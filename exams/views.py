from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Exam, Question, ExamSession
from .forms import ExamForm, QuestionForm
from datetime import datetime

@login_required
def exam_list(request):
    if request.user.role == 'student':
        exams = request.user.assigned_exams.all()
    else:
        exams = Exam.objects.all()
    return render(request, 'exams/exam_list.html', {'exams': exams})

@login_required
def student_results(request):
    if request.user.role != 'student':
        messages.error(request, 'Only students can view exam results.')
        return redirect('dashboard')
    sessions = ExamSession.objects.filter(student=request.user).exclude(score__isnull=True).order_by('-end_time')
    return render(request, 'exams/student_results.html', {'sessions': sessions})

@login_required
def exam_detail(request, pk):
    exam = get_object_or_404(Exam, pk=pk)
    session = None
    if request.user.role == 'student':
        session = ExamSession.objects.filter(exam=exam, student=request.user).first()
    can_edit = request.user.role == 'examiner' and exam.created_by == request.user
    return render(request, 'exams/exam_detail.html', {
        'exam': exam,
        'session': session,
        'can_edit': can_edit,
    })

def calculate_score(exam, answers):
    questions = exam.question_set.all()
    total_questions = questions.count()
    if total_questions == 0:
        return {
            'percentage': 0.0,
            'correct': 0,
            'total': 0,
            'details': [],
        }

    correct = 0
    details = []
    for question in questions:
        answer = str(answers.get(str(question.pk), '')).strip()
        correct_answer = question.correct_answer or ''
        is_correct = False
        if question.question_type == 'mcq':
            is_correct = answer == correct_answer
        else:
            if correct_answer:
                is_correct = answer.lower() == correct_answer.strip().lower()
        if is_correct:
            correct += 1
        details.append({
            'question': question,
            'answer': answer,
            'correct_answer': correct_answer,
            'is_correct': is_correct,
        })

    percentage = round((correct / total_questions) * 100, 2)
    return {
        'percentage': percentage,
        'correct': correct,
        'total': total_questions,
        'details': details,
    }

@login_required
def take_exam(request, pk):
    exam = get_object_or_404(Exam, pk=pk)
    if request.user not in exam.students.all():
        messages.error(request, 'You are not assigned to this exam.')
        return redirect('exam_list')
    questions = exam.question_set.all()
    if not questions:
        messages.warning(request, 'No questions are available for this exam yet. Please contact your examiner.')
        return redirect('exam_detail', pk=pk)
    session, created = ExamSession.objects.get_or_create(exam=exam, student=request.user)
    if created:
        session.start_time = datetime.now()
        session.save()
    return render(request, 'exams/take_exam.html', {'exam': exam, 'questions': questions, 'session': session})

@login_required
def add_question(request, pk):
    exam = get_object_or_404(Exam, pk=pk)
    if request.user.role != 'examiner' or exam.created_by != request.user:
        messages.error(request, 'Only the exam creator can add questions.')
        return redirect('exam_detail', pk=pk)

    if request.method == 'POST':
        form = QuestionForm(request.POST)
        if form.is_valid():
            question = form.save(commit=False)
            question.exam = exam
            question.save()
            messages.success(request, 'Question added successfully.')
            return redirect('exam_detail', pk=pk)
    else:
        form = QuestionForm()
    return render(request, 'exams/question_form.html', {'form': form, 'exam': exam})

@login_required
def submit_exam(request, pk):
    exam = get_object_or_404(Exam, pk=pk)
    session = get_object_or_404(ExamSession, exam=exam, student=request.user)
    if request.method == 'POST':
        answers = {}
        for key, value in request.POST.items():
            if key.startswith('question_'):
                qid = key.split('_')[1]
                answers[qid] = value
        session.answers = answers
        session.end_time = datetime.now()
        result = calculate_score(exam, answers)
        session.score = result['percentage']
        session.save()
        messages.success(request, f"Exam submitted successfully. Score: {session.score}%")
        return redirect('exam_result', pk=pk)
    return redirect('take_exam', pk=pk)

@login_required
def exam_result(request, pk):
    exam = get_object_or_404(Exam, pk=pk)
    session = get_object_or_404(ExamSession, exam=exam, student=request.user)
    if session.score is None:
        messages.warning(request, 'The exam result is not available yet.')
        return redirect('exam_detail', pk=pk)
    questions = exam.question_set.all()
    score_detail = calculate_score(exam, session.answers or {})
    return render(request, 'exams/exam_result.html', {
        'exam': exam,
        'session': session,
        'questions': questions,
        'score_detail': score_detail,
    })