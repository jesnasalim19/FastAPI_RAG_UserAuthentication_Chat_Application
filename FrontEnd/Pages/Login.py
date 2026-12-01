import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Login", 
    page_icon="�")

st.title("� Login")
st.write("Login to access the document chat application.")

if st.session_state.get("token"):
    st.success(f"Already logged in as "
            f"{st.session_state.username}")
    if st.button("Go to Chat"):
        st.switch_page("Pages/Chat.py")
    st.stop()

with st.form("login_form"):
    username = st.text_input("Username", 
            placeholder="Enter username")
    password = st.text_input("Password", 
            type="password", placeholder="Enter password")
    login_button = st.form_submit_button("Login")

if login_button:
    if not username.strip():
        st.warning( "Please enter username.")
    elif not password:
        st.warning( "Please enter password.")
    else:
        try:
            response = requests.post(f"{API_URL}/login", 
            data={"username": username, 
            "password": password})
            if response.status_code == 200:
                result = response.json()
                st.session_state.token = (
                    result["access_token"]
                )
                st.session_state.username = username
                if "messages" not in st.session_state:
                    st.session_state.messages = []
                st.success("Login successful!")
                st.switch_page("Pages/Chat.py")
            else:
                try:
                    detail = response.json()["detail"]
                except Exception:
                    detail = ("Incorrect username or password.")
                    st.error(detail)
        except requests.exceptions.ConnectionError:
            st.error("Cannot connect to FastAPI. "
            "Please start the FastAPI server.")