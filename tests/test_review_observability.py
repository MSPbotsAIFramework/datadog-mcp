"""Review checks for the observability op table: classes, secret handling, effects, summaries."""
import json
import re

import httpx
import pytest

try:
    from mcp.server.fastmcp import FastMCP
    _V1 = True
except ImportError:
    from fastmcp import FastMCP
    _V1 = False

from datadog_mcp.api_client import DatadogClient
from datadog_mcp.tools_v2 import generated as G
from datadog_mcp.tools_v2.generated_ops.observability import OPS
from datadog_mcp.tools_v2.notes import observability as N

BY = {o["name"]: o for o in OPS}
LONG_URL = "https://bucket.s3.amazonaws.com/" + "a" * 900 + "?X-Amz-Signature=deadbeef"
SECRET = {n for n in BY if n.startswith(("datadog_v2_get_test_file_download_url", "datadog_v2_get_test_file_multipart_presigned_urls"))}


class _Gc:
    async def request(self, method, path, **kw):
        async with DatadogClient("k", "a") as c:
            return await c.request(method, path, **kw)


def _app():
    app = FastMCP("t")
    G.register(app, lambda: _Gc(), check_grant=lambda n: True, served=("read", "restricted_read", "write", "high_risk"))
    return app


async def _tool(app, name):
    return app._tool_manager.get_tool(name) if _V1 else await app.get_tool(name)


def _text(res):
    content = getattr(res, "content", None) or (res[0] if isinstance(res, tuple) else res)
    return "\n".join(getattr(c, "text", str(c)) for c in content)


@pytest.fixture
def upstream(monkeypatch):
    box = {"json": {}}

    async def send(client, request, **kw):
        await request.aread()
        return httpx.Response(200, json=box["json"], request=request)

    monkeypatch.setattr(httpx.AsyncClient, "send", send)
    return box


def _short(n):
    return n[len("datadog_v2_"):]


def test_secret_tools_declared_and_classed():
    assert N.SECRET_TOOLS == SECRET and len(SECRET) == 2
    for n in SECRET:
        assert BY[n]["cls"] in ("restricted_read", "high_risk")
    assert BY[next(n for n in SECRET if "download_url" in n)]["cls"] == "restricted_read"
    assert BY[next(n for n in SECRET if "multipart" in n)]["cls"] == "high_risk"


@pytest.mark.parametrize("short,cls", [
    ("query_scalar_data_af45de", "restricted_read"), ("query_timeseries_data_c4fdf5", "restricted_read"),
    ("create_logs_custom_destination_8c4a04", "high_risk"), ("update_logs_custom_destination_c654db", "high_risk"),
    ("delete_logs_archive_dac3bc", "high_risk"), ("create_restriction_query", "high_risk"),
    ("list_logs_45a2a1", "restricted_read"), ("submit_metrics_6f4c04", "write"), ("get_spans_metric_7ce01b", "read"),
])
def test_classes(short, cls):
    assert BY["datadog_v2_" + short]["cls"] == cls


def test_every_change_has_effect_and_no_confirm():
    for o in OPS:
        assert all(p["py"] != "confirm" for p in o["params"])
        if o["cls"] in ("write", "high_risk"):
            e = N.EFFECTS.get(o["name"])
            assert e and e.endswith(".") and "\n" not in e, o["name"]
        else:
            assert o["name"] not in N.EFFECTS
    assert set(N.EFFECTS) <= set(BY)


def test_deletes_say_recovery():
    for o in OPS:
        if o["method"] == "DELETE" and o["cls"] == "high_risk":
            assert re.search(r"cannot be undone|can be|again", N.EFFECTS[o["name"]], re.I), o["name"]


def test_summaries_clean():
    for o in OPS:
        s = o["summary"]
        assert s.strip() and "<br" not in s and "**" not in s and "](" not in s and "\n" not in s, o["name"]
        for p in o["params"]:
            assert p.get("desc"), (o["name"], p["py"])


def test_no_param_reaches_withheld_fields():
    bad = re.compile(r"password|secret|token|api_?key|private", re.I)
    for o in OPS:
        for p in o["params"]:
            assert not bad.search(p["wire"]), (o["name"], p["wire"])


@pytest.mark.asyncio
async def test_registered_with_explicit_grant():
    app = _app()
    for n in BY:
        t = await _tool(app, n)
        assert t.meta["requiresExplicitGrant"] is True, n


@pytest.mark.asyncio
async def test_plain_tool_withholds_secret_fields(upstream):
    upstream["json"] = {"data": [{"attributes": {"author_uuid": "u1", "payload": {
        "config": {"request": {"basicAuth": {"username": "bob", "password": "hunter2"}, "headers": {"Authorization": "Bearer abc", "Accept": "x"}}}}}}]}
    app = _app()
    name = "datadog_v2_list_synthetics_test_versions_795abb"
    out = _text(await app.call_tool(name, {"public_id": "abc-def-ghi"}))
    assert "hunter2" not in out and "Bearer abc" not in out
    assert "bob" in out


@pytest.mark.asyncio
async def test_secret_tool_returns_long_url_whole(upstream):
    upstream["json"] = {"url": LONG_URL}
    app = _app()
    name = next(n for n in SECRET if "download_url" in n)
    out = _text(await app.call_tool(name, {"public_id": "abc-def-ghi", "body": {"bucketKey": "k"}}))
    assert json.loads(out)["url"] == LONG_URL
    tool = await _tool(app, name)
    assert tool.description.startswith("Returns a password / secret in plain text.")


@pytest.mark.asyncio
async def test_plain_tool_caps_long_string(upstream):
    upstream["json"] = {"data": {"attributes": {"note": "b" * 2000}}}
    out = _text(await _app().call_tool("datadog_v2_get_synthetics_test_result_426d1b", {"public_id": "abc-def-ghi", "result_id": "1"}))
    assert "b" * 2000 not in out
