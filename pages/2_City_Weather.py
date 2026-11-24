# City Weather page
# Data comes from the free Open-Meteo API. No API key is needed.
# This page does not use an AI model. The charts are built with normal Python.


# Imports
import io
import matplotlib.pyplot as plt
import pandas as pd
import requests
import streamlit as st


# Page setup
st.set_page_config(
    page_title="City Weather",
    page_icon="🌡️",
)

st.title("City Weather")
st.write(
    "Look up a city and see how much rain and wind are expected. "
    "The numbers come from Open-Meteo. This page turns that data into a short summary and two charts."
)


# Helper functions

# Download one web address and turn the answer into a Python dictionary.
def get_json(url, params):
    
    """Download JSON from a URL. Return None if the download fails."""
    
    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        return response.json()
    
    except Exception:
        return None


# Ask Open-Meteo for cities that match the name the user typed
def search_cities(city_name):
    
    """Return a list of cities that match the name the user typed."""
    
    cleaned = city_name.strip()
    if cleaned == "": return []

    data = get_json(
        "https://geocoding-api.open-meteo.com/v1/search",
        {"name": cleaned, "count": 5},
    )
    
    if data is None: return []
    if "results" not in data: return []
    
    return data["results"]


# Turn one search result into the text shown in the dropdown
def place_label(place):
    
    """Make a readable label such as 'Atlanta, Georgia, United States'."""
    
    name = place.get("name", "Unknown city")
    region = place.get("admin1", "")
    country = place.get("country", "")

    label = name
    if region != "":
        label = label + ", " + region
    if country != "":
        label = label + ", " + country
    return label


# Download 7 days of rain and wind for the city the user picked
def get_forecast(latitude, longitude):
    data = get_json(
        "https://api.open-meteo.com/v1/forecast",
        {
            "latitude": latitude,
            "longitude": longitude,
            "daily": "precipitation_sum,wind_speed_10m_max",
            "forecast_days": 7,
            "wind_speed_unit": "mph",
            "timezone": "auto",
        })
    return data



# Add up a list and divide by how many numbers are in it
def average(numbers):
    
    """Return the average of a list of numbers."""
    
    total = 0
    for number in numbers:
        total = total + number
    return total / len(numbers)


# Walk the list and keep the day with the biggest number
def day_with_most(dates, amounts):
    
    """Return the date with the largest amount, and that amount."""
    
    best_index = 0
    for index in range(len(amounts)):
        if amounts[index] > amounts[best_index]:
            best_index = index
    return dates[best_index], amounts[best_index]


# Draw one bar chart as a picture
def draw_bar_chart(dates, amounts, ylabel, place):
    
    """Draw a plain bar chart. A picture does not zoom."""
    
    # Same 3:2 shape as the photos, so the chart and the picture match.
    fig, ax = plt.subplots(figsize=(3, 2))
    ax.bar(dates, amounts)
    ax.set_xlabel("Date")
    ax.set_ylabel(ylabel)
    plt.xticks(rotation=45)
    fig.subplots_adjust(left=0.18, right=0.97, bottom=0.28, top=0.95)
    
    # Save the chart as a picture, then show it like the photos.
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200)
    place.image(buf, use_container_width=True)
    plt.close(fig)


# Search
# The dropdown below does not change until Search is clicked
city_typed = st.text_input("City name", value="Atlanta")
search_clicked = st.button("Search")

# Remember the last city list so the dropdown stays put while other widgets move
if "places" not in st.session_state: st.session_state.places = search_cities("Atlanta")
if search_clicked: st.session_state.places = search_cities(city_typed)

places = st.session_state.places

if city_typed.strip() == "":
    st.warning("Type a city name to start.")
    
elif len(places) == 0:
    st.warning("No city matched that name. Try a different spelling.")
    
else:
    # City menu
    # This list is the choices the user sees
    labels = []
    for place in places:
        labels.append(place_label(place))

    choice = st.selectbox("Which city did you mean?", labels)

    # Find the matching city so we can read its latitude and longitude
    chosen = None
    for place in places:
        if place_label(place) == choice:
            chosen = place
            break

    # Day slider
    # It sits under the city menu, not between the two city boxes
    day_count = st.slider(
        "How many days should the charts show?", 
        min_value=1, max_value=7, value=5
    )

    # Forecast
    forecast = get_forecast(chosen["latitude"], chosen["longitude"])

    if forecast is None or "daily" not in forecast:
        st.error("The forecast could not be loaded. Check your internet and try again.")
        
    else:
        daily = forecast["daily"]
        # Keep only the first day_count days. The slider controls this
        dates = daily["time"][:day_count]
        rain = daily["precipitation_sum"][:day_count]
        wind = daily["wind_speed_10m_max"][:day_count]

        # Summary
        wet_date, wet_amount = day_with_most(dates, rain)
        windy_date, windy_amount = day_with_most(dates, wind)
        avg_wind = average(wind)

        st.subheader(choice)
        st.write(
            "Latitude "
            + str(round(chosen["latitude"], 2))
            + ", longitude "
            + str(round(chosen["longitude"], 2))
        )

        left, middle, right = st.columns(3)
        left.metric("Rainiest day", wet_date)
        middle.metric("Rain that day", str(wet_amount) + " mm")
        right.metric("Average wind", str(round(avg_wind, 1)) + " mph")

        if wet_amount == 0:
            st.write("None of these days has rain in the forecast.")
        st.write("Windiest day: " + windy_date + " at " + str(windy_amount) + " mph.")

        # Table
        # One row per day, using the same lists as the charts
        rows = []
        for index in range(len(dates)):
            rows.append({
                "Date": dates[index],
                "Rain (mm)": rain[index],
                "Wind (mph)": wind[index],
            })

        st.subheader("Daily numbers")
        st.dataframe(pd.DataFrame(rows), hide_index=True)

        # Charts
        # The chart and the picture sit on the same row
        st.subheader("Rain")
        chart, photo = st.columns(2)
        draw_bar_chart(dates, rain, "Rain (mm)", chart)
        if wet_amount == 0:
            photo.image("images/sunny-hike.jpg", caption="No rain, so it is a good day for a hike", use_container_width=True)
        else:
            photo.image("images/raining-umbrellas.jpg", caption="Rain in the forecast, so bring an umbrella", use_container_width=True)

        st.subheader("Wind")
        chart, photo = st.columns(2)
        draw_bar_chart(dates, wind, "Wind (mph)", chart)
        # Under 15 mph is a light breeze. 15 or more is very windy.
        if windy_amount < 15:
            photo.image("images/biking.jpg", caption="A light breeze, so bring your bike", use_container_width=True)
        else:
            photo.image("images/windy-walk.jpg", caption="Very windy, so skip the bike", use_container_width=True)

        st.caption("Forecast data: Open-Meteo. Rain is in millimeters. Wind is in miles per hour.")
