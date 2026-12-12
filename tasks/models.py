from django.db import models
from django.conf import settings
from django.utils import timezone

class TaskList(models.Model):
    title = models.CharField(max_length=100, verbose_name="Название списка")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True, blank=True,
        verbose_name="Пользователь"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.title
    class Meta:
        verbose_name = "Список задач"
        verbose_name_plural = "Списки задач"

class Category(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='categories',
        null=True, blank=True,
        verbose_name="Пользователь"
    )
    name = models.CharField(max_length=50, verbose_name="Название категории")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'name'],
                name='unique_user_category'
            )
        ]

class Task(models.Model):
    STATUS_CHOICES = [
        ('todo', 'К выполнению'),
        ('in_progress', 'В процессе'),
        ('done', 'Выполнено'),
    ]
    PRIORITY_CHOICES = [
        ('low', 'Низкий'),
        ('medium', 'Средний'),
        ('high', 'Высокий'),
    ]
    title = models.CharField(max_length=200, verbose_name="Название задачи")
    description = models.TextField(blank=True, verbose_name="Описание")
    task_list = models.ForeignKey(
        TaskList,
        on_delete=models.SET_NULL,
        related_name='tasks',
        null=True, blank=True,
        verbose_name="Список задач"
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='todo', verbose_name="Статус")
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium', verbose_name="Приоритет")
    due_date = models.DateField(null=True, blank=True, verbose_name="Дедлайн")
    due_time = models.TimeField(null=True, blank=True, verbose_name="Время выполнения")
    image = models.ImageField(upload_to='tasks/images/', null=True, blank=True, verbose_name="Изображение")
    attachment = models.FileField(upload_to='tasks/attachments/', null=True, blank=True, verbose_name="Файл")
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='tasks',
        verbose_name="Категория"
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    @property
    def is_past_day(self):
        return bool(self.due_date and self.due_date < timezone.localdate())
    def __str__(self):
        return self.title
    class Meta:
        verbose_name = "Задача"
        verbose_name_plural = "Задачи"
