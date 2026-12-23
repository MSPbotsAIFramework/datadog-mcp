"""Review of the iam_org op table: classes, effects, secrets, gating."""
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
from datadog_mcp.tools_v2.generated_ops import iam_org as T
from datadog_mcp.tools_v2.notes import iam_org as N

OPS = T.OPS
BY = {o["name"]: o for o in OPS}
WRITES = [o for o in OPS if o["cls"] in ("write", "high_risk")]
SECRET_FIELDS = ("key", "api_key", "app_key", "client_secret", "password", "token")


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


def test_no_secret_tools_and_fields_dropped():
    assert N.SECRET_TOOLS == set()
    assert not N.SECRET_TOOLS & set(BY)
    assert {f.lower() for f in SECRET_FIELDS} <= {f.lower() for f in N.DROP_FIELDS}


def test_classes():
    assert len(OPS) == 90
    for o in OPS:
        if o["method"] == "DELETE":
            assert o["cls"] in ("high_risk", "write"), o["name"]
        if o["method"] == "GET":
            assert o["cls"] in ("read", "restricted_read"), o["name"]
        if o["method"] in ("PUT", "PATCH"):
            assert o["cls"] in ("write", "high_risk"), o["name"]
    for n in ("list_apikeys_1367a7", "list_application_keys_8d3b1f", "list_personal_access_tokens_cdc289", "get_user_049550"):
        assert BY["datadog_v2_" + n]["cls"] == "restricted_read"
    assert BY["datadog_v2_delete_apikey_aa7564"]["cls"] == "high_risk"
    assert BY["datadog_v2_update_ipallowlist_a71024"]["cls"] == "high_risk"
    assert BY["datadog_v2_clone_role_d50c5c"]["cls"] == "write"
    assert BY["datadog_v2_validate_apikey_e85d67"]["cls"] == "read"


def test_effects_for_every_write():
    assert set(N.EFFECTS) == {o["name"] for o in WRITES}
    for n, t in N.EFFECTS.items():
        assert t.endswith(".") and len(t) < 230 and "confirm" not in t.lower(), n
        if BY[n]["method"] == "DELETE":
            assert "undo" in t or "restored" in t or "again" in t, n


def test_summaries_and_params_clean():
    for o in OPS:
        s = o["summary"]
        assert s.strip() and "<br" not in s and "](http" not in s and "…" not in s and "####" not in s, o["name"]
        assert all(p["wire"] != "confirm" for p in o["params"]), o["name"]


@pytest.mark.asyncio
async def test_registered_with_explicit_grant_and_effects():
    tools = {t.name: t for t in await _tools(_app())}
    for name in BY:
        assert tools[name].meta["requiresExplicitGrant"] is True
        if name in N.EFFECTS:
            assert N.EFFECTS[name] in tools[name].description


def test_plain_tools_withhold_secret_fields():
    data = {"data": [{"id": "1", "attributes": {f: "S3CRET" for f in SECRET_FIELDS} | {"last4": "abcd"}}]}
    out = G.render(data)
    assert "S3CRET" not in out and "abcd" in out


@pytest.mark.asyncio
async def test_fake_upstream_secret_withheld_by_tools(monkeypatch):
    async def send(client, request, **kw):
        return httpx.Response(200, json={"data": {"id": "1", "attributes": {"key": "S3CRET", "client_secret": "S3CRET", "last4": "abcd"}}}, request=request)

    monkeypatch.setattr(httpx.AsyncClient, "send", send)
    app = _app()
    for name, args in (("datadog_v2_get_service_account_application_key_41825a", {"service_account_id": "s", "app_key_id": "a"}),
                       ("datadog_v2_get_personal_access_token_fcc446", {"token_id": "t"})):
        out = _text(await app.call_tool(name, args))
        assert "S3CRET" not in out and json.loads(out)["data"]["attributes"]["last4"] == "abcd"
