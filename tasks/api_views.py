from rest_framework import viewsets
from .models import Task, TaskList
from .serializers import TaskSerializer, TaskListSerializer

class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all().order_by('-created_at')
    serializer_class = TaskSerializer

class TaskListViewSet(viewsets.ModelViewSet):
    queryset = TaskList.objects.all().order_by('-created_at')
    serializer_class = TaskListSerializer
