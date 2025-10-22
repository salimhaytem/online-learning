from django.urls import path
from . import views

urlpatterns = [
    path('course/<slug:course_slug>/create/', views.create_evaluation, name='create_evaluation'),
    path('course/<slug:course_slug>/', views.evaluation_list, name='evaluation_list'),
]
