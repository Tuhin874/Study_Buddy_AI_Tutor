from Learning.models import StudentExperience


def get_student_memory(student_id, subject=None, topic=None, limit=5):
    """
    Retrieve a student's previous learning experiences
    so the AI Tutor can understand their past mistakes."""
    # Fetch the last 'limit' experiences for the student
    experiences = StudentExperience.objects.filter(student_id=student_id)

    if subject:
        experiences = experiences.filter(subject=subject)
    if topic:
        experiences = experiences.filter(topic=topic)

    experiences = experiences.order_by('-created_at')[:limit]

    # Create a summary of the experiences
    memories = []
    for exp in experiences:
        memories.append({
            "subject": exp.subject,
            "topic": exp.topic,
            "question": exp.question,
            "student_answer": exp.student_answer,
            "correct_answer": exp.correct_answer,
            "is_correct": exp.is_correct,
            "mistake_type": exp.mistake_type,
            "learning_lesson": exp.learning_lesson,
            "created_at": exp.created_at.strftime("%Y-%m-%d %H:%M:%S"),
        })

    return memories


def create_learning_context(student_id, subject=None, topic=None, learning_level=None, language=None, learning_style=None, background=None, limit=5):
    """
    Convert previous experiences into context
    that can be provided to the AI Tutor.
    """

    memories = get_student_memory(
        student_id,
        subject,
        topic,
        limit,
    )

    if not memories:
        return "No previous learning experiences found."

    context = "STUDENT'S PREVIOUS LEARNING EXPERIENCES:\n"

    for index, memory in enumerate(memories, start=1):
        context += f"\nExperience {index}:\n"
        context += f"Topic: {memory['topic']}\n"
        context += f"Question: {memory['question']}\n"
        context += f"Student's Answer: {memory['student_answer']}\n"
        context += f"Correct Answer: {memory['correct_answer']}\n"
        context += f"Correct: {memory['is_correct']}\n"

        if memory["mistake_type"]:
            context += f"Mistake Type: {memory['mistake_type']}\n"

        if memory["learning_lesson"]:
            context += f"Lesson Learned: {memory['learning_lesson']}\n"

    return context



import re

def detect_repeated_mistakes(student_id, topic=None):
    experiences = StudentExperience.objects.filter(
        student_id=student_id,
        is_correct=False
    )

    if topic:
        experiences = experiences.filter(topic__iexact=topic)

    mistake_counts = {}

    for exp in experiences:
        # Use the student's incorrect answer as a grouping key.
        answer = exp.student_answer or exp.mistake_type or "Unknown"

        mistake_key = re.sub(
            r"[^\w\s]",
            "",
            answer.lower()
        )

        mistake_key = " ".join(mistake_key.split())

        mistake_counts[mistake_key] = (
            mistake_counts.get(mistake_key, 0) + 1
        )

    repeated_mistakes = {
        mistake: count
        for mistake, count in mistake_counts.items()
        if count >= 2
    }

    return repeated_mistakes


def get_adaptive_teaching_strategy(student_id, topic=None):
    repeated_mistakes = detect_repeated_mistakes(
        student_id=student_id,
        topic=topic
    )

    if not repeated_mistakes:
        return "normal"

    highest_count = max(repeated_mistakes.values())

    if highest_count >= 3:
        return "extra_support"

    return "simplified"

