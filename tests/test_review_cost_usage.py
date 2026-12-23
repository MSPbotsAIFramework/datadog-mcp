"""Review tests for the cost_usage v2 domain: classes, withheld fields, grant gating, effects."""
import json

import pytest
try:
    from mcp.server.fastmcp import FastMCP
    _V1 = True
except ImportError:
    from fastmcp import FastMCP
    _V1 = False

from datadog_mcp.tools_v2 import generated as G
from datadog_mcp.tools_v2.generated_ops.cost_usage import OPS
from datadog_mcp.tools_v2.notes import cost_usage as N

BY = {o["name"]: o for o in OPS}
PREFIX = "datadog_v2_"


class _Fake:
    def __init__(self, payload):
        self.payload = payload

    async def request(self, method, path, **kw):
        return self.payload


def _app(payload):
    app = FastMCP("t")
    G.register(app, lambda: _Fake(payload), check_grant=lambda n: True)
    return app


async def _tools(app):
    return app._tool_manager.list_tools() if _V1 else await app.list_tools()


def _text(res):
    content = getattr(res, "content", None) or (res[0] if isinstance(res, tuple) else res)
    return "\n".join(getattr(c, "text", str(c)) for c in content)


def test_no_secret_tools_and_classes():
    assert N.SECRET_TOOLS == set()
    assert "external_id" in N.DROP_FIELDS
    # spend / cost data is never an unrestricted read
    for name in ("get_monthly_cost_attribution_e30008", "get_estimated_cost_by_org_a9b028",
                 "get_historical_cost_by_org_fba1c1", "get_projected_cost_d2b43f", "get_budget_f316e4"):
        assert BY[PREFIX + name]["cls"] == "restricted_read", name
    for o in OPS:
        if o["method"] == "DELETE":
            assert o["cls"] == "high_risk", o["name"]
        elif o["method"] in ("PUT", "PATCH") or (o["method"] == "POST" and o["cls"] not in ("restricted_read",)):
            assert o["cls"] in ("write", "high_risk"), o["name"]


def test_effects_cover_all_changes_and_no_confirm():
    changing = {o["name"] for o in OPS if o["cls"] in ("write", "high_risk")}
    assert changing == set(N.EFFECTS)
    for o in OPS:
        assert "confirm" not in {p["py"] for p in o["params"]}
        assert "<br" not in o["summary"] and "**" not in o["summary"] and o["summary"]


@pytest.mark.asyncio
async def test_registered_with_explicit_grant():
    tools = await _tools(_app({}))
    got = {t.name: t for t in tools if t.name in BY}
    assert set(got) == set(BY)
    assert all(t.meta["requiresExplicitGrant"] is True for t in got.values())
    desc = got[PREFIX + "delete_budget_bc228d"].description
    assert "cannot be undone" in desc


@pytest.mark.asyncio
async def test_external_id_withheld():
    name = PREFIX + "get_cost_awscurconfig_b698a7"
    app = _app({"data": {"attributes": {"account_id": "123", "external_id": "TOPSECRET"}}})
    out = _text(await app.call_tool(name, {"cloud_account_id": 1}))
    assert "TOPSECRET" not in out
    assert "123" in json.dumps(json.loads(out))
