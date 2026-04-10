from django.urls import path
from . import views

urlpatterns = [
    path('exams/', views.exam_list, name='exam_list'),
    path('exam/<int:pk>/', views.exam_detail, name='exam_detail'),
    path('exam/<int:pk>/take/', views.take_exam, name='take_exam'),
    path('exam/<int:pk>/submit/', views.submit_exam, name='submit_exam'),
    path('exam/<int:pk>/result/', views.exam_result, name='exam_result'),
    path('exam/<int:pk>/question/add/', views.add_question, name='add_question'),
    path('results/', views.student_results, name='student_results'),
]