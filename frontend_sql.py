######## IMPORTS ########
import streamlit as st
from backend_sql import chatbot, retreive_all_threads
from langchain_core.messages import HumanMessage
import uuid

######## UTILITY FUNCTIONS ########
def create_thread_id():
    return uuid.uuid4()

def reset_chat():
    st.session_state['thread_id'] = create_thread_id()
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []

def add_thread(thread_id):
    if thread_id not in st.session_state['chat_thread']:
        st.session_state['chat_thread'].append(thread_id)

def load_conversation(thread_id):
    return chatbot.get_state(config = {'configurable': {'thread_id': thread_id}}).values['messages']

######## SESSION STATE INIT ########
if 'chat_thread' not in st.session_state:
    st.session_state['chat_thread'] = retreive_all_threads()  #<----------- edit here

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = create_thread_id()

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []
 
add_thread(st.session_state['thread_id'])

######## CONFIGURATION ########
CONFIG = {'configurable': {'thread_id': st.session_state['thread_id']}}

######## SIDEBAR ########
st.sidebar.title('LangGraph ChatBot')
st.sidebar.header('My Conversations')
 
for thread_id in st.session_state['chat_thread']:
    if st.sidebar.button(str(thread_id)):
        st.session_state['thread_id'] = thread_id
        messages = load_conversation(thread_id)

        temp_messages = []

        for msg in messages:
            if isinstance(msg, HumanMessage):
                role = "user"
            else:
                role = "assistant"
            temp_messages.append({'role': role, 'content': msg.content })   # since we want in [{'role': 'user', 'content': 'Hello},{'role': 'assistant', 'content': 'Hi There!!.}]
        st.session_state["message_history"] = temp_messages
        

if st.sidebar.button('New Chat'):
    reset_chat()

######## RENDER OLD MESSAGES ########
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

######## CHAT INPUT ########
user_input = st.chat_input("Type here...")

######## HANDLE INPUT + RESPONSE ########
if user_input:
    st.session_state['message_history'].append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.text(user_input)

    with st.chat_message("assistant"):
        ai_message = st.write_stream(
            message_chunk.content for message_chunk, metadata in chatbot.stream(  # similar to invoke
                {'messages': [HumanMessage(content=user_input)]}, 
                config=CONFIG, 
                stream_mode='messages'
            )
        )
    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})
