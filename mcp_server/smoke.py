"""Live smoke test: start the server over stdio with the official client, list tools, call each once.

    .venv/bin/python -m mcp_server.smoke [NPI]
"""
import asyncio
import json
import sys
from pathlib import Path

from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

ROOT = Path(__file__).resolve().parent.parent


def _text(result) -> str:
    return "".join(getattr(c, "text", "") for c in result.content)


async def main(npi: str) -> None:
    params = StdioServerParameters(command=sys.executable, args=["-m", "mcp_server.server"], cwd=str(ROOT))
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("tools:", [t.name for t in tools.tools])
            r = await session.call_tool("search_providers", {"callable_only": True, "max_tier": 2, "limit": 3})
            print("search_providers:", _text(r)[:400])
            r = await session.call_tool("explain_score", {"npi": npi})
            print("explain_score:", _text(r)[:400])
            r = await session.call_tool("verify_provider", {"npi": npi}, read_timeout_seconds=300)
            d = json.loads(_text(r))
            print("verify_provider:", json.dumps({k: d.get(k) for k in ("npi", "found", "is_stale", "callable", "priority_score", "priority_tier")}),
                  "| phone:", d["phone"]["chosen_value"], d["phone"]["confidence"], "|", d["phone"]["reason"][:120])


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "1093830978"))
