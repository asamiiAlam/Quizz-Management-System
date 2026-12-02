from datetime import timedelta
from django.utils import timezone

from django.db import models

# Create your models here.
class Category(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name




class BaseQuestion(models.Model):

    class Difficulty(models.TextChoices):
        EASY = 'Easy', 'Easy'
        MEDIUM = 'Medium', 'Medium'
        HARD = 'Hard', 'Hard'

    created_by=models.ForeignKey(
        'Accounts.User', on_delete=models.CASCADE,
        related_name='%(class)s_created'

    )
         
    text = models.TextField()
    marks = models.PositiveIntegerField(default=1)
    category = models.ForeignKey(Category, on_delete=models.CASCADE,  related_name='%(class)s_set')

    difficulty = models.CharField(
        max_length=10,
        choices=Difficulty.choices,
        default=Difficulty.EASY
    )

    class Meta:
        abstract = True


class SingleChoiceQuestion(BaseQuestion):

    class Answer(models.TextChoices):
        A = 'A', 'Option A'
        B = 'B', 'Option B'
        C = 'C', 'Option C'
        D = 'D', 'Option D'

    option_a = models.CharField(max_length=500)
    option_b = models.CharField(max_length=500)
    option_c = models.CharField(max_length=500)
    option_d = models.CharField(max_length=500)

    correct_answer = models.CharField(
        max_length=1,
        choices=Answer.choices
    )
    def __str__(self):
        return f"SingleChoiceQuestion: {self.text[:50]}..."

class MultipleChoiceQuestion(BaseQuestion):

    class Answer(models.TextChoices):
        A = 'A', 'Option A'
        B = 'B', 'Option B'
        C = 'C', 'Option C'
        D = 'D', 'Option D'

    option_a = models.CharField(max_length=500)
    option_b = models.CharField(max_length=500)
    option_c = models.CharField(max_length=500)
    option_d = models.CharField(max_length=500)

    
    correct_answers = models.JSONField(default=list)

    def __str__(self):
        return f"MultipleChoiceQuestion: {self.text[:50]}..."


class TrueFalseQuestion(BaseQuestion):
    correct_answer = models.BooleanField()
    def __str__(self):
        return f"TrueFalseQuestion: {self.text[:50]}..."


class Quiz(models.Model):
    status_choices = [
      ('Draft', 'Draft'),
      ('Published', 'Published'),
      ('Archived', 'Archived')

    ]
    created_by= models.ForeignKey('Accounts.User', on_delete=models.CASCADE, related_name='quizzes_created')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='quizzes')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    duration = models.DurationField(default=timedelta(minutes=30))
    total_marks = models.IntegerField(default=100)  # Total marks for the quiz
    pass_percentage = models.FloatField(default=50.0)  # Pass percentage for the quiz
    start_time = models.DateTimeField(blank=True, null=True)  # Start time of the quiz
    end_time = models.DateTimeField(blank=True, null=True)  # End time of the quiz
    negative_marking = models.BooleanField(default=False)  # Whether negative marking is enabled
    status = models.CharField(max_length=20, choices=status_choices)  # Whether
    min_atteempts_per_user=models.IntegerField(default=1)  # Minimum attempts per user

    #questions
    single_choice_questions = models.ManyToManyField(
    SingleChoiceQuestion,
    blank=True,
    related_name='quizzes_single_choice'
     )

    multiple_choice_questions = models.ManyToManyField(
    MultipleChoiceQuestion,
    blank=True,
    related_name='quizzes_multiple_choice'
     )

    true_false_questions = models.ManyToManyField(
    TrueFalseQuestion,
    blank=True,
    related_name='quizzes_true_false'
     )

    @property
    def time_started(self):
        if self.start_time:
            return timezone.now() >= self.start_time
        return True  

    @property
    def time_ended(self):
        if self.end_time:
            return timezone.now() >= self.end_time
        return False 
    


    def __str__(self):
        return self.title

class QuizAnswer(models.Model):
    quiz = models.OneToOneField(Quiz, on_delete=models.CASCADE, related_name="answer_key")
    answers = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Answer key for: {self.quiz.title}"



class UserQuizSubmission_Session(models.Model):
    submitted_by = models.ForeignKey('Accounts.User', on_delete=models.CASCADE, related_name='quiz_attempts')
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='user_attempts')
    user_answer=models.JSONField(default=dict, blank=True)  
    score = models.FloatField(blank=True, null=True) 
    started_at=models.DateTimeField(auto_now_add=True)
    submitted_at=models.DateTimeField(blank=True, null=True)
    ans_metadata=models.JSONField(default=dict, blank=True) 
    completed_time=models.FloatField(default=0)  

    @property
    def deadline(self):
        deadline=self.started_at + self.quiz.duration
        if self.quiz.end_time:
            deadline=min(deadline, self.quiz.end_time)
        return deadline
    @property
    def time_remaining(self):
            if self.submitted_at:
                return timedelta(0)  # No time remaining if already submitted
            deadline = self.deadline
            remaining = deadline - timezone.now()
            return max(remaining, timedelta(0))  # Return zero if time has passed
    def is_expired(self,grace=timedelta(minutes=5)):
        return self.deadline+grace < timezone.now()
    def __str__(self):
        return f"{self.submitted_by.username} - {self.quiz.title} - Score: {self.score}"
    def save(self, *args, **kwargs):
        if self.submitted_at and self.started_at:
            self.completed_time = (self.submitted_at - self.started_at).total_seconds()
        super().save(*args, **kwargs)

class QuizLeaderboard(models.Model):

    user = models.ForeignKey(
        'Accounts.User',
        on_delete=models.CASCADE,
        related_name='quiz_leaderboards'
    )

    quiz = models.ForeignKey(
        Quiz,
        on_delete=models.CASCADE,
        related_name='leaderboard'
    )

    mark = models.FloatField(default=0)

    completed_time = models.FloatField(default=0)

    count = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'quiz'],
                name='unique_user_quiz_leaderboard'
            )
        ]

        ordering = [ '-mark', 'count','completed_time']


class GlobalLeaderboard(models.Model):
    user = models.ForeignKey(
        'Accounts.User',
        on_delete=models.CASCADE,
        related_name='global_leaderboards'
    )

    avg_mark = models.FloatField(default=0)

    avg_completed_time = models.FloatField(default=0)

    total_count = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user'],
                name='unique_user_global_leaderboard'
            )
        ]

        ordering=[ '-avg_mark', '-total_count', 'avg_completed_time']