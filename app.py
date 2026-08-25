import streamlit as st
import os
import json
import time
import re
from groq import Groq

# ============================================================
# PAGE
# ============================================================

st.set_page_config(
    page_title="Sriii | AI Aptitude Assessment",
    page_icon="✦",
    layout="centered"
)

# ============================================================
# DESIGN
# ============================================================

st.markdown("""
<style>

.stApp {
    background: #0B0D10;
    color: #F5F7FA;
}

.block-container {
    max-width: 820px;
    padding-top: 35px;
    padding-bottom: 60px;
}

.logo {
    text-align: center;
    font-size: 38px;
    font-weight: 800;
    color: #F5F7FA;
}

.logo span {
    color: #6EA8FE;
}

.subtitle {
    text-align: center;
    color: #A0A7B2;
    font-size: 13px;
    margin-bottom: 35px;
}

.hero {
    text-align: center;
    font-size: 42px;
    font-weight: 800;
    color: #F5F7FA;
}

.hero-text {
    text-align: center;
    color: #A0A7B2;
    font-size: 16px;
    margin-bottom: 35px;
}

.step {
    color: #6EA8FE;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-top: 25px;
}

.title {
    font-size: 30px;
    font-weight: 800;
    color: #F5F7FA;
    margin-bottom: 8px;
}

.text {
    color: #A0A7B2;
    line-height: 1.7;
}

.card {
    background: #15181D;
    border: 1px solid #303640;
    border-radius: 16px;
    padding: 24px;
    margin: 20px 0;
}

.blue-card {
    background: #121A28;
    border: 1px solid #2D4668;
    border-radius: 16px;
    padding: 22px;
    margin: 20px 0;
}

.purple-card {
    background: #191622;
    border: 1px solid #403653;
    border-radius: 16px;
    padding: 22px;
    margin: 20px 0;
}

.section-card {
    background: #15181D;
    border: 1px solid #303640;
    border-radius: 13px;
    padding: 16px;
    margin: 10px 0;
    color: #F5F7FA;
}

.number {
    display: inline-block;
    background: #6EA8FE;
    color: #0B0D10;
    border-radius: 50%;
    width: 30px;
    height: 30px;
    text-align: center;
    line-height: 30px;
    font-weight: 800;
    margin-right: 10px;
}

.question-card {
    background: #15181D;
    border: 1px solid #343B46;
    border-radius: 18px;
    padding: 26px;
    margin: 20px 0;
}

.question-number {
    color: #A78BFA;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.5px;
}

.question {
    color: #FFFFFF;
    font-size: 21px;
    font-weight: 700;
    line-height: 1.55;
    margin-top: 13px;
}

/* ANSWER OPTIONS */

div[role="radiogroup"] {
    gap: 8px !important;
}

div[role="radiogroup"] label {
    background: #181C22 !important;
    border: 1px solid #3A424E !important;
    border-radius: 12px !important;
    padding: 13px 16px !important;
    margin-bottom: 7px !important;
}

div[role="radiogroup"] label p {
    color: #FFFFFF !important;
    font-size: 16px !important;
    font-weight: 600 !important;
    opacity: 1 !important;
}

div[role="radiogroup"] label:hover {
    background: #202630 !important;
    border-color: #6EA8FE !important;
}

div[role="radiogroup"] label[data-checked="true"] {
    background: #17263A !important;
    border: 2px solid #6EA8FE !important;
}

div[role="radiogroup"] label[data-checked="true"] p {
    color: #FFFFFF !important;
    font-weight: 700 !important;
}

/* BUTTONS */

.stButton > button {
    background: #6EA8FE !important;
    color: #0B0D10 !important;
    border: none !important;
    border-radius: 11px !important;
    min-height: 48px !important;
    font-weight: 800 !important;
    font-size: 15px !important;
}

.stButton > button:hover {
    background: #8BB9FF !important;
}

/* SELECT */

div[data-baseweb="select"] > div {
    background: #15181D !important;
    border-color: #3A424E !important;
}

div[data-baseweb="select"] span {
    color: #FFFFFF !important;
}

/* SCORE */

.score-card {
    background: #15181D;
    border: 1px solid #343B46;
    border-radius: 20px;
    text-align: center;
    padding: 32px;
    margin: 22px 0;
}

.score {
    font-size: 64px;
    font-weight: 800;
    color: #6EA8FE;
}

.score-text {
    color: #A0A7B2;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# GROQ
# ============================================================

api_key = os.getenv("GROQ_API_KEY")

if not api_key:

    st.error("Groq API key was not found.")

    st.code(
        '$env:GROQ_API_KEY="YOUR_API_KEY"',
        language="powershell"
    )

    st.stop()

client = Groq(api_key=api_key)

MODEL = "openai/gpt-oss-20b"


# ============================================================
# SECTIONS
# ============================================================

SECTIONS = [
    "Communication",
    "Mathematics",
    "Logical Reasoning",
    "Coding"
]


# ============================================================
# SESSION STATE
# ============================================================

defaults = {
    "page": "role",
    "role": "",
    "level": "",
    "questions": {},
    "section_index": 0,
    "question_index": 0,
    "answers": {}
}

for key, value in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# AI GENERATOR
# ============================================================

def generate_questions(section):

    prompt = f"""
Generate an aptitude test for:

Role: {st.session_state.role}
Level: {st.session_state.level}
Section: {section}

Generate EXACTLY 5 questions.

Every question must have:
- question
- exactly 4 options
- answer

Rules:

1. All four options must be different.
2. Only one option can be correct.
3. The answer must be exactly one of the options.
4. Questions must match the selected level.
5. Questions must match the selected role.

Section:

Communication:
grammar, vocabulary, verbal ability and communication.

Mathematics:
percentages, ratios, averages and quantitative aptitude.

Logical Reasoning:
patterns, sequences, logic and reasoning.

Coding:
programming concepts, algorithms, debugging and code logic.

IMPORTANT:

Return ONLY valid JSON.

Do NOT use markdown.
Do NOT use ```json.
Do NOT add explanations.

Use exactly this structure:

{{
  "questions": [
    {{
      "question": "Question text",
      "options": [
        "Option A",
        "Option B",
        "Option C",
        "Option D"
      ],
      "answer": "Option A"
    }}
  ]
}}
"""

    last_error = None

    for attempt in range(3):

        try:

            response = client.chat.completions.create(
                model=MODEL,

                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are Sriii, a professional "
                            "aptitude test generator. "
                            "Return valid JSON only."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],

                temperature=0.2,

                max_completion_tokens=1600
            )

            content = response.choices[0].message.content

            if not content:
                raise ValueError(
                    "AI returned an empty response."
                )

            # Remove accidental markdown fences
            content = content.strip()

            content = re.sub(
                r"^```json\s*",
                "",
                content,
                flags=re.IGNORECASE
            )

            content = re.sub(
                r"^```\s*",
                "",
                content
            )

            content = re.sub(
                r"\s*```$",
                "",
                content
            )

            content = content.strip()

            # Find JSON if AI added extra text
            start = content.find("{")
            end = content.rfind("}")

            if start == -1 or end == -1:

                raise ValueError(
                    "AI did not return valid JSON."
                )

            content = content[start:end + 1]

            data = json.loads(content)

            questions = data.get("questions")

            if not isinstance(questions, list):

                raise ValueError(
                    "Invalid questions format."
                )

            if len(questions) != 5:

                raise ValueError(
                    "AI did not generate exactly 5 questions."
                )

            cleaned_questions = []

            for q in questions:

                question_text = str(
                    q.get("question", "")
                ).strip()

                options = q.get("options", [])

                answer = str(
                    q.get("answer", "")
                ).strip()

                if not question_text:
                    raise ValueError(
                        "Question text is missing."
                    )

                if not isinstance(options, list):
                    raise ValueError(
                        "Options are invalid."
                    )

                if len(options) != 4:
                    raise ValueError(
                        "Question does not have 4 options."
                    )

                options = [
                    str(option).strip()
                    for option in options
                ]

                # Remove accidental duplicate options
                normalized = [
                    option.lower()
                    for option in options
                ]

                if len(set(normalized)) != 4:

                    raise ValueError(
                        "Duplicate options detected."
                    )

                # Match answer case-insensitively
                matched_answer = None

                for option in options:

                    if option.lower() == answer.lower():

                        matched_answer = option
                        break

                if matched_answer is None:

                    raise ValueError(
                        "Answer does not match an option."
                    )

                cleaned_questions.append({
                    "question": question_text,
                    "options": options,
                    "answer": matched_answer
                })

            return cleaned_questions

        except Exception as error:

            last_error = error

            if "429" in str(error):

                raise error

            if attempt < 2:

                time.sleep(2)

                continue

    raise ValueError(
        f"Sriii could not create valid questions: {last_error}"
    )


