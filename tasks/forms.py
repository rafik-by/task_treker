from django import forms
from django.utils import timezone
from .models import Task, TaskList, Category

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

        fields = ['title', 'description', 'task_list', 'status', 'priority', 'due_date', 'due_time', 'image', 'attachment', 'category']

        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Что нужно сделать?'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Детали задачи...'}),
            'task_list': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
            'due_date': forms.DateInput(format='%Y-%m-%d', attrs={'class': 'form-control', 'type': 'date'}),
            
            'due_time': forms.TimeInput(format='%H:%M', attrs={'class': 'form-control', 'type': 'time'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'attachment': forms.FileInput(attrs={'class': 'form-control'}),

            'category': forms.Select(attrs={'class': 'form-select'}),
        }
    def clean_title(self):
        title = self.cleaned_data.get('title')
        if len(title.strip()) < 3:
            raise forms.ValidationError("Название задачи должно содержать хотя бы 3 символа.")
        return title
    
    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields['category'].queryset = Category.objects.filter(user=user).order_by('name')
        if not self.instance.pk:
            self.fields['due_date'].widget.attrs['min'] = timezone.localdate().isoformat()
        self.fields['task_list'].required = False

    def clean(self):
        cleaned_data = super().clean()
        due_date = cleaned_data.get('due_date')
        due_time = cleaned_data.get('due_time')

        if not due_date:
            return cleaned_data

        today = timezone.localdate()
        is_new = self.instance.pk is None
        date_changed = 'due_date' in self.changed_data
        time_changed = 'due_time' in self.changed_data

        if (is_new or date_changed) and due_date < today:
            self.add_error('due_date', 'Нельзя запланировать задачу на прошедшую дату.')
        elif due_date == today and due_time and (is_new or date_changed or time_changed):
            now_time = timezone.localtime().time().replace(second=0, microsecond=0)
            if due_time < now_time:
                self.add_error('due_time', 'Это время сегодня уже прошло. Выберите более позднее время.')

        return cleaned_data

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Например: Учёба, Работа, Личное'
            }),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_name(self):
        name = self.cleaned_data.get('name', '').strip()
        if len(name) < 2:
            raise forms.ValidationError("Название категории должно содержать хотя бы 2 символа.")
        if self.user and Category.objects.filter(user=self.user, name__iexact=name).exists():
            raise forms.ValidationError("У вас уже есть категория с таким названием.")
        return name
