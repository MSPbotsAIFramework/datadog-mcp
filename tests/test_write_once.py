"""Changes are sent exactly once and failures are worded by outcome (httpx.MockTransport, no network)."""
from __future__ import annotations

import json
import logging

import httpx
import pytest
from mcp.server.fastmcp import FastMCP

import datadog_mcp.api_client as api_client_module
from datadog_mcp.api_client import DatadogClient
from datadog_mcp.errors import NOT_CARRIED_OUT, UNKNOWN_RESULT
from datadog_mcp.logging_utils import logger as dd_logger, mask_path
from datadog_mcp.server import RequestCredentials, _credentials, build_mcp
from datadog_mcp.tools import generated as G

_real_init = httpx.AsyncClient.__init__
STATE: dict = {}


@pytest.fixture(autouse=True)
def transport(monkeypatch):
    calls = []
    STATE["calls"] = calls

    def handler(req: httpx.Request) -> httpx.Response:
        calls.append(req)
        out = STATE["answer"]
        if isinstance(out, Exception):
            raise out
        return out

    def init(self, *a, **kw):
        kw["transport"] = httpx.MockTransport(handler)
        _real_init(self, *a, **kw)

    monkeypatch.setattr(httpx.AsyncClient, "__init__", init)
    monkeypatch.setattr(api_client_module.asyncio, "sleep", _no_sleep)
    return calls


async def _no_sleep(_s):
    return None


class _Gc:
    async def request(self, method, path, **kw):
        async with DatadogClient("k", "a") as c:
            return await c.request(method, path, **kw)


_APP = FastMCP("t")
G.register(_APP, lambda: _Gc(), check_grant=lambda n: True)


def _text(res):
    content = getattr(res, "content", None) or (res[0] if isinstance(res, tuple) else res)
    return "\n".join(getattr(c, "text", str(c)) for c in content)


async def _generated():
    out = _text(await _APP.call_tool("datadog_submit_service_check", {"body": [{"check": "c", "status": 0}], "confirm": True}))
    return json.loads(out)


async def _mute():
    mcp = build_mcp()
    token = _credentials.set(RequestCredentials(api_key="k", application_key="a", site=None))
    try:
        out = _text(await mcp.call_tool("datadog_mute_monitor", {"monitor_id": 42}))
    finally:
        _credentials.reset(token)
    return json.loads(out)


CASES = [
    (httpx.Response(500, json={"errors": ["boom"]}), "unknown"),
    (httpx.Response(502, text="bad gateway"), "unknown"),
    (httpx.ReadTimeout("slow"), "unknown"),
    (httpx.ConnectError("gone"), "unknown"),
    (httpx.Response(301, headers={"Location": "https://elsewhere.example/x"}), "unknown"),
    (httpx.Response(302, headers={"Location": "/y"}), "unknown"),
    (httpx.Response(200, content=b""), "unknown"),
    (httpx.Response(200, text="<html>login</html>"), "unknown"),
    (httpx.Response(429, headers={"Retry-After": "1"}, json={"errors": ["slow down"]}), "rate"),
    (httpx.Response(403, json={"errors": ["Forbidden: missing scope monitors_write", "second reason"]}), "refused"),
]


@pytest.mark.asyncio
@pytest.mark.parametrize("runner", [_generated, _mute])
@pytest.mark.parametrize("answer,kind", CASES)
async def test_failure_sent_once(transport, runner, answer, kind):
    STATE["answer"] = answer
    err = (await runner())["error"]
    assert len(transport) == 1
    if kind == "unknown":
        assert err["message"] == UNKNOWN_RESULT and err["retryable"] is False
    elif kind == "rate":
        assert err["message"] == NOT_CARRIED_OUT and err["retryable"] is True
    else:
        assert "missing scope monitors_write" in err["message"] and "second reason" in err["message"]
        assert err["retryable"] is False and err["code"] == "unauthorized"


@pytest.mark.asyncio
async def test_204_is_ok(transport):
    STATE["answer"] = httpx.Response(204)
    assert await _generated() == {"ok": True}
    assert len(transport) == 1
    out = await _mute()
    assert out["muted"] is True and len(transport) == 2


@pytest.mark.asyncio
async def test_reads_still_retry(transport):
    STATE["answer"] = httpx.Response(503, json={"errors": ["down"]})
    async with DatadogClient("k", "a") as c:
        with pytest.raises(Exception):
            await c.request("GET", "/api/v1/monitor/1")
    assert len(transport) == 4


