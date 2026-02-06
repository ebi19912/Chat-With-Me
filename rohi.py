import streamlit as st
import requests
import json

# تنظیمات اولیه
st.set_page_config(
    page_title="چت هوشمند با Ollama",
    page_icon="🤖",
    layout="wide"
)

# عنوان برنامه
st.title("💬 چت هوشمند با Ollama")
st.caption("با مدل‌های محلی Ollama چت کنید!")

# CSS برای استایل زیبا
st.markdown("""
<style>
    /* استایل کلی */
    .stApp {
        background-color: #f0f2f6;
    }
    
    /* استایل پیام‌ها */
    .message {
        padding: 1rem;
        border-radius: 1rem;
        margin: 0.5rem 0;
        max-width: 80%;
    }
    
    .user-message {
        background-color: #e3f2fd;
        margin-left: auto;
    }
    
    .bot-message {
        background-color: #ffffff;
        margin-right: auto;
    }
    
    /* دکمه‌ها */
    .stButton>button {
        background-color: #4CAF50;
        color: white;
        border-radius: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# مدیریت تاریخچه چت
if "messages" not in st.session_state:
    st.session_state.messages = []

# نمایش تاریخچه چت
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"], unsafe_allow_html=True)

# فرم ورودی کاربر
prompt = st.chat_input("پیام خود را وارد کنید...")

if prompt:
    # افزودن پیام کاربر به تاریخچه
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt, unsafe_allow_html=True)

    # ارسال درخواست به Ollama
    with st.spinner("در حال پردازش..."):
        try:
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": "llama2",  # نام مدل را تغییر دهید
                    "prompt": prompt,
                    "stream": False
                },
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                response_text = result["response"]
            else:
                response_text = "⚠️ خطا در ارتباط با سرور Ollama"

        except Exception as e:
            response_text = f"❌ خطا: {str(e)}"

    # افزودن پاسخ به تاریخچه
    st.session_state.messages.append({"role": "assistant", "content": response_text})
    with st.chat_message("assistant"):
        st.markdown(response_text, unsafe_allow_html=True)

# نوار کناری برای تنظیمات
with st.sidebar:
    st.header("⚙️ تنظیمات")
    
    # انتخاب مدل
    model_name = st.selectbox(
        "مدل مورد نظر را انتخاب کنید:",
        ("llama2", "mistral", "wizardcoder"),
        index=0
    )
    
    # پاک کردن تاریخچه چت
    if st.button("🧹 پاک کردن تاریخچه"):
        st.session_state.messages = []
        st.experimental_rerun()
    
    st.markdown("---")
    st.markdown("**نکات:**")
    st.markdown("- مطمئن شوید Ollama در حال اجراست")
    st.markdown("- مدل مورد نظر باید از قبل دانلود شده باشد")