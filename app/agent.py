# app/agent.py
import asyncio
import os
import sys
from dotenv import load_dotenv

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from langchain_mcp_adapters.tools import load_mcp_tools
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

load_dotenv()

async def run_agent(user_prompt: str):
    # Capture the exact executable and site-packages path running this script
    python_executable = sys.executable
    python_path = os.pathsep.join(sys.path)

    # Pass the full environment and PYTHONPATH to the sub-process
    env = dict(os.environ)
    env["PYTHONPATH"] = python_path

    server_params = StdioServerParameters(
        command=python_executable,
        args=["-m", "app.mcp_server"],
        env=env
    )

    print(f"🔌 Connecting to MCP Server via stdio using: {python_executable}...")
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize MCP connection
            await session.initialize()

            # Dynamically convert MCP tools for LangChain/LangGraph
            tools = await load_mcp_tools(session)
            print(f"✅ Loaded {len(tools)} tools from MCP Server: {[t.name for t in tools]}")

            # Initialize LLM & ReAct Agent Runtime
            llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
            
            system_prompt = (
                "You are an Enterprise AI Operations Assistant for Atkore infrastructure systems.\n"
                "You assist operations teams by checking ERP inventory and CRM customer status.\n"
                "Rule: Always check inventory levels before attempting a purchase reorder."
            )

            agent = create_react_agent(llm, tools, prompt=system_prompt)

            print(f"\n💬 Executing User Prompt: '{user_prompt}'\n" + "-"*50)
            
            # Execute agent graph
            response = await agent.ainvoke({"messages": [("user", user_prompt)]})
            
            final_message = response["messages"][-1].content
            print(f"\n🏁 Final Agent Response:\n{final_message}")

if __name__ == "__main__":
    prompt = "Check the stock for SKU-1009 in our Dallas warehouse. If stock is below the reorder point, place an order for 50 units."
    asyncio.run(run_agent(prompt))