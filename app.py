import json

import streamlit as st
from google import genai

# If this model stops working, change the name here (see Google AI Studio).
MODEL = "gemini-3.5-flash-lite"

st.title("Study Helper")
st.write("Paste your notes to get a summary and a 5-question quiz.")

api_key = st.sidebar.text_input("Gemini API key", type="password")
notes = st.text_area("Your notes", height=250)

PROMPT = """Use only the notes below. Reply with JSON only, in this shape:
{"summary": "short summary",
 "quiz": [{"question": "...", "options": ["a", "b", "c", "d"], "answer": 0}]}
Write 5 questions. "answer" is the position (0-3) of the correct option.

NOTES:
"""

if st.button("Make summary and quiz"):
    if not api_key:
        st.warning("Paste your API key in the sidebar first.")
    elif not notes.strip():
        st.warning("Paste some notes first.")
    else:
        try:
            with st.spinner("Reading your notes..."):
                client = genai.Client(api_key=api_key)
                reply = client.interactions.create(model=MODEL, input=PROMPT + notes)
                text = reply.output_text
                # Keep only the JSON part, in case the model adds extra text
                data = json.loads(text[text.find("{"): text.rfind("}") + 1])
                st.session_state.data = data
                # A new round number resets old quiz choices
                st.session_state.round = st.session_state.get("round", 0) + 1
        except Exception as error:
            st.error(f"Something went wrong: {error}")

if "data" in st.session_state:
    data = st.session_state.data
    st.subheader("Summary")
    st.write(data["summary"])

    st.subheader("Quiz")
    choices = []
    for i, q in enumerate(data["quiz"]):
        choice = st.radio(
            f"{i + 1}. {q['question']}",
            q["options"],
            index=None,
            key=f"q{st.session_state.round}_{i}",
        )
        choices.append(choice)

    if st.button("Check my answers"):
        score = 0
        for i, (q, choice) in enumerate(zip(data["quiz"], choices)):
            correct = q["options"][q["answer"]]
            if choice == correct:
                score += 1
            else:
                st.write(f"Question {i + 1}: the correct answer is **{correct}**")
        st.success(f"You scored {score} out of {len(choices)}")
