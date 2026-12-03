from rest_framework import serializers
from .models import (
    GlobalLeaderboard,
    Quiz,
    QuizLeaderboard,
    SingleChoiceQuestion,
    MultipleChoiceQuestion,
    TrueFalseQuestion,
    UserQuizSubmission_Session,
)


class BaseQuestionSerializer(serializers.ModelSerializer):
    created_by = serializers.ReadOnlyField(source="created_by.username")
    category=serializers.StringRelatedField()  # Display category name instead of ID
    class Meta:
        model = None  # This will be set in the subclasses
        fields = ["id", "text", "marks", "category", "difficulty", "created_by"]


class SingleChoiceQuestionSerializer(BaseQuestionSerializer):

    class Meta(BaseQuestionSerializer.Meta):
        model = SingleChoiceQuestion

        fields = BaseQuestionSerializer.Meta.fields + [
            "option_a",
            "option_b",
            "option_c",
            "option_d",
            "correct_answer",
        ]


class MultipleChoiceQuestionSerializer(BaseQuestionSerializer):

    correct_answers = serializers.ListField(
        child=serializers.ChoiceField(choices=["A", "B", "C", "D"]), allow_empty=False
    )

    class Meta(BaseQuestionSerializer.Meta):
        model = MultipleChoiceQuestion

        fields = BaseQuestionSerializer.Meta.fields + [
            "option_a",
            "option_b",
            "option_c",
            "option_d",
            "correct_answers",
        ]


class TrueFalseQuestionSerializer(BaseQuestionSerializer):

    class Meta(BaseQuestionSerializer.Meta):
        model = TrueFalseQuestion

        fields = BaseQuestionSerializer.Meta.fields + ["correct_answer"]


class QuizSerializer(serializers.ModelSerializer):
    single_choice_questions = SingleChoiceQuestionSerializer(many=True, read_only=True)
    multiple_choice_questions = MultipleChoiceQuestionSerializer(
        many=True, read_only=True
    )
    true_false_questions = TrueFalseQuestionSerializer(many=True, read_only=True)
    single_choice_questions_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=SingleChoiceQuestion.objects.all(),
        write_only=True,
        source="single_choice_questions",
    )
    multiple_choice_questions_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=MultipleChoiceQuestion.objects.all(),
        write_only=True,
        source="multiple_choice_questions",
    )
    true_false_questions_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=TrueFalseQuestion.objects.all(),
        write_only=True,
        source="true_false_questions",
    )
    created_by = serializers.ReadOnlyField(source="created_by.username")
    class Meta:
        model = Quiz
        fields = [
         
            "id",
            "created_by",
            "title",
            "description",
            "duration",
            "total_marks",
            "negative_marking",
            "status",
            "min_atteempts_per_user",
            "category",
            "single_choice_questions",
            "multiple_choice_questions",
            "true_false_questions",
            "single_choice_questions_ids",
            "multiple_choice_questions_ids",
            "true_false_questions_ids",
        ]

    def validate(self, attrs):

        if not (
            attrs.get("single_choice_questions")
            or attrs.get("multiple_choice_questions")
            or attrs.get("true_false_questions")
        ):
            raise serializers.ValidationError(
                "A quiz must contain at least one question."
            )

        # Not allowing Duplicate questions in a quiz
        question_fields = [
            "single_choice_questions",
            "multiple_choice_questions",
            "true_false_questions",
        ]
        

        for field in question_fields:
            questions = attrs.get(field, [])
            ids = [q.id for q in questions]
            

            if len(ids) != len(set(ids)):
                raise serializers.ValidationError(
                    {field: "Duplicate questions are not allowed."}
                )
        #validate total marks of all questions should be equal to total_marks of quiz
        total_marks = 0
        for field in question_fields:
            questions = attrs.get(field, [])
            total_marks += sum(q.marks for q in questions)
        if total_marks != attrs.get("total_marks"):
            raise serializers.ValidationError(
                "Total marks of all questions must be equal to the total marks of the quiz."
            )

        return attrs

