
import streamlit as st

from modules.pdf_processor import (
    extract_pdf_text,
    split_into_chunks,
    get_full_text
)

from modules.summarizer import generate_summary

from modules.question_generator import (
    generate_mcqs,
    generate_flashcards,
    generate_exam_questions
)

from modules.chatbot import answer_question


# ==============================================
# 1. PAGE CONFIGURATION
# ==============================================

st.set_page_config(
    page_title="StudyMate AI",
    page_icon="📚",
    layout="wide"
)


# ==============================================
# 2. CUSTOM DESIGN
# ==============================================

st.markdown("""
<style>

.stApp {
    background-color: #F5F7FC;
}

.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #27345C;
}

.subtitle {
    color: #737F98;
    font-size: 16px;
}

div.stButton > button {
    border-radius: 10px;
    font-weight: 600;
}

.feature {
    background-color: white;
    border: 1px solid #E3E8F1;
    border-radius: 15px;
    padding: 22px;
    margin-bottom: 12px;
}

</style>
""", unsafe_allow_html=True)


# ==============================================
# 3. SESSION STATE
# ==============================================

defaults = {
    "pages": [],
    "chunks": [],
    "full_text": "",
    "pdf_name": "",
    "pdf_hash": "",
    "summary": "",
    "messages": [],
    "questions": [],
    "answers": {},
    "submitted": False,
    "flashcards": [],
    "exam_questions": ""
}

for key, value in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value


def clear_results():

    st.session_state.summary = ""
    st.session_state.messages = []
    st.session_state.questions = []
    st.session_state.answers = {}
    st.session_state.submitted = False
    st.session_state.flashcards = []
    st.session_state.exam_questions = ""


# ==============================================
# 4. PDF UPLOAD FUNCTION
# ==============================================

def process_pdf(uploaded_file):

    import hashlib

    file_bytes = uploaded_file.getvalue()

    file_hash = hashlib.sha256(file_bytes).hexdigest()

    if file_hash == st.session_state.pdf_hash:
        return

    try:

        with st.spinner("Processing your PDF..."):

            pages = extract_pdf_text(uploaded_file)

            chunks = split_into_chunks(pages)

            full_text = get_full_text(pages)

            st.session_state.pages = pages
            st.session_state.chunks = chunks
            st.session_state.full_text = full_text
            st.session_state.pdf_name = uploaded_file.name
            st.session_state.pdf_hash = file_hash

            clear_results()

        st.success("PDF processed successfully!")

    except Exception as e:

        st.error(f"PDF processing error: {e}")


# ==============================================
# 5. SIDEBAR
# ==============================================

with st.sidebar:

    st.title("📚 StudyMate AI")

    st.caption("Your personal AI study assistant")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "🏠 Home",
            "📄 Summary",
            "💬 Ask Your PDF",
            "📝 MCQ Quiz",
            "🗂️ Flashcards",
            "✍️ Exam Questions"
        ]
    )

    st.divider()

    st.subheader("Upload Study Material")

    uploaded_file = st.file_uploader(
        "Choose your PDF",
        type=["pdf"]
    )

    if uploaded_file is not None:
        process_pdf(uploaded_file)

    if st.session_state.pdf_name:

        st.success(
            f"Loaded: {st.session_state.pdf_name}"
        )

        st.caption(
            f"Pages: {len(st.session_state.pages)}"
        )

        st.caption(
            f"Text chunks: {len(st.session_state.chunks)}"
        )

        if st.button("Remove PDF", use_container_width=True):

            for key in defaults:
                st.session_state[key] = defaults[key]

            st.rerun()


# ==============================================
# 6. HOME PAGE
# ==============================================

