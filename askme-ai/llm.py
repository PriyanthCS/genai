import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
import streamlit as st

load_dotenv()

@st.cache_resource
def get_llm():
    llm = ChatGroq(
        model="openai/gpt-oss-120b",
        temperature=0.3,
        api_key=os.getenv("GROQ_API_KEY")
    )
    return llm
