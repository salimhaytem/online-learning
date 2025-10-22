from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from .forms import UserRegistrationForm, UserUpdateForm, ProfileUpdateForm
from .models import User, Profile
from courses.models import Course, Enrollment

def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                user = form.save()
                Profile.objects.create(user=user)
                login(request, user)
                messages.success(request, 'Inscription réussie!')
                return redirect('dashboard')
    else:
        form = UserRegistrationForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def dashboard(request):
    user = request.user
    context = {}
    
    if user.user_type == 'instructor':
        context['courses'] = Course.objects.filter(instructor=user)
        context['total_students'] = Enrollment.objects.filter(course__instructor=user).count()
    elif user.user_type == 'student':
        context['enrollments'] = Enrollment.objects.filter(student=user).select_related('course')
        context['completed_courses'] = Enrollment.objects.filter(student=user, completed=True).count()
    
    return render(request, 'accounts/dashboard.html', context)

@login_required
def profile(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, request.FILES, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, instance=profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Profil mis à jour avec succès!')
            return redirect('profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=profile)
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form
    }
    return render(request, 'accounts/profile.html', context)

def instructor_list(request):
    instructors = User.objects.filter(user_type='instructor')
    return render(request, 'accounts/instructor_list.html', {'instructors': instructors})

def instructor_detail(request, instructor_id):
    instructor = get_object_or_404(User, id=instructor_id, user_type='instructor')
    courses = Course.objects.filter(instructor=instructor)
    return render(request, 'accounts/instructor_detail.html', {
        'instructor': instructor,
        'courses': courses
    })
