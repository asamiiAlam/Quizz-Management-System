from django.contrib import admin
from django.urls import include, path
from .views import LoginView, RegistrationView

urlpatterns = [
    path('register/', RegistrationView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),

]
     