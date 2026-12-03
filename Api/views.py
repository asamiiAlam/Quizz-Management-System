from django.utils import timezone

from django.shortcuts import render
from rest_framework import serializers

from .models import MultipleChoiceQuestion, MultipleChoiceQuestion, Quiz, QuizLeaderboard, SingleChoiceQuestion, TrueFalseQuestion, UserQuizSubmission_Session
from .serializers import All_Questions_OF_A_Quizz, GlobalLeaderboardSerializer, MultipleChoiceQuestionSerializer2, QuizSerializer, QuizSerializer_Without_Questions, SingleChoiceQuestionSerializer,MultipleChoiceQuestionSerializer, SingleChoiceQuestionSerializer2, TrueFalseQuestionSerializer, TrueFalseQuestionSerializer2, UserQuizSubmission_SessionSerializer

#import ListCreateAPIView
from rest_framework.generics import CreateAPIView, ListAPIView, ListCreateAPIView
# Create your views here.
#quizz view
from .permissions import IsAdmin, Question_Creation_Permission, QuizzPermission
#import ISAuthenticated
from rest_framework.permissions import IsAuthenticated
#pagination kelash


class QuizView(CreateAPIView):
    queryset = Quiz.objects.all()
    serializer_class = QuizSerializer
    permission_classes = [IsAdmin] 
   
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class Get_ALL_QUizzes(ListAPIView):
    queryset = Quiz.objects.all()
    serializer_class =QuizSerializer_Without_Questions
    permission_classes = [IsAdmin]
    filterset_fields = ['status', 'category','created_by'] 
    search_fields = ['title', 'description','category__name','created_by__username']  # Allow searching by title and description

class ALL_Quesions_Of_A_Quiz(ListAPIView):
    serializer_class = All_Questions_OF_A_Quizz
    permission_classes = [IsAdmin]
    filterset_fields = ['single_choice_questions__category', 'multiple_choice_questions__category', 'true_false_questions__category']  # Allow filtering by question categories

    def get_queryset(self):
        quiz_id = self.kwargs['pk']
        return Quiz.objects.filter(id=quiz_id)
from rest_framework.generics import RetrieveUpdateDestroyAPIView
class QuizDetailView(RetrieveUpdateDestroyAPIView):
    queryset = Quiz.objects.all()
    serializer_class = QuizSerializer
    permission_classes = [QuizzPermission]
     # Use the custom permission class

class Create_Single_Choice_Question_View(ListCreateAPIView):
    queryset = SingleChoiceQuestion.objects.all()
    serializer_class = SingleChoiceQuestionSerializer
    permission_classes = [Question_Creation_Permission,IsAuthenticated]
    filterset_fields = ['category', 'difficulty']  # Only admins can create questions

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class Create_Single_Choice_Question_View_Detail(RetrieveUpdateDestroyAPIView):
    queryset = SingleChoiceQuestion.objects.all()
    serializer_class = SingleChoiceQuestionSerializer
    permission_classes = [Question_Creation_Permission,IsAuthenticated]  # Only admins can create questions

    def perform_destroy(self, instance):
        if instance.quizzes.exists():
            raise serializers.ValidationError("Cannot delete question as it is associated with a quiz.")
        instance.delete()

class Create_Multiple_Choice_Question_View(ListCreateAPIView):
    queryset = MultipleChoiceQuestion.objects.all()
    serializer_class = MultipleChoiceQuestionSerializer
    permission_classes = [Question_Creation_Permission,IsAuthenticated]
    filterset_fields = ['category', 'difficulty']  # Only admins can create questions

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class Create_Multiple_Choice_Question_View_Detail(RetrieveUpdateDestroyAPIView):
    queryset = MultipleChoiceQuestion.objects.all()
    serializer_class = MultipleChoiceQuestionSerializer
    permission_classes = [Question_Creation_Permission,IsAuthenticated]  # Only admins can create questions

    def perform_destroy(self, instance):
        if instance.quizzes.exists():
            raise serializers.ValidationError("Cannot delete question as it is associated with a quiz.")
        instance.delete()

class Create_True_False_Question_View(ListCreateAPIView):
    queryset = TrueFalseQuestion.objects.all()
    serializer_class = TrueFalseQuestionSerializer
    permission_classes = [Question_Creation_Permission,IsAuthenticated]  # Only admins can create questions

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
class Create_True_False_Question_View_Detail(RetrieveUpdateDestroyAPIView):
    queryset = TrueFalseQuestion.objects.all()
    serializer_class = TrueFalseQuestionSerializer
    permission_classes = [Question_Creation_Permission,IsAuthenticated]  # Only admins can create questions

    def perform_destroy(self, instance):
        if instance.quizzes.exists():
            raise serializers.ValidationError("Cannot delete question as it is associated with a quiz.")
        instance.delete()