@pytest.mark.asyncio
async def test_read_only_post_retries_and_side_effect_get_does_not(transport):
    STATE["answer"] = httpx.Response(429, json={"errors": ["slow"]})
    async with DatadogClient("k", "a") as c:
        with pytest.raises(Exception):
            await c.request("POST", "/api/v2/logs/events/search", json_body={}, read_only=True)
    assert len(transport) == 4
    transport.clear()
    STATE["answer"] = httpx.Response(503, json={"errors": ["down"]})
    async with DatadogClient("k", "a") as c:
        with pytest.raises(Exception):
            await c.request("GET", "/api/v1/x", side_effect=True)
    assert len(transport) == 1


@pytest.mark.asyncio
async def test_secret_path_masked_in_log_and_error(transport, caplog):
    STATE["answer"] = httpx.Response(400, json={"errors": ["no such token SECRETTOK123"]})
    dd_logger.propagate = True
    with caplog.at_level(logging.INFO, logger="datadog_mcp"):
        async with DatadogClient("key-123", "app-456") as c:
            with pytest.raises(Exception) as ei:
                await c.request("DELETE", "/api/v1/dashboard/public/SECRETTOK123")
    assert "SECRETTOK123" not in str(ei.value)
    logged = json.dumps([r.__dict__.get("path") for r in caplog.records]) + caplog.text
    assert "SECRETTOK123" not in logged and "***" in logged
    assert "key-123" not in logged and "app-456" not in logged
    assert mask_path("/api/v1/dashboard/public/abc/invitation") == "/api/v1/dashboard/public/***/invitation"


@pytest.mark.asyncio
async def test_multipart_form_and_raw_bodies_on_the_wire(transport):
    STATE["answer"] = httpx.Response(200, json={"ok": 1})
    async with DatadogClient("k", "a") as c:
        await c.request("POST", "/up", multipart_body={"idp_file": "<xml/>", "meta": {"a": 1}, "n": "x"})
        await c.request("POST", "/form", form_body={"a": "1", "b": "two"})
        await c.request("PUT", "/raw", content="<xml/>", content_type="application/xml")
        await c.request("POST", "/json", json_body={"a": 1})
    mp, form, raw, js = transport
    assert mp.headers["content-type"].startswith("multipart/form-data; boundary=")
    assert b'name="idp_file"; filename="idp_file"' in mp.content and b"<xml/>" in mp.content
    assert b'name="meta"' in mp.content and b'{"a": 1}' in mp.content and b'name="n"' in mp.content
    assert form.headers["content-type"] == "application/x-www-form-urlencoded" and form.content == b"a=1&b=two"
    assert raw.headers["content-type"] == "application/xml" and raw.content == b"<xml/>"
    assert js.headers["content-type"] == "application/json"
    assert all(r.headers["dd-api-key"] == "k" for r in transport)


@pytest.mark.asyncio
async def test_multipart_change_is_sent_once(transport):
    STATE["answer"] = httpx.Response(503, json={"errors": ["down"]})
    async with DatadogClient("k", "a") as c:
        with pytest.raises(Exception):
            await c.request("POST", "/up", multipart_body={"file": "x"})
    assert len(transport) == 1


@pytest.mark.asyncio
async def test_read_post_kwargs_make_post_queries_reads(transport):
    from datadog_mcp.tools import generated_notes as N1
    from datadog_mcp.tools_v2 import generated_notes as N2
    assert N1.READ_POST_KWARGS == N2.READ_POST_KWARGS == {"read_only": True}
    STATE["answer"] = httpx.Response(429, json={"errors": ["slow"]})
    async with DatadogClient("k", "a") as c:
        with pytest.raises(Exception):
            await c.request("POST", "/api/v2/q", json_body={}, **N1.READ_POST_KWARGS)
    assert len(transport) == 4
    transport.clear()
    STATE["answer"] = httpx.Response(200)
    async with DatadogClient("k", "a") as c:
        assert await c.request("POST", "/api/v2/q", json_body={}, **N1.READ_POST_KWARGS) == {}


def test_v2_masks_secure_record_values():
    from datadog_mcp.tools_v2 import generated as G2
    assert G2.MASKED == ("secure", "value")
    out = json.loads(G2.render({"vars": [{"name": "t", "secure": True, "value": "x"}, {"name": "u", "secure": False, "value": "y"}]},
                               frozenset(), strict=True))
    assert out["vars"][0].get("value") != "x"
    assert out["vars"][1]["value"] == "y"


def test_httpx_url_logger_is_quiet():
    import logging
    from datadog_mcp.logging_utils import configure_logging
    configure_logging()
    assert logging.getLogger("httpx").getEffectiveLevel() >= logging.WARNING


def test_v1_drops_header_and_secure_values():
    from datadog_mcp.tools import generated as g
    out = g.render({"config": {"request": {"headers": {"Authorization": "Bearer SEC1"}},
                               "variables": [{"secure": True, "value": "SEC2"}]}, "token": "SEC4"}, frozenset(), strict=True)
    assert "SEC1" not in out and "SEC2" not in out and "SEC4" not in out
