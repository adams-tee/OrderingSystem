# app/agent.py
import asyncio
import os
import sys
import logging
from dotenv import load_dotenv

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from langchain_mcp_adapters.tools import load_mcp_tools
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

load_dotenv()

# Setup Logging for the Orchestrator
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("AgentOrchestrator")

async def run_agent(user_prompt: str):
    python_executable = sys.executable
    python_path = os.pathsep.join(sys.path)
    env = dict(os.environ)
    env["PYTHONPATH"] = python_path

    server_params = StdioServerParameters(
        command=python_executable,
        args=["-m", "app.mcp_server"],
        env=env
    )

    logger.info("🔌 Starting up MCP connection via stdio...")
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            tools = await load_mcp_tools(session)
            logger.info(f"✅ Loaded {len(tools)} tools: {[t.name for t in tools]}")

            llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
            system_prompt = (
                "You are an Enterprise AI Operations Assistant for Atkore infrastructure systems.\n"
                "Rule: Always check inventory levels before attempting a purchase reorder."
            )

            agent = create_react_agent(llm, tools, prompt=system_prompt)

            logger.info(f"💬 Prompt Received: '{user_prompt}'")
            
            # Execute agent graph
            response = await agent.ainvoke({"messages": [("user", user_prompt)]})
            
            final_message = response["messages"][-1].content
            print(f"\n🏁 Final Agent Response:\n{final_message}")

if __name__ == "__main__":
    # INTENTIONAL TRIGGER: Asking for 150 units to trip the > 100 guardrail
    prompt = "Check the stock for SKU-1003. If it's low, place an order for 150 units."
    asyncio.run(run_agent(prompt))