from rest_framework.permissions import IsAuthenticated

from rest_framework.views import APIView, Response
class UserQuizSubmission_Session_View(APIView):
    queryset = UserQuizSubmission_Session.objects.all()
    serializer_class = UserQuizSubmission_SessionSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        quiz_id = self.kwargs.get('pk')
        user = request.user

        # Check if the quiz exists
        try:
            quiz = Quiz.objects.get(id=quiz_id)
        except Quiz.DoesNotExist:
            return Response({"error": "Quiz not found."}, status=404)

        if quiz.time_started is False:
            return Response({"error": "Quiz has not started yet."}, status=400)
        if quiz.time_ended is True:
            return Response({"error": "Quiz has already ended."}, status=400)
        # Check if the user has already submitted for this quiz and submit limit is exceeded
        count=UserQuizSubmission_Session.objects.filter(submitted_by=user, quiz=quiz, submitted_at__isnull=False).count()
        if count>=quiz.min_atteempts_per_user:
            return Response({"error": "You have exceeded the maximum number of attempts for this quiz."}, status=400)


        #Returning previous session if it exists and not expired
        
        submission_session = UserQuizSubmission_Session.objects.filter(submitted_by=user, quiz=quiz, submitted_at__isnull=True).order_by('-started_at').first()
        if submission_session and not  submission_session.is_expired():
                serializer = self.serializer_class(submission_session)
                return Response(serializer.data, status=200)
            
        submission_session = UserQuizSubmission_Session.objects.create(
                submitted_by=user,
                quiz=quiz,
                started_at=timezone.now())
                
        
        serializer = self.serializer_class(submission_session)
        return Response(serializer.data, status=201)

#import atomic
from django.db import transaction
from django.shortcuts import get_object_or_404

class Final_Submit_With_Answer_View(APIView):


    queryset = UserQuizSubmission_Session.objects.all()
    serializer_class = UserQuizSubmission_SessionSerializer 
    permission_classes = [IsAuthenticated]
    
    def calculate_score(self, quiz, user_answers):

        correct_answers = quiz.answer_key.answers

        correct_count = 0
        incorrect_count = 0
        unanswered_count = 0

        total_marks = 0
        obtained_marks = 0

        marks_per_question = {}

        # Negative marking: deduction for each wrong answer
        negative_penalty = 1.25 if quiz.negative_marking else 0

        question_types = [
            ("single_choice", "correct_answer"),
            ("multiple_choice", "correct_answers"),
            ("true_false", "correct_answer")
        ]

        for question_type, answer_key in question_types:

            correct_questions = correct_answers.get(question_type, {})
            submitted_questions = user_answers.get(question_type, {})

            for question_id, data in correct_questions.items():

                correct_answer = data[answer_key]
                marks = data["marks"]

                total_marks += marks

                marks_per_question[question_id] = marks

                user_answer = submitted_questions.get(question_id)

                # Check unanswered questions
                if user_answer is None or user_answer == "" or user_answer == []:
                    unanswered_count += 1
                    continue

                # Compare multiple choice answers without considering order
                if question_type == "multiple_choice":
                    is_correct = (
                        isinstance(user_answer, list)
                        and set(user_answer) == set(correct_answer)
                    )
                else:
                    is_correct = user_answer == correct_answer

                if is_correct:
                    correct_count += 1
                    obtained_marks += marks

                else:
                    incorrect_count += 1
                    obtained_marks -= negative_penalty

        # Prevent negative final scores
        obtained_marks = max(0, obtained_marks)

        # Calculate percentage
        percentage = (
            (obtained_marks / total_marks) * 100
            if total_marks > 0 else 0
        )

        # Check pass percentage
        pass_percentage = quiz.pass_percentage

        result = (
            "Pass" if percentage >= pass_percentage else "Fail"
        )

        return {
            "total_questions": sum(
                len(correct_answers.get(qtype, {}))
                for qtype, _ in question_types
            ),
            "marks_per_question": marks_per_question,
            "correct_answers": correct_count,
            "incorrect_answers": incorrect_count,
            "unanswered": unanswered_count,
            "negative_marks": incorrect_count * negative_penalty,
            "total_marks": total_marks,
            "obtained_marks": obtained_marks,
            "percentage": round(percentage, 2),
            "pass_percentage": pass_percentage,
            "result": result
        }


    @transaction.atomic
    def post(self, request, *args, **kwargs):
        quiz_id = self.kwargs.get('pk')
        user = request.user
        session_id=self.kwargs.get('session_id')
        # Check if the quiz exists
        try:
            quiz = Quiz.objects.get(id=quiz_id)
        except Quiz.DoesNotExist:
            return Response({"error": "Quiz not found."}, status=404)
        if quiz.time_started is False:
            return Response({"error": "Quiz has not started yet."}, status=400)
        if quiz.time_ended is True:
            return Response({"error": "Quiz has already ended."}, status=400)


        #already having a submission session for this quiz and submitted_at is null means the user has an active session
        count=UserQuizSubmission_Session.objects.filter(submitted_by=user, quiz=quiz, submitted_at__isnull=False).count()
        if count>=quiz.min_atteempts_per_user:
            return Response({"error": "You have exceeded the maximum number of attempts for this quiz."}, status=400)
        

            

        # Check if the user has an active submission session for this quiz
        submission_session = get_object_or_404(UserQuizSubmission_Session.objects.select_for_update(),
                                               id=session_id,submitted_by=user,quiz=quiz)
        if submission_session.submitted_at is not None:
                return Response({"error": "This quiz has already been submitted."},
                status=400
         )
        # Check if the submission session has expired
        if submission_session.is_expired():
            return Response({"error": "The submission session has expired."}, status=400)

        # Update the user's answers and mark the submission as completed
        user_answers = request.data.get("user_answer", {})

        if not isinstance(user_answers, dict):
         return Response({"error": "Invalid answer format."}, status=400)

        evaluation = self.calculate_score(quiz, user_answers)

        submission_session.user_answer = user_answers
        submission_session.score = evaluation["obtained_marks"]
        submission_session.submitted_at = timezone.now()
        submission_session.answer_metadata =evaluation

        submission_session.save()
        return Response({
            "message": "Quiz submitted successfully.",
            "session_id": submission_session.id,
            "evaluation": evaluation
        }, status=200)

