import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import ToolMessage
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from typing import Annotated, TypedDict
from langgraph.graph.message import add_messages
from tools import get_all_tools

# 加载安全配置
load_dotenv()
os.environ["OPENAI_API_KEY"] = os.getenv("DEEPSEEK_API_KEY")
os.environ["OPENAI_API_BASE"] = "https://api.deepseek.com"
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

llm = ChatOpenAI(model="deepseek-chat")
tools = get_all_tools()
tools_by_name = {t.name: t for t in tools}

class State(TypedDict):
    messages: Annotated[list, add_messages]

llm_with_tools = llm.bind_tools(tools)

def chatbot_node(state: State):
    system_prompt = "你是一个星际物流客服小樱。语气温柔。必须先查单号，再看 RAG 政策，最后建单。"
    messages = [{"role": "system", "content": system_prompt}] + state["messages"]
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}

def custom_tool_node(state: State):
    last_message = state["messages"][-1]
    tool_responses = []
    for tool_call in last_message.tool_calls:
        result = tools_by_name[tool_call["name"]].invoke(tool_call["args"])
        tool_responses.append(ToolMessage(content=str(result), name=tool_call["name"], tool_call_id=tool_call["id"]))
    return {"messages": tool_responses}

def custom_router(state: State):
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and len(last_message.tool_calls) > 0:
        return "tools"
    return END

graph_builder = StateGraph(State)
graph_builder.add_node("chatbot", chatbot_node)
graph_builder.add_node("tools", custom_tool_node)
graph_builder.add_edge(START, "chatbot")
graph_builder.add_conditional_edges("chatbot", custom_router)
graph_builder.add_edge("tools", "chatbot")

memory = MemorySaver()
app = graph_builder.compile(checkpointer=memory)

class LangGraphWrapper:
    def invoke(self, inputs, config):
        lg_config = {"configurable": {"thread_id": config["configurable"]["session_id"]}}
        events = app.invoke({"messages": [("user", inputs["input"])]}, config=lg_config)
        return {"output": events["messages"][-1].content}

agent_with_chat_history = LangGraphWrapper()