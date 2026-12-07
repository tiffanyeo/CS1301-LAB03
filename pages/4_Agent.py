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


# -- PAGE SETUP --
st.set_page_config(page_title="Sky the Weather Agent", layout="wide")

st.title("Sky the Weather Agent")

st.write("Ask me about the weather in your own words. I can:")

st.markdown(
    "- **Find a city**: *\"Where is Savannah?\"*\n"
    "- **Show the week ahead**: *\"What does the week look like in Atlanta?\"*\n"
    "- **Say if you should bike**: *\"Should I bike to class tomorrow?\"*\n"
    "- **Pick the best day outside**: *\"What is the best day for a hike in Denver?\"*"
)

st.write("The **Steps** tab shows which tools I used to answer.")

chat_column, results_column = st.columns(2)


# -- END OF PAGE SETUP --


# -- TOOLS --

def get_json(url, params):

    """Download JSON from a URL. Return None if the download fails."""
    """ 
        get_json() downloads one URL and turns the reply into a Python dictionary. 
        If the download fails, it returns None. 
        The agent never calls this itself. The other functions use it. 
    """

    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        return response.json()

    except Exception:
        return None


def find_cities(city_name: str) -> list[dict]:

    """
        Find up to 5 cities that match a name. Calls this before any other tool when the user names a city.
    """
    """ 
        Searches Open-Meteo for a city name and returns up to 5 matches. 
        Each match has: the name, region, country, latitude, and longitude. An empty or unknown name returns an empty list.
    """

    cleaned = city_name.strip()
    if cleaned == "":
        return []

    data = get_json(
        "https://geocoding-api.open-meteo.com/v1/search",
        {"name": cleaned, "count": 5},
    )

    if data is None:
        return []
    if "results" not in data:
        return []

    matches = []
    for place in data["results"]:
        matches.append({
            "name": place.get("name", "Unknown city"),
            "region": place.get("admin1", ""),
            "country": place.get("country", ""),
            "latitude": place.get("latitude"),
            "longitude": place.get("longitude"),
        })
    return matches


def get_week_forecast(latitude: float, longitude: float) -> dict:

    """ 
        get_week_forecast() uses a latitude and longitude to get 7 days of weather. Each day has the date, high, low, rain in millimeters, and wind in miles per hour. If the download fails, it returns an error.
    """
    """
        Get 7 days of weather for one latitude and longitude.
        Uses this when the user asks what the week looks like. Each day has a date, high_f, low_f, rain_mm, and wind_mph.
    """

    data = get_json(
        "https://api.open-meteo.com/v1/forecast",
        {
            "latitude": latitude,
            "longitude": longitude,
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max",
            "forecast_days": 7,
            "temperature_unit": "fahrenheit",
            "wind_speed_unit": "mph",
            "timezone": "auto",
        },
    )

    if data is None or "daily" not in data:
        return {"error": "The forecast could not be loaded."}

    daily = data["daily"]
    days = []
    for index in range(len(daily["time"])):
        days.append({
            "date": daily["time"][index],
            "high_f": daily["temperature_2m_max"][index],
            "low_f": daily["temperature_2m_min"][index],
            "rain_mm": daily["precipitation_sum"][index],
            "wind_mph": daily["wind_speed_10m_max"][index],
        })
    return {"days": days}


def should_i_bike(latitude: float, longitude: float) -> dict:

    """
        Decide if tomorrow is a good day to bike.
        Use this for a bike or ride question. Pass the latitude and longitude from find_cities.
        Returns no when tomorrow's rain is above 0 mm or the wind is 15 mph or more.
    """

    forecast = get_week_forecast(latitude, longitude)
    if "error" in forecast:
        return forecast

    days = forecast["days"]
    if len(days) < 2:
        tomorrow = days[0]
    else:
        tomorrow = days[1]

    rain = tomorrow["rain_mm"]
    wind = tomorrow["wind_mph"]
    bike = "yes"
    reason = "Little rain and a light wind, so biking looks fine."
    if rain > 0:
        bike = "no"
        reason = "Rain is in the forecast, so skip the bike."
    elif wind >= 15:
        bike = "no"
        reason = "The wind is 15 mph or more, so skip the bike."

    return {
        "date": tomorrow["date"],
        "bike": bike,
        "reason": reason,
        "rain_mm": rain,
        "wind_mph": wind,
        "high_f": tomorrow["high_f"],
    }


def best_outdoor_day(latitude: float, longitude: float) -> dict:

    """
        Pick the best of the next 7 days to be outside.
        Use this for a hike or best-day question. Pass the latitude and longitude from find_cities.
        Prefers little rain, wind under 15 mph, and a high near 70 F.
    """

    forecast = get_week_forecast(latitude, longitude)
    if "error" in forecast:
        return forecast

    best = None
    best_score = None
    for day in forecast["days"]:
        score = day["rain_mm"] * 10
        if day["wind_mph"] >= 15:
            score = score + 20
        score = score + abs(day["high_f"] - 70)

        if best_score is None or score < best_score:
            best = day
            best_score = score

    reason = "Low rain, lighter wind, and a mild high."
    if best["rain_mm"] > 0:
        reason = "Every day has some rain. This one is the lightest mix of rain, wind, and temperature."
    elif best["wind_mph"] >= 15:
        reason = "The week is windy. This day is still the calmest good option."

    return {
        "date": best["date"],
        "reason": reason,
        "high_f": best["high_f"],
        "low_f": best["low_f"],
        "rain_mm": best["rain_mm"],
        "wind_mph": best["wind_mph"],
    }

# -- END OF TOOLS --


# -- API --

# API key is stored in .streamlit/secrets.toml
api_key = ""
try:
    api_key = st.secrets["GOOGLE_API_KEY"]
    
