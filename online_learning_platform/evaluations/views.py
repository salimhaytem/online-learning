from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Evaluation, Criteria, CriteriaEvaluation
from .forms import EvaluationForm
from courses.models import Course, Enrollment

@login_required
def create_evaluation(request, course_slug):
    course = get_object_or_404(Course, slug=course_slug)
    enrollment = get_object_or_404(Enrollment, student=request.user, course=course)
    
    if request.method == 'POST':
        form = EvaluationForm(request.POST)
        if form.is_valid():
            evaluation, created = Evaluation.objects.get_or_create(
                student=request.user,
                course=course,
                defaults={
                    'rating': form.cleaned_data['rating'],
                    'feedback': form.cleaned_data['feedback']
                }
            )
            if not created:
                evaluation.rating = form.cleaned_data['rating']
                evaluation.feedback = form.cleaned_data['feedback']
                evaluation.save()
            
            messages.success(request, 'Évaluation enregistrée avec succès!')
            return redirect('course_detail', slug=course_slug)
    else:
        form = EvaluationForm()
    
    context = {
        'form': form,
        'course': course
    }
    return render(request, 'evaluations/create_evaluation.html', context)

def evaluation_list(request, course_slug):
    course = get_object_or_404(Course, slug=course_slug)
    evaluations = Evaluation.objects.filter(course=course).select_related('student')
    
    context = {
        'course': course,
        'evaluations': evaluations
    }
    return render(request, 'evaluations/evaluation_list.html', context)
