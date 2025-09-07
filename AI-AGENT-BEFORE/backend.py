import smtplib
import re
from langgraph.graph import StateGraph, START, END
from typing import Annotated, TypedDict
from langgraph.graph.message import add_messages
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_core.tools import tool
from email.mime.text import MIMEText
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import InMemorySaver

llm = ChatGoogleGenerativeAI(model='gemini-2.5-flash', api_key="AIzaSyAcO7p5nQkPU2K88l4gm2yT5F9EUVpTdH8")

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

def chat_node(state: ChatState):
    messages = state["messages"]
    response = LLM_with_tool.invoke(messages)
    return {"messages": [response]}

#==========creating tools=====================#    

@tool
def send_email(subject: str, body: str, to_email: str):

    """TO DRAFT THE MAIL WITH THE PROPER CONTENT AND SUBJECT IN STANDARD AND PROFESSIONAL FORMAT."""

    sender = "23ad004@kpriet.ac.in"
    password = "uncd vlzu eluo lkqz"  # Put real password here

    format = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'

    if re.match(format, to_email):
        msg = MIMEText(body)
        msg["Subject"] = subject
        msg["From"] = sender
        msg["To"] = to_email  # Use the parameter, not hardcoded

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender, password)
            server.sendmail(sender, to_email, msg.as_string())
            return "DONE✅"
    else:
        return f"{to_email} is not a proper format."            

#==========conditional node ==================#    

checkpointer = InMemorySaver()
tools = [send_email]      
tool_node = ToolNode(tools)  

LLM_with_tool = llm.bind_tools([send_email])   

#==========creating nodes=====================#    

graph = StateGraph(ChatState)

graph.add_node("chat_node", chat_node)
graph.add_node("tools", tool_node)

graph.add_edge(START, "chat_node")
graph.add_conditional_edges("chat_node", tools_condition)
graph.add_edge("tools", "chat_node")

mero_chatbot = graph.compile(checkpointer=checkpointer)

"""state = {
    'messages': [HumanMessage(content = "Draft a mail to ajheshbasnet@gmail.com regarding climate change and ajheshb@gmail.com regarding the importance of Artificial Intelligence in modern world.")]
}

response = mero_chatbot.invoke(state)

print(response)"""