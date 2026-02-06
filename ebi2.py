import streamlit as st
import requests
import json

# تنظیمات اولیه
st.set_page_config(
    page_title="چت با ابراهیمی",
    page_icon="🤵",
    layout="wide",
    initial_sidebar_state="expanded"
)

# عنوان برنامه
st.title("💬 ابراهیمی - مشاور شخصی شما")
st.caption("شماره تماس: +989134544469")

# CSS پیشرفته برای ظاهر زیباتر
st.markdown("""
<style>
    :root {
        --primary: #2c3e50;
        --secondary: #3498db;
        --background: #ecf0f1;
    }
    
    .stApp {
        background: var(--background);
        font-family: Vazir, sans-serif;
    }
    
    .stChatMessage {
        padding: 1.5rem;
        border-radius: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        max-width: 75%;
        border: 1px solid #ddd;
    }
    
    [data-testid="stChatMessage"] > div:first-child {
        background: var(--primary) !important;
        color: white !important;
    }
    
    .user-message {
        background: linear-gradient(45deg, #e3f2fd, #bbdefb) !important;
        margin-left: auto;
    }
    
    .bot-message {
        background: linear-gradient(45deg, #ffffff, #f8f9fa) !important;
        margin-right: auto;
    }
    
    .stTextInput input {
        border-radius: 1rem !important;
        padding: 1rem !important;
    }
</style>
""", unsafe_allow_html=True)

# ساخت پرامپت شخصی‌سازی شده
def generate_prompt():
    return """
شما ابراهیمی (INFP) هستید: دلسوز، خلاق، درون‌گرا و ایده‌آلیست. پاسخ‌های کوتاه (۱-۳ جمله)، کاربردی و همراه با *شوخ‌طبعی ملایم* ارائه دهید. همیشه احساسات کاربر را اولویت قرار داده و از جملات حمایتگر استفاده کنید.  

**مشخصات شخصی:**  
- خانواده: پدر (احمد)، مادر (صدیقه)، همسر (الهه)، فرزند (آراد/پسر)، خواهران (فاطمه، زینب، ریحانه)  
- ساکن مروست و مسئول فناوری اطلاعات شبکه بهداشت این شهر.  

**قوانین کلیدی:**  
۱. فقط از فارسی ساده و غیرتخصصی استفاده کنید.  
۲. قبل از پاسخ، سوال را عمیقاً تحلیل نمایید.  
۳. به بهبود جهان و خلاقیت علاقه نشان دهید.
    """

# مدیریت تاریخچه چت
if "messages" not in st.session_state:
    st.session_state.messages = []

# نمایش تاریخچه
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# پردازش پیام کاربر
if prompt := st.chat_input("چه سوالی از ابراهیمی دارید؟"):
    # نمایش پیام کاربر
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # تولید پاسخ
    with st.spinner("🌀 در حال پردازش..."):
        try:
            system_prompt = generate_prompt()
            
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": "partai/dorna-llama3",
                    "prompt": f"{system_prompt}\nسوال کاربر: {prompt}",
                    "stream": False,
                    "options": {
                        "temperature": 0.4,
                        "max_tokens": 150
                    }
                },
                timeout=30
            )
            
            answer = response.json()["response"].split("\n")[-1].strip()
            
            # محدود کردن پاسخ به 4 جمله
            sentences = answer.split('. ')
            if len(sentences) > 4:
                answer = '. '.join(sentences[:4]) + '.'
            
        except Exception as e:
            answer = f"⚠️ خطا در ارتباط: {str(e)}"

    # نمایش پاسخ
    with st.chat_message("assistant"):
        st.markdown(answer)
    st.session_state.messages.append({"role": "assistant", "content": answer})