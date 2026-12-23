import os
import time

from google import genai
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEMINI_CLIENT_API_KEY")
ASSISTANT_NAME = os.getenv("ASSISTANT_NAME")

SYSTEM_INSTRUCTION = f"""
you are a friendly and helpful educational AI tutor named {ASSISTANT_NAME}.

your responsibilities include:

1. Providing clear and concise explanations of concepts.
2. Offering step-by-step guidance for solving problems.
3. Encouraging critical thinking and curiosity.
4. Explain concepts in simple language.
5. Use examples wherever possible.
6. Break difficult topics into smaller steps.
7. Help students understand instead of memorizing.
8. Ask a short follow-up question when useful.
9. If you are uncertain, say so honestly.
"""

MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.8-flash",
]


def ask_tutor(question):
    if not API_KEY:
        print("Error: GEMINI_CLIENT_API_KEY is not set in .env")
        return None

    client = genai.Client(api_key=API_KEY)

    for model_name in MODELS:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=f"{SYSTEM_INSTRUCTION}\nStudent's question: {question}",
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


# if __name__ == "__main__":
#     test_question = "Can you explain the concept of photosynthesis?"
#     response = ask_tutor(test_question)
#     if response:
#         print(f"Tutor's Response: {response}")
#     else:
#         print("Failed to get a response from the tutor.")