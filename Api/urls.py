
from django.contrib import admin
from django.urls import include, path

from .views import ALL_Quesions_Of_A_Quiz, Create_Multiple_Choice_Question_View, Create_Multiple_Choice_Question_View, Create_Multiple_Choice_Question_View_Detail, Create_True_False_Question_View, Create_True_False_Question_View_Detail, Final_Submit_With_Answer_View, Get_ALL_QUizzes, Get_All_Multiple_Choice_Questions, Get_All_Single_Choice_Questions, Get_All_True_False_Questions, Get_GLobal_Leadersboard, QuizDetailView, QuizLeaderBoardView, QuizView,Create_Single_Choice_Question_View, Create_Single_Choice_Question_View_Detail, See_All_Correct_Answers, UserQuizSubmission_Session_View
Final_Submit_With_Answer_View,UserQuizSubmission_Session_View

urlpatterns = [
path('quizzes/', QuizView.as_view(), name='quiz-list'),
path('quizzes/all/', Get_ALL_QUizzes.as_view(), name='quiz-list-all'),
path('quizz/<int:pk>/questions/', ALL_Quesions_Of_A_Quiz.as_view(), name='quiz-questions'),
path('quizzes/<int:pk>/', QuizDetailView.as_view(), name='quiz-detail'),
path('single-choice-questions/create/', Create_Single_Choice_Question_View.as_view(), name='create-single-choice-question'),
path('single-choice-questions/<int:pk>/', Create_Single_Choice_Question_View_Detail.as_view(), name='single-choice-question-detail'),
path('multiple-choice-questions/create/', Create_Multiple_Choice_Question_View.as_view(), name='create-multiple-choice-question'),
path('multiple-choice-questions/<int:pk>/', Create_Multiple_Choice_Question_View_Detail.as_view(), name='multiple-choice-question-detail'),
path('true-false-questions/create/', Create_True_False_Question_View.as_view(), name='create-true-false-question'),
path('true-false-questions/<int:pk>/', Create_True_False_Question_View_Detail.as_view(), name='true-false-question-detail'),    
path(
    'quizzes/<int:pk>/start/',
    UserQuizSubmission_Session_View.as_view()
),
path(
    'create_session/<int:pk>/',
    UserQuizSubmission_Session_View.as_view(),name='create-session'
),
path(
    'quizzes/<int:pk>/submit/<int:session_id>/',
    Final_Submit_With_Answer_View.as_view(),name='final-submit'
),
path('get_correct_answers/<int:pk>/<int:session_id>/', See_All_Correct_Answers.as_view(), name='get-correct-answers'),
path('leaderboard/<int:pk>/', QuizLeaderBoardView.as_view(), name='quiz-leaderboard'),
path('global-leaderboard/', Get_GLobal_Leadersboard.as_view(), name='global-leaderboard'),


#get all single choice questions
path('single-choice-questions/', Get_All_Single_Choice_Questions.as_view(), name='single-choice-question-list'),
#get all multiple choice questions
path('multiple-choice-questions/', Get_All_Multiple_Choice_Questions.as_view(), name='multiple-choice-question-list'),
#get all true false questions
path('true-false-questions/', Get_All_True_False_Questions.as_view(), name='true-false-question-list'),


]

