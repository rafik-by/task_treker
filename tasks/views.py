from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from .models import Task, TaskList, Category
from .forms import TaskForm, TaskListForm
from django.db.models import Q
from django.shortcuts import get_object_or_404, render, redirect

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

        year = self.request.GET.get('year')
        month = self.request.GET.get('month')

        if year and month:
            year = int(year)
            month = int(month)
        else:
            today = date.today()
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
                    week_data.append({
                        'day': day,
                        'tasks': tasks_by_day.get(day, [])
                    })
                else:
                    week_data.append({
                        'day': 0,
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
        context['today'] = date.today()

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
                Q(title__icontains=query) | Q(description__icontains=query)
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
@require_http_methods(["DELETE"])
def task_delete_htmx(request, pk):
    task = get_object_or_404(Task, pk=pk)
    task.delete()
    return HttpResponse("")

class TaskDetailView(LoginRequiredMixin, DetailView):
    model = Task
    template_name = 'tasks/task_detail.html'

class TaskCreateView(LoginRequiredMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = 'tasks/task_form.html'
    success_url = reverse_lazy('task-list')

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

class TaskDeleteView(LoginRequiredMixin, DeleteView):
    model = Task
    template_name = 'tasks/task_confirm_delete.html'
    success_url = reverse_lazy('task-list')

class CategoryCreateView(LoginRequiredMixin, CreateView):
    model = Category
    fields = ['name']
    template_name = 'tasks/category_form.html'
    success_url = reverse_lazy('task-create')
