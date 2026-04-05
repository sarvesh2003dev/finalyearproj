"""
Students admin configuration.
"""
from django.contrib import admin
from apps.students.models import (
    StudentProfile,
    AttendanceRecord,
    Assignment,
    ExamResult,
    FeeRecord,
)


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ['student_id', 'user', 'department', 'year', 'semester', 'cgpa', 'is_active']
    list_filter = ['department', 'year', 'semester', 'is_active']
    search_fields = ['student_id', 'user__username', 'user__first_name', 'user__last_name', 'roll_number']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ['student', 'subject', 'date', 'status']
    list_filter = ['status', 'date', 'subject']
    search_fields = ['student__student_id', 'subject']
    date_hierarchy = 'date'


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ['title', 'student', 'subject', 'due_date', 'status', 'marks_obtained']
    list_filter = ['status', 'subject']
    search_fields = ['title', 'student__student_id', 'subject']
    date_hierarchy = 'due_date'


@admin.register(ExamResult)
class ExamResultAdmin(admin.ModelAdmin):
    list_display = ['student', 'subject', 'exam_type', 'marks_obtained', 'total_marks', 'grade', 'exam_date']
    list_filter = ['exam_type', 'semester', 'grade']
    search_fields = ['student__student_id', 'subject']
    date_hierarchy = 'exam_date'


@admin.register(FeeRecord)
class FeeRecordAdmin(admin.ModelAdmin):
    list_display = ['student', 'fee_type', 'amount', 'paid_amount', 'due_date', 'status']
    list_filter = ['fee_type', 'status']
    search_fields = ['student__student_id', 'transaction_id']
    date_hierarchy = 'due_date'
