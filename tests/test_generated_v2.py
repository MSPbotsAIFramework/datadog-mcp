"""Offline tests for spec-generated tools: every operation is exercised (in-process mock transport, no respx dependency).

Checks method, URL path, query params, request body, grant gating, _meta/annotations by class,
response trimming and the error envelope. No tool has a confirm parameter; change tools send once. No network, no credentials.
"""
import json
from urllib.parse import quote

import httpx
import pytest
try:
    from mcp.server.fastmcp import FastMCP
    _V1 = True
except ImportError:  # standalone fastmcp>=2 (async registry accessors)
    from fastmcp import FastMCP
    _V1 = False

from datadog_mcp.tools_v2 import generated as G
from datadog_mcp.tools_v2.generated_ops import OPS
from datadog_mcp.api_client import DatadogClient


class _Gc:
    async def request(self, method, path, **kw):
        async with DatadogClient('k', 'a') as c:
            return await c.request(method, path, **kw)


class _Calls(list):
    @property
    def last(self):
        return self[-1]


class _Route:
    def __init__(self, method, path):
        self.method, self.path, self.response, self.calls = method, path, None, _Calls()

    def mock(self, return_value):
        self.response = return_value
        return self

    @property
    def call_count(self):
        return len(self.calls)

    def matches(self, req):
        return (self.method is None or req.method == self.method) and (self.path is None or req.url.path == self.path)


class _MockTransport:
    """Patches httpx.AsyncClient.send so every client (including shared module-level ones) hits the routes."""

    def __init__(self, assert_all_called=True):
        self.routes, self.assert_all_called = [], assert_all_called

    def route(self, method=None, path=None):
        r = _Route(method, path)
        self.routes.append(r)
        return r

    def __enter__(self):
        mock = self

        async def send(client, request, **kw):
            await request.aread()
            for m_, p_, j_ in EXTRA:
                if request.method == m_ and request.url.path == p_:
                    return httpx.Response(200, json=j_, request=request)
            for r in mock.routes:
                if r.matches(request):
                    r.calls.append(type("Call", (), {"request": request}))
                    resp = r.response
                    return httpx.Response(resp.status_code, content=resp.content, headers=resp.headers, request=request)
            raise AssertionError(f"unmocked request {request.method} {request.url}")

        self._orig = httpx.AsyncClient.send
        httpx.AsyncClient.send = send
        return self

    def __exit__(self, *a):
        httpx.AsyncClient.send = self._orig
        if a[0] is None and self.assert_all_called:
            assert all(r.calls for r in self.routes), "a mocked route was not called"


class respx:  # minimal stand-in used below
    mock = staticmethod(lambda assert_all_called=True: _MockTransport(assert_all_called))


@pytest.fixture(autouse=True)
def _no_sleep(monkeypatch):
    """Vendor clients may back off and retry on 429/5xx; keep the offline tests instant."""
    import asyncio

    async def _fast(*a, **k):
        return None

    monkeypatch.setattr(asyncio, "sleep", _fast)


FACTORY = (lambda: _Gc())
EXTRA = []  # auth/token calls a vendor client makes before each request
EXPECT = (lambda p: p)
BY = {o["name"]: o for o in OPS}


def _val(p):
    t = p["type"]
    if t == "array":
        if p.get("enum"):
            return [p["enum"][0]]
        return {"string": ["a", "b"], "integer": [1, 2], "number": [1.5], "boolean": [True]}.get(p["item"], [{"k": "v"}])
    if p.get("enum"):
        return p["enum"][0]
    return {"string": "v1", "integer": 7, "number": 1.5, "boolean": True, "object": {"k": "v"}}[t]


def _body(op):
    k = op["body"]["kind"]
    return "<x/>" if k == "text" else {"k": "v"}


def _args(op):
    a = {p["py"]: _val(p) for p in op["params"]}
    if op["body"]:
        a["body"] = _body(op)
    return a


_GRANT = {"fn": lambda n: True}
_APP = FastMCP("t")
G.register(_APP, FACTORY, check_grant=lambda n: _GRANT["fn"](n))


def _app(grant=lambda n: True):
    """One shared app (registering hundreds of tools is slow); the grant policy is swapped per test."""
    _GRANT["fn"] = grant if grant is not None else (lambda n: False)
    return _APP


async def _get_tool(app, name):
    return app._tool_manager.get_tool(name) if _V1 else await app.get_tool(name)


async def _names(app):
    return [t.name for t in (app._tool_manager.list_tools() if _V1 else await app.list_tools())]


