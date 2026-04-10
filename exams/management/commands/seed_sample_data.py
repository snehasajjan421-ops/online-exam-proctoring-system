from django.core.management.base import BaseCommand
from django.utils import timezone
from users.models import User
from exams.models import Exam, Question

class Command(BaseCommand):
    help = 'Seed sample exam data: admin, examiner, student, exam, and questions.'

    def handle(self, *args, **options):
        admin_user, created_admin = User.objects.get_or_create(
            username='admin',
            defaults={'email': 'admin@example.com', 'role': 'admin', 'is_staff': True, 'is_superuser': True}
        )
        if created_admin:
            admin_user.set_password('adminpass')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS('Created admin user admin/adminpass'))
        else:
            self.stdout.write(self.style.WARNING('Admin user already exists'))

        examiner_user, created_examiner = User.objects.get_or_create(
            username='examiner',
            defaults={'email': 'examiner@example.com', 'role': 'examiner'}
        )
        if created_examiner:
            examiner_user.set_password('examinerpass')
            examiner_user.save()
            self.stdout.write(self.style.SUCCESS('Created examiner user examiner/examinerpass'))
        else:
            self.stdout.write(self.style.WARNING('Examiner user already exists'))

        student_user, created_student = User.objects.get_or_create(
            username='student',
            defaults={'email': 'student@example.com', 'role': 'student'}
        )
        if created_student:
            student_user.set_password('studentpass')
            student_user.save()
            self.stdout.write(self.style.SUCCESS('Created student user student/studentpass'))
        else:
            self.stdout.write(self.style.WARNING('Student user already exists'))

        sample_exam, created_exam = Exam.objects.get_or_create(
            title='Sample Math and Science Exam',
            defaults={
                'description': 'A sample exam covering basic math and science questions.',
                'duration': 30,
                'scheduled_time': timezone.now() + timezone.timedelta(days=1),
                'created_by': examiner_user,
            }
        )
        if created_exam:
            sample_exam.students.add(student_user)
            sample_exam.save()
            self.stdout.write(self.style.SUCCESS('Created sample exam and assigned to student'))
        else:
            sample_exam.created_by = examiner_user
            sample_exam.description = 'A sample exam covering basic math and science questions.'
            sample_exam.duration = 30
            sample_exam.scheduled_time = timezone.now() + timezone.timedelta(days=1)
            sample_exam.save()
            sample_exam.students.add(student_user)
            self.stdout.write(self.style.WARNING('Sample exam already exists; updated assignment'))

        questions = [
            {
                'question_text': 'What is 2 + 2?',
                'question_type': 'mcq',
                'options': ['3', '4', '5', '6'],
                'correct_answer': '4',
            },
            {
                'question_text': 'Explain why water expands when it freezes.',
                'question_type': 'subjective',
                'options': None,
                'correct_answer': '',
            },
            {
                'question_text': 'Which planet is known as the Red Planet?',
                'question_type': 'mcq',
                'options': ['Mars', 'Venus', 'Jupiter', 'Saturn'],
                'correct_answer': 'Mars',
            },
        ]

        for data in questions:
            question, created_question = Question.objects.get_or_create(
                exam=sample_exam,
                question_text=data['question_text'],
                defaults={
                    'question_type': data['question_type'],
                    'options': data['options'],
                    'correct_answer': data['correct_answer'],
                }
            )
            if created_question:
                self.stdout.write(self.style.SUCCESS(f"Created question: {data['question_text']}"))
            else:
                question.question_type = data['question_type']
                question.options = data['options']
                question.correct_answer = data['correct_answer']
                question.save()
                self.stdout.write(self.style.WARNING(f"Updated question: {data['question_text']}"))

        self.stdout.write(self.style.SUCCESS('Sample data seeding complete.'))