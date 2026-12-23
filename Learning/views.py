from django.shortcuts import render

# Create your views here.

from .Agents.tutor_agent import ask_tutor

def Home(request):
    answer = ""
    question = ""
    error_message = ""

    if request.method == 'POST':
        question = request.POST.get('question' , '').strip()
        if not question:
            error_message = "Please enter a question."
        elif len(question) > 2000:
            error_message = "Please keep your question under 2000 characters."
        else:
            try:
                answer = ask_tutor(question)
            except Exception as e:
                print(f"Tutor error: {e}")
                error_message = ("Sorry, the AI is temporarily unavilable. Please check your API configuration and try again.")

    else:
        return render(request, 'Learning/Home.html', {'answer': answer, 'question': question,"error_message": error_message})
    