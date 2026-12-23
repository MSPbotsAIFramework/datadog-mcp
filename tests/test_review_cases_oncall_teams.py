"""Review decisions for the cases / on-call / teams / incidents / status pages operations."""
import asyncio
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
from datadog_mcp.tools_v2.generated_ops.cases_oncall_teams import OPS
from datadog_mcp.tools_v2.notes import cases_oncall_teams as N

BY = {o["name"]: o for o in OPS}
CHANGING = [o for o in OPS if o["cls"] in ("write", "high_risk")]


class _Gc:
    async def request(self, method, path, **kw):
        async with DatadogClient("k", "a") as c:
            return await c.request(method, path, **kw)


def _tools(app):
    if _V1:
        return {t.name: t for t in app._tool_manager.list_tools()}
    return {t.name: t for t in asyncio.get_event_loop().run_until_complete(app.list_tools())}


def _text(res):
    content = getattr(res, "content", None) or (res[0] if isinstance(res, tuple) else res)
    return "\n".join(getattr(c, "text", str(c)) for c in content)


def _suffix(name):
    return name.replace("datadog_v2_", "")


def test_op_count_and_classes_valid():
    assert len(OPS) == 203
    assert {o["cls"] for o in OPS} <= {"read", "restricted_read", "write", "high_risk"}
    for o in OPS:
        if o["method"] == "DELETE":
            assert o["cls"] == "high_risk", o["name"]
        if o["method"] == "GET":
            assert o["cls"] == "restricted_read", o["name"]


@pytest.mark.parametrize("suffix,cls", [
    ("archive_case_45451a", "write"), ("disable_case_automation_rule_c26ead", "write"),
    ("update_incident_integration", "write"), ("create_status_page_4e4cf6", "write"),
    ("update_status_page_3bc503", "high_risk"), ("bulk_update_cases_c0f09c", "high_risk"),
    ("publish_status_page_534bed", "high_risk"), ("unpublish_status_page_ea86aa", "high_risk"),
    ("aggregate_cases_f49471", "restricted_read"),
])
def test_class(suffix, cls):
    assert BY["datadog_v2_" + suffix]["cls"] == cls


def test_no_secret_tools_in_this_domain():
    assert N.SECRET_TOOLS == set() and N.DROP_FIELDS == set()
    for o in OPS:
        for p in o["params"]:
            assert not re.search(r"secret|token|password|api_?key", p["py"], re.I), (o["name"], p["py"])


def test_effects_cover_every_change_and_nothing_else():
    assert set(N.EFFECTS) == {o["name"] for o in CHANGING}
    for name, text in N.EFFECTS.items():
        assert text.strip().endswith(".") and len(text) < 220, name
        assert "confirm" not in text.lower()


def test_delete_effects_say_recovery():
    for o in CHANGING:
        if o["method"] == "DELETE":
            t = N.EFFECTS[o["name"]].lower()
            assert "cannot be undone" in t or "can be" in t, o["name"]


def test_summaries_and_params_clean():
    for o in OPS:
        assert o["summary"].strip(), o["name"]
        for text in [o["summary"]] + [p.get("desc") or "" for p in o["params"]]:
            assert not re.search(r"<br|\*\*|\]\(#|\n", text), (o["name"], text[:80])
        assert not any(p["py"] == "confirm" for p in o["params"])


def test_registered_tools_require_explicit_grant():
    app = FastMCP("t")
    G.register(app, lambda: _Gc(), check_grant=lambda n: True, served=("read", "restricted_read", "write", "high_risk"))
    tools = _tools(app)
    for o in OPS:
        t = tools[o["name"]]
        assert t.meta["requiresExplicitGrant"] is True, o["name"]
        a = t.annotations
        assert a.readOnlyHint is (o["cls"] in ("read", "restricted_read")), o["name"]
        if o["method"] == "DELETE":
            assert a.destructiveHint is True
        if o["name"] in N.EFFECTS:
            assert N.EFFECTS[o["name"]] in t.description


def test_secret_looking_fields_withheld_and_effects_shown(monkeypatch):
    out = json.loads(G.render({"data": {"id": "1", "password": "SECRET", "title": "t", "api_key": "SECRET2"}}))
    assert "SECRET" not in json.dumps(out) and "SECRET2" not in json.dumps(out)
    assert out["data"]["title"] == "t"


@pytest.mark.asyncio
async def test_restricted_read_call_goes_through_mock_upstream(monkeypatch):
    name = "datadog_v2_get_case_c9804e"
    seen = []

    async def send(client, request, **kw):
        seen.append((request.method, request.url.path))
        return httpx.Response(200, json={"data": {"id": "c1", "token": "SECRET"}}, request=request)

    monkeypatch.setattr(httpx.AsyncClient, "send", send)
    app = FastMCP("t")
    G.register(app, lambda: _Gc(), check_grant=lambda n: True, served=("restricted_read",))
    if _V1:
        res = await app.call_tool(name, {"case_id": "c1"})
    else:
        res = await app.call_tool(name, {"case_id": "c1"})
    assert seen == [("GET", "/api/v2/cases/c1")]
    assert "SECRET" not in _text(res)
