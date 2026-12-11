from django import forms
from .models import Task, TaskList

class TaskListForm(forms.ModelForm):
    class Meta:
        model = TaskList
        fields = ['title']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Название списка'}),
        }

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task

        fields = ['title', 'description', 'task_list', 'status', 'priority', 'due_date', 'due_time', 'image', 'attachment']

        fields = ['title', 'description', 'task_list', 'status', 'priority', 'due_date', 'category']

        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Что нужно сделать?'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Детали задачи...'}),
            'task_list': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
            'due_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),

            'due_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'attachment': forms.FileInput(attrs={'class': 'form-control'}),

            'category': forms.Select(attrs={'class': 'form-select'}),
        }
    def clean_title(self):
        title = self.cleaned_data.get('title')
        if len(title.strip()) < 3:
            raise forms.ValidationError("Название задачи должно содержать хотя бы 3 символа.")
        return title
