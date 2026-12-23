"""Review of the security_cloud op table: classes, effects, secrets, gating."""
import json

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
from datadog_mcp.tools_v2.generated_ops import security_cloud as T
from datadog_mcp.tools_v2.notes import security_cloud as N

OPS = T.OPS
BY = {o["name"]: o for o in OPS}
WRITES = [o for o in OPS if o["cls"] in ("write", "high_risk")]


class _Gc:
    async def request(self, method, path, **kw):
        async with DatadogClient("k", "a") as c:
            return await c.request(method, path, **kw)


def _app():
    app = FastMCP("t")
    G.register(app, lambda: _Gc(), check_grant=lambda n: True)
    return app


async def _tools(app):
    return app._tool_manager.list_tools() if _V1 else await app.list_tools()


def _text(res):
    content = getattr(res, "content", None) or (res[0] if isinstance(res, tuple) else res)
    return "\n".join(getattr(c, "text", str(c)) for c in content)


def test_no_secret_tools_in_this_domain():
    assert N.SECRET_TOOLS == set()
    assert not N.SECRET_TOOLS & set(BY)


def test_classes():
    assert len(OPS) == 154
    for o in OPS:
        if o["method"] == "DELETE":
            assert o["cls"] == "high_risk", o["name"]
        if o["method"] in ("PUT", "PATCH") or (o["method"] == "POST" and o["cls"] == "read"):
            assert o["cls"] in ("write", "high_risk", "read"), o["name"]
        if o["method"] == "GET":
            assert o["cls"] in ("read", "restricted_read"), o["name"]
    assert BY["datadog_v2_create_aws_on_demand_task_cf436d"]["cls"] == "write"
    for n in ("convert_security_monitoring_rule_from_jsonto__66310e", "test_security_monitoring_rule_5b3d97"):
        assert BY["datadog_v2_" + n]["cls"] == "read"


def test_effects_for_every_write():
    assert set(N.EFFECTS) == {o["name"] for o in WRITES}
    for n, t in N.EFFECTS.items():
        assert t.endswith(".") and len(t) < 220 and "confirm" not in t.lower(), n
        if BY[n]["method"] == "DELETE" and "restore" not in t:
            assert "undo" in t or "restored" in t, n


def test_summaries_and_params_clean():
    for o in OPS:
        s = o["summary"]
        assert s.strip() and "<br" not in s and "](http" not in s, o["name"]
        assert all(p["wire"] != "confirm" for p in o["params"]), o["name"]


@pytest.mark.asyncio
async def test_registered_with_explicit_grant_and_effects():
    tools = {t.name: t for t in await _tools(_app())}
    for name, o in BY.items():
        assert tools[name].meta["requiresExplicitGrant"] is True
        if name in N.EFFECTS:
            assert N.EFFECTS[name] in tools[name].description


def test_plain_tools_withhold_secret_fields():
    data = {"data": [{"id": "1", "attributes": {"password": "S3CRET", "api_key": "S3CRET", "client_secret": "S3CRET", "ok": "yes"}}]}
    out = G.render(data)
    assert "S3CRET" not in out and "yes" in out


@pytest.mark.asyncio
async def test_fake_upstream_secret_withheld_by_tool(monkeypatch):
    async def send(client, request, **kw):
        return httpx.Response(200, json={"data": {"id": "1", "attributes": {"password": "S3CRET", "client_secret": "S3CRET", "name": "n"}}}, request=request)

    monkeypatch.setattr(httpx.AsyncClient, "send", send)
    out = _text(await _app().call_tool("datadog_v2_get_security_filter_17db77", {"security_filter_id": "abc"}))
    assert "S3CRET" not in out and json.loads(out)["data"]["attributes"]["name"] == "n"
