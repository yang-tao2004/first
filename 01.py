import streamlit as st

with st.chat_message("user"):
    st.write("Hello, how can I help you today?")

with st.chat_message("assistant"):
    st.write("你好，有什么可以帮助的吗")