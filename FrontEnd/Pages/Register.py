import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Register",page_icon="�")
st.title("� Create Account")
st.write("Register a new account to use the RAG application.")

with st.form("register_form"):
    username = st.text_input(
        "Username",
        placeholder="Enter username"
    )
    password = st.text_input(
            "Password",
            type='password',
            placeholder="Enter password"
    )
    confirm_password = st.text_input(
                "Confirm Password",
                type='password',
                placeholder="Confirm password"
    )
    register_button = st.form_submit_button("Register")

if register_button:
    if not username.strip():
        st.warning("Please enter a username.")
    elif not password:
        st.warning("Please enter a password.")
    elif password != confirm_password:
        st.error("Passwords do not match.")
    else:
        try:
            response = requests.post(f"{API_URL}/register",
            json={"username": username, 
                "password": password}
            )
            if response.status_code == 200:
                st.success( "Registration successful!")
                st.info( "Please go to the Login page.")
            else:
                try:
                    detail = response.json()["detail"]
                except Exception:
                    detail = "Registration failed."
                    st.error(detail)
        except requests.exceptions.ConnectionError:
            st.error( "Cannot connect to FastAPI. "
            "Please start the FastAPI server.")



