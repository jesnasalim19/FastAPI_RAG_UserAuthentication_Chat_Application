import streamlit as st

st.set_page_config(
page_title="Secure RAG", 
page_icon="�", 
layout="centered"
)

st.title("� Secure RAG Application")

st.write( "Welcome to the Authenticated Document Chat Application.")
st.write( "Please use the sidebar to Register or Login.")

if "token" not in st.session_state:
    st.session_state.token = None
if "username" not in st.session_state:
    st.session_state.username = None
if st.session_state.token:
    st.success(f"You are logged in as "f"{st.session_state.username}")
    st.info( "Go to the Chat page from the sidebar.")
else:
    st.info( "Please login before accessing the Chat page.")