if page == "🏠 Home":

    st.markdown(
        '<div class="main-title">Welcome to StudyMate AI 📚</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Transform your study material into an intelligent learning experience.'
        '</div>',
        unsafe_allow_html=True
    )

    st.write("")

    if st.session_state.pdf_name:

        st.success(
            f"Currently studying: {st.session_state.pdf_name}"
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "PDF Pages",
            len(st.session_state.pages)
        )

        col2.metric(
            "Text Chunks",
            len(st.session_state.chunks)
        )

        col3.metric(
            "Characters",
            f"{len(st.session_state.full_text):,}"
        )

    else:

        st.info(
            "Upload your study material using the sidebar "
            "to begin."
        )

    st.markdown("## Explore Your Learning Tools")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("""
        <div class="feature">
        <h3>📄 Smart Summary</h3>
        Generate easy-to-understand notes.
        </div>

        <div class="feature">
        <h3>💬 AI Chatbot</h3>
        Ask questions from your PDF.
        </div>

        <div class="feature">
        <h3>📝 MCQ Quiz</h3>
        Test your knowledge with AI questions.
        </div>
        """, unsafe_allow_html=True)

    with col2:

        st.markdown("""
        <div class="feature">
        <h3>🗂️ Flashcards</h3>
        Revise important concepts.
        </div>

        <div class="feature">
        <h3>✍️ Exam Questions</h3>
        Practise 2, 5 and 10-mark questions.
        </div>

        <div class="feature">
        <h3>📊 Quiz Results</h3>
        Check your performance.
        </div>
        """, unsafe_allow_html=True)


# ==============================================
# 7. SUMMARY PAGE
# ==============================================

elif page == "📄 Summary":

    st.title("📄 Smart PDF Summary")

    if not st.session_state.full_text:

        st.warning("Please upload a PDF first.")

    else:

        if st.button("✨ Generate Summary"):

            try:

                with st.spinner("Generating summary..."):

                    st.session_state.summary = generate_summary(
                        st.session_state.full_text
                    )

            except Exception as e:

                st.error(f"Summary error: {e}")

        if st.session_state.summary:

            st.markdown("### Your Study Notes")

            st.markdown(st.session_state.summary)

            st.download_button(
                "⬇️ Download Summary",
                st.session_state.summary,
                file_name="StudyMate_Summary.md",
                mime="text/markdown"
            )


# ==============================================
# 8. PDF CHATBOT
# ==============================================

elif page == "💬 Ask Your PDF":

    st.title("💬 Chat with Your PDF")

    if not st.session_state.chunks:

        st.warning("Upload a PDF first.")

    else:

        st.caption(
            "Ask questions about your uploaded study material."
        )

        for message in st.session_state.messages:

            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        question = st.chat_input(
            "Ask something about your PDF..."
        )

        if question:

            st.session_state.messages.append({
                "role": "user",
                "content": question
            })

            with st.chat_message("user"):
                st.markdown(question)

            with st.chat_message("assistant"):

                try:

                    with st.spinner("Thinking..."):

                        response = answer_question(
                            question,
                            st.session_state.chunks
                        )

                    st.markdown(response)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response
                    })

                except Exception as e:

                    st.error(f"Chatbot error: {e}")


# ==============================================
# 9. MCQ QUIZ
# ==============================================