class See_All_Correct_Answers(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        quiz_id = self.kwargs.get('pk')
        session_id = self.kwargs.get('session_id')
        user = request.user

        # Check if the quiz exists
        try:
            quiz = Quiz.objects.get(id=quiz_id)
        except Quiz.DoesNotExist:
            return Response({"error": "Quiz not found."}, status=404)

        # Check if the user has submitted for this quiz
        submission_session = UserQuizSubmission_Session.objects.filter(
            submitted_by=user, quiz=quiz, submitted_at__isnull=False, id=session_id
        ).first()

        if not submission_session:
            return Response({"error": "You have not submitted this quiz yet."}, status=400)
        #return the user answerrs
        submission_session_data = UserQuizSubmission_SessionSerializer(submission_session).data
        user_answers = submission_session_data.get("user_answer", {})


        correct_answers = quiz.answer_key.answers

        return Response({
            "quiz_title": quiz.title,
            "correct_answers": correct_answers,
            "user_answers": user_answers
        }, status=200)







from .serializers import QuizLeaderBoardSerializer
class QuizLeaderBoardView(ListAPIView):
    serializer_class = QuizLeaderBoardSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        quiz_id = self.kwargs.get('pk')
        return QuizLeaderboard.objects.filter(quiz__id=quiz_id)

from .models import GlobalLeaderboard
class Get_GLobal_Leadersboard(ListAPIView):
    serializer_class = GlobalLeaderboardSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return GlobalLeaderboard.objects.all()




#get all single choice questions
class Get_All_Single_Choice_Questions(ListAPIView):
    queryset = SingleChoiceQuestion.objects.all()
    serializer_class = SingleChoiceQuestionSerializer2 
    permission_classes = [IsAuthenticated]
    filterset_fields = ['category', 'created_by'] 
    search_fields = ['category__name','created_by__username']  # Allow searching by title and description

#get all multiple choice questions
class Get_All_Multiple_Choice_Questions(ListAPIView):
    queryset = MultipleChoiceQuestion.objects.all()
    serializer_class = MultipleChoiceQuestionSerializer2
    permission_classes = [IsAuthenticated]
    filterset_fields = ['category', 'created_by']  # Allow filtering by category and created_by
#GEt all True False Questions
class Get_All_True_False_Questions(ListAPIView):
    queryset = TrueFalseQuestion.objects.all()
    serializer_class = TrueFalseQuestionSerializer2
    permission_classes = [IsAuthenticated]
    filterset_fields = ['category', 'created_by']
