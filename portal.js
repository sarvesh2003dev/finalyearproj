/**
 * Student Portal JavaScript
 */

const API_BASE_URL = window.location.origin.includes('localhost') 
    ? 'http://localhost:8000/api' 
    : '/api';

// Check authentication
document.addEventListener('DOMContentLoaded', () => {
    const token = localStorage.getItem('authToken');
    const user = JSON.parse(localStorage.getItem('user') || '{}');
    
    if (!token) {
        window.location.href = 'student-login.html';
        return;
    }
    
    // Set user name
    if (user.username) {
        document.getElementById('studentName').textContent = user.username;
    }
    
    // Load dashboard data
    loadDashboardData();
});

// Show section
function showSection(sectionId) {
    // Hide all sections
    document.querySelectorAll('.portal-section').forEach(section => {
        section.classList.remove('active');
    });
    
    // Show selected section
    document.getElementById(`${sectionId}-section`).classList.add('active');
    
    // Update nav items
    document.querySelectorAll('.portal-nav .nav-item').forEach(item => {
        item.classList.remove('active');
    });
    event.target.closest('.nav-item').classList.add('active');
}

// Load dashboard data
async function loadDashboardData() {
    const token = localStorage.getItem('authToken');
    
    try {
        // Fetch student data
        const response = await fetch(`${API_BASE_URL}/students/dashboard/`, {
            headers: {
                'Authorization': `Token ${token}`
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            updateDashboard(data);
        }
    } catch (error) {
        console.error('Failed to load dashboard:', error);
    }
}

// Update dashboard with data
function updateDashboard(data) {
    // Update stats
    if (data.attendance) {
        document.querySelector('.stat-card:nth-child(1) h3').textContent = `${data.attendance}%`;
    }
    if (data.assignments_completed !== undefined) {
        document.querySelector('.stat-card:nth-child(2) h3').textContent = data.assignments_completed;
    }
    if (data.upcoming_exams !== undefined) {
        document.querySelector('.stat-card:nth-child(3) h3').textContent = data.upcoming_exams;
    }
    if (data.cgpa) {
        document.querySelector('.stat-card:nth-child(4) h3').textContent = data.cgpa;
    }
}

// Logout
function logout() {
    localStorage.removeItem('authToken');
    localStorage.removeItem('user');
    window.location.href = 'student-login.html';
}

// Mobile menu toggle
function toggleMobileMenu() {
    document.querySelector('.portal-sidebar').classList.toggle('open');
}

// Notification click
function showNotifications() {
    // Show notification dropdown
    alert('Notifications feature coming soon!');
}

// User dropdown
function toggleUserDropdown() {
    // Toggle user menu dropdown
    const dropdown = document.querySelector('.user-dropdown-menu');
    if (dropdown) {
        dropdown.classList.toggle('show');
    }
}
