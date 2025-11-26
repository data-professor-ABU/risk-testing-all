import streamlit as st
import json
import random
import time
from streamlit_autorefresh import st_autorefresh

# ------------------------ Page Config ------------------------
st.set_page_config(
    page_title="Risk-Dp Quiz",
    page_icon="❓",
)

# ------------------------ CSS for Mobile Responsive ------------------------
st.markdown("""
<style>
.container {
    padding: 15px !important;
}
.score-box {
    border-radius: 15px;
    text-align: center;
    color: white;
    font-weight: bold;
}
.css-1aumxhk .stProgress > div > div > div {
    height: 8px !important;
}
@media (min-width: 768px) {
    .score-box {
        font-size: 42px;
        padding: 30px;
    }
}
@media (max-width: 767px) {
    .score-box {
        font-size: 28px;
        padding: 15px;
    }
}
</style>
""", unsafe_allow_html=True)

# ------------------------ Session State Defaults ------------------------
default_values = {
    'quiz_questions': [],
    'current_index': 0,
    'score': 0,
    'selected_option': None,
    'answer_submitted': False,
    'finished': False,
    'started': False,
    'start_time': None,
    'category': None
}
for key, value in default_values.items():
    st.session_state.setdefault(key, value)

# ------------------------ Categories ------------------------
CATEGORIES = {
    "Ижро": 'content/ijro.json',
    "Комплаенс": 'content/komplens.json',
    "Одоб ахлоқ": 'content/odob.json',
    "Стратегия": 'content/strategiya.json',
    "Юридик": 'content/yuridik.json',
    "Риск менежмент": 'content/quiz.json'
}

# ------------------------ Load Questions By Category ------------------------
def load_questions_by_category(category):
    file_path = CATEGORIES[category]
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    random.shuffle(data)
    if category == "Риск менежмент":
        return data
    return data[:50]

# ------------------------ Functions ------------------------

def restart_quiz():
    st.session_state.current_index = 0
    st.session_state.score = 0
    st.session_state.selected_option = None
    st.session_state.answer_submitted = False
    st.session_state.finished = False
    st.session_state.started = False
    st.session_state.start_time = None
    st.session_state.quiz_questions = []
    st.session_state.category = None


def next_question():
    st.session_state.current_index += 1
    st.session_state.selected_option = None
    st.session_state.answer_submitted = False


def finish_quiz():
    st.session_state.finished = True
    st.session_state.score = sum(
        1 for q in st.session_state.quiz_questions 
        if q.get('selected_option') is not None and q.get('selected_option') == q.get('answer')
    )

# ------------------------ CATEGORY SELECTION ------------------------
if not st.session_state.started and st.session_state.category is None:
    st.markdown("## 📚 Test kategoriyasini tanlang")
    selected_category = st.selectbox(
        "Kategoriya tanlang:",
        list(CATEGORIES.keys()) + ["50 ta aralash"],
        index=None,
        placeholder="Kategoriya tanlang..."
    )

    if selected_category:
        if selected_category == "50 ta aralash":
            st.markdown("### 50 ta aralash test")
            st.link_button(
                "🚀 50 ta aralash testni ochish",
                "https://risk-testing-asliddin.streamlit.app"
            )
            st.stop()
        else:
            st.session_state.category = selected_category
            st.session_state.quiz_questions = load_questions_by_category(selected_category)
            st.session_state.started = True
            st.session_state.start_time = time.time()

# ------------------------ Autorefresh Timer ------------------------
if st.session_state.started and not st.session_state.finished:
    st_autorefresh(interval=1000, key="timer_refresh")
    if st.session_state.category == "Риск менежмент":
        total_seconds = 42 * 60
    else:
        total_seconds = 8 * 60

    elapsed = time.time() - st.session_state.start_time
    remaining_seconds = max(0, total_seconds - int(elapsed))

    minutes = remaining_seconds // 60
    seconds = remaining_seconds % 60

    st.markdown(f"**⏱ Vaqt qoldi: {minutes:02d}:{seconds:02d}**")

    if remaining_seconds <= 0:
        finish_quiz()

# ------------------------ FINISHED VIEW ------------------------
if st.session_state.finished:
    st.balloons()
    correct_answers = st.session_state.score
    total_questions = len(st.session_state.quiz_questions)
    st.markdown("## 🎉 Imtihon yakunlandi!")
    st.markdown(f"""
    <div class="score-box" style="background: linear-gradient(135deg, #4facfe, #00f2fe);">
        📊 Natija ({st.session_state.category})<br>
        <span>{correct_answers} / {total_questions} ta to‘g‘ri</span>
    </div>
    """, unsafe_allow_html=True)

    if correct_answers >= 30:
        st.success("✅ Siz muvaffaqiyatli o'tdingiz")
    else:
        st.error("❌ Siz imtihondan yiqildingiz")

    if st.button("📋 Xatolarni ko'rish"):
        st.markdown("### ❌ Xato javoblar ro'yxati")
        for idx, q in enumerate(st.session_state.quiz_questions, 1):
            if q.get('selected_option') is not None and q.get('selected_option') != q.get('answer'):
                st.markdown(f"**{idx}. {q['question']}**")
                st.markdown(f"- Sizning javobingiz: {q.get('selected_option')}")
                st.markdown(f"- To'g'ri javob: {q.get('answer')}")
                st.markdown("---")

    if st.button("🔄 Boshqa kategoriya tanlash"):
        restart_quiz()

# ------------------------ QUIZ IN PROGRESS ------------------------
elif st.session_state.started and st.session_state.current_index < len(st.session_state.quiz_questions):
    question_item = st.session_state.quiz_questions[st.session_state.current_index]
    st.write(f"**{question_item['question']}**")
    st.write(question_item.get('information', ''))

    progress_value = (st.session_state.current_index) / len(st.session_state.quiz_questions)
    st.progress(progress_value)
    st.markdown("---")

    st.session_state.selected_option = st.radio(
        "Javobni tanlang:",
        question_item['options'],
        index=0 if st.session_state.selected_option is None else question_item['options'].index(st.session_state.selected_option)
    )

    with st.container():
        col1, col2 = st.columns(2)
        with col1:
            if st.session_state.current_index < len(st.session_state.quiz_questions) - 1:
                if st.button("Next"):
                    if st.session_state.selected_option is not None:
                        st.session_state.quiz_questions[st.session_state.current_index]['selected_option'] = st.session_state.selected_option
                    next_question()
        with col2:
            st.button("Finish Test", on_click=finish_quiz)

elif st.session_state.started:
    finish_quiz()