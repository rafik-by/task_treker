from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views, api_views
router = DefaultRouter()
router.register(r'tasks', api_views.TaskViewSet)
router.register(r'task-lists', api_views.TaskListViewSet)
urlpatterns = [
    path('api/', include(router.urls)),
    path('lists/', views.TaskListListView.as_view(), name='tasklist-list'),
    path('lists/create/', views.TaskListCreateView.as_view(), name='tasklist-create'),
    path('lists/<int:pk>/edit/', views.TaskListUpdateView.as_view(), name='tasklist-update'),
    path('lists/<int:pk>/delete/', views.TaskListDeleteView.as_view(), name='tasklist-delete'),
    path('', views.TaskListView.as_view(), name='task-list'),
    path('calendar/', views.TaskCalendarView.as_view(), name='task-calendar'),
    path('task/<int:pk>/', views.TaskDetailView.as_view(), name='task-detail'),
    path('task/create/', views.TaskCreateView.as_view(), name='task-create'),
    path('task/<int:pk>/edit/', views.TaskUpdateView.as_view(), name='task-update'),
    path('task/<int:pk>/delete/', views.TaskDeleteView.as_view(), name='task-delete'),
    path('task/<int:pk>/status/', views.task_status_update, name='task-status-update'),
    path('task/<int:pk>/delete-htmx/', views.task_delete_htmx, name='task-delete-htmx'),
    path('category/create/', views.CategoryCreateView.as_view(), name='category-create'),
]

