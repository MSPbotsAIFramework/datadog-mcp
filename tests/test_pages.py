import json
from unittest.mock import AsyncMock

import pytest
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError

from datadog_mcp.tools.pages import register


@pytest.mark.asyncio
@pytest.mark.parametrize("kind", ["monitor", "active_metric"])
@pytest.mark.parametrize("case", ["ok", "wrong", "oversize", "bool", "bad", "private", "missing", "error", "next", "empty"])
async def test_visible_page(kind, case):
    client = AsyncMock()
    server = FastMCP()
    name = f"datadog_{kind}_page"
    canary = "PRIVATE_SENTINEL"

    def current(requested):
        assert requested == name
        if case == "missing":
            raise LookupError(canary)
        return client

    register(server, current)
    args = {"page_size": 1}
    if kind == "monitor":
        first = {"id": 123, "name": "Example", "type": "status", "query": canary}
        old = {"monitors": [first]}
        records = [dict(first, message=canary)]
        new = records
        if case == "wrong":
            records[0]["id"] = 456
        if case == "private":
            records[0]["name"] = canary
        if case == "next":
            args["page"] = 1
        paths = ["/api/v1/monitor/search", "/api/v1/monitor"]
        key = "monitors"
    else:
        old = {"metrics": ["test.count", "other.count"]}
        records = [{"id": "test.count", "type": "metrics", "attributes": {"tags": canary}}]
        new = {"data": records}
        args["prefix"] = "test."
        if case == "wrong":
            records[0]["id"] = "other.count"
        if case == "private":
            old["metrics"] = ["test.a"] * 200 + ["test.count"]
        paths = ["/api/v1/metrics", "/api/v2/metrics"]
        key = "metrics"
    if case == "oversize":
        records.extend(records)
    if case == "empty":
        records.clear()
    if case in ("bool", "bad"):
        args["page"] = True if case == "bool" else -1
        with pytest.raises(ToolError):
            await server.call_tool(name, args)
        client.request.assert_not_called()
        return
    requests = [old, new]
    if case == "next" and key == "metrics":
        args["page"] = 1
        paths.append(paths[-1])
        requests.insert(1, {"data": [], "meta": {"pagination": {"next_cursor": "abc"}}})
    if case == "error":
        requests[1] = ValueError(canary)
    client.request.side_effect = requests
    raw = (await server.call_tool(name, args))[0][0].text
    assert canary not in raw
    result = json.loads(raw)
    if case == "missing":
        assert result["error"]["code"] == "not_configured"
        client.request.assert_not_called()
        return
    if case in ("oversize", "error"):
        assert "error" in result
    else:
        assert len(result[key]) == int(case in ("ok", "next"))
    assert [c.args for c in client.request.await_args_list] == [("GET", p) for p in paths]
    if case == "next" and key == "metrics":
        assert client.request.call_args.kwargs["params"]["page[cursor]"] == "abc"
