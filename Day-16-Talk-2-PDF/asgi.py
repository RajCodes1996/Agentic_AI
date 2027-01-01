"""Vercel entry point: serves the Streamlit app as an ASGI application."""
import os

# Vercel rejects request bodies over 4.5 MB.
os.environ.setdefault("STREAMLIT_SERVER_MAX_UPLOAD_SIZE", "4")

import streamlit as st

app = st.App("pdf_app.py")
