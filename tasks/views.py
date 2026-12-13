from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from .models import Task, TaskList, Category
from .forms import TaskForm, TaskListForm, CategoryForm
from django.db.models import Q
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.utils import timezone
from django.views.decorators.http import require_POST

def index(request):
    if request.user.is_authenticated:
        return TaskListView.as_view()(request)
    return render(request, 'landing.html')

class TaskListListView(LoginRequiredMixin, ListView):
    model = TaskList
    template_name = 'tasks/tasklist_list.html'
    context_object_name = 'task_lists'
    paginate_by = 6

class TaskListCreateView(LoginRequiredMixin, CreateView):
    model = TaskList
    form_class = TaskListForm
    template_name = 'tasks/tasklist_form.html'
    success_url = reverse_lazy('tasklist-list')

class TaskListUpdateView(LoginRequiredMixin, UpdateView):
    model = TaskList
    form_class = TaskListForm
    template_name = 'tasks/tasklist_form.html'
    success_url = reverse_lazy('tasklist-list')

class TaskListDeleteView(LoginRequiredMixin, DeleteView):
    model = TaskList
    template_name = 'tasks/tasklist_confirm_delete.html'
    success_url = reverse_lazy('tasklist-list')

from django.shortcuts import get_object_or_404, render
from django.http import HttpResponse
from django.views.decorators.http import require_http_methods

import calendar
from datetime import date, datetime, timedelta

class TaskCalendarView(LoginRequiredMixin, ListView):
    model = Task
    template_name = 'tasks/task_calendar.html'
    context_object_name = 'tasks'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.localdate()

        year = self.request.GET.get('year')
        month = self.request.GET.get('month')

        if year and month:
            year = int(year)
            month = int(month)
        else:
            year = today.year
            month = today.month

        cal = calendar.Calendar(firstweekday=0)
        month_days = cal.monthdayscalendar(year, month)

        tasks_in_month = Task.objects.filter(
            due_date__year=year,
            due_date__month=month
        ).order_by('due_date', 'due_time')

        tasks_by_day = {}
        for task in tasks_in_month:
            day = task.due_date.day
            if day not in tasks_by_day:
                tasks_by_day[day] = []
            tasks_by_day[day].append(task)

        calendar_data = []
        for week in month_days:
            week_data = []
            for day in week:
                if day != 0:
                    current_date = date(year, month, day)
                    week_data.append({
                        'day': day,
                        'date': current_date,
                        'is_past': current_date < today,
                        'is_today': current_date == today,
                        'tasks': tasks_by_day.get(day, [])
                    })
                else:
                    week_data.append({
                        'day': 0,
                        'date': None,
                        'is_past': False,
                        'is_today': False,
                        'tasks': []
                    })
            calendar_data.append(week_data)

        context['year'] = year
        context['month'] = month
        from django.utils import formats
        d = date(year, month, 1)
        context['month_name'] = formats.date_format(d, "F")
        context['calendar_data'] = calendar_data

        prev_month = date(year, month, 1) - timedelta(days=1)
        next_month = date(year, month, 28) + timedelta(days=5)
        next_month = date(next_month.year, next_month.month, 1)

        context['prev_month'] = prev_month
        context['next_month'] = next_month
        context['today'] = today

        return context

class TaskListView(LoginRequiredMixin, ListView):
    model = Task
    template_name = 'tasks/task_list.html'
    context_object_name = 'tasks'
    ordering = ['-created_at']
    paginate_by = 6

    def get_queryset(self):
        queryset = super().get_queryset()
        query = self.request.GET.get('q')

        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) | Q(description__icontains=query)| Q(category__name__icontains=query)
            )
        return queryset

from django.contrib.auth.decorators import login_required

@login_required
@require_http_methods(["PATCH"])
def task_status_update(request, pk):
    task = get_object_or_404(Task, pk=pk)
    from django.http import QueryDict
    patch_data = QueryDict(request.body)
    status = patch_data.get('status')
    if status:
        task.status = status
        task.save()
    return render(request, 'tasks/partials/task_card.html', {'task': task})

@login_required
@require_POST
def task_toggle_status(request, pk):
    task = get_object_or_404(Task, pk=pk)
    task.status = 'todo' if task.status == 'done' else 'done'
    task.save(update_fields=['status', 'updated_at'])
    next_url = request.POST.get('next')
    return redirect(next_url) if next_url else redirect('task-calendar')

@login_required
@require_http_methods(["DELETE"])
def task_delete_htmx(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if task.is_past_day:
        return HttpResponse("Нельзя удалить задачу за прошедший день.", status=403)
    task.delete()
    return HttpResponse("")

@login_required
@require_POST
def remove_task_from_list(request, pk):
    task = get_object_or_404(Task, pk=pk)
    task.task_list = None
    task.save(update_fields=['task_list'])
    messages.success(request, f'Задача «{task.title}» перемещена во Входящие.')
    return redirect('tasklist-list')

class TaskDetailView(LoginRequiredMixin, DetailView):
    model = Task
    template_name = 'tasks/task_detail.html'

class TaskCreateView(LoginRequiredMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = 'tasks/task_form.html'
    success_url = reverse_lazy('task-list')

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        due_date_str = request.GET.get('due_date')
        if due_date_str:
            try:
                if date.fromisoformat(due_date_str) < timezone.localdate():
                    messages.error(request, 'Нельзя добавлять задачи в прошедшие дни.')
                    return redirect('task-calendar')
            except ValueError:
                pass
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def get_initial(self):
        initial = super().get_initial()
        due_date = self.request.GET.get('due_date')
        if due_date:
            initial['due_date'] = due_date
        return initial

class TaskUpdateView(LoginRequiredMixin, UpdateView):
    model = Task
    form_class = TaskForm
    template_name = 'tasks/task_form.html'
    success_url = reverse_lazy('task-list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

class TaskDeleteView(LoginRequiredMixin, DeleteView):
    model = Task
    template_name = 'tasks/task_confirm_delete.html'
    success_url = reverse_lazy('task-list')
    
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if self.get_object().is_past_day:
            messages.error(request, 'Нельзя удалить задачу за прошедший день.')
            return redirect('task-calendar')
        return super().dispatch(request, *args, **kwargs)

class CategoryListView(LoginRequiredMixin, ListView):
    model = Category
    template_name = 'tasks/category_list.html'
    context_object_name = 'categories'

    def get_queryset(self):
        return Category.objects.filter(user=self.request.user).order_by('name')


class CategoryCreateView(LoginRequiredMixin, CreateView):
    model = Category
    form_class = CategoryForm
    template_name = 'tasks/category_form.html'
    success_url = reverse_lazy('category-list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, f'Категория «{form.instance.name}» создана.')
        return super().form_valid(form)

    def get_success_url(self):
        next_url = self.request.GET.get('next') or self.request.POST.get('next')
        return next_url or super().get_success_url()


class CategoryDeleteView(LoginRequiredMixin, DeleteView):
    model = Category
    success_url = reverse_lazy('category-list')

    def get_queryset(self):
        return Category.objects.filter(user=self.request.user)
