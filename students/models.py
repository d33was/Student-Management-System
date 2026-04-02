from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse


class Course(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    credits = models.PositiveIntegerField(default=3)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['title']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('students:course_list')


class Student(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    course = models.ForeignKey(
        Course, on_delete=models.SET_NULL, null=True, blank=True, related_name='students'
    )
    enrollment_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('students:student_detail', kwargs={'pk': self.pk})