#
class QuizSerializer_Without_Questions(serializers.ModelSerializer):
    category = serializers.StringRelatedField()  # Display category name instead of ID
    
    created_by = serializers.ReadOnlyField(source="created_by.username")
    class Meta:
        model = Quiz
        fields = [
         
            "id",
            "created_by",
            "title",
            "description",
            "duration",
            "total_marks",
            "negative_marking",
            "status",
            "min_atteempts_per_user",
            "category",
        ]

class All_Questions_OF_A_Quizz(serializers.ModelSerializer):
    single_choice_questions = SingleChoiceQuestionSerializer(many=True, read_only=True)
    multiple_choice_questions = MultipleChoiceQuestionSerializer(
        many=True, read_only=True
    )
    true_false_questions = TrueFalseQuestionSerializer(many=True, read_only=True)
    class Meta:
        model = Quiz
        fields = [
            "id",
            "title",
            "single_choice_questions",
            "multiple_choice_questions",
            "true_false_questions",
        ]







#question of a quizz without correct answers


class SingleChoiceQuestionSerializer2(serializers.ModelSerializer):
    category=serializers.StringRelatedField()  # Display category name instead of ID
    class Meta:
        model = SingleChoiceQuestion
        fields = ["id", "text", "marks", "category", "difficulty", "option_a", "option_b", "option_c", "option_d"]
class MultipleChoiceQuestionSerializer2(serializers.ModelSerializer):
    category=serializers.StringRelatedField()  # Display category name instead of ID
    class Meta:
        model = MultipleChoiceQuestion
        fields = ["id", "text", "marks", "category", "difficulty", "option_a", "option_b", "option_c", "option_d"]
class TrueFalseQuestionSerializer2(serializers.ModelSerializer):
    category=serializers.StringRelatedField()  # Display category name instead of ID
    class Meta:
        model = TrueFalseQuestion
        fields = ["id", "text", "marks", "category", "difficulty"]

class All_Questions_OF_A_Quizz_without_Correct_Answers(serializers.ModelSerializer):
    single_choice_questions = SingleChoiceQuestionSerializer2(many=True, read_only=True)
    multiple_choice_questions = MultipleChoiceQuestionSerializer2(
        many=True, read_only=True
    )
    true_false_questions = TrueFalseQuestionSerializer2(many=True, read_only=True)
    class Meta:
        model = Quiz
        fields = [
            "id",
            "title",
            "single_choice_questions",
            "multiple_choice_questions",
            "true_false_questions",
        ]
#Serializer for UserQuizSubmission_Session
class UserQuizSubmission_SessionSerializer(serializers.ModelSerializer):
    submitted_by = serializers.ReadOnlyField(source="submitted_by.username")
    started_at = serializers.DateTimeField(read_only=True)
    submitted_at = serializers.DateTimeField(read_only=True)
    deadline = serializers.DateTimeField(read_only=True)
    time_remaining = serializers.SerializerMethodField(read_only=True)
    completed_time = serializers.FloatField(read_only=True)
    all_qustions=All_Questions_OF_A_Quizz_without_Correct_Answers(read_only=True, source='quiz')
    class Meta:
        model = UserQuizSubmission_Session
        fields = [
            "id",
            "started_at",
            "submitted_by",
            "quiz",
            "user_answer",
            "score",
            "completed_time",
            "submitted_at",
            "time_remaining",
            "deadline",
            'all_qustions'
        ]
        read_only_fields = [ "score","quiz","user_answer"]
    def get_time_remaining(self, obj):
        return obj.time_remaining.total_seconds() 

#seerializer for individual Quizzz
class QuizLeaderBoardSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source="user.username")
    quiz = serializers.ReadOnlyField(source="quiz.title")
    class Meta:
        model = QuizLeaderboard
        fields = ["id", "user", "quiz", "mark", "count", "completed_time"]






#global leaderboard Serializer
class GlobalLeaderboardSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source="user.username")
    class Meta:
        model = GlobalLeaderboard
        fields = ["id", "user", "avg_mark", "avg_completed_time", "total_count"]