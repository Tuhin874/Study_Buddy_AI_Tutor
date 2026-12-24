
import os
import json

from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_CLIENT_API_KEY")

MODEL_NAME = "gemini-3.5-flash-lite"


def evaluate_student_answer(
    student_id,
    subject,
    topic,
    question,
    student_answer
):
    if not API_KEY:
        raise ValueError("GEMINI_CLIENT_API_KEY is missing from .env")

    client = genai.Client(api_key=API_KEY)

    prompt = f"""
You are an expert educational answer evaluator.

Evaluate the student's answer carefully.

Question: {question}
Student's Answer: {student_answer}
Subject: {subject}
Topic: {topic}

Return ONLY valid JSON in this exact format:

{{
    "is_correct": true,
    "correct_answer": "The correct answer",
    "mistake_type": "",
    "learning_lesson": "A simple lesson to help the student learn",
    "feedback": "Friendly feedback for the student"
}}

Rules:
1. is_correct must be true or false.
2. If the answer is correct, mistake_type must be an empty string.
3. If incorrect, identify the type of mistake.
4. Explain the correct concept simply.
5. Do not mark a partially correct answer as completely wrong.
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    result = json.loads(response.text)

    required_fields = [
        "is_correct",
        "correct_answer",
        "mistake_type",
        "learning_lesson",
        "feedback"
    ]

    for field in required_fields:
        if field not in result:
            raise ValueError(f"Missing evaluation field: {field}")

    if not isinstance(result["is_correct"], bool):
        raise ValueError("is_correct must be a boolean")

    # Save the student's learning experience
    from Learning.Agents.experience_agent import save_student_experience

    save_student_experience(
        student_id=student_id,
        subject=subject,
        topic=topic,
        question=question,
        student_answer=student_answer,
        correct_answer=result["correct_answer"],
        is_correct=result["is_correct"],
        mistake_type=result["mistake_type"],
        learning_lesson=result["learning_lesson"]
    )

    return result
