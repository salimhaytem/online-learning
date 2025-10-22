from django.urls import path
from . import views

urlpatterns = [
    path('course/<slug:course_slug>/', views.quiz_list, name='quiz_list'),
    path('course/<slug:course_slug>/create/', views.create_quiz, name='create_quiz'),
    path('<int:quiz_id>/', views.quiz_detail, name='quiz_detail'),
    path('<int:quiz_id>/take/', views.take_quiz, name='take_quiz'),
    path('<int:quiz_id>/edit/', views.edit_quiz, name='edit_quiz'),
    path('attempt/<int:attempt_id>/result/', views.quiz_result, name='quiz_result'),
]
