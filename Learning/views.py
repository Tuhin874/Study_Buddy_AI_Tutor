from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_POST

import json

from .Agents.tutor_agent import ask_tutor
from .models import StudentExperience , QuizHistory

def Home(request):
    return render(request, 'Learning/Home.html')

def Quiz(request):
    return render(request,'Learning/Quiz.html')




# =========================================
# ASK A QUESTION - DJANGO VIEW
# =========================================

@require_POST
def GetExplanation(request):

    # Receive question and subject from JavaScript
    question = request.POST.get("question", "").strip()
    subject = request.POST.get("subject", "General").strip()
    learningLevel = request.POST.get("level", "Beginner").strip()
    language = request.POST.get("language", "English").strip()
    learningStyle = request.POST.get("style", "Conceptual").strip()
    background = request.POST.get("background", "Not specified").strip()


    # Validate question
    if not question:
        return JsonResponse(
            {"error": "Please enter a question."},
            status=400
        )

    if len(question) > 2000:
        return JsonResponse(
            {"error": "Question must be under 2000 characters."},
            status=400
        )

    try:
        # Call the existing Gemini Tutor Agent
        answer = ask_tutor(
            question=question,
            student_id="student_001",
            learning_level=learningLevel,
            background=background,
            language=language,
            learning_style=learningStyle


        )

        if not answer:
            return JsonResponse(
                {"error": "AI could not generate an answer."},
                status=502
            )

        # Return Gemini's answer to JavaScript
        return JsonResponse({"answer": answer})

    except Exception as e:
        print("Ask Tutor Error:", e)

        return JsonResponse(
            {"error": "AI is temporarily unavailable."},
            status=500
        )



@require_POST
def EvaluateAnswer(request):
    student_answer = request.POST.get("student_answer", "").strip()
    question = request.POST.get("question", "").strip()
    subject = request.POST.get("subject", "").strip()
    topic = request.POST.get("topic", "").strip()

    if not all([student_answer, question, subject, topic]):
        return JsonResponse(
            {"error": "All fields are required."},
            status=400
        )

    if any(len(value) > 5000 for value in [
        student_answer, question, subject, topic
    ]):
        return JsonResponse(
            {"error": "One or more fields are too long."},
            status=400
        )


    try:
        from .Agents.evaluation import evaluate_student_answer

        # Temporary student ID until login/registration is implemented.
        student_id = "student_001"

        result = evaluate_student_answer(
            student_id=student_id,
            subject=subject,
            topic=topic,
            question=question,
            student_answer=student_answer
        )

        return JsonResponse(result)

    except Exception as e:
        print(f"Evaluation error: {e}")

        return JsonResponse(
            {"error": "Unable to evaluate your answer. Please try again."},
            status=500
        )





# =========================================
# DASHBOARD VIEW
# =========================================

def Dashboard(request):

    student_id = "student_001"

    experiences = StudentExperience.objects.filter(
        student_id=student_id
    )

    total_attempts = experiences.count()

    correct_answers = experiences.filter(
        is_correct=True
    ).count()

    incorrect_answers = experiences.filter(
        is_correct=False
    ).count()

    accuracy = (
        round((correct_answers / total_attempts) * 100, 1)
        if total_attempts > 0 else 0
    )

    recent_activities = experiences.order_by(
        "-created_at"
    )[:5]

    context = {
        "page_title": "Dashboard",
        "page_subtitle": "Track your learning progress and performance.",
        "total_attempts": total_attempts,
        "correct_answers": correct_answers,
        "incorrect_answers": incorrect_answers,
        "accuracy": accuracy,
        "recent_activities": recent_activities,
    }

    return render(
        request,
        "Learning/Dashboard.html",
        context
    )



def Evaluation(request):
    context = {
        "page_title": "Evaluation",
        "page_subtitle": "Understand your mistakes and improve your learning.",
    }
    return render(request, "Learning/Evaluation.html", context)


def Adaptivelearning(request):
    student_id = "student_001"

    experiences = StudentExperience.objects.filter(
        student_id=student_id
    ).order_by("-created_at")

    total_attempts = experiences.count()
    correct_answers = experiences.filter(is_correct=True).count()
    incorrect_answers = experiences.filter(is_correct=False).count()


    accuracy = round(
    (correct_answers / total_attempts) * 100, 1
) if total_attempts > 0 else 0

    incorrect_percentage = round(
    (incorrect_answers / total_attempts) * 100, 1
) if total_attempts > 0 else 0

    active_mistakes = experiences.filter(
        is_correct=False,
        is_outdated=False
    )

    context = {
        "page_title": "Adaptive Learning",
        "page_subtitle": "Your AI tutor adapts to your learning needs.",
        "total_attempts": total_attempts,
        "correct_answers": correct_answers,
        "incorrect_answers": incorrect_answers,
        "active_mistakes": active_mistakes,
        "accuracy": accuracy,
        "incorrect_percentage": incorrect_percentage,
    }

    return render(request, "Learning/Adaptivelearning.html", context)




