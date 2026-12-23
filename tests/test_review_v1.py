"""Review checks for the v1 generated tools: classes of secret tools, withholding of secret fields, grant gating, effects."""
import asyncio
import json

import pytest
try:
    from mcp.server.fastmcp import FastMCP
    _V1 = True
except ImportError:
    from fastmcp import FastMCP
    _V1 = False

from datadog_mcp.tools import generated as G
from datadog_mcp.tools import generated_notes as N
from datadog_mcp.tools.generated_ops import OPS

BY = {o["name"]: o for o in OPS}
SECRET_FIELDS = {
    "datadog_create_child_org": {"api_key": {"key": "AKEY123"}, "application_key": {"hash": "APPHASH"}, "org": {"public_id": "p1"}},
    "datadog_create_private_location": {"config": {"authentication": {"id": "i", "key": "PLKEY"}}, "result_encryption": {"key": "ENCKEY"}},
    "datadog_create_public_dashboard": {"token": "TOK", "public_url": "https://p.datadoghq.com/sb/TOK", "title": "t"},
    "datadog_get_public_dashboard": {"token": "TOK", "public_url": "https://p.datadoghq.com/sb/TOK", "title": "t"},
    "datadog_update_public_dashboard": {"token": "TOK", "public_url": "https://p.datadoghq.com/sb/TOK", "title": "t"},
    "datadog_get_pager_duty_integration_service": {"service_name": "svc", "service_key": "PDKEY"},
}


class _Client:
    def __init__(self, data):
        self.data = data

    async def request(self, method, path, **kw):
        return self.data


def _call(name, data, grant=True):
    app = FastMCP("t")
    G.register(app, lambda: _Client(data), check_grant=lambda n: grant)
    args = {p["py"]: "x" for p in BY[name]["params"] if p["req"]}
    if BY[name]["body"] and BY[name]["body"]["req"]:
        args["body"] = {"k": "v"}
    res = asyncio.run(app.call_tool(name, args))
    content = getattr(res, "content", None) or (res[0] if isinstance(res, tuple) else res)
    return "\n".join(getattr(c, "text", str(c)) for c in content)


def _tools(app):
    return app._tool_manager.list_tools() if _V1 else asyncio.run(app.list_tools())


def test_secret_tools_are_known_and_restricted():
    assert N.SECRET_TOOLS == set(SECRET_FIELDS)
    for n in N.SECRET_TOOLS:
        assert BY[n]["cls"] in ("restricted_read", "high_risk"), n
        assert G._summary(BY[n]).startswith(G.SECRET_NOTE), n


def test_every_change_tool_has_effect_and_no_confirm():
    for o in OPS:
        if o["cls"] in G.CHANGING:
            assert N.EFFECTS.get(o["name"], "").strip().endswith("."), o["name"]
        assert all(p["py"] != "confirm" for p in o["params"])
        assert "<br" not in o["summary"].lower() and o["summary"].strip()


def test_registered_with_explicit_grant():
    app = FastMCP("t")
    G.register(app, lambda: None, check_grant=lambda n: True)
    tools = {t.name: t for t in _tools(app)}
    assert set(tools) == {o["name"] for o in OPS}
    for t in tools.values():
        assert (t.meta or {}).get("requiresExplicitGrant") is True, t.name


@pytest.mark.parametrize("name", sorted(SECRET_FIELDS))
def test_secret_tool_returns_secret(name):
    out = _call(name, SECRET_FIELDS[name])
    flat = json.dumps(SECRET_FIELDS[name])
    for v in ("AKEY123", "APPHASH", "PLKEY", "ENCKEY", "TOK", "PDKEY"):
        if v in flat:
            assert v in out, (name, v)


@pytest.mark.parametrize("name,field,value", [
    ("datadog_list_orgs", "api_key", "AKEY123"),
    ("datadog_get_org", "application_key", "APPHASH"),
    ("datadog_get_private_location", "secrets", "PLKEY"),
    ("datadog_get_apitest", "basicAuth", "BASICPW"),
    ("datadog_get_test", "clientSecret", "OAUTHSECRET"),
    ("datadog_list_azure_integration", "client_secret", "AZSECRET"),
    ("datadog_get_webhooks_integration", "custom_headers", "Bearer XYZ"),
    ("datadog_create_pager_duty_integration_service", "service_key", "PDKEY"),
    ("datadog_get_public_dashboard_invitations", "share_token", "SHARETOK"),
    ("datadog_delete_public_dashboard", "deleted_public_dashboard_token", "DELTOK"),
])
def test_plain_tool_withholds_secret(name, field, value):
    assert name not in N.SECRET_TOOLS
    out = _call(name, {"ok": 1, "nested": [{field: value, "keep": "visible"}]})
    assert value not in out and field not in out
    assert "visible" in out


def test_classes():
    assert BY["datadog_create_public_dashboard"]["cls"] == "high_risk"
    assert BY["datadog_get_graph_snapshot"]["cls"] == "write"
    assert BY["datadog_get_dashboard"]["cls"] == "restricted_read"


def test_denied_without_grant():
    out = json.loads(_call("datadog_create_child_org", {"api_key": {"key": "AKEY123"}}, grant=False))
    assert out["error"]["code"] == "unauthorized" and "AKEY123" not in json.dumps(out)
