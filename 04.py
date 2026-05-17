import streamlit as st
from openai import OpenAI
client = OpenAI(
    base_url='https://api-inference.modelscope.cn/v1',
    api_key='ms-69d69ea4-af07-47bd-9082-6adca7e3a510', # ModelScope Token
)

def generate_response(messages):
    try:
        response=client.chat.completions.create(
            model="deepseek-ai/DeepSeek-V4-Flash",
            messages=messages,
            stream=True,
        )
        return response

    except Exception as e :
        st.error(f"API调用失败：{str(e)}")
        return None

st.title("AI 助手")
model =st.selectbox("选择功能",["对话","翻译","摘要"])
if "messages" not in st.session_state:
    st.session_state.messages=[]

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["cententes"])

prompt = st.chat_input("请输入内容")

if prompt:
    with st.chat_message("user"):
        st.markdown(prompt)

    st.session_state.messages.append({"role":"user","content":prompt})
    system_prompts={
        "对话": "你是一个友好的AI助手。",
        "翻译": "你是一个专业的翻译助手,请将用户输入的内容翻译成中文。",
        "摘要": "你是一个文本摘要助手,请对用户输入的内容进行简洁的总结。"
    }

    messages_with_system=[
        {"role":"system","content":system_prompts[model]}
    ] + st.session_state.messages

    stream =generate_response(messages_with_system)

    if stream:
        with st.chat_message("assistant"):
            response =st.write_stream(stream)

        st.session_state.messages.append({"role":"assistant","centent":response})