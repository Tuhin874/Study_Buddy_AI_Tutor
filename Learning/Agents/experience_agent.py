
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
    # Find previous incorrect attempts for the same question
    previous_experiences = StudentExperience.objects.filter(
        student_id=student_id,
        subject=subject,
        topic=topic,
        question=question,
        is_correct=False,
        is_outdated=False
    )

    # Link the new successful experience to the latest old mistake
    previous_experience = previous_experiences.first() if is_correct else None

    # Save the new experience
    experience = StudentExperience.objects.create(
        student_id=student_id,
        subject=subject,
        topic=topic,
        question=question,
        student_answer=student_answer,
        correct_answer=correct_answer,
        is_correct=is_correct,
        mistake_type=mistake_type,
        learning_lesson=learning_lesson,
        updated_from=previous_experience
    )

    # Mark previous incorrect attempts as outdated after a correct answer
    if is_correct:
        previous_experiences.update(is_outdated=True)

    return experience
