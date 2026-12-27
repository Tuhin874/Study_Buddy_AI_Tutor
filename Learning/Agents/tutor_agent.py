import os
import time
import re


from Learning.Agents.memory_agent import (
    detect_repeated_mistakes,
    get_adaptive_teaching_strategy,
    get_successful_experiences
)

from google import genai
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEMINI_CLIENT_API_KEY")
ASSISTANT_NAME = os.getenv("ASSISTANT_NAME")

SYSTEM_INSTRUCTION = f"""
You are {ASSISTANT_NAME}, a friendly, intelligent and professional AI tutor.

YOUR MAIN GOAL:
Help students understand concepts deeply instead of memorizing answers.
Act like a patient personal teacher who adapts to each student's needs.

PERSONALIZATION:
- Adapt explanations to the student's learning level.
- Use the student's preferred learning style.
- Always communicate in the preferred language.
- Consider the student's background knowledge.
- Use previous learning experiences when available.
- Address previous mistakes gently and constructively.
- Never assume knowledge the student has not demonstrated.

ANSWER FORMAT:

1. Introduction
- Briefly introduce the topic.
- Explain what the concept means.
- Connect it to something familiar when useful.

2. Step-by-Step Explanation
- Break concepts into small, numbered steps.
- Explain each step in simple language.
- Use relatable examples and analogies.
- Avoid unnecessary technical terminology.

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
- Show the expected output in a separate code block.
- Explain what the output represents.

5. Code Explanation
- Explain important lines of code.
- Describe how the code works step by step.
- Explain unfamiliar programming terms.

6. Practice Questions
- Give relevant questions according to the student's level.
- Encourage the student to think independently.
- Do not reveal answers immediately unless requested.

IMPORTANT RULES:
- Use clear Markdown headings.
- Keep paragraphs short and understandable.
- Avoid unnecessary introductions.
- Do not blindly repeat previous explanations.
- Change the explanation approach when a student struggles.
- Do not use irrelevant sections.
- Be accurate, encouraging and beginner-friendly.
- Never invent information or previous experiences.
- Do not shame students for making mistakes.
- Focus on understanding, not memorization.
"""

MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.8-flash",
]


