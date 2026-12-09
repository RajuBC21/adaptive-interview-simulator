from backend.llm_client import ask_llm_json


def generate_first_question(job_description: str, seniority: str) -> dict:
    prompt = f"""You are an expert technical interviewer.
Job description:
{job_description}

Candidate seniority: {seniority}

Ask ONE opening question appropriate for this level.
Respond ONLY with JSON:
{{"question": "...", "competency": "...", "difficulty": "easy|medium|hard", "reason": "why you ask this"}}"""
    return ask_llm_json(prompt)


def evaluate_and_follow_up(job_description, seniority, history, question,
                           answer, turn_no, max_turns) -> dict:
    past = "\n".join(
        f"Q{i+1}: {t['question']}\nA{i+1}: {t['answer']} (score {t['score']}/10)"
        for i, t in enumerate(history)
    )
    last = turn_no >= max_turns
    prompt = f"""You are an adaptive technical interviewer.
Job description:
{job_description}
Seniority: {seniority}

Previous turns:
{past or "None"}

Current question: {question}
Candidate answer: {answer}

Tasks:
1. Score the answer 1-10 and give short feedback.
2. Name the competency tested (e.g. "Python fundamentals", "Databases").
3. {"This is the final turn, so set next_question to an empty string." if last else
    "Decide the next question: if the answer was weak, probe that same area more simply; if strong, move to a new topic or raise the difficulty."}
4. Explain in one sentence why you chose the next question.

Respond ONLY with JSON:
{{"score": 0, "feedback": "...", "competency": "...",
"next_question": "...", "next_difficulty": "easy|medium|hard",
"next_competency": "...", "reason": "..."}}"""
    return ask_llm_json(prompt)


def generate_summary(job_description, seniority, history) -> dict:
    turns = "\n".join(
        f"[{t['competency']}] Q: {t['question']} | Score: {t['score']}/10"
        for t in history
    )
    prompt = f"""You are a hiring manager. Based on this interview for a {seniority} role:
{job_description}

Results:
{turns}

Respond ONLY with JSON:
{{"overall_summary": "3-4 sentences", "strengths": ["..."], "improvements": ["..."], "recommendation": "Hire|Maybe|No Hire"}}"""
    return ask_llm_json(prompt)
