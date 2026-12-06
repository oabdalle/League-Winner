import requests
import streamlit as st


API_BASE_URL = "http://127.0.0.1:8000"


@st.cache_data
def load_players():
    response = requests.get(f"{API_BASE_URL}/players", timeout=10)
    response.raise_for_status()
    return response.json()


@st.cache_data
def load_player(player_id):
    response = requests.get(f"{API_BASE_URL}/player/{player_id}", timeout=10)
    response.raise_for_status()
    return response.json()


@st.cache_data
def load_ranks(player_id):
    response = requests.get(f"{API_BASE_URL}/player/{player_id}/ranks", timeout=10)
    response.raise_for_status()
    return response.json()["category_ranks"]
