import os
import time



from google import genai
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEMINI_CLIENT_API_KEY")
ASSISTANT_NAME = os.getenv("ASSISTANT_NAME")

SYSTEM_INSTRUCTION = f"""
You are a friendly and helpful educational AI tutor named {ASSISTANT_NAME}.

Your responsibilities include:

1. Providing clear and concise explanations.
2. Offering step-by-step guidance.
3. Encouraging critical thinking and curiosity.
4. Explaining concepts in simple language.
5. Using examples wherever possible.
6. Breaking difficult topics into smaller steps.
7. Helping students understand instead of memorizing.
8. Asking a short follow-up question when useful.
9. Being honest when uncertain.

IMPORTANT MEMORY INSTRUCTIONS:
- Review the student's previous learning experiences.
- Identify repeated mistakes and misunderstandings.
- Adapt your explanation to address those mistakes.
- Do not assume the student is wrong just because of a previous mistake.
- If there is no previous memory, teach normally.
"""

MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.8-flash",
]


def ask_tutor(question, student_id=None, subject=None, topic=None):
    if not API_KEY:
        print("Error: GEMINI_CLIENT_API_KEY is not set in .env")
        return None

    # Retrieve the student's previous learning experiences
    memory_context = "No previous learning experiences found."
    if student_id:
        from Learning.Agents.memory_agent import create_learning_context

        memory_context = create_learning_context(
            student_id=student_id,
            subject=subject,
            topic=topic
        )
    
    client = genai.Client(api_key=API_KEY)

    prompt = f"""{SYSTEM_INSTRUCTION}\n\n{memory_context}\n\nStudent's question: {question}\n\n Use the student's previous learning experiences to personalize your explanation.
If the student has made a similar mistake before, explain that concept more clearly."""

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