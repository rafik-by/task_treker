from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import Task, TaskList
from .forms import TaskForm, TaskListForm
from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from django.http import HttpResponse
from django.views.decorators.http import require_http_methods

class TaskListListView(ListView):
    model = TaskList
    template_name = 'tasks/tasklist_list.html'
    context_object_name = 'task_lists'
    paginate_by = 6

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
    paginate_by = 6
    ordering = ['-created_at']
    def get_queryset(self):
        queryset = super().get_queryset()
        query = self.request.GET.get('q')
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) | Q(description__icontains=query)
            )
        return queryset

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

@require_http_methods(["DELETE"])
def task_delete_htmx(request, pk):
    task = get_object_or_404(Task, pk=pk)
    task.delete()
    return HttpResponse("")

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
