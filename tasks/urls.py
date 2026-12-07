from django.urls import path
from . import views

urlpatterns = [
    # Маршруты для списков задач
    path('lists/', views.TaskListListView.as_view(), name='tasklist-list'),
    path('lists/create/', views.TaskListCreateView.as_view(), name='tasklist-create'),
    path('lists/<int:pk>/edit/', views.TaskListUpdateView.as_view(), name='tasklist-update'),
    path('lists/<int:pk>/delete/', views.TaskListDeleteView.as_view(), name='tasklist-delete'),

    # Маршруты для задач
    path('', views.TaskListView.as_view(), name='task-list'),
    path('task/<int:pk>/', views.TaskDetailView.as_view(), name='task-detail'),
    path('task/create/', views.TaskCreateView.as_view(), name='task-create'),
    path('task/<int:pk>/edit/', views.TaskUpdateView.as_view(), name='task-update'),
    path('task/<int:pk>/delete/', views.TaskDeleteView.as_view(), name='task-delete'),
]