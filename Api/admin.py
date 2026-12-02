from django.contrib import admin
from .models import (
    Quiz, QuizAnswer, QuizLeaderboard, SingleChoiceQuestion, MultipleChoiceQuestion,
    TrueFalseQuestion, Category, UserQuizSubmission_Session
)


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'total_marks', 'status', 'category')
    list_filter = ('status', 'category')
    search_fields = ('title',)
    ordering = ('id',)


@admin.register(SingleChoiceQuestion)
class SingleChoiceQuestionAdmin(admin.ModelAdmin):
    list_display = ('id', 'text', 'marks', 'category', 'difficulty')
    list_filter = ('category', 'difficulty')
    search_fields = ('text',)
    ordering = ('id',)


@admin.register(MultipleChoiceQuestion)
class MultipleChoiceQuestionAdmin(admin.ModelAdmin):
    list_display = ('id', 'text', 'marks', 'category', 'difficulty')
    list_filter = ('category', 'difficulty')
    search_fields = ('text',)
    ordering = ('id',)


@admin.register(TrueFalseQuestion)
class TrueFalseQuestionAdmin(admin.ModelAdmin):
    list_display = ('id', 'text', 'marks', 'category', 'difficulty')
    list_filter = ('category', 'difficulty')
    search_fields = ('text',)
    ordering = ('id',)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)
    ordering = ('id',)


@admin.register(QuizAnswer)
class QuizAnswerAdmin(admin.ModelAdmin):
    list_display = ('id', 'quiz', 'created_at', 'updated_at')
    search_fields = ('quiz__title',)
    ordering = ('id',)





@admin.register(UserQuizSubmission_Session)
class UserQuizSubmissionSessionAdmin(admin.ModelAdmin):
    list_display = ('id', 'submitted_by', 'quiz', 'submitted_at')
    list_filter = ('quiz',)
    search_fields = ('user__username', 'quiz__title')
    ordering = ('id',)
@admin.register(QuizLeaderboard)
class QuizLeaderboardAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'quiz', 'mark', 'count', 'completed_time')
    list_filter = ('quiz',)
    search_fields = ('user__username', 'quiz__title')
