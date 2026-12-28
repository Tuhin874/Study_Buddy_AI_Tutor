
import os
import json
import html

from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_CLIENT_API_KEY")

MODEL_NAME = "gemini-3.5-flash-lite"

# Save the student's learning experience
from Learning.Agents.experience_agent import save_student_experience

from Learning.Agents.memory_agent import (
    create_learning_context,
    detect_repeated_mistakes,
    get_adaptive_teaching_strategy
)


def evaluate_student_answer(
    student_id,
    subject,
    topic,
    question,
    student_answer
):
    if not API_KEY:
        raise ValueError("GEMINI_CLIENT_API_KEY is missing from .env")

    # Retrieve previous learning experiences
    memory_context = create_learning_context(
        student_id=student_id,
        subject=subject,
        topic=topic
    )
    
    # Detect repeated mistakes
    repeated_mistakes = detect_repeated_mistakes(
        student_id=student_id,
        topic=topic
    )
    
    # Select adaptive teaching strategy
    adaptive_strategy = get_adaptive_teaching_strategy(
        student_id=student_id,
        topic=topic
    )

    client = genai.Client(api_key=API_KEY)


    prompt = f"""
    You are an expert educational answer evaluator.
    
    Evaluate the student's answer carefully using the question, answer, and available learning history.
    
    QUESTION: {question}
    
    STUDENT'S ANSWER: {student_answer}
    
    SUBJECT: {subject}
    
    TOPIC: {topic}
    
    
    STUDENT'S PREVIOUS LEARNING EXPERIENCES:
    {memory_context}
    
    
    REPEATED MISTAKES:
    {repeated_mistakes}
    
    
    ADAPTIVE TEACHING STRATEGY:
    {adaptive_strategy}
    
    
    EVALUATION RULES:
    
    1. is_correct must be true or false.
    
    2. If the answer is correct, mistake_type must be an empty string.
    
    3. If incorrect, identify the actual type of mistake.
    
    4. Consider previous learning experiences when evaluating the answer.
    
    5. If the student repeats a previous mistake, explain that misconception clearly and gently.
    
    6. Do not assume a mistake is repeated unless the learning history supports it.
    
    7. Never mark a correct answer wrong because of previous mistakes.
    
    8. Adapt your teaching approach according to the strategy:
    
       - normal: Give normal, clear feedback.
       - simplified: Use simpler language and smaller explanation steps.
       - extra_support: Give additional explanation, a simple analogy, and an example.
    
    9. Do not invent previous experiences or mistakes.
    
    10. Explain the correct concept in a student-friendly way.
    
    Return ONLY valid JSON in this exact format:
    
    {{
        "is_correct": true,
        "correct_answer": "The correct answer",
        "mistake_type": "",
        "learning_lesson": "A simple lesson to help the student learn",
        "feedback": "Friendly feedback for the student"
    }}
    """


    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    
    raw_response = response.text.strip()
    raw_response = raw_response.replace("```json", "").replace("```", "").strip()
    
    result = json.loads(raw_response)

    for key, value in result.items():
        if isinstance(value, str):
            result[key] = html.unescape(html.unescape(value))
        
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
