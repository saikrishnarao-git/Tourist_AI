import streamlit as st
import requests

# Set page to wide mode for a better look
st.set_page_config(page_title="LuminaGuide AI", layout="wide")

st.title("🌍 LuminaGuide: AI Travel Agent")
st.markdown("---")

# --- SIDEBAR INPUTS ---
with st.sidebar:
    st.header("Plan Your Trip")
    dest = st.text_input("Destination (e.g., Paris)", "Paris")
    days = st.slider("Number of Days", 1, 7, 3)
    
    st.header("Search Flights")
    origin = st.text_input("Origin IATA (e.g., JFK)", "JFK")
    dest_iata = st.text_input("Dest IATA (e.g., CDG)", "CDG")
    date = st.date_input("Travel Date")
    
    submit = st.button("Generate Full Plan")

# --- MAIN AREA ---
if submit:
    # 1. Fetch Itinerary
    with st.spinner("🧠 Gemini is crafting your itinerary..."):
        itinerary_res = requests.get(f"http://127.0.0.1:8000/plan?destination={dest}&days={days}")
        
    # 2. Fetch Flights
    with st.spinner("✈️ Amadeus is looking for the best prices..."):
        flight_res = requests.get(f"http://127.0.0.1:8000/flights?origin={origin}&destination={dest_iata}&date={date}")

    # Layout Columns
    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader(f"📍 {days}-Day Itinerary for {dest}")
        if itinerary_res.status_code == 200:
            st.write(itinerary_res.json()["itinerary"])
        else:
            st.error("Failed to get itinerary.")

    with col2:
        st.subheader("💰 Top Flight Deals")
        if flight_res.status_code == 200 and "flights" in flight_res.json():
            flights = flight_res.json()["flights"]
            for f in flights:
                with st.container(border=True):
                    st.write(f"**Price:** {f['price']['total']} {f['price']['currency']}")
                    st.write(f"**Last Date to Book:** {f['lastTicketingDate']}")
                    st.button("View Deal", key=f['id'])
        else:
            st.warning("No flights found. Check your IATA codes!")