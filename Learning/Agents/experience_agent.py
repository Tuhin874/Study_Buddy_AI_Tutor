
from Learning.models import StudentExperience


def save_student_experience(
    student_id,
    subject,
    topic,
    question,
    student_answer,
    correct_answer,
    is_correct,
    mistake_type="",
    learning_lesson=""
):
    experience = StudentExperience.objects.create(
        student_id=student_id,
        subject=subject,
        topic=topic,
        question=question,
        student_answer=student_answer,
        correct_answer=correct_answer,
        is_correct=is_correct,
        mistake_type=mistake_type,
        learning_lesson=learning_lesson
    )

    return experience
