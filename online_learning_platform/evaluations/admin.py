from django.contrib import admin
from .models import Evaluation, Criteria, CriteriaEvaluation

@admin.register(Evaluation)
class EvaluationAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'rating', 'created_at')
    list_filter = ('rating', 'evaluation_type', 'created_at')
    search_fields = ('student__username', 'course__title')

@admin.register(Criteria)
class CriteriaAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')

@admin.register(CriteriaEvaluation)
class CriteriaEvaluationAdmin(admin.ModelAdmin):
    list_display = ('evaluation', 'criteria', 'score')
