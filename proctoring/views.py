from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from exams.models import ExamSession
from .models import ProctoringLog

@login_required
def proctoring_dashboard(request, session_id):
    session = get_object_or_404(ExamSession, id=session_id)
    logs = ProctoringLog.objects.filter(session=session).order_by('-timestamp')
    return render(request, 'proctoring/dashboard.html', {'session': session, 'logs': logs})