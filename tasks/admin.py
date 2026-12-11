from django.contrib import admin
from .models import Task, TaskList

@admin.register(TaskList)
class TaskListAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'created_at')

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'task_list', 'status', 'priority', 'due_date', 'due_time')
    list_filter = ('status', 'priority')
    search_fields = ('title', 'description')
