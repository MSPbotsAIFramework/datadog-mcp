# Copyright 2026 MSPbots.ai
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Generated tools ship switched off: listed and run only for requests that carry the explicit header.

Everything is offline: httpx.AsyncClient.send is replaced, nothing reaches the vendor.
"""
import asyncio
import json

import httpx
import pytest
from starlette.testclient import TestClient

from datadog_mcp import server
from datadog_mcp.server import build_app, build_mcp
from datadog_mcp.tools import explicit
from datadog_mcp.tools_v2 import explicit as explicit_v2
from datadog_mcp.tools_v2.generated_ops import OPS as OPS_V2
from datadog_mcp.tools.generated_ops import OPS as OPS_V1

OPS = list(OPS_V1) + list(OPS_V2)
assert explicit_v2.HEADER == explicit.HEADER  # one gate for both generated modules
OPEN = {explicit.HEADER: "1"}
CREDS = {"X-Datadog-Api-Key": "k", "X-Datadog-Application-Key": "a"}


def _result(response):
    if response.headers["content-type"].startswith("text/event-stream"):  # the transport answers as one SSE message
        data = [line[6:] for line in response.text.splitlines() if line.startswith("data: ")]
        return json.loads(data[-1])["result"]
    return response.json()["result"]


@pytest.fixture
def rpc(monkeypatch):
    sent = []

    async def send(client, request, **kw):
        sent.append(request)
        return httpx.Response(200, json={"data": [], "meta": {}}, request=request)

    monkeypatch.setattr(httpx.AsyncClient, "send", send)
    app = build_app()
    with TestClient(app) as client:

        def call(method, params=None, headers=None):
            r = client.post(
                "/mcp",
                json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}},
                headers={"Accept": "application/json, text/event-stream", **CREDS, **(headers or {})},
            )
            assert r.status_code == 200, r.text
            return _result(r)

        call.sent = sent
        yield call


def tools(result):
    return {t["name"]: t for t in result["tools"]}


def _served(cls):
    return [op["name"] for op in OPS if op["cls"] == cls]


def _args(op):
    vals = {"string": "v1", "integer": 7, "number": 1.5, "boolean": True}
    return {p["py"]: ([vals.get(p["item"], "v1")] if p["type"] == "array" else p["enum"][0] if p.get("enum") else vals.get(p["type"], "v1"))
            for p in op["params"] if p["req"]}


ALL = {"read", "restricted_read", "write", "high_risk"}


def _new_names(plain):
    """Ops that are new tools (an op named like an old tool is not registered)."""
    return {op["name"] for op in OPS} - set(plain)


def test_listed_only_with_the_header(rpc):
    plain = tools(rpc("tools/list"))
    opened = tools(rpc("tools/list", headers=OPEN))
    original = {t.name for t in asyncio.run(build_mcp().list_tools())}
    assert set(plain) == original  # without the header: exactly the tools there were before
    new = set(opened) - set(plain)
    assert new and new == _new_names(plain)  # every class is listed, and only generated tools are added
    assert {op["cls"] for op in OPS if op["name"] in new} == ALL
    assert all(opened[n]["_meta"][explicit.MARK] is True for n in new)
    assert all("confirm" not in opened[n]["inputSchema"].get("properties", {}) for n in new)
    assert {n: opened[n] for n in plain} == plain
    assert set(tools(rpc("tools/list"))) == set(plain)


def test_a_new_tool_is_refused_without_the_header(rpc):
    plain = tools(rpc("tools/list"))
    for cls in sorted(ALL):
        op = next(o for o in OPS if o["cls"] == cls and o["name"] not in plain)
        refused = rpc("tools/call", {"name": op["name"], "arguments": _args(op)})
        assert refused["isError"] and "Unknown tool" in refused["content"][0]["text"], cls
    assert not rpc.sent  # nothing went to the vendor


@pytest.mark.parametrize("cls", ["read", "restricted_read", "write", "high_risk"])
def test_a_new_tool_runs_with_the_header(rpc, cls):
    plain = tools(rpc("tools/list"))
    op = next(o for o in OPS if o["cls"] == cls and o["name"] not in plain and not any(
        p["loc"] == "path" and (p.get("slash") or p.get("ns")) for p in o["params"]))
    body = {"body": {"k": "v"}} if op["body"] and op["body"]["req"] and op["body"]["kind"] == "json" else {}
    result = rpc("tools/call", {"name": op["name"], "arguments": {**_args(op), **body}}, OPEN)
    assert not result.get("isError"), result
    assert len(rpc.sent) == 1  # changes are sent once, without any confirm argument


def test_write_without_a_body_it_needs_is_refused_before_sending(rpc):
    plain = tools(rpc("tools/list"))
    op = next(o for o in OPS if o["cls"] in ("write", "high_risk") and o["name"] not in plain
              and o["body"] and o["body"]["req"] and o["body"]["kind"] == "json")
    result = rpc("tools/call", {"name": op["name"], "arguments": _args(op)}, OPEN)
    assert result["isError"]
    assert not rpc.sent


def test_production_entry_passes_the_gate(monkeypatch):
    seen = {}
    real = server.build_mcp

    def spy(check_grant=None):
        seen["check_grant"] = check_grant
        return real(check_grant=check_grant)

    monkeypatch.setattr(server, "build_mcp", spy)
    server.build_app()
    assert seen["check_grant"] is explicit.opened
