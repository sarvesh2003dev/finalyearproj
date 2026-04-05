"""
Students API views.
"""
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.db.models import Avg, Count, Q
from django.utils import timezone

from apps.students.models import (
    StudentProfile,
    AttendanceRecord,
    Assignment,
    ExamResult,
    FeeRecord,
)
from apps.students.serializers import (
    StudentProfileSerializer,
    AttendanceRecordSerializer,
    AssignmentSerializer,
    ExamResultSerializer,
    FeeRecordSerializer,
)


class StudentDashboardAPIView(APIView):
    """API endpoint for student dashboard data."""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get dashboard data for the current student."""
        try:
            student = request.user.student_profile
        except StudentProfile.DoesNotExist:
            return Response(
                {'error': 'Student profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Calculate attendance percentage
        total_classes = AttendanceRecord.objects.filter(student=student).count()
        present_classes = AttendanceRecord.objects.filter(
            student=student, status__in=['present', 'late']
        ).count()
        attendance_pct = (present_classes / total_classes * 100) if total_classes > 0 else 0
        
        # Count completed assignments
        assignments_completed = Assignment.objects.filter(
            student=student, status='submitted'
        ).count()
        
        # Count upcoming exams
        upcoming_exams = ExamResult.objects.filter(
            student=student,
            exam_date__gte=timezone.now().date()
        ).count()
        
        # Get recent assignments
        recent_assignments = Assignment.objects.filter(
            student=student
        ).order_by('-due_date')[:5]
        
        # Get attendance by subject
        subjects = AttendanceRecord.objects.filter(
            student=student
        ).values('subject').distinct()
        
        attendance_by_subject = {}
        for subject in subjects:
            subject_name = subject['subject']
            subject_total = AttendanceRecord.objects.filter(
                student=student, subject=subject_name
            ).count()
            subject_present = AttendanceRecord.objects.filter(
                student=student, subject=subject_name, status__in=['present', 'late']
            ).count()
            attendance_by_subject[subject_name] = round(
                (subject_present / subject_total * 100) if subject_total > 0 else 0, 1
            )
        
        data = {
            'attendance': round(attendance_pct, 1),
            'assignments_completed': assignments_completed,
            'upcoming_exams': upcoming_exams,
            'cgpa': float(student.cgpa),
            'recent_assignments': AssignmentSerializer(recent_assignments, many=True).data,
            'attendance_by_subject': attendance_by_subject,
        }
        
        return Response(data)


class StudentProfileAPIView(APIView):
    """API endpoint for student profile."""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get student profile."""
        try:
            profile = request.user.student_profile
            serializer = StudentProfileSerializer(profile)
            return Response(serializer.data)
        except StudentProfile.DoesNotExist:
            return Response(
                {'error': 'Student profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    def put(self, request):
        """Update student profile."""
        try:
            profile = request.user.student_profile
            serializer = StudentProfileSerializer(profile, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except StudentProfile.DoesNotExist:
            return Response(
                {'error': 'Student profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class AttendanceListAPIView(APIView):
    """API endpoint for listing attendance records."""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get attendance records for the current student."""
        try:
            student = request.user.student_profile
        except StudentProfile.DoesNotExist:
            return Response(
                {'error': 'Student profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        subject = request.query_params.get('subject')
        records = AttendanceRecord.objects.filter(student=student)
        
        if subject:
            records = records.filter(subject=subject)
        
        serializer = AttendanceRecordSerializer(records, many=True)
        return Response(serializer.data)


class AssignmentListAPIView(APIView):
    """API endpoint for listing assignments."""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get assignments for the current student."""
        try:
            student = request.user.student_profile
        except StudentProfile.DoesNotExist:
            return Response(
                {'error': 'Student profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        status_filter = request.query_params.get('status')
        assignments = Assignment.objects.filter(student=student)
        
        if status_filter:
            assignments = assignments.filter(status=status_filter)
        
        serializer = AssignmentSerializer(assignments, many=True)
        return Response(serializer.data)


class AssignmentSubmitAPIView(APIView):
    """API endpoint for submitting assignments."""
    permission_classes = [IsAuthenticated]
    
    def post(self, request, pk):
        """Submit an assignment."""
        try:
            student = request.user.student_profile
            assignment = get_object_or_404(Assignment, pk=pk, student=student)
            
            if assignment.status == 'graded':
                return Response(
                    {'error': 'Cannot submit a graded assignment'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            assignment.status = 'submitted'
            assignment.submitted_date = timezone.now()
            if 'attachment' in request.FILES:
                assignment.attachment = request.FILES['attachment']
            assignment.save()
            
            serializer = AssignmentSerializer(assignment)
            return Response(serializer.data)
        except StudentProfile.DoesNotExist:
            return Response(
                {'error': 'Student profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class ExamResultListAPIView(APIView):
    """API endpoint for listing exam results."""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get exam results for the current student."""
        try:
            student = request.user.student_profile
        except StudentProfile.DoesNotExist:
            return Response(
                {'error': 'Student profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        semester = request.query_params.get('semester')
        results = ExamResult.objects.filter(student=student)
        
        if semester:
            results = results.filter(semester=semester)
        
        serializer = ExamResultSerializer(results, many=True)
        return Response(serializer.data)


class FeeRecordListAPIView(APIView):
    """API endpoint for listing fee records."""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get fee records for the current student."""
        try:
            student = request.user.student_profile
        except StudentProfile.DoesNotExist:
            return Response(
                {'error': 'Student profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        records = FeeRecord.objects.filter(student=student)
        serializer = FeeRecordSerializer(records, many=True)
        return Response(serializer.data)
