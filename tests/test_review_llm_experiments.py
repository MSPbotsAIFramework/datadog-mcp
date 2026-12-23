"""Review decisions for the llm_experiments domain: classes, no secret tools, effects, gating."""
import json
import re

import httpx
import pytest

from mcp.server.fastmcp import FastMCP

from datadog_mcp.api_client import DatadogClient
from datadog_mcp.tools_v2 import generated as G
from datadog_mcp.tools_v2.generated_ops.llm_experiments import OPS
from datadog_mcp.tools_v2.notes import llm_experiments as N

BY = {o["name"]: o for o in OPS}


def _n(base):
    return next(n for n in BY if re.fullmatch(rf"datadog_v2_{base}_[0-9a-f]{{6}}", n))


class _Gc:
    async def request(self, method, path, **kw):
        async with DatadogClient("k", "a") as c:
            return await c.request(method, path, **kw)


def _app():
    app = FastMCP("t")
    G.register(app, lambda: _Gc(), check_grant=lambda n: True, served=("read", "restricted_read", "write", "high_risk"))
    return app


def test_no_secret_tools_in_this_domain():
    assert N.SECRET_TOOLS == set()
    for o in OPS:
        for p in o["params"]:
            assert not re.search(r"secret|password|api_?key|client_token", p["wire"], re.I), (o["name"], p["wire"])


@pytest.mark.parametrize("base,cls", [
    ("update_exposure_sqlmodel", "high_risk"), ("update_metric_sqlmodel", "high_risk"),
    ("replace_experiment_protocol", "high_risk"), ("update_feature_flag_approvals", "high_risk"),
    ("approve_flag_suggestion", "high_risk"), ("start_exposure_schedule", "high_risk"),
    ("restore_llmobs_dataset_version", "high_risk"), ("delete_experiment", "high_risk"),
    ("create_llmobs_integration_inference", "high_risk"), ("pause_exposure_schedule", "write"),
    ("evaluate_aiguard_request", "restricted_read"), ("search_llmobs_spans", "restricted_read"),
    ("export_feature_flag_history", "restricted_read"),
])
def test_class(base, cls):
    assert BY[_n(base)]["cls"] == cls


def test_every_change_has_effects_and_no_confirm():
    for o in OPS:
        if o["cls"] in ("write", "high_risk"):
            e = N.EFFECTS[o["name"]]
            assert e.endswith(".") and len(e) > 20
            assert not e.startswith("Changes data;"), o["name"]
        else:
            assert o["name"] not in N.EFFECTS
        assert all(p["py"] != "confirm" for p in o["params"])
        s = o["summary"]
        assert s.strip() and "<br" not in s and "**" not in s and "](" not in s


@pytest.mark.asyncio
async def test_registered_with_explicit_grant_and_effects():
    app = _app()
    tools = {t.name: t for t in app._tool_manager.list_tools()}
    assert set(BY) <= set(tools)
    for n in BY:
        assert tools[n].meta["requiresExplicitGrant"] is True
    assert N.EFFECTS[_n("delete_experiment")] in tools[_n("delete_experiment")].description


@pytest.mark.asyncio
async def test_secret_looking_field_withheld_by_plain_tool(monkeypatch):
    async def send(client, request, **kw):
        return httpx.Response(200, json={"data": {"id": "1", "attributes": {"name": "x", "api_key": "SEKRET", "client_secret": "SEKRET"}}}, request=request)

    monkeypatch.setattr(httpx.AsyncClient, "send", send)
    out = await _app().call_tool(_n("get_experiment"), {"experiment_id": "1"})
    text = "\n".join(getattr(c, "text", str(c)) for c in (out[0] if isinstance(out, tuple) else out))
    assert "SEKRET" not in text and json.loads(text)["data"]["attributes"]["name"] == "x"
