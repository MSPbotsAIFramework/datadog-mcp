"""Bounded metadata intersections using the same Datadog connection on both reads."""

import json
import re
import time
from typing import Annotated

from mcp.types import ToolAnnotations
from pydantic import Field, StrictInt, StrictStr

from ..api_client import InvalidSiteError
from ..errors import ToolError, UpstreamError, from_upstream_error

Size = Annotated[StrictInt, Field(ge=1, le=100)]
Page = Annotated[StrictInt, Field(ge=0, le=1000)]
Prefix = Annotated[StrictStr, Field(pattern=r"^[A-Za-z0-9_.]{0,128}$")]
Window = Annotated[StrictInt, Field(ge=60, le=86400)]
Depth = Annotated[StrictInt, Field(ge=0, le=4)]
READ = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True)


def require(ok):
    if not ok:
        raise ValueError("Malformed page")


def check_page(value, limit):
    require(type(value) is list and len(value) <= limit)
    return value


async def metrics(client, prefix, window_seconds, page, page_size):
    old = await client.request("GET", "/api/v1/metrics", params={"from": int(time.time()) - window_seconds})
    names = check_page(old["metrics"], 250000)
    visible = set([n for n in names if isinstance(n, str) and n.startswith(prefix)][:200])
    params = {"page[size]": page_size, "window[seconds]": window_seconds}
    if prefix:
        params["filter[metrics.id]"] = prefix + "*"
    cursors = set()
    for index in range(page + 1):
        payload = await client.request("GET", "/api/v2/metrics", params=dict(params))
        require(not payload.get("errors"))
        records = check_page(payload["data"], page_size)
        if index == page:
            result = []
            for row in records:
                name = row["id"]
                require(row["type"] == "metrics" and isinstance(name, str))
                if name in visible and re.fullmatch(r"[A-Za-z][A-Za-z0-9_.]{0,199}", name):
                    require(name not in result)
                    result.append(name)
            return {"page": page, "metrics": result}
        cursor = payload["meta"]["pagination"].get("next_cursor")
        if cursor is None:
            return {"page": page, "metrics": []}
        require(isinstance(cursor, str) and re.fullmatch(r"[-A-Za-z0-9+/=_]{1,2048}", cursor))
        require(cursor not in cursors)
        cursors.add(cursor)
        params["page[cursor]"] = cursor


def by_id(rows, limit):
    result = {}
    for obj in check_page(rows, limit):
        key = obj["id"]
        require(type(key) is int and 0 < key <= 9007199254740991 and key not in result)
        result[key] = obj
    return result


async def monitors(client, page, page_size):
    found = await client.request("GET", "/api/v1/monitor/search", params={"page": page, "per_page": page_size})
    visible = by_id(found["monitors"], page_size)
    rows = await client.request("GET", "/api/v1/monitor", params={"page": page, "page_size": page_size})
    items = []
    for key, obj in by_id(rows, page_size).items():
        if key not in visible:
            continue
        previous = visible[key]
        item = {"id": key}
        for field in ("name", "type", "overall_state"):
            value = obj.get(field)
            if isinstance(value, str) and 0 < len(value) <= 256 and value.isprintable() and previous.get(field) == value:
                item[field] = value
        if "name" in item:
            items.append(item)
    return {"page": page, "monitors": items}


def register(mcp, factory):
    async def run(name, fn, *args):
        try:
            try:
                client = factory(name)
            except LookupError:
                return ToolError("not_configured", "Missing Datadog credentials", False).to_json()
            async with client:
                return json.dumps(await fn(client, *args))
        except InvalidSiteError:
            return ToolError("invalid_argument", "Invalid Datadog site", False).to_json()
        except UpstreamError as exc:
            return from_upstream_error(UpstreamError(exc.status_code, "Datadog lookup failed"))
        except Exception:
            return ToolError("upstream_error", "Page could not be verified", False).to_json()

    @mcp.tool(annotations=READ, meta={"category": "metrics", "tags": ["datadog", "metrics"]})
    async def datadog_active_metric_page(
        prefix: Prefix = "", window_seconds: Window = 3600, page: Depth = 0, page_size: Size = 50
    ) -> str:
        """List metric names active in both APIs. Zero-based pages 0–4 replay cursors; intersections may be empty."""
        return await run("datadog_active_metric_page", metrics, prefix, window_seconds, page, page_size)

    @mcp.tool(annotations=READ, meta={"category": "monitors", "tags": ["datadog", "monitors"]})
    async def datadog_monitor_page(page: Page = 0, page_size: Size = 50) -> str:
        """Return monitor labels common to the same zero-based list and search page. Different sort orders can omit rows."""
        return await run("datadog_monitor_page", monitors, page, page_size)
