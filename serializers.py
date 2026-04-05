"""
Students serializers.
"""
from rest_framework import serializers
from apps.students.models import (
    StudentProfile,
    AttendanceRecord,
    Assignment,
    ExamResult,
    FeeRecord,
)


class StudentProfileSerializer(serializers.ModelSerializer):
    """Serializer for StudentProfile model."""
    username = serializers.CharField(source='user.username', read_only=True)
    full_name = serializers.CharField(source='user.get_full_name', read_only=True)
    email = serializers.CharField(source='user.email', read_only=True)
    department_display = serializers.CharField(source='get_department_display', read_only=True)
    year_display = serializers.CharField(source='get_year_display', read_only=True)
    
    class Meta:
        model = StudentProfile
        fields = [
            'id', 'user', 'username', 'full_name', 'email', 'student_id',
            'department', 'department_display', 'year', 'year_display',
            'semester', 'roll_number', 'cgpa', 'phone', 'address',
            'date_of_birth', 'guardian_name', 'guardian_phone',
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class AttendanceRecordSerializer(serializers.ModelSerializer):
    """Serializer for AttendanceRecord model."""
    student_name = serializers.CharField(source='student.user.get_full_name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = AttendanceRecord
        fields = [
            'id', 'student', 'student_name', 'subject', 'date',
            'status', 'status_display', 'remarks', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class AssignmentSerializer(serializers.ModelSerializer):
    """Serializer for Assignment model."""
    student_name = serializers.CharField(source='student.user.get_full_name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Assignment
        fields = [
            'id', 'student', 'student_name', 'title', 'description',
            'subject', 'due_date', 'submitted_date', 'status', 'status_display',
            'marks_obtained', 'total_marks', 'feedback', 'attachment', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class ExamResultSerializer(serializers.ModelSerializer):
    """Serializer for ExamResult model."""
    student_name = serializers.CharField(source='student.user.get_full_name', read_only=True)
    exam_type_display = serializers.CharField(source='get_exam_type_display', read_only=True)
    
    class Meta:
        model = ExamResult
        fields = [
            'id', 'student', 'student_name', 'subject', 'exam_type',
            'exam_type_display', 'marks_obtained', 'total_marks',
            'grade', 'semester', 'exam_date', 'remarks', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'grade']


class FeeRecordSerializer(serializers.ModelSerializer):
    """Serializer for FeeRecord model."""
    student_name = serializers.CharField(source='student.user.get_full_name', read_only=True)
    fee_type_display = serializers.CharField(source='get_fee_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = FeeRecord
        fields = [
            'id', 'student', 'student_name', 'fee_type', 'fee_type_display',
            'amount', 'paid_amount', 'due_date', 'paid_date',
            'status', 'status_display', 'transaction_id', 'remarks', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class StudentDashboardSerializer(serializers.Serializer):
    """Serializer for student dashboard data."""
    attendance = serializers.FloatField()
    assignments_completed = serializers.IntegerField()
    upcoming_exams = serializers.IntegerField()
    cgpa = serializers.FloatField()
    recent_assignments = AssignmentSerializer(many=True)
    attendance_by_subject = serializers.DictField()
