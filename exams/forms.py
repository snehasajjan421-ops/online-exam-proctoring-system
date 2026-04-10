from django import forms
from .models import Exam, Question

class ExamForm(forms.ModelForm):
    class Meta:
        model = Exam
        fields = ['title', 'description', 'duration', 'scheduled_time', 'students']

class QuestionForm(forms.ModelForm):
    options = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 3}),
        help_text='Enter comma-separated options for MCQ questions.',
    )

    class Meta:
        model = Question
        fields = ['question_text', 'question_type', 'options', 'correct_answer']
        widgets = {
            'question_text': forms.Textarea(attrs={'rows': 3}),
            'correct_answer': forms.TextInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk and self.instance.options:
            self.initial['options'] = ', '.join(self.instance.options)

    def clean_options(self):
        options = self.cleaned_data.get('options', '')
        question_type = self.cleaned_data.get('question_type')
        if question_type == 'mcq':
            if not options:
                raise forms.ValidationError('Options are required for MCQ questions.')
            if isinstance(options, str):
                option_list = [opt.strip() for opt in options.split(',') if opt.strip()]
            else:
                option_list = options
            if not option_list:
                raise forms.ValidationError('Please enter at least one option.')
            return option_list
        return []

    def clean(self):
        cleaned_data = super().clean()
        question_type = cleaned_data.get('question_type')
        correct_answer = cleaned_data.get('correct_answer', '').strip()
        options = cleaned_data.get('options')

        if question_type == 'mcq':
            if not correct_answer:
                self.add_error('correct_answer', 'Correct answer is required for MCQ questions.')
            elif options and correct_answer not in options:
                self.add_error('correct_answer', 'Correct answer must match one of the provided options.')
        elif question_type == 'subjective' and not correct_answer:
            self.add_error('correct_answer', 'Correct answer is recommended for subjective questions.')

        return cleaned_data