import os
import sys
import asyncio
import json
from pathlib import Path

from mcp import Resource
from mcp.types import Prompt

from commons.constants import DIAL_API_KEY, DIAL_CLAUDE_HAIKU_MODEL
# from commons.constants import OPENAI_API_KEY
from commons.models.message import Message
from commons.models.role import Role
from t9_mcp_fundamentals.agent.agent import AgentMCPFundamentals
from t9_mcp_fundamentals.agent.mcp_clients.http import HttpMCPClient
from t9_mcp_fundamentals.agent.mcp_clients.stdio import StdioMCPClient
from t9_mcp_fundamentals.agent.prompts import SYSTEM_PROMPT
# near the top, after the imports:
PROJECT_ROOT = Path(__file__).resolve().parents[2]          # how many levels up to the repo root?
STDIO_SERVER_PATH = PROJECT_ROOT / "t9_mcp_fundamentals" / "mcp_server" / "stdio_server.py"  # path to the stdio server script

async def main():
    # async with HttpMCPClient(mcp_server_url="http://localhost:8005/mcp") as mcp_client:
    async with StdioMCPClient(
            command=sys.executable,
            args=[str(STDIO_SERVER_PATH)],
            env={**os.environ, "PYTHONPATH": str(PROJECT_ROOT)},
    ) as mcp_client:
    # async with StdioMCPClient(docker_image="mcp/duckduckgo:latest") as mcp_client:
        resources: list[Resource] = await mcp_client.get_resources()
        print("\n=== Resources ===")
        for r in resources:
            print(r)

        tools = await mcp_client.get_tools()
        print("\n=== Tools ===")
        for t in tools:
            print(json.dumps(t, indent=2))

        agent = AgentMCPFundamentals(
            api_key=DIAL_API_KEY,
            model=DIAL_CLAUDE_HAIKU_MODEL,
            tools=tools,
            mcp_client=mcp_client
        )

        messages: list[Message] = [Message(role=Role.SYSTEM, content=SYSTEM_PROMPT)]
        # messages: list[Message] = [Message(role=Role.SYSTEM, content="You are a helpful assistant. Use the search tool for current information.")]
        prompts: list[Prompt] = await mcp_client.get_prompts()
        print("\n=== Prompts ===")
        for p in prompts:
            print(p)

        while True:
            user_input = input("\n> ").strip()
            if user_input.lower() == 'exit':
                break

            messages.append(Message(role=Role.USER, content=user_input))
            ai_message: Message = await agent.get_response(messages)
            messages.append(ai_message)

if __name__ == "__main__":
    asyncio.run(main())
