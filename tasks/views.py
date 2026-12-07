from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import Task, TaskList
from .forms import TaskForm, TaskListForm
from django.db.models import Q

class TaskListListView(ListView):
    model = TaskList
    template_name = 'tasks/tasklist_list.html'
    context_object_name = 'task_lists'

class TaskListCreateView(CreateView):
    model = TaskList
    form_class = TaskListForm
    template_name = 'tasks/tasklist_form.html'
    success_url = reverse_lazy('tasklist-list')

class TaskListUpdateView(UpdateView):
    model = TaskList
    form_class = TaskListForm
    template_name = 'tasks/tasklist_form.html'
    success_url = reverse_lazy('tasklist-list')

class TaskListDeleteView(DeleteView):
    model = TaskList
    template_name = 'tasks/tasklist_confirm_delete.html'
    success_url = reverse_lazy('tasklist-list')

class TaskListView(ListView):
    model = Task
    template_name = 'tasks/task_list.html'
    context_object_name = 'tasks'
    ordering = ['-created_at']

    def get_queryset(self):
        queryset = super().get_queryset()
        query = self.request.GET.get('q')

        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) | Q(description__icontains=query)
            )
        return queryset

class TaskDetailView(DetailView):
    model = Task
    template_name = 'tasks/task_detail.html'

class TaskCreateView(CreateView):
    model = Task
    form_class = TaskForm
    template_name = 'tasks/task_form.html'
    success_url = reverse_lazy('task-list')

class TaskUpdateView(UpdateView):
    model = Task
    form_class = TaskForm
    template_name = 'tasks/task_form.html'
    success_url = reverse_lazy('task-list')

class TaskDeleteView(DeleteView):
    model = Task
    template_name = 'tasks/task_confirm_delete.html'
    success_url = reverse_lazy('task-list')