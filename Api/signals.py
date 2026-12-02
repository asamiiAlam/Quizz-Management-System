


from django.db.models.aggregates import Avg, Count, Max, Min

from .models import GlobalLeaderboard, Quiz, QuizAnswer, QuizLeaderboard,  UserQuizSubmission_Session
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db.models.signals import m2m_changed

def generate_answers(quiz):
    return {
        "single_choice": {
            str(q.id): {
                "correct_answer": q.correct_answer,
                "marks": q.marks
            }
            for q in quiz.single_choice_questions.all()
        },

        "multiple_choice": {
            str(q.id): {
                "correct_answers": q.correct_answers,
                "marks": q.marks
            }
            for q in quiz.multiple_choice_questions.all()
        },

        "true_false": {
            str(q.id): {
                "correct_answer": q.correct_answer,
                "marks": q.marks
            }
            for q in quiz.true_false_questions.all()
        }
    }

@receiver(post_save, sender=Quiz)
def create_quiz_answer(sender, instance, created, **kwargs):
    if created:
        QuizAnswer.objects.create(quiz=instance)


@receiver(m2m_changed, sender=Quiz.single_choice_questions.through)
@receiver(m2m_changed, sender=Quiz.multiple_choice_questions.through)
@receiver(m2m_changed, sender=Quiz.true_false_questions.through)
def sync_quiz_answer(sender, instance, action, reverse, **kwargs):
    # reverse=True means the change came from the question side; skip it here
    if reverse or action not in ("post_add", "post_remove", "post_clear"):
        return
    QuizAnswer.objects.update_or_create(
        quiz=instance, defaults={"answers": generate_answers(instance)}
    )



@receiver(post_save, sender=UserQuizSubmission_Session)
def update_quiz_leaderboard(sender, instance, created, **kwargs):

    # Ignore sessions that haven't been submitted
    if not instance.submitted_at or instance.user_answer is None:
        return
    
    user = instance.submitted_by
    quiz = instance.quiz

    # Get all completed submissions for this user and quiz
    submissions = UserQuizSubmission_Session.objects.filter(
        submitted_by=user,
        quiz=quiz,
        submitted_at__isnull=False
    )

    # Calculate highest mark and total submissions
    stats = submissions.aggregate(
        highest_mark=Max('score'),
        lowest_completion_time=Min('completed_time'),
        count=Count('id')
    )

    

    # Create or update the leaderboard
    QuizLeaderboard.objects.update_or_create(
        user=user,
        quiz=quiz,
        defaults={
            "mark": stats["highest_mark"] or 0,
            "completed_time": stats["lowest_completion_time"] or 0,
            "count": stats["count"] or 0
            
        }
    )

#receiver of a global model for the global leaderboard

@receiver(post_save, sender=QuizLeaderboard)
def update_global_leaderboard(sender, instance, created, **kwargs):
    user=instance.user
    entries=QuizLeaderboard.objects.filter(user=user)
    if not entries.exists():
        return
    # Calculate the average mark, average completion time, and total count
    stats=entries.aggregate(
        average_mark=Avg('mark'),
        average_completion_time=Avg('completed_time'),
        total_count=Count('id')
    )
    GlobalLeaderboard.objects.update_or_create(
        user=user,
        defaults={
            "avg_mark": stats["average_mark"] or 0,
            "avg_completed_time": stats["average_completion_time"] or 0,
            "total_count": stats["total_count"] or 0
        }
    )

