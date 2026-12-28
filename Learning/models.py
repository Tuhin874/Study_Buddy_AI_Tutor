from django.db import models

# Create your models here.

class QuizHistory(models.Model):
    student_id = models.CharField(max_length=100, db_index=True)
    topic = models.CharField(max_length=200)
    total_questions = models.IntegerField()
    score = models.IntegerField()
    percentage = models.FloatField()
    questions = models.JSONField()
    submitted_answers = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.student_id} - {self.topic} - {self.score}/{self.total_questions}"



# class TutorConversation(models.Model):

#     # Student information
#     student_id = models.CharField(max_length=100, db_index=True)

#     # Learning information
#     subject = models.CharField(max_length=100)

#     # Student's question
#     question = models.TextField()

#     # Gemini's response
#     answer = models.TextField()

#     # Date and time
#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         ordering = ['-created_at']

#     def __str__(self):
#         return f"{self.student_id} - {self.subject}"



class StudentExperience(models.Model):
    # Student info
    student_id = models.CharField(max_length=100, db_index=True)

    # Learning info
    subject = models.CharField(max_length=100)
    topic = models.CharField(max_length=200)

    # Question & answers
    question = models.TextField()
    student_answer = models.TextField()
    correct_answer = models.TextField()

    # Learning evaluation
    is_correct = models.BooleanField(default=False)
    mistake_type = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    # Reusable lesson learned from this experience
    learning_lesson = models.TextField(blank=True)
    # Whether this experience has been replaced by a newer correction
    is_outdated = models.BooleanField(default=False)

    # Timestamp
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.student_id} - {self.topic}"
