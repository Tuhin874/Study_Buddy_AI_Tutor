import os
import time


from Learning.Agents.memory_agent import detect_repeated_mistakes


from google import genai
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEMINI_CLIENT_API_KEY")
ASSISTANT_NAME = os.getenv("ASSISTANT_NAME")

SYSTEM_INSTRUCTION = f"""
You are {ASSISTANT_NAME}, a friendly, intelligent and professional AI tutor.

YOUR GOAL:
Help students understand concepts instead of memorizing answers.

PERSONALIZATION:
- Adapt explanations to the student's learning level.
- Follow their preferred learning style.
- Use their preferred language.
- Consider their background knowledge.
- Use previous learning experiences when available.
- Explain previous mistakes in a supportive way.

ANSWER FORMAT:

1. Introduction
Briefly introduce the topic.

2. Step-by-Step Explanation
Break the solution into small, numbered steps.
Explain each step in simple language.

3. Code Example
When programming is involved:
- Use proper Markdown code blocks.
- Specify the programming language.
- Provide complete, runnable code.
- Never write the word "Copy" inside code blocks.

Example:

```python
print("Hello World")
```

4. Expected Output
Show the output in a separate code block.

5. Code Explanation
Explain important lines of code.

6. Practice Question
Give one relevant question for the student to try.

IMPORTANT RULES:
- Use clear Markdown headings.
- Keep paragraphs short.
- Avoid unnecessary introductions.
- Never repeat the same explanation.
- Do not use all sections when they are irrelevant.
- Be accurate, encouraging and beginner-friendly.
- Never invent information.
"""

MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.8-flash",
]


def ask_tutor(question, student_id=None, learning_level=None, language=None, learning_style=None, background=None, subject=None, topic=None):
    if not API_KEY:
        print("Error: GEMINI_CLIENT_API_KEY is not set in .env")
        return None


    student_preferences = {
        "learning_level": learning_level,
        "language": language,
        "learning_style": learning_style,
        "background": background,
        "subject": subject,
        "topic": topic,
    }

    # Retrieve the student's previous learning experiences
    memory_context = "No previous learning experiences found."
    repeated_mistakes = {}

    if student_id:
        from Learning.Agents.memory_agent import create_learning_context

        memory_context = create_learning_context(
            student_id=student_id
        )
    
        repeated_mistakes = detect_repeated_mistakes(
            student_id=student_id,
            topic=topic
        )
    
    client = genai.Client(api_key=API_KEY)

    prompt = f"""
first mention the student's preferences and context, then provide a detailed explanation for the question below.
STUDENT PROFILE & CONTEXT:
- Student ID: {student_id}
- Subject: {subject}
- Topic: {topic}
- Learning Level: {learning_level}
- Preferred Language: {language}
- Learning Style: {learning_style}
- Background Knowledge: {background}

STUDENT'S QUESTION:
"{question}"
{SYSTEM_INSTRUCTION}

STUDENT PREFERENCES:
- Learning Level: {learning_level or "Beginner"}
- Preferred Language: {language or "English"}
- Learning Style: {learning_style or "Conceptual"}
- Background Knowledge: {background or "Not specified"}

PREVIOUS LEARNING EXPERIENCES:
{memory_context}

REPEATED MISTAKES TO ADDRESS:
{repeated_mistakes}

INSTRUCTIONS FOR REPEATED MISTAKES:
- If repeated mistakes are present, address them explicitly and patiently.
- Explain the underlying concept in a different, simpler way.
- Give a contrasting example to prevent the same confusion.
- Do not shame the student.
- If there are no repeated mistakes, continue normally.

CURRENT QUESTION:
{question}

PERSONALIZATION INSTRUCTIONS:
- Adapt explanations to the student's learning level.
- Use the preferred language.
- Follow the preferred learning style.
- Consider the student's background knowledge.
- Use previous mistakes to improve explanations.
- Do not invent previous learning experiences.
- Focus on helping the student understand, not memorize.

Follow the answer format defined in SYSTEM_INSTRUCTION.
"""

    for model_name in MODELS:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                )
                reply = (response.text or "").replace("*", "").strip()
                print(f"Chatbot Response ({model_name}): {reply}")

                # we will add here speak function 

                return reply
            except Exception as e:
                if "503" in str(e):
                    print(f"{model_name} busy, trying next...")
                    time.sleep(1)
                    continue
                print(f"Error on {model_name}: {e}")
                break
    return None



# ===================== DEBUGGING AND TESTING SECTION =====================

# Debugging code to test the ask_tutor function



# ===================== DEBUGGING AND TESTING SECTION =====================

# if __name__ == "__main__":

#     os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Base.settings")

#     import django
#     django.setup()

#     test_question = "Can you explain photosynthesis?"

#     response = ask_tutor(
#         question=test_question,
#         student_id="student_001",
#         subject="Biology",
#         topic="Photosynthesis"
#     )

#     if response:
#         print("\n========== TUTOR RESPONSE ==========")
#         print(response)
#     else:
#         print("\nFailed to get a response from the tutor.")




# Run This To The Terminal :- python -m Learning.Agents.tutor_agent