from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .Agents.tutor_agent import ask_tutor


def Home(request):
    return render(request, 'Learning/Home.html',)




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
