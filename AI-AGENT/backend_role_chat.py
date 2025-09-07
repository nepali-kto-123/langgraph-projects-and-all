from langgraph.graph import StateGraph, START, END
from typing import Annotated, TypedDict
from langgraph.graph.message import add_messages
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_core.tools import tool
from prompt_template import reply_prompt, my_intrest_structure
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import InMemorySaver
from database import matching

print("----------------------------------------------------------------------------------------------------------------------")

llm = ChatGoogleGenerativeAI(model='gemini-2.5-flash', api_key="AIzaSyAcO7p5nQkPU2K88l4gm2yT5F9EUVpTdH8")

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

def chat_node(state: ChatState):
    messages = state["messages"]
    response = LLM_with_tool.invoke(messages)
    return {"messaes": [response]}


@tool
def matching_partner(my_intrest: str):
    """Triggered if user provides their interest to find matching partner."""
    prompt = f"GIVEN MY INTREST IS IN **STRING PLANE TEXT**:\n{my_intrest}\n\n.Structure my interest **STRICTLY** in this format:\n{my_intrest_structure()}\n "
    my_intrest_format = llm.invoke(prompt).content      
    myPartner_info, confidence_score = matching(my_intrest_format)
    prompt = f'This human right below is the perfect match similar to mine intrest: \n{myPartner_info} \nwith confidence score of whooping {confidence_score}'
    reply = llm.invoke(prompt)
    return {"messages": [reply]}

@tool
def replying_message(all_message: list):
    '''REPLY TO THE MESSAGE'''
    prompt = f"{reply_prompt(all_message)}"
    reply = llm.invoke(prompt)
    return {"messages": [reply]}


#=============tools stuff===================#

tools = [matching_partner, replying_message]
tool_node = ToolNode(tools)

LLM_with_tool = llm.bind_tools(tools)

#=============memory saver==================#    

checkpointer = InMemorySaver()

#===========defining graph===================#  

graph = StateGraph(ChatState)

#===============creating nodes===============#    

graph.add_node("chat_node", chat_node)
graph.add_node("tools", tool_node)

#==========creating edge=====================#    

graph.add_edge(START, "chat_node")
graph.add_conditional_edges("chat_node", tools_condition)
graph.add_edge("tools", "chat_node")

mero_chatbot = graph.compile(checkpointer=checkpointer)