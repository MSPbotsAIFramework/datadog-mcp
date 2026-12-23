"""Review checks for the integrations v2 op table: classes, secret handling, effects, grant gating."""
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
from datadog_mcp.tools_v2.generated_ops import integrations as T
from datadog_mcp.tools_v2.notes import integrations as N

BY = {o["name"]: o for o in T.OPS}
EXT_ID = "datadog_v2_create_new_awsexternal_id_b573f0"
GET_AWS = "datadog_v2_get_awsaccount_13cfb1"
LIST_AWS = "datadog_v2_list_awsaccounts_521ccc"
GET_OKTA = "datadog_v2_get_okta_account_3c3093"
GET_CONN = "datadog_v2_get_action_connection_fb6e04"
SECRET = "S3CRET-VALUE"


class _Gc:
    async def request(self, method, path, **kw):
        async with DatadogClient("k", "a") as c:
            return await c.request(method, path, **kw)


APP = FastMCP("t")
G.register(APP, lambda: _Gc(), check_grant=lambda n: True)


async def _tool(name):
    return APP._tool_manager.get_tool(name) if _V1 else await APP.get_tool(name)


def _text(res):
    content = getattr(res, "content", None) or (res[0] if isinstance(res, tuple) else res)
    return "\n".join(getattr(c, "text", str(c)) for c in content)


async def _call(name, args, payload, monkeypatch):
    async def send(client, request, **kw):
        await request.aread()
        return httpx.Response(200, json=payload, request=request)
    monkeypatch.setattr(httpx.AsyncClient, "send", send)
    return _text(await APP.call_tool(name, args))


def test_secret_tool_class_and_membership():
    assert N.SECRET_TOOLS == {EXT_ID}
    assert BY[EXT_ID]["cls"] in ("restricted_read", "high_risk")
    assert "datadog_v2_create_new_awsexternal_id_b573f0" in G.SECRET_TOOLS or EXT_ID in G.SECRET_TOOLS
    assert "Returns a password / secret in plain text." in G._summary(BY[EXT_ID])


def test_no_other_tool_is_secret():
    assert {n for n in BY if n in G.SECRET_TOOLS and n in BY} == {EXT_ID}


@pytest.mark.parametrize("name", sorted(BY))
def test_class_matches_method(name):
    op = BY[name]
    if op["method"] == "DELETE":
        assert op["cls"] == "high_risk"
    if op["cls"] == "read" or op["cls"] == "restricted_read":
        assert op["method"] == "GET"
    assert op["summary"].strip() and "<br>" not in op["summary"] and "](" not in op["summary"] and "`" not in op["summary"]


def test_every_change_has_effect():
    for n, op in BY.items():
        if op["cls"] in ("write", "high_risk"):
            e = N.EFFECTS[n]
            assert e.endswith(".") and len(e) < 200
            if op["method"] == "DELETE":
                assert "cannot be undone" in e or "cannot be recovered" in e or "again" in e
    assert set(N.EFFECTS) <= set(BY)
    assert not any("confirm" in p["py"] for o in T.OPS for p in o["params"])


@pytest.mark.parametrize("name", sorted(BY))
async def test_registered_with_grant_flag(name):
    t = await _tool(name)
    assert t.meta["requiresExplicitGrant"] is True


async def test_plain_tool_withholds_and_secret_tool_returns(monkeypatch):
    payload = {"data": {"attributes": {"account_id": "123", "auth_config": {"role_name": "r", "external_id": SECRET, "secret_access_key": SECRET}}}}
    out = await _call(GET_AWS, {"aws_account_config_id": "1"}, payload, monkeypatch)
    assert SECRET not in out and "123" in out
    out = await _call(LIST_AWS, {}, {"data": [payload["data"]]}, monkeypatch)
    assert SECRET not in out
    out = await _call(EXT_ID, {}, {"data": {"attributes": {"external_id": SECRET}}}, monkeypatch)
    assert SECRET in out


async def test_other_credentials_withheld(monkeypatch):
    out = await _call(GET_OKTA, {"account_id": "a"},
                      {"data": {"attributes": {"domain": "x.okta.com", "client_secret": SECRET, "api_key": SECRET}}}, monkeypatch)
    assert SECRET not in out and "x.okta.com" in out
    out = await _call(GET_CONN, {"connection_id": "c"},
                      {"data": {"attributes": {"name": "n", "integration": {"type": "HTTP", "credentials": {"password": SECRET}}}}}, monkeypatch)
    assert SECRET not in out


def test_no_param_can_select_withheld_values():
    bad = ("secret", "token", "password", "external_id", "api_key")
    for o in T.OPS:
        if o["name"] in N.SECRET_TOOLS:
            continue
        for p in o["params"]:
            if p["loc"] == "query":
                assert not any(b in p["wire"].lower() for b in bad), (o["name"], p["wire"])
