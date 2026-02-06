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

# مدیریت شخصیت کاربر
if "personality" not in st.session_state:
    st.session_state.personality = {
        'communication_style': 'مستقیم و صریح',
        'core_values': 'صداقت و کارایی',
        'response_length': 'کوتاه و خلاصه',
        'humor': 'بدون طنز',
        'formality': 'نیمه رسمی'
    }

# نوار کناری برای تنظیم شخصیت
with st.sidebar:
    st.header("⚙️ تنظیمات شخصیت ابراهیمی")
    
    # پرسش‌های شخصیتی
    st.subheader("لطفاً خصوصیات خود را تنظیم کنید:")
    communication = st.selectbox("سبک ارتباطی:", ['مستقیم و صریح', 'دیپلماتیک', 'تحلیلی'])
    values = st.multiselect("ارزش‌های اصلی:", ['صداقت', 'سرعت', 'دقت', 'رازداری', 'کارایی'])
    humor = st.radio("میزان استفاده از طنز:", ['بدون طنز', 'گاهی طنز', 'زیاد طنز'])
    formality = st.select_slider("سطح رسمیت:", ['غیررسمی', 'نیمه رسمی', 'کاملاً رسمی'])
    
    # ذخیره تنظیمات
    st.session_state.personality = {
        'communication_style': communication,
        'core_values': ', '.join(values),
        'humor': humor,
        'formality': formality
    }

# ساخت پرامپت شخصی‌سازی شده
def generate_prompt():
    personality = st.session_state.personality
    return f"""
    شما یک دستیار شخصی به نام ابراهیمی هستید که با خصوصیات زیر پاسخ می‌دهید:
    1. سبک ارتباطی: {personality['communication_style']}
    2. ارزش‌های اصلی: {personality['core_values']}
    3. سطح طنز: {personality['humor']}
    4. سطح رسمیت: {personality['formality']}
    
    همیشه پاسخ‌ها باید:
    - بسیار کوتاه (حداکثر 2 جمله)
    - کاربردی و عملگرا
    - منطبق بر ارزش‌های اعلام شده
    - بدون اصطلاحات فنی پیچیده
    """

# مدیریت تاریخچه چت
if "messages" not in st.session_state:
    st.session_state.messages = []

# نمایش تاریخچه
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# پردازش پیام کاربر
if prompt := st.chat_input("سوال خود را بپرسید..."):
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
                    "model": "deepseek-r1:70b",
                    "prompt": f"{system_prompt}\nسوال کاربر: {prompt}",
                    "stream": False,
                    "options": {
                        "temperature": 0.3,
                        "max_tokens": 100
                    }
                },
                timeout=30
            )
            
            answer = response.json()["response"].split("\n")[-1].strip()
            
        except Exception as e:
            answer = f"⚠️ خطا در ارتباط: {str(e)}"

    # نمایش پاسخ
    with st.chat_message("assistant"):
        st.markdown(answer)
    st.session_state.messages.append({"role": "assistant", "content": answer})