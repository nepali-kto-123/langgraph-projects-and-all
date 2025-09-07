import streamlit as st
import uuid
from backend_role_chat import mero_chatbot
from langchain_core.messages import HumanMessage, ToolMessage, AIMessage

#=========utility function=================#

def generate_thread_id():
    return uuid.uuid4()

def new_chat():
    st.session_state['current_thread_id'] = generate_thread_id()
    thread_id_history(st.session_state['current_thread_id'])
    st.session_state['message_history'] = []

def thread_id_history(thread_id):
    if thread_id not in st.session_state['all_thread_ids']:
        st.session_state['all_thread_ids'].append(thread_id)

def load_conversation(thread_id):
    return mero_chatbot.get_state(config = {'configurable': {'thread_id': thread_id}}).values['messages']        

#==========session initialization==========#

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'all_thread_ids' not in st.session_state:
    st.session_state['all_thread_ids'] = []

if 'current_thread_id' not in st.session_state:
    st.session_state['current_thread_id'] = generate_thread_id()

thread_id_history(st.session_state['current_thread_id'])

#==========configuration====================#

CONFIG = {'configurable': {'thread_id': st.session_state['current_thread_id']}}

#==============side bar=====================#

st.sidebar.title("Mail-Chatbot")
st.sidebar.header("My Conversations")

if st.sidebar.button("New Chat"):
    new_chat()

for thread_id in st.session_state['all_thread_ids']:
    if st.sidebar.button(str(thread_id)):
        st.session_state['thread_id'] = thread_id
        messages = load_conversation(thread_id)
        temp_messages = []
        for msg in messages:
            if isinstance(msg, HumanMessage):
                role = "user"
            else:
                role = "assistant"
            temp_messages.append({'role': role, 'content': msg.content})                

        st.session_state['message_history'] = temp_messages

#==========render old messages==============#

for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

user_input = st.chat_input("Enter your text")     

if user_input:
    st.session_state['message_history'].append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.text(user_input)

    with st.chat_message("assistant"):

        def only_stream():
            output_content = ""
            for message_chunk, metadata in mero_chatbot.stream( {'messages': [HumanMessage(content = user_input)]},
                                                               config = CONFIG, stream_mode = 'messages'):
                
                if isinstance(message_chunk, AIMessage):
                    yield message_chunk.content

        ai_message = st.write_stream(only_stream())
    
        
    st.session_state['message_history'].append({'role':'assistant', 'content': ai_message})
