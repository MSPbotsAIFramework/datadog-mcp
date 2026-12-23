"""Review checks for the rum_replay v2 domain: classes, secret handling, effects."""
import json

import pytest
try:
    from mcp.server.fastmcp import FastMCP
    _V1 = True
except ImportError:
    from fastmcp import FastMCP
    _V1 = False

from datadog_mcp.tools_v2 import generated as G
from datadog_mcp.tools_v2.generated_ops.rum_replay import OPS
from datadog_mcp.tools_v2.notes import rum_replay as N

BY = {o["name"]: o for o in OPS}
GET_APP = "datadog_v2_get_rumapplication_36e6af"
CREATE_APP = "datadog_v2_create_rumapplication_d9fc46"
LIST_APPS = "datadog_v2_get_rumapplications_ba79d0"
UPDATE_APP = "datadog_v2_update_rumapplication_93b796"
TOKEN = "pub-CLIENT-TOKEN-123"
PAYLOAD = {"data": {"id": "a1", "attributes": {"name": "web", "client_token": TOKEN, "application_id": "a1"}}}


class _Fake:
    async def request(self, method, path, **kw):
        return json.loads(json.dumps(PAYLOAD))


_APP = FastMCP("t")
G.register(_APP, lambda: _Fake(), check_grant=lambda n: True, served=("read", "restricted_read", "write", "high_risk"))


async def _tool(name):
    return _APP._tool_manager.get_tool(name) if _V1 else await _APP.get_tool(name)


def _text(res):
    content = getattr(res, "content", None) or (res[0] if isinstance(res, tuple) else res)
    return "\n".join(getattr(c, "text", str(c)) for c in content)


def _args(op):
    a = {}
    for p in op["params"]:
        if p["req"]:
            a[p["py"]] = {"string": "v1", "integer": 7, "boolean": True}.get(p["type"], "v1")
    if op["body"]:
        a["body"] = {"data": {"id": "a1", "type": "rum_application_update", "attributes": {"name": "x"}}}
    return a


def test_secret_tools_and_classes():
    assert N.SECRET_TOOLS == {GET_APP, CREATE_APP}
    assert BY[GET_APP]["cls"] == "restricted_read"
    assert BY[CREATE_APP]["cls"] == "high_risk"
    assert "client_token" in N.DROP_FIELDS
    assert BY["datadog_v2_batch_get_journeys_by_test_suite_ids_7e314a"]["cls"] == "read"
    assert BY["datadog_v2_update_rumarchive_config_29bca7"]["cls"] == "high_risk"


def test_effects_cover_every_change_and_no_confirm():
    changing = {n for n, o in BY.items() if o["cls"] in ("write", "high_risk")}
    assert changing <= set(N.EFFECTS)
    assert set(N.EFFECTS) <= set(BY)
    assert all(e.endswith(".") and len(e) < 200 for e in N.EFFECTS.values())
    for o in OPS:
        assert "<br>" not in o["summary"] and o["summary"].strip()
        assert all(p["py"] != "confirm" for p in o["params"])


@pytest.mark.asyncio
async def test_registered_with_explicit_grant():
    for name in BY:
        t = await _tool(name)
        assert t.meta["requiresExplicitGrant"] is True
    desc = (await _tool(GET_APP)).description
    assert "Returns a password / secret in plain text" in desc
    assert "Returns a password / secret in plain text" in (await _tool(CREATE_APP)).description
    assert "Returns a password / secret in plain text" not in (await _tool(LIST_APPS)).description


@pytest.mark.asyncio
async def test_secret_tools_return_token_plain_tools_withhold_it():
    for name in (GET_APP, CREATE_APP):
        assert TOKEN in _text(await _APP.call_tool(name, _args(BY[name])))
    for name in (LIST_APPS, UPDATE_APP):
        out = _text(await _APP.call_tool(name, _args(BY[name])))
        assert TOKEN not in out and "client_token" not in out
        assert "web" in out
