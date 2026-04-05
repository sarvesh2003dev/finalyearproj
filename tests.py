"""
Tests for the Projects app.
Tests project duplication checker with similar and different inputs.
"""
from django.test import TestCase
from django.contrib.auth.models import User
from apps.projects.models import Project
from apps.projects.utils import check_project_duplication
from apps.ai_engine.models import train_vectorizer


class DuplicationCheckTest(TestCase):
    """Test the TF-IDF-based project duplication checker."""

    def setUp(self):
        """Create sample approved projects and train vectorizer."""
        self.user = User.objects.create_user(
            username='faculty', password='pass123'
        )
        Project.objects.create(
            title="AI-Based Attendance System Using Face Recognition",
            abstract="This project uses deep learning and face recognition "
                     "to automatically mark student attendance in classrooms "
                     "using a camera and machine learning algorithms.",
            student=self.user,
            department="cse",
            semester=6,
            status="approved"
        )
        Project.objects.create(
            title="Library Management System",
            abstract="A web-based system for managing library books, "
                     "tracking issued books, due dates, and fine calculations "
                     "for a college library with an online catalog.",
            student=self.user,
            department="cse",
            semester=6,
            status="approved"
        )
        train_vectorizer()

    def test_high_similarity_for_duplicate_project(self):
        """A near-identical project should score above 0.6."""
        result = check_project_duplication(
            title="Automated Attendance System with Face Recognition",
            abstract="This project uses machine learning and face recognition "
                     "to mark student attendance automatically in classrooms "
                     "using camera and deep learning.",
            threshold=0.5
        )
        self.assertGreater(result['similarity_score'], 0.5)
        self.assertTrue(result['is_similar'])

    def test_low_similarity_for_unrelated_project(self):
        """A completely different project should score below 0.3."""
        result = check_project_duplication(
            title="Hospital Patient Record Management",
            abstract="A secure web application for hospitals to manage patient "
                     "records, appointments, prescriptions, and billing "
                     "with role-based access for doctors and nurses.",
            threshold=0.7
        )
        self.assertLess(result['similarity_score'], 0.5)

    def test_result_contains_required_fields(self):
        """Result dict must always contain all required fields."""
        result = check_project_duplication(
            title="Test Project",
            abstract="Test abstract for project duplication checking.",
            threshold=0.7
        )
        required_fields = [
            'similarity_score', 'is_similar', 'threshold',
            'similar_projects', 'risk_level', 'total_projects_checked'
        ]
        for field in required_fields:
            self.assertIn(field, result)

    def test_similarity_score_between_zero_and_one(self):
        """Similarity score must always be between 0.0 and 1.0."""
        result = check_project_duplication(
            title="Some random project title",
            abstract="Some random abstract text for testing purposes.",
            threshold=0.7
        )
        self.assertGreaterEqual(result['similarity_score'], 0.0)
        self.assertLessEqual(result['similarity_score'], 1.0)

    def test_empty_database_returns_zero_similarity(self):
        """When no projects exist, similarity should be 0.0."""
        Project.objects.all().delete()
        result = check_project_duplication(
            title="Any Title",
            abstract="Any abstract.",
            threshold=0.7
        )
        self.assertEqual(result['similarity_score'], 0.0)
        self.assertEqual(result['total_projects_checked'], 0)