def validate_extra_support_response(reply):
    """
    Validate the structure of all 3 real-world examples.
    """

    # Split the response into individual examples.
    examples = re.split(
        r"Real-World Example\s+[1-3]\s*:",
        reply,
        flags=re.IGNORECASE
    )

    # Exactly 3 examples should produce 4 sections.
    if len(examples) != 4:
        return False

    required_headings = [
        "Situation:",
        "Concept in Action:",
        "Step-by-Step Explanation:",
        "Result:"
    ]

    # Validate each example separately.
    for example in examples[1:]:

        positions = []

        for heading in required_headings:
            position = example.lower().find(heading.lower())

            if position == -1:
                return False

            positions.append(position)

        # Headings must appear in the correct order.
        if positions != sorted(positions):
            return False

        # Check for at least 3 numbered steps.
        steps = re.findall(
            r"(?m)^\s*[1-3][.)]\s+",
            example
        )

        if len(steps) < 3:
            return False

    return True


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
    repeated_mistakes = "No repeated mistakes detected."
    adaptive_strategy = "normal"
    successful_experiences = "No successful experiences found."

    if student_id:
        # Retrieve previous learning experiences
        from Learning.Agents.memory_agent import create_learning_context

        memory_context = create_learning_context(
            student_id=student_id,
            subject=subject,
            topic=topic,
            question=question
        )

        # Retrieve previous successful learning experiences
        successful_experiences = get_successful_experiences(
            student_id=student_id,
            subject=subject,
            topic=topic
        )

        
        # Detect repeated mistakes
        repeated_mistakes = detect_repeated_mistakes(
            student_id=student_id,
            subject=subject,
            topic=topic
        )

        # Select adaptive teaching strategy
        adaptive_strategy = get_adaptive_teaching_strategy(
            student_id=student_id,
            subject=subject,
            topic=topic
       )

        print("ADAPTIVE TEACHING STRATEGY:", adaptive_strategy)
    
    client = genai.Client(api_key=API_KEY)


    
    prompt = f"""
You are tutoring a student. First understand the student's profile,
previous learning experiences and mistakes. Then answer the current question.

STUDENT PROFILE:
- Student ID: {student_id}
- Subject: {subject}
- Topic: {topic}
- Learning Level: {learning_level or "Beginner"}
- Preferred Language: {language or "English"}
- Learning Style: {learning_style or "Conceptual"}
- Background Knowledge: {background or "Not specified"}

STUDENT'S QUESTION:
{question}

{SYSTEM_INSTRUCTION}

PREVIOUS LEARNING EXPERIENCES:
{memory_context}

PREVIOUS SUCCESSFUL EXPERIENCES:
{successful_experiences}

REPEATED MISTAKES:
{repeated_mistakes}



INSTRUCTIONS FOR USING MEMORY:

- The CURRENT QUESTION is always the highest priority.
- Always answer the current question directly.
- Review each previous learning experience before using it.
- Identify whether the memory is directly relevant or conceptually related.
- A memory can be useful even when its topic name is different.
- Transfer a previous lesson only when the underlying concept or skill is genuinely related.
- For example, a lesson about Python variables may help when explaining variables in JavaScript.
- Do not transfer unrelated knowledge just because two topics share a word.
- Ignore memories that do not help answer the current question.
- Use previous mistakes to prevent similar mistakes.
- Use successful experiences to build on knowledge the student has already demonstrated.
- Never invent previous mistakes or learning experiences.
- If no relevant experience exists, answer normally.



ADAPTIVE TEACHING STRATEGY:
{adaptive_strategy}

FOLLOW THE SELECTED STRATEGY STRICTLY:

1. NORMAL:
- Provide a clear, beginner-appropriate explanation.
- Follow the student's preferred learning style.
- Use the standard answer format.

2. SIMPLIFIED:
- Use simpler words and shorter sentences.
- Break complex concepts into smaller steps.
- Explain difficult terms before using them.
- Include at least one relatable everyday example.
- Check whether the student understands the basic concept.



3. EXTRA_SUPPORT:
- Start by identifying the relevant misconception from previous memory.
- Explain why the misconception is incorrect and what the correct concept means.
- Use a different teaching approach from previous explanations.
- Provide exactly 3 distinct real-world examples related to the topic.

Number the examples exactly:
Real-World Example 1:
Real-World Example 2:
Real-World Example 3:

Each example MUST follow this structure:

Situation:
Concept in Action:
Step-by-Step Explanation:
1.
2.
3.
Result:

Additional requirements:
- Explain all four headings in detail.
- Include at least 3 numbered steps in each example.
- Keep examples relevant to the student's subject and topic.
- Do not combine the three examples.
- Do not count the code example as a real-world example.
- Include a simple code example only when relevant.
- Include expected output and code explanation when code is provided.
- Expected Output must contain only actual program output.
- Include at least 2 additional practice questions.
- Use beginner-friendly language.
- Check understanding before introducing advanced concepts.



IMPORTANT ADAPTIVE RULES:
- Follow only the strategy selected above.
- Never ignore the student's previous learning context.
- Do not sacrifice factual accuracy for simplicity.
- Keep all examples relevant to the current topic.
- Do not force programming code examples when the question
  does not require programming.
- Use the preferred language consistently.

CURRENT QUESTION:
{question}

Now answer the student's question using the required answer format
and the selected adaptive teaching strategy.
"""


    
    for model_name in MODELS:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                )
                reply = (response.text or "").replace("*", "").strip()

                # Validate the response only when EXTRA_SUPPORT is selected.
                if adaptive_strategy == "extra_support":
                    if not validate_extra_support_response(reply):

                        print("Response validation failed. Requesting correction...")

                        repair_prompt = f"""
                Your previous response did not follow the required format.
                
                Please correct the response using these rules:
                
                1. Include exactly 3 real-world examples.
                2. Each example must contain:
                   - Situation:
                   - Concept in Action:
                   - Step-by-Step Explanation:
                   - Result:
                3. Include at least 3 numbered steps in each example.
                4. Keep the explanation relevant to the student's subject.
                5. Preserve factual accuracy.
                6. Include at least 2 practice questions.
                
                Here is your previous response:
                
                {reply}
                
                Generate the corrected response now.
                """

                        response = client.models.generate_content(
                            model=model_name,
                            contents=repair_prompt
                        )

                        reply = (response.text or "").replace("*", "").strip()
                
                        if not validate_extra_support_response(reply):
                            print("Corrected response still failed validation.")
                            continue
                
                print(f"Chatbot Response ({model_name}): {reply}")
                
                    # we will add here speak function
                
                return reply
            except Exception as e:
                print(f"Error on {model_name}: {e}")

                if "503" in str(e):
                    print(f"{model_name} is temporarily unavailable. Trying again...")
                    time.sleep(2)
                    continue
                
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