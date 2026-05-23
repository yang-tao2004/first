import streamlit as st
from openai import OpenAI
from pypdf import PdfReader
import io
import os
from dotenv import load_dotenv
from pathlib import Path

# 获取当前脚本所在目录
current_dir = Path(__file__).parent
env_path = current_dir / '.env'

# 加载环境变量（指定完整路径）
load_dotenv(dotenv_path=env_path)

# 从环境变量读取配置
API_KEY = os.getenv("MODELSCOPE_API_KEY")
API_BASE = os.getenv("OPENAI_API_BASE", "https://api-inference.modelscope.cn/v1")
MODEL_NAME = os.getenv("MODEL_NAME", "deepseek-ai/DeepSeek-V4-Flash")

if not API_KEY:
    st.error("未找到 API Key，请在 .env 文件中配置 MODELSCOPE_API_KEY")
    st.info(f"查找路径: {env_path}")
    st.info(f"文件是否存在: {env_path.exists()}")
    st.stop()

client = OpenAI(
    base_url=API_BASE,
    api_key=API_KEY,
)

def extract_pdf_text(pdf_file):
    """从上传的PDF文件中提取文本"""
    try:
        pdf_bytes = pdf_file.read()
        pdf_stream = io.BytesIO(pdf_bytes)
        reader = PdfReader(pdf_stream)
        
        text = ""
        num_pages = len(reader.pages)
        
        for page_num, page in enumerate(reader.pages, 1):
            text += page.extract_text() or ""
            if page_num < num_pages:
                text += "\n\n"
        
        return text.strip(), num_pages
    
    except Exception as e:
        return f"PDF解析错误: {str(e)}", 0

def generate_response(messages):
    try:
        response=client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            stream=True,
        )
        return response

    except Exception as e :
        st.error(f"API调用失败：{str(e)}")
        return None

st.title("AI 助手")
model =st.selectbox("选择功能",["对话","翻译","摘要","PDF分析"])
if "messages" not in st.session_state:
    st.session_state.messages=[]

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["cententes"])

# PDF上传功能
pdf_text = None
if model == "PDF分析":
    uploaded_file = st.file_uploader("上传PDF文件", type=["pdf"])
    
    if uploaded_file is not None:
        with st.spinner("正在解析PDF..."):
            pdf_text, num_pages = extract_pdf_text(uploaded_file)
            
            if num_pages > 0:
                st.success(f"PDF加载成功！共 {num_pages} 页")
                
                with st.expander("查看PDF内容预览"):
                    preview_length = min(500, len(pdf_text))
                    st.text_area("前500个字符", pdf_text[:preview_length], height=200)
                
                if "pdf_content" not in st.session_state:
                    st.session_state.pdf_content = pdf_text
            else:
                st.error(pdf_text)

prompt = st.chat_input("请输入内容")

if prompt:
    with st.chat_message("user"):
        st.markdown(prompt)

    st.session_state.messages.append({"role":"user","content":prompt})
    
    system_prompts={
        "对话": "你是一个友好的AI助手。",
        "翻译": "你是一个专业的翻译助手,请将用户输入的内容翻译成中文。",
        "摘要": "你是一个文本摘要助手,请对用户输入的内容进行简洁的总结。",
        "PDF分析": "你是一个PDF文档分析助手。请基于用户上传的PDF内容进行回答和分析。"
    }

    messages_with_system=[
        {"role":"system","content":system_prompts[model]}
    ] + st.session_state.messages
    
    # 如果有PDF内容，将其添加到上下文中
    if model == "PDF分析" and "pdf_content" in st.session_state:
        pdf_context = f"\n\n以下是用户上传的PDF文档内容：\n{st.session_state.pdf_content}\n\n请基于以上内容回答用户的问题。"
        messages_with_system[-1]["content"] += pdf_context

    stream =generate_response(messages_with_system)

    if stream:
        with st.chat_message("assistant"):
            response =st.write_stream(stream)

        st.session_state.messages.append({"role":"assistant","centent":response})