from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg, Count
from django.core.paginator import Paginator
from django.http import JsonResponse
from .models import Course, Category, Lesson, Enrollment, LessonCompletion, Review
from .forms import CourseForm, LessonForm, ReviewForm

def course_list(request):
    courses = Course.objects.filter(is_published=True).select_related('instructor', 'category')
    categories = Category.objects.all()
    
    # Filtres
    category_id = request.GET.get('category')
    difficulty = request.GET.get('difficulty')
    search = request.GET.get('search')
    
    if category_id:
        courses = courses.filter(category_id=category_id)
    if difficulty:
        courses = courses.filter(difficulty_level=difficulty)
    if search:
        courses = courses.filter(
            Q(title__icontains=search) | 
            Q(description__icontains=search) |
            Q(instructor__first_name__icontains=search) |
            Q(instructor__last_name__icontains=search)
        )
    
    # Pagination
    paginator = Paginator(courses, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'categories': categories,
        'current_category': category_id,
        'current_difficulty': difficulty,
        'search_query': search,
    }
    return render(request, 'courses/course_list.html', context)

def course_detail(request, slug):
    course = get_object_or_404(Course, slug=slug, is_published=True)
    lessons = Lesson.objects.filter(course=course).order_by('order')
    reviews = Review.objects.filter(course=course).select_related('student')
    
    is_enrolled = False
    enrollment = None
    
    if request.user.is_authenticated:
        enrollment = Enrollment.objects.filter(student=request.user, course=course).first()
        is_enrolled = enrollment is not None
    
    # Calcul de la note moyenne
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg']
    
    context = {
        'course': course,
        'lessons': lessons,
        'reviews': reviews,
        'is_enrolled': is_enrolled,
        'enrollment': enrollment,
        'avg_rating': avg_rating,
    }
    return render(request, 'courses/course_detail.html', context)

@login_required
def enroll_course(request, slug):
    course = get_object_or_404(Course, slug=slug, is_published=True)
    
    enrollment, created = Enrollment.objects.get_or_create(
        student=request.user,
        course=course
    )
    
    if created:
        messages.success(request, f'Vous êtes maintenant inscrit au cours "{course.title}"!')
    else:
        messages.info(request, 'Vous êtes déjà inscrit à ce cours.')
    
    return redirect('course_detail', slug=slug)

@login_required
def lesson_detail(request, course_slug, lesson_slug):
    course = get_object_or_404(Course, slug=course_slug)
    lesson = get_object_or_404(Lesson, course=course, slug=lesson_slug)
    
    # Vérifier l'inscription
    enrollment = get_object_or_404(Enrollment, student=request.user, course=course)
    
    # Marquer la leçon comme complétée
    completion, created = LessonCompletion.objects.get_or_create(
        enrollment=enrollment,
        lesson=lesson
    )
    
    # Mettre à jour le pourcentage de progression
    total_lessons = Lesson.objects.filter(course=course).count()
    completed_lessons = LessonCompletion.objects.filter(enrollment=enrollment).count()
    progress = int((completed_lessons / total_lessons) * 100) if total_lessons > 0 else 0
    
    enrollment.progress_percentage = progress
    if progress == 100:
        enrollment.completed = True
        enrollment.completion_date = timezone.now()
    enrollment.save()
    
    # Obtenir la leçon suivante et précédente
    lessons = Lesson.objects.filter(course=course).order_by('order')
    current_index = list(lessons).index(lesson)
    
    previous_lesson = lessons[current_index - 1] if current_index > 0 else None
    next_lesson = lessons[current_index + 1] if current_index < len(lessons) - 1 else None
    
    context = {
        'course': course,
        'lesson': lesson,
        'enrollment': enrollment,
        'previous_lesson': previous_lesson,
        'next_lesson': next_lesson,
    }
    return render(request, 'courses/lesson_detail.html', context)

@login_required
def instructor_courses(request):
    if request.user.user_type != 'instructor':
        messages.error(request, 'Accès refusé. Vous devez être formateur.')
        return redirect('dashboard')
    
    courses = Course.objects.filter(instructor=request.user)
    return render(request, 'courses/instructor_courses.html', {'courses': courses})

@login_required
def create_course(request):
    if request.user.user_type != 'instructor':
        messages.error(request, 'Accès refusé. Vous devez être formateur.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES)
        if form.is_valid():
            course = form.save(commit=False)
            course.instructor = request.user
            course.save()
            messages.success(request, 'Cours créé avec succès!')
            return redirect('instructor_courses')
    else:
        form = CourseForm()
    
    return render(request, 'courses/create_course.html', {'form': form})

@login_required
def add_review(request, slug):
    course = get_object_or_404(Course, slug=slug)
    enrollment = get_object_or_404(Enrollment, student=request.user, course=course)
    
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review, created = Review.objects.get_or_create(
                course=course,
                student=request.user,
                defaults={
                    'rating': form.cleaned_data['rating'],
                    'comment': form.cleaned_data['comment']
                }
            )
            if not created:
                review.rating = form.cleaned_data['rating']
                review.comment = form.cleaned_data['comment']
                review.save()
            
            messages.success(request, 'Votre avis a été ajouté!')
            return redirect('course_detail', slug=slug)
    
    return redirect('course_detail', slug=slug)
