import sys
from pathlib import Path

# Lets the frontend import from the backend folder
sys.path.append(str(Path(__file__).resolve().parent.parent))

import streamlit as st
from backend.config import MAX_TURNS
from backend.database import init_db, create_session, save_turn
from backend.interviewer import (generate_first_question,
                                 evaluate_and_follow_up, generate_summary)
from backend.report_generator import build_report

st.set_page_config(page_title="Adaptive Interview Simulator")
init_db()

# ---------- session state ----------
defaults = {"stage": "setup", "history": [], "turn": 1, "session_id": None,
            "question": "", "difficulty": "easy", "competency": "",
            "reason": "", "jd": "", "seniority": "", "pdf": None}
for k, v in defaults.items():
    st.session_state.setdefault(k, v)

st.title(" Adaptive Interview Simulator")

# ---------- SETUP ----------
if st.session_state.stage == "setup":
    jd = st.text_area("Paste the job description", height=200)
    seniority = st.selectbox("Seniority level", ["Junior", "Mid-level", "Senior"])
    if st.button("Start Interview", disabled=not jd.strip()):
        with st.spinner("Preparing your first question..."):
            first = generate_first_question(jd, seniority)
        st.session_state.update(
            jd=jd, seniority=seniority, stage="interview",
            session_id=create_session(jd, seniority),
            question=first["question"], difficulty=first["difficulty"],
            competency=first["competency"], reason=first["reason"])
        st.rerun()

# ---------- INTERVIEW ----------
elif st.session_state.stage == "interview":
    s = st.session_state
    st.progress((s.turn - 1) / MAX_TURNS, text=f"Question {s.turn} of {MAX_TURNS}")

    for t in s.history:
        with st.chat_message("assistant"):
            st.write(t["question"])
        with st.chat_message("user"):
            st.write(t["answer"])
        st.caption(f"Score: {t['score']}/10 — {t['feedback']}")

    with st.chat_message("assistant"):
        st.write(s.question)
        st.caption(f"💡 Why I'm asking: {s.reason}  |  Difficulty: {s.difficulty}")

    answer = st.chat_input("Type your answer...")
    if answer:
        with st.spinner("Evaluating..."):
            result = evaluate_and_follow_up(
                s.jd, s.seniority, s.history, s.question,
                answer, s.turn, MAX_TURNS)

        turn_data = {"question": s.question, "answer": answer,
                     "score": result["score"], "feedback": result["feedback"],
                     "competency": s.competency, "difficulty": s.difficulty}
        s.history.append(turn_data)
        save_turn(s.session_id, s.turn, s.question, answer, result["score"],
                  s.competency, result["feedback"], s.difficulty)

        if s.turn >= MAX_TURNS:
            with st.spinner("Generating your report..."):
                summary = generate_summary(s.jd, s.seniority, s.history)
                s.pdf = build_report(s.seniority, s.history, summary)
                s.summary = summary
            s.stage = "done"
        else:
            s.turn += 1
            s.question = result["next_question"]
            s.difficulty = result["next_difficulty"]
            s.competency = result["next_competency"]
            s.reason = result["reason"]
        st.rerun()

# ---------- DONE ----------
else:
    s = st.session_state
    st.success("Interview complete!")
    avg = sum(t["score"] for t in s.history) / len(s.history)
    st.metric("Overall score", f"{avg:.1f} / 10")
    st.write(s.summary["overall_summary"])
    st.write(f"**Recommendation:** {s.summary['recommendation']}")
    st.download_button("📄 Download PDF Report", s.pdf,
                       file_name="interview_report.pdf", mime="application/pdf")
    if st.button("Start a new interview"):
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        st.rerun()
