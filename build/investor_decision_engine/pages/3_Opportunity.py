import streamlit as st
from components.banners import render_research_only_banner, render_compliance_banner
from state.session import init_session

init_session()
render_research_only_banner()

st.title("Opportunity")
st.write("Coming in a future implementation prompt.")

render_compliance_banner()
