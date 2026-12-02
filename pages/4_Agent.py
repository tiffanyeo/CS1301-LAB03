# Lab 4: Agent page
# TODO: Rename this file to fit your page. Keep the number at the front.
#
# Your chatbot again, but now the agent can call your own Python functions as tools
# (see "Giving Your Agent Tools" on Canvas).
# It should:
#   - include at least 2 data-processing functions for your API, written by you, with type
#     hints and docstrings (the agent reads these to decide when to use each tool)
#   - include at least 2 extra tools, which you may build with help from AI. Base these tools
#     on the "cool things to do" in your Dream Project Plan (see "Building Tools for Your Plan" on Canvas)
#   - leave a comment on each tool, and any other code, that AI helped you write
#   - give your tools to a Pydantic AI Agent with tools=[...]
#   - use Streamlit's chat elements, remember the conversation, and use try/except
#   - show what the agent did: which tools it called, and a display of their results
#     (see "Displaying What the Agent Does" on Canvas)

import requests
import os
import streamlit as st
from pydantic_ai import Agent


# PAGE SETUP
st.title("Lab 4 Agent-Chat")
st.title("Sky The Weathe Agent")
st.write(
    "Sky can help you decide ---- "
    "----"
)


# Your tools go here (You must define your tools before your agent!):

# API
# API key is stored in .streamlit/secrets.toml
api_key = ""
try:
    api_key = st.secrets["GOOGLE_API_KEY"]
    
except Exception:
    api_key = ""




# AGENT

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
                "You do have live weather data. If the user asks for today's temperature, "
                "a forecast, or a number for a specific city tell them to open the City Weather page. Or usse the page 3 chat."
                "This chat section is to help the user understand the weather data and get personal recomendations, not for just looking up the weather. That's the page 3 chat bot"
                "Remember details the user shares, such as their name or type of questions asked."
            ),
        )
        
    except Exception:
        agent = None
        st.warning("The chatbot could not start. Check the Gemini key and try again.")



# AGENT MEMORY


# "messages" is what we draw on the page
# "history" is what we send back to the model so it remembers the chat
if "messages" not in st.session_state: st.session_state.messages = []
if "history" not in st.session_state: st.session_state.history = []


# Old messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]): st.write(message["text"])


# New message
user_text = st.chat_input("Ask about how the weather feels like, what to do in that weather or what day has the most promising weather.")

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




