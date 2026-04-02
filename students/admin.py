from django.contrib import admin
from .models import Course, Student


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['title', 'credits', 'student_count', 'created_at']
    search_fields = ['title', 'description']

    def student_count(self, obj):
        return obj.students.count()
    student_count.short_description = 'Students'


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'course', 'enrollment_date', 'created_at']
    list_filter = ['course', 'enrollment_date']
    search_fields = ['name', 'email']
    date_hierarchy = 'enrollment_date'
    ordering = ['name']
