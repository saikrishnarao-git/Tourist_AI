import os
from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
import google.generativeai as genai
from amadeus import Client, ResponseError

# 1. Load Keys
load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# FIX: Using the 2026 stable model name
model = genai.GenerativeModel('gemini-2.5-flash')

# 2. Initialize Amadeus
amadeus = Client(
    client_id=os.getenv("AMADEUS_CLIENT_ID"),
    client_secret=os.getenv("AMADEUS_CLIENT_SECRET")
)

app = FastAPI(title="LuminaGuide AI")

@app.get("/")
def home():
    return {"message": "System Online. Gemini 2.5 & Amadeus Active."}

@app.get("/plan")
async def get_itinerary(destination: str, days: int = 3):
    try:
        prompt = f"Create a {days}-day itinerary for {destination}."
        response = model.generate_content(prompt)
        return {"itinerary": response.text}
    except Exception as e:
        # This will tell us if the model name is still an issue
        raise HTTPException(status_code=500, detail=f"AI Error: {str(e)}")

@app.get("/flights")
async def search_flights(origin: str, destination: str, date: str):
    """
    REQUIRED: Use 3-letter IATA codes.
    Example: origin=JFK, destination=CDG, date=2026-06-15
    """
    try:
        response = amadeus.shopping.flight_offers_search.get(
            originLocationCode=origin.upper(),
            destinationLocationCode=destination.upper(),
            departureDate=date,
            adults=1
        )
        return {"flights": response.data[:3]}
    except ResponseError as error:
        # Better error reporting for Amadeus
        return {"error_detail": error.response.body if hasattr(error, 'response') else str(error)}