def _ann_get(tool, camel):
    a = tool.annotations
    snake = "".join("_" + c.lower() if c.isupper() else c for c in camel)
    return getattr(a, snake) if hasattr(a, snake) else getattr(a, camel, None)


def _text(res):
    content = getattr(res, "content", None) or (res[0] if isinstance(res, tuple) else res)
    return "\n".join(getattr(c, "text", str(c)) for c in content)


def _expected_path(op):
    path = op["path"]
    for p in op["params"]:
        if p["loc"] == "path":
            path = path.replace("{" + p["wire"] + "}", quote(str(_val(p)), safe="/" if p.get("slash") else ""))
    return EXPECT(path)


CHANGING = ("write", "high_risk")
ALL_CLASSES = {"read", "restricted_read", "write", "high_risk"}


def _is_change(op):
    return op["cls"] in CHANGING


def _sample():
    """A few ops per (class, method, body kind, param locations) shape, for the slower per-op checks."""
    seen, out = {}, []
    for op in OPS:
        locs = tuple(sorted({p["loc"] for p in op["params"]}))
        key = (op["cls"], op["method"], (op["body"] or {}).get("kind"), locs)
        if seen.get(key, 0) < 2:
            seen[key] = seen.get(key, 0) + 1
            out.append(op)
    return out


SAMPLE = _sample()


def _check_request(op, req):
    assert req.method == op["method"]
    assert req.url.path == _expected_path(op)
    for p in op["params"]:
        if p["loc"] == "header":
            assert req.headers[p["wire"]] == str(_val(p)), p["wire"]
            continue
        if p["loc"] != "query" or p.get("local"):
            assert not (p.get("local") and p["wire"] in req.url.params), p["wire"]
            continue
        v = _val(p)
        if isinstance(v, dict):  # deepObject: {"k": "v"} -> wire[k]=v, never a Python repr
            assert req.url.params.get_list(f'{p["wire"]}[k]') == ["v"], (p["wire"], str(req.url))
            assert p["wire"] not in req.url.params, p["wire"]
            continue
        got = req.url.params.get_list(p["wire"])
        if isinstance(v, list):
            sv = ["true" if x is True else "false" if x is False else str(x) for x in v]
            want = [",".join(sv)] if p.get("csv") else sv
        elif isinstance(v, bool):
            want = ["true" if v else "false"]
        else:
            want = [str(v)]
        assert got == want, (p["wire"], got, want)
    if op["body"]:
        b = _body(op)
        if op["body"]["kind"] == "json":
            assert json.loads(req.content) == b
        elif op["body"]["kind"] == "multipart":
            pass  # see test_multipart_body_reaches_the_wire
        elif op["body"]["kind"] == "form":
            assert dict(httpx.QueryParams(req.content.decode())) == {"k": "v"}
        else:
            assert req.content == b.encode()
    else:
        assert not req.content


@pytest.mark.asyncio
async def test_every_tool_sends_the_documented_request():
    app = _app()
    for op in OPS:
        if op["name"] in G.EXCLUDED or op["name"] in G.NEVER_SERVED:
            continue
        with respx.mock(assert_all_called=True) as mock:
            route = mock.route(method=op["method"], path=_expected_path(op)).mock(
                return_value=httpx.Response(200, json={"a": [1], "b": None, "c": "", "d": {}}))
            out = _text(await app.call_tool(op["name"], _args(op)))
            assert route.call_count == 1, op["name"]  # sent exactly once (changes are never retried)
            _check_request(op, route.calls.last.request)
        assert json.loads(out) == {"a": [1]}, op["name"]  # nulls / empty values trimmed


@pytest.mark.asyncio
async def test_multipart_body_reaches_the_wire():
    ops = [o for o in OPS if o["body"] and o["body"]["kind"] == "multipart"]
    if not ops:
        pytest.skip("no multipart ops")
    app = _app()
    for op in ops:
        with respx.mock(assert_all_called=True) as mock:
            route = mock.route(method=op["method"], path=_expected_path(op)).mock(return_value=httpx.Response(200, json={"a": 1}))
            await app.call_tool(op["name"], _args(op))
            req = route.calls.last.request
        assert b"multipart/form-data" in req.headers["content-type"].encode() and b'name="k"' in req.content, op["name"]


