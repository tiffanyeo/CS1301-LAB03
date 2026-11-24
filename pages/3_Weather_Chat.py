# Weather Chat page
# This chatbot has no tools and does not call the weather API.
# It only talks about weather in general.


# Imports
import os
import streamlit as st
from pydantic_ai import Agent


# Page setup
st.set_page_config(
    page_title="Weather Chat",
    page_icon="💬",
)

st.title("Weather Chat")
st.write(
    "Sky can talk about seasons, clouds, and what to wear. "
    "Sky cannot look up a live forecast. Use the City Weather page for real numbers."
)

left, middle, right = st.columns([1, 2, 1])
middle.image("images/sunny-hike.jpg", caption="Ask Sky what to wear for a day like this", use_container_width=True)


# API key
# The key is stored in .streamlit/secrets.toml
# Pydantic AI looks for GOOGLE_API_KEY in the environment, so copy it over here
api_key = ""
try:
    api_key = st.secrets["GOOGLE_API_KEY"]
    
except Exception:
    api_key = ""


# Agent
# Build the agent only when a key is present
# Creating it without a key will cause an error
agent = None

if api_key == "":
    st.warning("Add the Gemini key in .streamlit/secrets.toml and restart the app")
    
else:
    os.environ["GOOGLE_API_KEY"] = api_key
    
    try:
        # instructions= tells the model who it is. There are no tools on this page
        agent = Agent(
            "google:gemini-3.5-flash-lite",
            instructions=(
                "You are Sky, a friendly weather helper for a student project. "
                "Only talk about weather, seasons, clouds, rain and what to wear. "
                "Use 2 or 3 short sentences. "
                "You do not have live weather data. If the user asks for today's temperature, "
                "a forecast, or a number for a specific city, say you cannot look that up "
                "and tell them to open the City Weather page. "
                "Remember details the user shares, such as their name or favorite season."
            ),
        )
        
    except Exception:
        agent = None
        st.warning("The chatbot could not start. Check the Gemini key and try again.")


# Chat memory
# "messages" is what we draw on the page
# "history" is what we send back to the model so it remembers the chat
if "messages" not in st.session_state: st.session_state.messages = []
if "history" not in st.session_state: st.session_state.history = []


# Old messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]): st.write(message["text"])


# New message
user_text = st.chat_input("Ask about weather, seasons or what to wear")

if user_text:
    st.session_state.messages.append({
        "role": "user",
        "text": user_text
    })
    with st.chat_message("user"): st.write(user_text)

    try:
        if agent is None:
            reply = "Add your Gemini API key in .streamlit/secrets.toml, then restart the app."
            
        else:
            result = agent.run_sync(user_text, message_history=st.session_state.history)
            reply = result.output
            # Save the full conversation for the next question
            st.session_state.history = result.all_messages()
            
    except Exception:
        reply = "Sorry, something went wrong. Please try again."

    st.session_state.messages.append({
        "role": "assistant",
        "text": reply
    })
    with st.chat_message("assistant"): st.write(reply)