except Exception:
    api_key = ""
    
# -- END OF API --


# -- AGENT --

agent = None

if api_key == "":
    st.warning("Add the Gemini key in .streamlit/secrets.toml and restart the app")
    
else:
    os.environ["GOOGLE_API_KEY"] = api_key
    
    try:
        # This page looks numbers up. Weather Chat is the page that cannot.
        agent = Agent(
            "google:gemini-3.5-flash-lite",
            instructions=(
                "You are Sky, a friendly weather helper for a student project. "
                "You help people decide how to spend time outside. "
                "You have tools with a live forecast. Use them. Do not send the user to another page. "
                "If the user names a city, call find_cities before any other tool. "
                "If several cities match, use the first match and say the city, region, and country. "
                "A bike or ride question calls should_i_bike with that latitude and longitude. "
                "A hike or best-day-outside question calls best_outdoor_day with that latitude and longitude. "
                "A question about the week ahead calls get_week_forecast with that latitude and longitude. "
                "Only say a temperature, rain amount or wind speed that a tool returned. Never invent a number. "
                "Use 2 or 3 short sentences. Stay on weather and time outside. "
                "Remember details the user shares, such as their name."
            ),
            tools=[find_cities, get_week_forecast, should_i_bike, best_outdoor_day],
        )
        
    except Exception:
        agent = None
        st.warning("The chatbot could not start. Check the Gemini key and try again.")
        
# -- END OF AGENT --


# -- AGENT MEMORY --

# "messages" is what we draw on the page
# "history" is what we send back to the model so it remembers the chat
# "tool_results" is what each tool returned for the newest question
# "steps" is the list of things the agent did to answer it
if "messages" not in st.session_state: st.session_state.messages = []
if "history" not in st.session_state: st.session_state.history = []
if "tool_results" not in st.session_state: st.session_state.tool_results = []
if "steps" not in st.session_state: st.session_state.steps = []

# -- LEFT CARD: CHAT --

with chat_column:
    chat_box = st.container(border=True)

with chat_box:
    st.subheader("Chat")

    # A fixed height box so the card keeps its shape as the chat grows
    message_area = st.container(height=520, border=False)

    # Old messages
    with message_area:
        for message in st.session_state.messages:
            with st.chat_message(message["role"]): st.write(message["text"])

    # New message. The input sits at the bottom of the card
    user_text = st.chat_input("Ask the agent...")

# -- RIGHT CARD: RESULTS --

with results_column:
    results_box = st.container(border=True)

with results_box:
    st.subheader("Results")

    results_area = st.container(height=520, border=False)

    with results_area:
        # TODO: draw the tool results here (tables, charts, images)
        st.info("Ask a question on the left. Results appear here.")

# -- HANDLE THE NEW MESSAGE --

if user_text:
    st.session_state.messages.append({
        "role": "user",
        "text": user_text
    })
    with message_area:
        with st.chat_message("user"): st.write(user_text)

    st.session_state.tool_results = []
    st.session_state.steps = []

    try:
        if agent is None:
            reply = "Add your Gemini API key in .streamlit/secrets.toml, then restart the app."

        else:
            result = agent.run_sync(user_text, message_history=st.session_state.history)
            reply = result.output
            # Save the full conversation for the next question
            st.session_state.history = result.all_messages()

            for message in result.new_messages():
                for part in message.parts:

                    if part.part_kind == "tool-call":
                        st.session_state.steps.append({
                            "text": "Called " + part.tool_name + " with",
                            "data": part.args_as_dict(),
                        })

                    elif part.part_kind == "tool-return":
                        st.session_state.steps.append({
                            "text": part.tool_name + " returned",
                            "data": part.content,
                        })
                        st.session_state.tool_results.append({
                            "tool": part.tool_name,
                            "result": part.content,
                        })
                

    except Exception:
        reply = "Sorry, something went wrong. Please try again."

    st.session_state.messages.append({
        "role": "assistant",
        "text": reply
    })
    with message_area:
        with st.chat_message("assistant"): st.write(reply)

# -- END OF AGENT MEMORY --

with results_area:

    if len(st.session_state.tool_results) == 0:
        st.info("Ask a question on the left. Results appear here.")

    else:
        result_tab, steps_tab = st.tabs(["Result", "Steps"])

        # One branch per tool, the way "Make it your own" on Canvas shows it
        with result_tab:
            for item in st.session_state.tool_results:

                if "error" in item["result"]:
                    st.warning(item["result"]["error"])

                elif item["tool"] == "find_cities":
                    st.write("**Cities found**")
                    st.dataframe(item["result"], hide_index=True)

                elif item["tool"] == "get_week_forecast":
                    st.write("**The week ahead**")
                    st.line_chart(item["result"]["days"], x="date", y=["high_f", "low_f"])
                    st.dataframe(item["result"]["days"], hide_index=True)

                elif item["tool"] == "should_i_bike":
                    if item["result"]["bike"] == "yes":
                        st.success("Yes, bike tomorrow.")
                    else:
                        st.error("No, skip the bike tomorrow.")
                    st.write(item["result"]["reason"])
                    st.write("Rain", item["result"]["rain_mm"], "mm. Wind", item["result"]["wind_mph"], "mph.")

                elif item["tool"] == "best_outdoor_day":
                    st.success("Best day outside: " + item["result"]["date"])
                    st.write(item["result"]["reason"])
                    st.write("High", item["result"]["high_f"], "F. Rain", item["result"]["rain_mm"], "mm.")

        # Every step the agent took, in order
        with steps_tab:
            for step in st.session_state.steps:
                st.write(step["text"])
                st.json(step["data"], expanded=False)

# -- END OF RESULTS CARD --
