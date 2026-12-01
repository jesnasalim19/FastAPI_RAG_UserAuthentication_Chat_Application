import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Document Chat",
    page_icon="📄",
    layout="wide"
)

if not st.session_state.get("token"):
    st.warning("Please login to access the Chat page.")
    if st.button("Go to Login"):
        st.switch_page("pages/Login.py")
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []

if "document_name" not in st.session_state:
    st.session_state.document_name = None

col1, col2 = st.columns([5, 1])

with col1:
    st.title("📄 Document Chat")
    st.caption(f"Logged in as: {st.session_state.username}")

with col2:
    if st.button("Logout", use_container_width=True):
        st.session_state.token = None
        st.session_state.username = None
        st.session_state.messages = []
        st.session_state.document_name = None
        st.switch_page("pages/Login.py")

st.divider()

headers = {
    "Authorization": f"Bearer {st.session_state.token}"
}

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if st.session_state.document_name:
    st.info(f"📄 Current document: {st.session_state.document_name}")
else:
    st.info("Attach a PDF using the 📎 button in the chat input.")

submission = st.chat_input(
    "Ask a question about your document...",
    accept_file=True,
    file_type=["pdf"]
)

if submission:
    question = submission.text.strip()
    files = submission.files

    if files:
        uploaded_file = files[0]

        if not uploaded_file.name.lower().endswith(".pdf"):
            st.error("Only PDF files are allowed.")
            st.stop()

        st.session_state.messages.append(
            {
                "role": "user",
                "content": f"📄 Uploaded document: **{uploaded_file.name}**"
            }
        )

        with st.chat_message("user"):
            st.markdown(f"📄 Uploaded document: **{uploaded_file.name}**")

        multipart_files = {
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                "application/pdf"
            )
        }

        with st.spinner("Processing document..."):
            try:
                response = requests.post(
                    f"{API_URL}/upload",
                    headers=headers,
                    files=multipart_files
                )
            except requests.exceptions.ConnectionError:
                st.error("Cannot connect to FastAPI.")
                st.stop()

            if response.status_code == 200:
                result = response.json()

                st.session_state.document_name = result["filename"]

                with st.chat_message("assistant"):
                    st.success("Document processed successfully.")
                    st.write(f"Created {result['chunks']} chunks.")

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": (
                            "📄 Document processed successfully. "
                            f"Created {result['chunks']} chunks."
                        )
                    }
                )

            else:
                try:
                    detail = response.json()["detail"]
                except Exception:
                    detail = "Error while processing document."

                st.error(detail)
                st.stop()

    if question:
        st.session_state.messages.append(
            {
                "role": "user",
                "content": question
            }
        )

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    response = requests.post(
                        f"{API_URL}/ask",
                        headers=headers,
                        json={"question": question}
                    )
                except requests.exceptions.ConnectionError:
                    st.error("Cannot connect to FastAPI.")
                    st.stop()

                if response.status_code == 200:
                    result = response.json()
                    answer = result["answer"]
                    final_answer = answer[0]['text']
                    st.markdown(final_answer)

                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": final_answer
                        }
                    )

                else:
                    try:
                        detail = response.json()["detail"]
                    except Exception:
                        detail = "Error while generating answer."

                    st.error(detail)