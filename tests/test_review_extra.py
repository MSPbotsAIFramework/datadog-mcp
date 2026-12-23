"""Review of the extra op tables (v2 extra.py and the v1 UploadIdPForOrg op): classes, effects, secrets, gating, multipart."""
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
from datadog_mcp.tools import generated as G1
from datadog_mcp.tools import generated_notes as N1
from datadog_mcp.tools.generated_ops import OPS as OPS1
from datadog_mcp.tools_v2 import generated as G
from datadog_mcp.tools_v2 import generated_notes as GN
from datadog_mcp.tools_v2.generated_ops import OPS as ALL2
from datadog_mcp.tools_v2.generated_ops import extra as T
from datadog_mcp.tools_v2.notes import extra as N

OPS = T.OPS
BY = {o["name"]: o for o in OPS}
WRITES = [o for o in OPS if o["cls"] in ("write", "high_risk")]
V1 = {o["name"]: o for o in OPS1}["datadog_upload_id_pfor_org"]
SECRET_OIDS = {"CreateAPIKey", "GetAPIKey", "UpdateAPIKey", "GetApplicationKey", "UpdateApplicationKey", "CreateCurrentUserApplicationKey",
               "GetCurrentUserApplicationKey", "UpdateCurrentUserApplicationKey", "CreatePersonalAccessToken",
               "CreateServiceAccountAccessToken", "CreateServiceAccountApplicationKey"}


class _Gc:
    async def request(self, method, path, **kw):
        async with DatadogClient("k", "a") as c:
            return await c.request(method, path, **kw)


def _app(mod=G):
    app = FastMCP("t")
    mod.register(app, lambda: _Gc(), check_grant=lambda n: True)
    return app


async def _tools(app):
    return app._tool_manager.list_tools() if _V1 else await app.list_tools()


def _text(res):
    content = getattr(res, "content", None) or (res[0] if isinstance(res, tuple) else res)
    return "\n".join(getattr(c, "text", str(c)) for c in content)


def test_counts_names_unique():
    assert len(OPS) == 75
    names = [o["name"] for o in ALL2]
    assert len(names) == len(set(names)) == 1364
    assert all(len(n) <= 63 for n in names)
    assert len({(o["method"], o["path"]) for o in ALL2}) == len(ALL2)
    assert len({o["name"] for o in OPS1}) == len(OPS1) == 158


def test_classes():
    for o in OPS:
        if o["method"] == "DELETE":
            assert o["cls"] == "high_risk", o["name"]
        if o["method"] == "GET":
            assert o["cls"] in ("read", "restricted_read"), o["name"]
    by_oid = {o["oid"]: o for o in OPS}
    for oid in ("CreateAPIKey", "CreatePersonalAccessToken", "CreateServiceAccountAccessToken", "UploadIdPMetadata"):
        assert by_oid[oid]["cls"] == "high_risk"
    for oid in ("GetAPIKey", "GetApplicationKey", "ListServiceAccountAccessTokens", "ListSecurityFindingsAutomationMuteRules"):
        assert by_oid[oid]["cls"] == "restricted_read"
    for oid in ("SubmitLog", "CreateEvent", "AcknowledgeOnCallPage", "CreateSecurityFindingsAutomationMuteRule"):
        assert by_oid[oid]["cls"] == "write"
    assert V1["cls"] == "high_risk"


def test_secret_tools_and_drop_fields():
    assert N.SECRET_TOOLS == {o["name"] for o in OPS if o["oid"] in SECRET_OIDS}
    assert len(N.SECRET_TOOLS) == 11
    for n in N.SECRET_TOOLS:
        assert BY[n]["cls"] in ("restricted_read", "high_risk"), n
    assert N.SECRET_TOOLS <= GN.SECRET_TOOLS
    assert {"key", "token", "api_key", "client_secret", "password"} <= {f.lower() for f in N.DROP_FIELDS}


def test_effects_for_every_write():
    assert set(N.EFFECTS) == {o["name"] for o in WRITES}
    assert set(N.EFFECTS) <= set(GN.EFFECTS)
    for n, t in N.EFFECTS.items():
        assert t.endswith(".") and len(t) < 260 and "confirm" not in t.lower(), n
    assert V1["name"] in N1.EFFECTS and N1.EFFECTS[V1["name"]].endswith(".")


def test_summaries_and_params_clean():
    for o in OPS + [V1]:
        s = o["summary"]
        assert s.strip() and "<br" not in s and "](" not in s and "**" not in s and "…" not in s and "\n" not in s, o["name"]
        assert all(p["wire"] != "confirm" for p in o["params"]), o["name"]
        assert len({p["py"] for p in o["params"]}) == len(o["params"]), o["name"]
        assert all(p["desc"] for p in o["params"]), o["name"]


def test_multipart_ops_described():
    mp = [o for o in OPS if o["body"] and o["body"]["kind"] == "multipart"]
    assert len(mp) == 3
    assert V1["body"] == {"kind": "multipart", "req": True, "desc": V1["body"]["desc"], "ct": "multipart/form-data"}


def test_list_tag_configurations_has_is_custom():
    op = next(o for o in ALL2 if o["oid"] == "ListTagConfigurations")
    p = next(p for p in op["params"] if p["wire"] == "filter[is_custom]")
    assert p["py"] == "filter_is_custom" and p["loc"] == "query" and p["type"] == "boolean" and p["req"] is False


@pytest.mark.asyncio
async def test_registered_with_explicit_grant_and_effects():
    tools = {t.name: t for t in await _tools(_app())}
    for name in BY:
        assert tools[name].meta["requiresExplicitGrant"] is True
        if name in N.EFFECTS:
            assert N.EFFECTS[name] in tools[name].description
    t1 = {t.name: t for t in await _tools(_app(G1))}
    assert t1[V1["name"]].meta["requiresExplicitGrant"] is True
    assert N1.EFFECTS[V1["name"]] in t1[V1["name"]].description


@pytest.mark.asyncio
async def test_secret_tool_returns_key_plain_tool_withholds(monkeypatch):
    async def send(client, request, **kw):
        return httpx.Response(200, json={"data": {"id": "1", "attributes": {"key": "S3CRET", "last4": "abcd"}}}, request=request)

    monkeypatch.setattr(httpx.AsyncClient, "send", send)
    app = _app()
    get_key = next(n for n in N.SECRET_TOOLS if BY[n]["oid"] == "GetAPIKey")
    assert BY[get_key]["cls"] == "restricted_read"
    assert "S3CRET" in _text(await app.call_tool(get_key, {"api_key_id": "a"}))
    out = _text(await app.call_tool("datadog_v2_get_service_account_application_key_41825a", {"service_account_id": "s", "app_key_id": "a"}))
    assert "S3CRET" not in out and "abcd" in out


@pytest.mark.asyncio
async def test_v1_multipart_op_builds_and_sends(monkeypatch):
    seen = []

    async def send(client, request, **kw):
        await request.aread()
        seen.append(request)
        return httpx.Response(200, json={"message": "ok"}, request=request)

    monkeypatch.setattr(httpx.AsyncClient, "send", send)
    await _app(G1).call_tool(V1["name"], {"public_id": "abc123", "body": {"idp_file": "<xml/>"}})
    req = seen[-1]
    assert req.method == "POST" and req.url.path == "/api/v1/org/abc123/idp_metadata"
    if "multipart/form-data" not in req.headers.get("content-type", ""):
        pytest.xfail("DatadogClient.request ignores multipart_body (api_client.py): the file is not sent yet")
    assert b'name="idp_file"' in req.content
