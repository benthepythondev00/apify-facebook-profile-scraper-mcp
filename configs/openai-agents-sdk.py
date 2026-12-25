"""Connect OpenAI Agents SDK to the local Facebook Profile & Page Scraper MCP stdio server."""
import asyncio
import os
from agents import Agent, Runner
from agents.mcp import MCPServerStdio


async def main() -> None:
    token = os.environ["APIFY_TOKEN"]
    async with MCPServerStdio(
        params={
            "command": "node",
            "args": ["/ABSOLUTE/PATH/TO/apify-facebook-profile-scraper-mcp/src/server.mjs"],
            "env": {"APIFY_TOKEN": token},
        }
    ) as server:
        agent = Agent(
            name="Social Lead Enrichment Analyst",
            instructions="Use the Facebook Profile & Page Scraper MCP tools to extract public Page contacts, audience metrics, and profile metadata.",
            mcp_servers=[server],
        )
        result = await Runner.run(
            agent,
            "Run extract_facebook_page_contacts for NASA and Millyscommunitycafe and summarize published email, phone, address, and exact followers.",
        )
        print(result.final_output)


if __name__ == "__main__":
    asyncio.run(main())
