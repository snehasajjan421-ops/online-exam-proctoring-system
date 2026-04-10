from django.contrib import admin
from .models import Exam, Question, ExamSession

class QuestionInline(admin.TabularInline):
    model = Question
    extra = 1
    fields = ('question_text', 'question_type', 'options', 'correct_answer')

class ExamAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_by', 'scheduled_time', 'duration')
    search_fields = ('title', 'description', 'created_by__username')
    list_filter = ('scheduled_time', 'created_by')
    filter_horizontal = ('students',)
    inlines = [QuestionInline]
    fieldsets = (
        (None, {
            'fields': ('title', 'description', 'duration', 'scheduled_time')
        }),
        ('Assignment', {
            'fields': ('created_by', 'students')
        }),
    )

class QuestionAdmin(admin.ModelAdmin):
    list_display = ('question_text', 'exam', 'question_type', 'correct_answer')
    list_filter = ('question_type', 'exam')
    search_fields = ('question_text', 'exam__title', 'correct_answer')
    fields = ('exam', 'question_text', 'question_type', 'options', 'correct_answer')

class ExamSessionAdmin(admin.ModelAdmin):
    list_display = ('exam', 'student', 'start_time', 'end_time', 'score')
    list_filter = ('exam', 'student')
    search_fields = ('exam__title', 'student__username')

admin.site.register(Exam, ExamAdmin)
admin.site.register(Question, QuestionAdmin)
admin.site.register(ExamSession, ExamSessionAdmin)