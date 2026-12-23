"""Review decisions for the misc_devx v2 operations: classes, withheld fields, effects."""
import json

import httpx
import pytest
from mcp.server.fastmcp import FastMCP

from datadog_mcp.tools_v2 import generated as G
from datadog_mcp.tools_v2.generated_ops import misc_devx as T
from datadog_mcp.tools_v2.notes import misc_devx as N

BY = {o["name"]: o for o in T.OPS}
FLEET = "datadog_v2_get_fleet_agent_detail_v2_1f8c17"


def test_no_secret_tools_and_classes():
    assert N.SECRET_TOOLS == set()
    assert not (N.SECRET_TOOLS - set(BY))
    assert BY["datadog_v2_create_scaresolve_vulnerable_symbols"]["cls"] == "restricted_read"
    for n in ("datadog_v2_create_hamr_org_connection", "datadog_v2_create_awscloud_auth_intake_mapping",
              "datadog_v2_update_awscloud_auth_intake_mapping", "datadog_v2_create_awscloud_auth_persona_mapping"):
        assert BY[n]["cls"] == "high_risk"


def test_every_change_has_an_effect_and_no_confirm():
    for o in T.OPS:
        if o["cls"] in ("write", "high_risk"):
            assert N.EFFECTS.get(o["name"], "").endswith("."), o["name"]
        assert all(p["py"] != "confirm" for p in o["params"])
        assert o["summary"].strip() and "<br" not in o["summary"] and "**" not in o["summary"] and "](" not in o["summary"]


def test_agent_config_files_cannot_be_requested():
    inc = next(p for p in BY[FLEET]["params"] if p["py"] == "include")
    assert inc["enum"] == ["integrations"]
    assert "configuration_files" in {k.lower() for k in N.DROP_FIELDS}


def test_render_withholds_keys():
    out = json.loads(G.render({"data": {"configuration_files": [{"c": "x"}], "api_key": "S", "ok": 1}}))
    assert out == {"data": {"ok": 1}}


@pytest.mark.asyncio
async def test_registered_gated_and_withheld(monkeypatch):
    class Gc:
        async def request(self, method, path, **kw):
            return {"data": {"attributes": {"agent_infos": {"hostname": "h"}, "configuration_files": [{"content": "api_key: S"}]}}}

    app = FastMCP("t")
    G.register(app, lambda: Gc(), check_grant=lambda n: True)
    tools = {t.name: t for t in app._tool_manager.list_tools()}
    for n in BY:
        assert tools[n].meta["requiresExplicitGrant"] is True, n
    res = await app.call_tool(FLEET, {"agent_key": "a" * 32})
    text = "\n".join(getattr(c, "text", str(c)) for c in (res[0] if isinstance(res, tuple) else res))
    assert "hostname" in text and "configuration_files" not in text and "api_key" not in text
