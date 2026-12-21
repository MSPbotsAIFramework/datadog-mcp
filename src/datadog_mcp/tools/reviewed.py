"""Narrow Datadog v2 reads. Timestamps only."""

import json
from typing import Annotated
from pydantic import Field
from mcp.types import ToolAnnotations
from ..errors import ToolError, UpstreamError, from_upstream_error
from ..api_client import InvalidSiteError

READ = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True)
Limit = Annotated[int, Field(ge=1, le=100)]


def register(mcp, client_factory):
    def read(category):
        return mcp.tool(
            annotations=READ,
            meta={
                "category": category,
                "tags": ["datadog", category],
                "requiresExplicitGrant": False,
            },
        )

    async def lookup(name, path, params=None):
        try:
            try:
                scoped_client = client_factory(name)
            except LookupError:
                return ToolError("not_configured", "Missing Datadog credentials", False).to_json()
            async with scoped_client as client:
                result = await client.request("GET", path, params=params)
        except UpstreamError as exc:
            return from_upstream_error(
                UpstreamError(exc.status_code, "Datadog lookup failed")
            )
        except InvalidSiteError:
            return ToolError(
                "invalid_argument", "Invalid Datadog site", False
            ).to_json()
        except Exception:
            return ToolError("upstream_error", "Datadog lookup failed", True).to_json()

        def summary(row):
            attrs = row["attributes"]
            keys = ("timestamp",)
            return {
                "id": row["id"],
                **{k: attrs[k] for k in keys if isinstance(attrs.get(k), str)},
            }

        try:
            rows = result["data"]
            if params is None:
                if rows.get("id") != path.rsplit("/",1)[1]:
                    raise TypeError
                rows = [rows]
            if not isinstance(rows, list) or any(
                not isinstance(row.get("id"), str) for row in rows
            ):
                raise TypeError
            data = [summary(row) for row in rows]
            out = {"data": data if params is not None else data[0]}
            cursor = ((result.get("meta") or {}).get("page") or {}).get("after")
            if params is not None and isinstance(cursor, str):
                out["cursor"] = cursor
            return json.dumps(out)
        except (KeyError, AttributeError, TypeError):
            return ToolError("upstream_error", "Invalid Datadog result", True).to_json()

    @read("events")
    async def datadog_get_event(
        event_id: Annotated[str, Field(pattern=r"^[a-zA-Z0-9_-]{1,512}$")],
    ) -> str:
        """Look up an event timestamp by event ID without message text."""
        return await lookup("datadog_get_event", f"/api/v2/events/{event_id}")

    @read("events")
    async def datadog_list_events(
        limit: Limit = 50, cursor: Annotated[str, Field(max_length=4096)] = ""
    ) -> str:
        """List event IDs and timestamps in the default time window. Pass cursor to continue."""
        params = {"page[limit]": limit}
        if cursor:
            params["page[cursor]"] = cursor
        return await lookup("datadog_list_events", "/api/v2/events", params)