def Experiencememory(request):
    student_id = "student_001"

    experiences = StudentExperience.objects.filter(
        student_id=student_id
    ).order_by("-created_at")

    total_memories = experiences.count()
    successful_memories = experiences.filter(is_correct=True).count()
    incorrect_memories = experiences.filter(is_correct=False).count()
    outdated_memories = experiences.filter(is_outdated=True).count()

    context = {
        "page_title": "Experience Memory",
        "page_subtitle": "Explore what your AI tutor has learned from your experiences.",
        "experiences": experiences,
        "total_memories": total_memories,
        "successful_memories": successful_memories,
        "incorrect_memories": incorrect_memories,
        "outdated_memories": outdated_memories,
    }

    return render(request, "Learning/Experiencememory.html", context)



@require_POST
def Generatequiz(request):

    topic = request.POST.get("topic", "").strip()
    count = request.POST.get("count", "5").strip()
    learningLevel = request.POST.get("Llevel", "Beginner").strip()
    language = request.POST.get("Planguage", "English").strip()
    learningStyle = request.POST.get("Lstyle", "Conceptual").strip()



    if not topic:
        return JsonResponse(
            {"error": "Please enter a quiz topic."},
            status=400
        )

    try:
        count = int(count)
        if count not in [5, 10]:
            raise ValueError
    except ValueError:
        return JsonResponse(
            {"error": "Choose either 5 or 10 questions."},
            status=400
        )

    prompt = f"""
    Create {count} every time random multiple-choice quiz questions about {topic}.

    Return ONLY valid JSON in this exact format:
    {{
        "questions": [
            {{
                "question": "Question text",
                "options": ["Option A", "Option B", "Option C", "Option D"],
                "answer": "Correct option",
                "explanation": "Explain why this answer is correct."
            }}
        ]
    }}

    Rules:
    - Include exactly {count} questions.
    - Each question must have exactly 4 options.
    - Only one option must be correct.
    - The answer must exactly match one of the options.
    - Keep questions educational and accurate.
    - Do not include Markdown or code fences.
    """

    try:
        ai_response = ask_tutor(
            question=prompt,
            student_id="student_001",
            learning_level=learningLevel,
            language=language,
            learning_style=learningStyle,
        )

        if not ai_response:
            return JsonResponse(
                {"error": "AI could not generate the quiz."},
                status=502
            )

        cleaned_response = ai_response.strip()

        if cleaned_response.startswith("```"):
            cleaned_response = cleaned_response.split("\n", 1)[1]
            cleaned_response = cleaned_response.rsplit("```", 1)[0]

        quiz_data = json.loads(cleaned_response)

        questions = quiz_data.get("questions", [])

        if len(questions) != count:
            raise ValueError("Incorrect number of questions generated.")

        return JsonResponse({
            "questions": questions
        })

    except Exception as e:
        print("Quiz Generation Error:", e)

        return JsonResponse(
            {"error": "Unable to generate quiz. Please try again."},
            status=500
        )



@require_POST
def Submitquiz(request):

    try:
        data = json.loads(request.body)

        topic = data.get("topic", "").strip()
        questions = data.get("questions", [])
        submitted_answers = data.get("submitted_answers", [])
        score = int(data.get("score", 0))
        total_questions = len(questions)

        if not topic or not questions:
            return JsonResponse(
                {"error": "Invalid quiz data."},
                status=400
            )

        if len(submitted_answers) != total_questions:
            return JsonResponse(
                {"error": "Submitted answers do not match questions."},
                status=400
            )

        if score < 0 or score > total_questions:
            return JsonResponse(
                {"error": "Invalid quiz score."},
                status=400
            )

        percentage = (score / total_questions) * 100

        QuizHistory.objects.create(
            student_id="student_001",
            topic=topic,
            total_questions=total_questions,
            score=score,
            percentage=percentage,
            questions=questions,
            submitted_answers=submitted_answers
        )

        return JsonResponse({
            "message": "Quiz history saved successfully!"
        })

    except Exception as e:
        print("Quiz History Error:", e)

        return JsonResponse(
            {"error": "Unable to save quiz history."},
            status=500
        )