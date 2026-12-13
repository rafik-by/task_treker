from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Task, TaskList, Category
from django.utils import timezone
import datetime

User = get_user_model()

class TaskModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password123')
        self.task_list = TaskList.objects.create(title='Test List', user=self.user)
        self.category = Category.objects.create(name='Test Category', user=self.user)

    def test_task_creation(self):
        task = Task.objects.create(
            title='Test Task',
            description='Test Description',
            task_list=self.task_list,
            category=self.category,
            status='todo',
            priority='medium'
        )
        self.assertEqual(task.title, 'Test Task')
        self.assertEqual(task.status, 'todo')
        self.assertEqual(str(task), 'Test Task')

    def test_task_list_creation(self):
        self.assertEqual(str(self.task_list), 'Test List')

    def test_category_creation(self):
        self.assertEqual(str(self.category), 'Test Category')

    def test_is_past_day(self):
        yesterday = timezone.localdate() - datetime.timedelta(days=1)
        task = Task.objects.create(title='Past Task', due_date=yesterday)
        self.assertTrue(task.is_past_day)

        tomorrow = timezone.localdate() + datetime.timedelta(days=1)
        task2 = Task.objects.create(title='Future Task', due_date=tomorrow)
        self.assertFalse(task2.is_past_day)

class TaskViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='viewuser', password='password123')
        self.client.login(username='viewuser', password='password123')
        self.task_list = TaskList.objects.create(title='View List', user=self.user)
        self.task = Task.objects.create(title='View Task', task_list=self.task_list)

    def test_index_view(self):
        response = self.client.get(reverse('task-list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tasks/task_list.html')

    def test_task_detail_view(self):
        response = self.client.get(reverse('task-detail', args=[self.task.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tasks/task_detail.html')

    def test_task_create_view(self):
        response = self.client.post(reverse('task-create'), {
            'title': 'New Task',
            'status': 'todo',
            'priority': 'medium'
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Task.objects.filter(title='New Task').exists())

    def test_task_update_view(self):
        response = self.client.post(reverse('task-update', args=[self.task.id]), {
            'title': 'Updated Task',
            'status': 'done',
            'priority': 'high'
        })
        self.assertEqual(response.status_code, 302)
        self.task.refresh_from_db()
        self.assertEqual(self.task.title, 'Updated Task')
        self.assertEqual(self.task.status, 'done')

    def test_task_delete_view(self):
        response = self.client.post(reverse('task-delete', args=[self.task.id]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Task.objects.filter(id=self.task.id).exists())




class APITest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='apiuser', password='password123')
        self.client.login(username='apiuser', password='password123')
        self.task = Task.objects.create(title='API Task')

    def test_get_tasks_api(self):
        response = self.client.get('/api/tasks/')
        self.assertEqual(response.status_code, 200)

    def test_get_task_lists_api(self):
        response = self.client.get('/api/task-lists/')
        self.assertEqual(response.status_code, 200)