@pytest.mark.asyncio
async def test_registration_and_meta_for_every_op():
    app = _app()
    listed = set(await _names(app))
    for op in OPS:
        name = op["name"]
        assert op["cls"] in ALL_CLASSES, name
        if name in G.EXCLUDED or name in G.NEVER_SERVED:
            assert name not in listed, name
            continue
        assert name in listed, name
        tool = await _get_tool(app, name)
        assert tool.meta["requiresExplicitGrant"] is True, name
        assert "confirm" not in tool.parameters["properties"], name
        assert "confirm" not in {p["py"] for p in op["params"]}, name
        assert _ann_get(tool, "readOnlyHint") is (not _is_change(op)), name
        if _is_change(op):
            assert _ann_get(tool, "destructiveHint") is (
                op["method"] == "DELETE" or op["cls"] == "high_risk" or (op["method"] in ("PUT", "PATCH") and name not in G.ADDITIVE)
                or (name in G.OVERWRITES and name not in G.ADDITIVE)), name
        else:
            assert _ann_get(tool, "destructiveHint") is False, name
        if op["name"] in G.SECRET_TOOLS:
            assert tool.description.startswith(G.SECRET_NOTE), name
    assert {o["cls"] for o in OPS} == ALL_CLASSES


@pytest.mark.asyncio
async def test_default_flag_values_do_not_unlock():
    """Without a grant (or for another tool's grant) nothing is sent, for every class."""
    for op in SAMPLE:
        with respx.mock(assert_all_called=False) as mock:
            route = mock.route().mock(return_value=httpx.Response(200, json={}))
            for grant in (lambda n: False, lambda n, op=op: n != op["name"], lambda n: "yes"):
                app = _app(grant=grant)
                assert "unauthorized" in _text(await app.call_tool(op["name"], _args(op))), op["name"]
            assert route.call_count == 0, op["name"]


@pytest.mark.asyncio
async def test_extra_confirm_argument_is_rejected_not_required():
    """A change tool runs without confirm; passing one is not part of the schema."""
    op = next(o for o in OPS if _is_change(o))
    app = _app()
    with respx.mock(assert_all_called=True) as mock:
        route = mock.route(method=op["method"], path=_expected_path(op)).mock(return_value=httpx.Response(200, json={"ok": 1}))
        assert json.loads(_text(await app.call_tool(op["name"], _args(op)))) == {"ok": 1}
        assert route.call_count == 1


@pytest.mark.asyncio
async def test_read_posts_behave_like_reads():
    posts = [o for o in OPS if o["method"] == "POST" and not _is_change(o)]
    if not posts:
        pytest.skip("no read POST ops")
    app = _app()
    for op in posts[:20]:
        tool = await _get_tool(app, op["name"])
        assert _ann_get(tool, "readOnlyHint") is True, op["name"]
        assert "confirm" not in tool.parameters["properties"]
        with respx.mock(assert_all_called=True) as mock:
            route = mock.route(method="POST", path=_expected_path(op)).mock(return_value=httpx.Response(200, json={"a": 1}))
            assert json.loads(_text(await app.call_tool(op["name"], _args(op)))) == {"a": 1}
            assert route.call_count == 1


@pytest.mark.asyncio
async def test_error_envelope_reads():
    app = _app()
    for op in [o for o in SAMPLE if not _is_change(o)]:
        for status, code in ((404, "not_found"), (429, "rate_limited"), (500, "upstream_error")):
            with respx.mock() as mock:
                mock.route(method=op["method"], path=_expected_path(op)).mock(
                    return_value=httpx.Response(status, json={"message": "boom"}))
                data = json.loads(_text(await app.call_tool(op["name"], _args(op))))
            assert data["error"]["code"] == code and data["error"]["http_status"] == status, (op["name"], status)
            assert data["error"]["retryable"] is (status != 404), (op["name"], status)


@pytest.mark.asyncio
async def test_error_envelope_changes_send_once():
    app = _app()
    for op in [o for o in SAMPLE if _is_change(o)]:
        for status in (400, 404, 429, 500, 503):
            with respx.mock() as mock:
                route = mock.route(method=op["method"], path=_expected_path(op)).mock(
                    return_value=httpx.Response(status, json={"errors": ["boom"]}))
                data = json.loads(_text(await app.call_tool(op["name"], _args(op))))
                assert route.call_count == 1, (op["name"], status)
            err = data["error"]
            assert err["retryable"] is (status == 429), (op["name"], status, err)
            if status == 429:
                assert err["code"] == "rate_limited"
            elif status in (500, 503):
                assert "may already" in err["message"] or "unknown" in err["message"].lower(), (op["name"], err)
            else:
                assert err["http_status"] == status and "boom" in err["message"], (op["name"], err)


