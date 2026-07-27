# dashboard.py
import streamlit as st
import asyncio
import os
import sys
import time
from dotenv import load_dotenv

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from langchain_mcp_adapters.tools import load_mcp_tools
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage

load_dotenv()

# 1. UI Setup
st.set_page_config(page_title="Atkore AI Ops", layout="wide")
st.title("🏭 Enterprise Operations Command Center")

# Create the two-column layout
left_col, right_col = st.columns([1, 1], gap="large")

with left_col:
    st.subheader("💬 Agent Chat")
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display previous messages
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

with right_col:
    st.subheader("⚙️ Observability Console")
    console_container = st.empty()
    console_container.info("Awaiting execution... System idle.")

# 2. Async Agent Engine
async def execute_agent(user_prompt: str):
    python_executable = sys.executable
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join(sys.path)

    server_params = StdioServerParameters(
        command=python_executable,
        args=["-m", "app.mcp_server"],
        env=env
    )

    with console_container.container():
        st.markdown("### Execution Trace")
        
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                tools = await load_mcp_tools(session)
                
                llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
                system_prompt = (
                    "You are an Enterprise AI Operations Assistant for Atkore infrastructure systems.\n"
                    "Rule: Always check inventory levels before attempting a purchase reorder."
                )
                agent = create_react_agent(llm, tools, prompt=system_prompt)

                start_time = time.time()
                
                # Stream the agent's internal steps
                async for chunk in agent.astream({"messages": [HumanMessage(content=user_prompt)]}):
                    if "agent" in chunk:
                        agent_msg = chunk["agent"]["messages"][-1]
                        if hasattr(agent_msg, 'tool_calls') and agent_msg.tool_calls:
                            for tc in agent_msg.tool_calls:
                                st.warning(f"🔧 **Tool Called:** `{tc['name']}`\n\n**Payload:** {tc['args']}")
                    
                    elif "tools" in chunk:
                        tool_msg = chunk["tools"]["messages"][-1]
                        st.success(f"📥 **Tool Response:** \n```json\n{tool_msg.content}\n```")

                end_time = time.time()
                latency = round(end_time - start_time, 2)
                st.info(f"⏱️ **Total Execution Time:** {latency} seconds")

                # Return final message
                final_state = await agent.ainvoke({"messages": [("user", user_prompt)]})
                return final_state["messages"][-1].content

# 3. Chat Interaction Logic
if prompt := st.chat_input("E.g., Check stock for SKU-1003 and reorder if low..."):
    # Add user message to UI
    st.session_state.messages.append({"role": "user", "content": prompt})
    with left_col:
        with st.chat_message("user"):
            st.markdown(prompt)

    # Execute Agent and update UI
    with left_col:
        with st.chat_message("assistant"):
            with st.spinner("Agent is reasoning..."):
                final_response = asyncio.run(execute_agent(prompt))
            st.markdown(final_response)
    
    st.session_state.messages.append({"role": "assistant", "content": final_response})