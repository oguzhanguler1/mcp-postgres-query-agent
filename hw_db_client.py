"""LangChain client that answers natural-language questions through MCP tools."""

import asyncio
import os
import sys

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()

DEFAULT_QUESTION = (
    "Engineering departmanındaki en yüksek maaşlı çalışanın adını ve maaşını ver. "
    "SQL yazmadan önce tabloları ve gerekli şemaları keşfet. Para birimi belirtme, "
    "çünkü veritabanında para birimi yok."
)


def create_model():
    """Create the OpenRouter-backed chat model."""
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENROUTER_API_KEY is not set. Copy .env.example to .env and configure it."
        )

    return init_chat_model(
        model="openai/gpt-oss-120b:free",
        model_provider="openai",
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
        max_tokens=500,
    )


async def main() -> None:
    question = " ".join(sys.argv[1:]).strip() or DEFAULT_QUESTION

    client = MultiServerMCPClient(
        {
            "database": {
                "transport": "streamable_http",
                "url": "http://127.0.0.1:8001/mcp",
            }
        }
    )
    tools = await client.get_tools()
    agent = create_agent(
        model=create_model(),
        tools=tools,
        system_prompt=(
            "You are a careful database assistant. First inspect available tables and "
            "relevant schemas, then use only read-only SELECT queries. Answer naturally "
            "and do not invent fields or units that are absent from the database."
        ),
    )

    response = await agent.ainvoke(
        {"messages": [{"role": "user", "content": question}]}
    )
    print(response["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())
