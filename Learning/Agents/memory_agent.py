
import re
from django.db.models import Q
from Learning.models import StudentExperience


def _get_keywords(text):
    """Extract meaningful words for basic relevance matching."""
    if not text:
        return set()

    words = re.findall(r"[a-zA-Z0-9]+", text.lower())

    stop_words = {
        "the", "is", "are", "was", "were", "a", "an",
        "in", "on", "of", "to", "for", "and", "or",
        "what", "how", "why", "explain", "with", "this",
        "that", "from", "it", "me", "my", "your"
    }

    return {
        word for word in words
        if len(word) > 2 and word not in stop_words
    }


def _calculate_relevance(memory, topic=None, question=None):
    """Score how relevant a previous experience is."""
    score = 0

    current_topic = (topic or "").strip().lower()
    old_topic = (memory.topic or "").strip().lower()

    if current_topic and old_topic == current_topic:
        score += 10

    current_keywords = (
        _get_keywords(topic) | _get_keywords(question)
    )

    old_keywords = (
        _get_keywords(memory.topic)
        | _get_keywords(memory.question)
        | _get_keywords(memory.learning_lesson)
    )

    shared_keywords = current_keywords & old_keywords

    score += len(shared_keywords) * 2

    return score


def get_student_memory(
    student_id,
    subject=None,
    topic=None,
    limit=5,
    question=None
):
    """
    Retrieve relevant previous learning experiences.
    Prioritizes exact topics and meaningful cross-topic connections.
    """

    experiences = StudentExperience.objects.filter(
        student_id=student_id,
        is_outdated=False
    )

    if subject:
        experiences = experiences.filter(subject__iexact=subject)

    candidates = list(
        experiences.order_by("-created_at")[:100]
    )

    scored_memories = []

    for exp in candidates:
        score = _calculate_relevance(
            exp,
            topic=topic,
            question=question
        )

        # Exact topic matches are always useful.
        # Other topics must share meaningful keywords.
        if score >= 2:
            scored_memories.append((score, exp))

    scored_memories.sort(
        key=lambda item: (item[0], item[1].created_at),
        reverse=True
    )

    memories = []

    for score, exp in scored_memories[:limit]:
        memories.append({
            "subject": exp.subject,
            "topic": exp.topic,
            "question": exp.question,
            "student_answer": exp.student_answer,
            "correct_answer": exp.correct_answer,
            "is_correct": exp.is_correct,
            "mistake_type": exp.mistake_type,
            "learning_lesson": exp.learning_lesson,
            "created_at": exp.created_at.strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            "relevance_score": score,
        })

    return memories


def create_learning_context(
    student_id,
    subject=None,
    topic=None,
    learning_level=None,
    language=None,
    learning_style=None,
    background=None,
    limit=5,
    question=None
):
    """Convert relevant experiences into AI Tutor context."""

    memories = get_student_memory(
        student_id=student_id,
        subject=subject,
        topic=topic,
        limit=limit,
        question=question
    )

    if not memories:
        return "No relevant previous learning experiences found."

    context = "RELEVANT PREVIOUS LEARNING EXPERIENCES:\n"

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


def normalize_mistake(mistake):
    if not mistake:
        return ""

    mistake = mistake.lower().strip()
    mistake = re.sub(r"[^\w\s]", "", mistake)
    mistake = re.sub(r"\s+", " ", mistake)

    return mistake


def detect_repeated_mistakes(student_id, subject=None, topic=None):
    experiences = StudentExperience.objects.filter(
        student_id=student_id,
        is_correct=False,
        is_outdated=False
    )

    if subject:
        experiences = experiences.filter(subject__iexact=subject)

    if topic:
        experiences = experiences.filter(topic__iexact=topic)

    mistake_counts = {}

    for exp in experiences:
        mistake_key = normalize_mistake(
            exp.student_answer or exp.mistake_type or "Unknown"
        )

        mistake_counts[mistake_key] = (
            mistake_counts.get(mistake_key, 0) + 1
        )

    return {
        mistake: count
        for mistake, count in mistake_counts.items()
        if count >= 2
    }


def get_adaptive_teaching_strategy(student_id, subject=None, topic=None):
    repeated_mistakes = detect_repeated_mistakes(
        student_id=student_id,
        subject=subject,
        topic=topic
    )

    if not repeated_mistakes:
        return "normal"

    highest_count = max(repeated_mistakes.values())

    if highest_count >= 3:
        return "extra_support"

    return "simplified"


def get_successful_experiences(
    student_id,
    subject=None,
    topic=None,
    limit=5
):
    experiences = StudentExperience.objects.filter(
        student_id=student_id,
        is_correct=True
    )

    if subject:
        experiences = experiences.filter(subject__iexact=subject)

    if topic:
        experiences = experiences.filter(topic__iexact=topic)

    experiences = experiences.order_by("-created_at")[:limit]

    return list(
        experiences.values(
            "subject",
            "topic",
            "question",
            "student_answer",
            "correct_answer",
            "learning_lesson"
        )
    )