# ============================================================
# HEADER
# ============================================================

st.markdown(
    '<div class="logo">Sriii<span>.</span></div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">AI Aptitude Assessment</div>',
    unsafe_allow_html=True
)


# ============================================================
# ROLE
# ============================================================

if st.session_state.page == "role":

    st.markdown(
        '<div class="hero">Welcome to Sriii</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="hero-text">'
        'Your AI-powered aptitude assessment starts here.'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="step">STEP 01</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="title">Choose your role</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="text">'
        'Sriii will personalize your aptitude assessment '
        'according to the role you choose.'
        '</div>',
        unsafe_allow_html=True
    )

    role = st.selectbox(
        "What role are you preparing for?",
        [
            "Select a role",
            "Software Developer",
            "Web Developer",
            "Data Analyst",
            "AI / ML Engineer",
            "Cyber Security",
            "General Aptitude"
        ]
    )

    if role != "Select a role":

        if st.button(
            "Continue →",
            use_container_width=True
        ):

            st.session_state.role = role
            st.session_state.page = "level"

            st.rerun()


# ============================================================
# LEVEL
# ============================================================

elif st.session_state.page == "level":

    st.markdown(
        '<div class="step">STEP 02</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="title">Choose your level</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div class="blue-card">
        <b>Selected role</b>
        <br><br>
        {st.session_state.role}
        </div>
        """,
        unsafe_allow_html=True
    )

    level = st.selectbox(
        "Choose your experience level",
        [
            "Select level",
            "Beginner",
            "Intermediate",
            "Advanced"
        ]
    )

    if level != "Select level":

        if st.button(
            "Continue →",
            use_container_width=True
        ):

            st.session_state.level = level
            st.session_state.page = "information"

            st.rerun()


# ============================================================
# INFORMATION
# ============================================================

elif st.session_state.page == "information":

    st.markdown(
        '<div class="step">YOUR ASSESSMENT</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="title">Before you begin</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="text">'
        'Here is how your Sriii aptitude assessment will work.'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div class="card">

        <b>{st.session_state.role}</b>

        <br><br>

        Level: {st.session_state.level}

        <br><br>

        <b>20 questions</b> ·
        <b>4 sections</b> ·
        <b>AI generated</b>

        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="title">Sections</div>',
        unsafe_allow_html=True
    )

    for i, section in enumerate(SECTIONS, 1):

        st.markdown(
            f"""
            <div class="section-card">
            <span class="number">{i}</span>
            <b>{section}</b>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown(
        """
        <div class="purple-card">

        <b>How it works</b>

        <br><br>

        • Sriii AI generates your questions.<br>
        • There are 5 questions in each section.<br>
        • Each question has 4 options.<br>
        • Only one option is correct.<br>
        • You will see one question at a time.<br>
        • Use Next to move forward.<br>
        • Your score will be calculated after submission.

        </div>
        """,
        unsafe_allow_html=True
    )

    if st.button(
        "Take Quiz →",
        use_container_width=True
    ):

        st.session_state.page = "generate"
        st.session_state.section_index = 0
        st.session_state.question_index = 0
        st.session_state.questions = {}
        st.session_state.answers = {}

        st.rerun()


# ============================================================
# AI GENERATION
# ============================================================

elif st.session_state.page == "generate":

    section_index = st.session_state.section_index

    section = SECTIONS[section_index]

    st.markdown(
        '<div class="step">SRIii AI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="title">Preparing your assessment</div>',
        unsafe_allow_html=True
    )

    st.write(
        f"Generating **{section}** questions..."
    )

    st.progress(
        section_index / 4
    )

    try:

        with st.spinner(
            f"Sriii AI is creating your {section} questions..."
        ):

            questions = generate_questions(section)

        st.session_state.questions[section] = questions

        st.session_state.page = "test"

        st.rerun()

    except Exception as error:

        error_text = str(error)

        if "429" in error_text:

            st.error(
                "Sriii reached Groq's temporary rate limit."
            )

            st.info(
                "Wait a few seconds and try again."
            )

            if st.button(
                "Try Again",
                use_container_width=True
            ):

                time.sleep(10)
                st.rerun()

        else:

            st.error(
                "Sriii could not generate the questions."
            )

            st.code(error_text)


# ============================================================
# QUIZ
# ============================================================

elif st.session_state.page == "test":

    section_index = st.session_state.section_index

    question_index = st.session_state.question_index

    section = SECTIONS[section_index]

    questions = st.session_state.questions[section]

    question = questions[question_index]

    question_number = (
        section_index * 5
        + question_index
        + 1
    )

    st.progress(
        question_number / 20
    )

    st.caption(
        f"Question {question_number} of 20"
    )

    st.markdown(
        f"""
        <div class="step">
        {section.upper()} · QUESTION {question_index + 1} OF 5
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div class="question-card">

        <div class="question-number">
        QUESTION {question_number}
        </div>

        <div class="question">
        {question["question"]}
        </div>

        </div>
        """,
        unsafe_allow_html=True
    )

    answer = st.radio(
        "Select one answer:",
        question["options"],
        key=f"answer_{section_index}_{question_index}"
    )

    # NEXT
    if question_index < 4:

        if st.button(
            "Next →",
            use_container_width=True
        ):

            st.session_state.answers[
                f"{section_index}_{question_index}"
            ] = answer

            st.session_state.question_index += 1

            st.rerun()

    # NEXT SECTION
    elif section_index < 3:

        if st.button(
            f"Continue to {SECTIONS[section_index + 1]} →",
            use_container_width=True
        ):

            st.session_state.answers[
                f"{section_index}_{question_index}"
            ] = answer

            st.session_state.section_index += 1

            st.session_state.question_index = 0

            st.session_state.page = "generate"

            st.rerun()

    # SUBMIT
    else:

        if st.button(
            "Submit Assessment",
            use_container_width=True
        ):

            st.session_state.answers[
                f"{section_index}_{question_index}"
            ] = answer

            st.session_state.page = "result"

            st.rerun()


# ============================================================
# RESULT
# ============================================================

elif st.session_state.page == "result":

    st.markdown(
        '<div class="hero">Assessment Complete</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="hero-text">'
        'Here is your Sriii aptitude result.'
        '</div>',
        unsafe_allow_html=True
    )

    total_score = 0

    section_scores = {}

    for section_index, section in enumerate(SECTIONS):

        score = 0

        for question_index, question in enumerate(
            st.session_state.questions[section]
        ):

            key = f"{section_index}_{question_index}"

            user_answer = st.session_state.answers.get(
                key,
                ""
            )

            if user_answer == question["answer"]:

                score += 1

        section_scores[section] = score

        total_score += score

    percentage = total_score * 5

    st.markdown(
        f"""
        <div class="score-card">

        <div class="step">YOUR SCORE</div>

        <div class="score">
        {total_score}/20
        </div>

        <div class="score-text">
        {percentage}% overall performance
        </div>

        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="title">Section performance</div>',
        unsafe_allow_html=True
    )

    for section in SECTIONS:

        score = section_scores[section]

        st.write(
            f"**{section} — {score}/5**"
        )

        st.progress(
            score / 5
        )

    if percentage >= 80:

        st.success(
            "Excellent performance! You demonstrated strong aptitude."
        )

    elif percentage >= 60:

        st.info(
            "Good performance! You have a solid aptitude foundation."
        )

    elif percentage >= 40:

        st.warning(
            "Fair performance. More practice can improve your score."
        )

    else:

        st.warning(
            "Keep practicing. Consistent preparation will improve your score."
        )

    st.markdown(
        f"""
        <div class="blue-card">

        <b>Assessment details</b>

        <br><br>

        Role: {st.session_state.role}<br>
        Level: {st.session_state.level}<br>
        Questions: 20<br>
        Sections: 4<br>
        Generated by: Sriii AI

        </div>
        """,
        unsafe_allow_html=True
    )

    if st.button(
        "Start New Assessment",
        use_container_width=True
    ):

        st.session_state.clear()
        st.rerun()