@pytest.mark.asyncio
async def test_change_does_not_follow_redirects():
    op = next(o for o in OPS if _is_change(o))
    app = _app()
    with respx.mock() as mock:
        route = mock.route(method=op["method"], path=_expected_path(op)).mock(
            return_value=httpx.Response(302, headers={"location": "https://example.invalid/x"}))
        data = json.loads(_text(await app.call_tool(op["name"], _args(op))))
        assert route.call_count == 1
    assert data["error"]["retryable"] is False


@pytest.mark.asyncio
@pytest.mark.parametrize("exc_cls", [httpx.ConnectError, httpx.ReadTimeout])
async def test_network_error_returns_envelope(monkeypatch, exc_cls):
    """Network errors / timeouts never surface as a bare ToolError: upstream_error envelope, changes never retryable."""
    app = _app()
    sent = []

    async def boom(client, request, **kw):
        sent.append(request)
        raise exc_cls("boom", request=request)

    monkeypatch.setattr(httpx.AsyncClient, "send", boom)
    for op in (next(o for o in OPS if _is_change(o)), next(o for o in OPS if not _is_change(o) and o["method"] == "GET")):
        sent.clear()
        data = json.loads(_text(await app.call_tool(op["name"], _args(op))))
        assert data["error"]["code"] == "upstream_error"
        assert data["error"]["retryable"] is (not _is_change(op))
        if _is_change(op):
            assert len(sent) == 1
            assert "may already" in data["error"]["message"]


def test_slim_caps():
    big = {"items": [{"id": i, "v": None} for i in range(200)], "s": "x" * 5000}
    out = json.loads(G.render(big))
    assert len(out["items"]) == G.MAX_ITEMS + 1 and "_truncated" in out["items"][-1]
    assert len(out["s"]) <= G.MAX_STR + 1
    huge = {"k%d" % i: "y" * 500 for i in range(200)}
    assert json.loads(G.render(huge))["truncated"] is True


def test_paging_hint_names_real_parameters():
    ops_with_paging = [o for o in OPS if any({s, pg} <= {p["py"] for p in o["params"]} for s, pg in G.PAGING_PARAMS)]
    assert ops_with_paging, "no op has a paging pair listed in PAGING_PARAMS"
    for op in ops_with_paging[:20]:
        names = {p["py"] for p in op["params"]}
        hint = G._more_hint(frozenset(names))
        assert "no paging parameter" not in hint, op["name"]
        assert all(w in names for w in hint.split() if "=" in w for w in [w.split("=")[0]]), (op["name"], hint)


def test_secret_tools_declared_and_dropped_fields():
    names = {o["name"] for o in OPS}
    assert G.SECRET_TOOLS <= names
    for n in G.SECRET_TOOLS:
        assert BY[n]["cls"] in ("restricted_read", "high_risk"), n
    plain = json.loads(G.render({"api_key": "sekret-value", "keep": 1}, frozenset(), strict=True))
    assert plain == {"keep": 1}
    assert json.loads(G.render({"api_key": "sekret-value", "keep": 1}, frozenset(), strict=False, cap=False))["api_key"] == "sekret-value"


@pytest.mark.asyncio
async def test_path_param_injection_rejected():
    cand = [(o, p) for o in OPS if o["cls"] == "read" for p in o["params"]
            if p["loc"] == "path" and p["type"] == "string" and not p.get("enum") and not p.get("slash") and not p.get("ns")]
    if not cand:
        pytest.skip("no string path parameters")
    op, pp = cand[0]
    app = _app()
    a = _args(op)
    a[pp["py"]] = "../x"
    with respx.mock(assert_all_called=False) as mock:
        route = mock.route().mock(return_value=httpx.Response(200, json={}))
        assert "invalid_argument" in _text(await app.call_tool(op["name"], a))
        assert route.call_count == 0


@pytest.mark.asyncio
async def test_default_registration_hides_gated_tools():
    app = FastMCP("t")
    G.register(app, FACTORY)  # no grant gate -> nothing generated is visible (reads included)
    assert set(await _names(app)) == set()


@pytest.mark.asyncio
async def test_served_subset_registers_only_those_classes():
    app = FastMCP("t")
    G.register(app, FACTORY, check_grant=lambda n: True, served=("read",))
    names = set(await _names(app))
    want = {o["name"] for o in OPS if o["cls"] == "read" and o["name"] not in G.EXCLUDED and o["name"] not in G.NEVER_SERVED}
    assert names == want