elif page == "📝 MCQ Quiz":

    st.title("📝 AI MCQ Quiz")

    if not st.session_state.full_text:

        st.warning("Upload a PDF first.")

    else:

        col1, col2 = st.columns(2)

        with col1:

            number = st.selectbox(
                "Number of questions",
                [5, 10, 15, 20]
            )

        with col2:

            difficulty = st.selectbox(
                "Difficulty level",
                ["Easy", "Medium", "Hard"]
            )

        if st.button("🚀 Generate Quiz"):

            try:

                with st.spinner("Creating your quiz..."):

                    st.session_state.questions = generate_mcqs(
                        st.session_state.full_text,
                        number,
                        difficulty
                    )

                    st.session_state.answers = {}
                    st.session_state.submitted = False

            except Exception as e:

                st.error(f"Quiz error: {e}")

        if st.session_state.questions:

            st.divider()

            st.subheader("Answer the following questions")

            for i, question in enumerate(
                st.session_state.questions
            ):

                st.markdown(
                    f"**Q{i+1}. {question['question']}**"
                )

                selected = st.radio(
                    "Choose your answer",
                    ["A", "B", "C", "D"],
                    format_func=lambda option, q=question:
                        f"{option}. {q['options'][option]}",
                    key=f"answer_{i}",
                    index=None
                )

                st.session_state.answers[i] = selected

                st.write("")

            if not st.session_state.submitted:

                if st.button("Submit Quiz"):

                    if len(st.session_state.answers) != len(
                        st.session_state.questions
                    ) or any(
                        value is None
                        for value in st.session_state.answers.values()
                    ):

                        st.warning(
                            "Please answer every question."
                        )

                    else:

                        st.session_state.submitted = True
                        st.rerun()

            if st.session_state.submitted:

                score = sum(
                    1
                    for i, question in enumerate(
                        st.session_state.questions
                    )
                    if st.session_state.answers[i] == question["answer"]
                )

                total = len(st.session_state.questions)

                percentage = score / total * 100

                st.divider()

                st.subheader("📊 Your Results")

                col1, col2 = st.columns(2)

                col1.metric(
                    "Score",
                    f"{score}/{total}"
                )

                col2.metric(
                    "Percentage",
                    f"{percentage:.1f}%"
                )

                st.progress(percentage / 100)

                if percentage >= 80:
                    st.success("Excellent performance!")

                elif percentage >= 50:
                    st.info("Good work! Keep practising.")

                else:
                    st.warning("Revise your material and try again.")

                st.subheader("Answer Explanations")

                for i, question in enumerate(
                    st.session_state.questions
                ):

                    correct = question["answer"]
                    selected = st.session_state.answers[i]

                    if selected == correct:
                        st.success(f"Question {i+1}: Correct")

                    else:
                        st.error(
                            f"Question {i+1}: Incorrect. "
                            f"Correct answer: {correct}"
                        )

                    st.write(question["explanation"])

                if st.button("🔄 Start New Quiz"):

                    st.session_state.questions = []
                    st.session_state.answers = {}
                    st.session_state.submitted = False

                    st.rerun()


# ==============================================
# 10. FLASHCARDS
# ==============================================

elif page == "🗂️ Flashcards":

    st.title("🗂️ AI Flashcards")

    if not st.session_state.full_text:

        st.warning("Upload a PDF first.")

    else:

        if st.button("Generate Flashcards"):

            try:

                with st.spinner("Creating flashcards..."):

                    st.session_state.flashcards = generate_flashcards(
                        st.session_state.full_text
                    )

            except Exception as e:

                st.error(f"Flashcard error: {e}")

        if st.session_state.flashcards:

            st.write("Select a card to reveal its answer.")

            for i, card in enumerate(
                st.session_state.flashcards
            ):

                with st.expander(
                    f"📌 Card {i+1}: {card['front']}"
                ):

                    st.markdown("**Answer:**")

                    st.write(card["back"])


# ==============================================
# 11. EXAM QUESTIONS
# ==============================================

elif page == "✍️ Exam Questions":

    st.title("✍️ Exam Preparation")

    if not st.session_state.full_text:

        st.warning("Upload a PDF first.")

    else:

        st.write(
            "Generate university examination questions "
            "from your study material."
        )

        if st.button("Generate Exam Questions"):

            try:

                with st.spinner("Preparing questions..."):

                    st.session_state.exam_questions = (
                        generate_exam_questions(
                            st.session_state.full_text
                        )
                    )

            except Exception as e:

                st.error(f"Question generation error: {e}")

        if st.session_state.exam_questions:

            st.markdown(
                st.session_state.exam_questions
            )

            st.download_button(
                "⬇️ Download Exam Questions",
                st.session_state.exam_questions,
                file_name="StudyMate_Exam_Questions.md",
                mime="text/markdown"
            )


# ==============================================
# 12. FOOTER
# ==============================================

st.divider()

st.markdown(
    """
    <div style="text-align:center;color:#8992A6;">
        StudyMate AI | Learn Smarter, Not Harder 📚
    </div>
    """,
    unsafe_allow_html=True
)
