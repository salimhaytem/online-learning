from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Avg, Count
from .models import Quiz, Question, Choice, QuizAttempt, Answer
from .forms import QuizForm, QuestionForm, ChoiceFormSet
from courses.models import Enrollment
import json

@login_required
def quiz_list(request, course_slug):
    course = get_object_or_404(Course, slug=course_slug)
    enrollment = get_object_or_404(Enrollment, student=request.user, course=course)
    quizzes = Quiz.objects.filter(course=course, is_active=True)
    
    quiz_data = []
    for quiz in quizzes:
        attempts = QuizAttempt.objects.filter(student=request.user, quiz=quiz)
        best_score = attempts.aggregate(best=models.Max('score'))['best'] or 0
        attempts_count = attempts.count()
        
        quiz_data.append({
            'quiz': quiz,
            'best_score': best_score,
            'attempts_count': attempts_count,
            'can_retake': attempts_count == 0 or best_score < quiz.passing_score
        })
    
    return render(request, 'quizzes/quiz_list.html', {
        'course': course,
        'quiz_data': quiz_data
    })

@login_required
def quiz_detail(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)
    enrollment = get_object_or_404(Enrollment, student=request.user, course=quiz.course)
    
    # Vérifier les tentatives précédentes
    previous_attempts = QuizAttempt.objects.filter(student=request.user, quiz=quiz)
    best_score = previous_attempts.aggregate(best=models.Max('score'))['best'] or 0
    
    can_take_quiz = (
        previous_attempts.count() == 0 or 
        best_score < quiz.passing_score
    )
    
    context = {
        'quiz': quiz,
        'previous_attempts': previous_attempts,
        'best_score': best_score,
        'can_take_quiz': can_take_quiz
    }
    return render(request, 'quizzes/quiz_detail.html', context)

@login_required
def take_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)
    enrollment = get_object_or_404(Enrollment, student=request.user, course=quiz.course)
    
    # Créer une nouvelle tentative
    attempt = QuizAttempt.objects.create(
        student=request.user,
        quiz=quiz
    )
    
    questions = Question.objects.filter(quiz=quiz).prefetch_related('choice_set')
    
    if request.method == 'POST':
        return submit_quiz(request, attempt, questions)
    
    context = {
        'quiz': quiz,
        'questions': questions,
        'attempt': attempt
    }
    return render(request, 'quizzes/take_quiz.html', context)

@login_required
def submit_quiz(request, attempt, questions):
    attempt.completed_at = timezone.now()
    attempt.time_taken = attempt.completed_at - attempt.started_at
    
    total_points = 0
    earned_points = 0
    
    for question in questions:
        total_points += question.points
        
        if question.question_type == 'multiple_choice':
            selected_choice_id = request.POST.get(f'question_{question.id}')
            if selected_choice_id:
                selected_choice = Choice.objects.get(id=selected_choice_id)
                is_correct = selected_choice.is_correct
                if is_correct:
                    earned_points += question.points
                
                Answer.objects.create(
                    attempt=attempt,
                    question=question,
                    selected_choice=selected_choice,
                    is_correct=is_correct
                )
        
        elif question.question_type == 'true_false':
            selected_choice_id = request.POST.get(f'question_{question.id}')
            if selected_choice_id:
                selected_choice = Choice.objects.get(id=selected_choice_id)
                is_correct = selected_choice.is_correct
                if is_correct:
                    earned_points += question.points
                
                Answer.objects.create(
                    attempt=attempt,
                    question=question,
                    selected_choice=selected_choice,
                    is_correct=is_correct
                )
        
        elif question.question_type == 'short_answer':
            text_answer = request.POST.get(f'question_{question.id}', '').strip()
            # Pour les réponses courtes, on peut implémenter une logique de correction automatique
            # ou marquer pour correction manuelle
            Answer.objects.create(
                attempt=attempt,
                question=question,
                text_answer=text_answer,
                is_correct=False  # À corriger manuellement
            )
    
    # Calculer le score
    if total_points > 0:
        score = (earned_points / total_points) * 100
    else:
        score = 0
    
    attempt.score = score
    attempt.passed = score >= attempt.quiz.passing_score
    attempt.save()
    
    return redirect('quiz_result', attempt_id=attempt.id)

@login_required
def quiz_result(request, attempt_id):
    attempt = get_object_or_404(QuizAttempt, id=attempt_id, student=request.user)
    answers = Answer.objects.filter(attempt=attempt).select_related('question', 'selected_choice')
    
    context = {
        'attempt': attempt,
        'answers': answers
    }
    return render(request, 'quizzes/quiz_result.html', context)

@login_required
def create_quiz(request, course_slug):
    course = get_object_or_404(Course, slug=course_slug, instructor=request.user)
    
    if request.method == 'POST':
        form = QuizForm(request.POST)
        if form.is_valid():
            quiz = form.save(commit=False)
            quiz.course = course
            quiz.save()
            messages.success(request, 'Quiz créé avec succès!')
            return redirect('edit_quiz', quiz_id=quiz.id)
    else:
        form = QuizForm()
    
    return render(request, 'quizzes/create_quiz.html', {
        'form': form,
        'course': course
    })

@login_required
def edit_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id, course__instructor=request.user)
    questions = Question.objects.filter(quiz=quiz).prefetch_related('choice_set')
    
    if request.method == 'POST':
        form = QuizForm(request.POST, instance=quiz)
        if form.is_valid():
            form.save()
            messages.success(request, 'Quiz mis à jour!')
            return redirect('edit_quiz', quiz_id=quiz.id)
    else:
        form = QuizForm(instance=quiz)
    
    context = {
        'quiz': quiz,
        'questions': questions,
        'form': form
    }
    return render(request, 'quizzes/edit_quiz.html', context)
