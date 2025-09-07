from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from typing import TypedDict
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import BaseMessage, HumanMessage
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import InMemorySaver

llm = ChatGoogleGenerativeAI(model='gemini-2.5-flash', api_key="AIzaSyAcO7p5nQkPU2K88l4gm2yT5F9EUVpTdH8")

class ChatState(TypedDict):
    messages : Annotated[list[BaseMessage], add_messages]

def chat_node(state: ChatState):
    messages = state['messages']
    response = llm.invoke(messages)
    return {"messages": [response]}

checkpointer = InMemorySaver()

graph = StateGraph(ChatState)

graph.add_node("chat_node", chat_node)

graph.add_edge(START, "chat_node")
graph.add_edge("chat_node", END)

chatbot = graph.compile(checkpointer = checkpointer)

"""stream = chatbot.stream(
    {'messages': [HumanMessage(content = 'How to make delicious pasta?')] }, 
    config = {'configurable': {'thread_id':'thread-1'}}, 
    stream_mode = 'messages'
)
# stream is a generator so we will do loop:
for message_chunk , meta_data in stream:
    if message_chunk.content:
        print(message_chunk.content, end = " ", flush = True)"""