# Imports
import streamlit as st


# Page setup
# The first Streamlit command
st.set_page_config(
    page_title="City Weather Desk",
    page_icon="🌤️",
)


# Title and team
st.title("City Weather Desk")

st.header("CS 1301, Lab 3")
st.subheader("Web Development")
st.subheader("Team 7: Tiffany Larsson, Filip Westbergen")


# Pictures
# This is the first picture on the app
left, middle, right = st.columns([1, 2, 1])
middle.image("images/going-otside.jpg", caption="Heading outside", use_container_width=True)


# Page guide
st.write(
    """
        This app is a small weather desk. A forecaster, or anyone planning time outside,
        can look up a city and see the next few days as charts instead of a long list of numbers.

        Use the sidebar to move between pages:

        1. **City Weather**: Type a city, pick the right match, and choose how many days to show.
        The page downloads the forecast from Open-Meteo and draws a rain chart and a wind chart.
        2. **Weather Chat**: Talk with Sky, a weather helper. Sky can chat about seasons and what to wear,
        but Sky cannot look up live numbers. Those stay on the City Weather page.
        3. **Agent**: Saved for Lab 4. It is not part of this lab yet.
    """
)

st.info("Start on City Weather. The sample city is Atlanta, so the charts show up right away.")