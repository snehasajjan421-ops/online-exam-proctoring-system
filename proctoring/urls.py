from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/<int:session_id>/', views.proctoring_dashboard, name='proctoring_dashboard'),
]