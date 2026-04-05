/**
 * Admin Panel JavaScript
 */

const API_BASE_URL = window.location.origin.includes('localhost') 
    ? 'http://localhost:8000/api' 
    : '/api';

// Check authentication
document.addEventListener('DOMContentLoaded', () => {
    const token = localStorage.getItem('authToken');
    const user = JSON.parse(localStorage.getItem('user') || '{}');
    
    if (!token) {
        window.location.href = 'admin-login.html';
        return;
    }
    
    // Set admin name
    if (user.username) {
        document.getElementById('adminName').textContent = user.username;
    }
    
    // Load admin dashboard data
    loadAdminDashboard();
});

// Show admin section
function showAdminSection(sectionId) {
    // Hide all sections
    document.querySelectorAll('.portal-section').forEach(section => {
        section.classList.remove('active');
    });
    
    // Show selected section
    document.getElementById(`admin-${sectionId}-section`).classList.add('active');
    
    // Update nav items
    document.querySelectorAll('.portal-nav .nav-item').forEach(item => {
        item.classList.remove('active');
    });
    event.target.closest('.nav-item').classList.add('active');
}

// Load admin dashboard data
async function loadAdminDashboard() {
    const token = localStorage.getItem('authToken');
    
    try {
        // Fetch admin stats
        const response = await fetch(`${API_BASE_URL}/administration/dashboard/`, {
            headers: {
                'Authorization': `Token ${token}`
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            updateAdminDashboard(data);
        }
    } catch (error) {
        console.error('Failed to load admin dashboard:', error);
    }
}

// Update admin dashboard with data
function updateAdminDashboard(data) {
    // Update stats cards
    if (data.total_students) {
        document.querySelector('.stat-card:nth-child(1) h3').textContent = data.total_students.toLocaleString();
    }
    if (data.total_faculty) {
        document.querySelector('.stat-card:nth-child(2) h3').textContent = data.total_faculty;
    }
    if (data.active_projects) {
        document.querySelector('.stat-card:nth-child(3) h3').textContent = data.active_projects;
    }
    if (data.daily_queries) {
        document.querySelector('.stat-card:nth-child(4) h3').textContent = data.daily_queries.toLocaleString();
    }
}

// Logout
function logout() {
    localStorage.removeItem('authToken');
    localStorage.removeItem('user');
    window.location.href = 'student-login.html';
}

// Approve student
async function approveStudent(studentId) {
    const token = localStorage.getItem('authToken');
    
    try {
        const response = await fetch(`${API_BASE_URL}/students/${studentId}/approve/`, {
            method: 'POST',
            headers: {
                'Authorization': `Token ${token}`,
                'Content-Type': 'application/json'
            }
        });
        
        if (response.ok) {
            showNotification('Student approved successfully', 'success');
            loadAdminDashboard();
        } else {
            showNotification('Failed to approve student', 'error');
        }
    } catch (error) {
        console.error('Approval error:', error);
        showNotification('Network error', 'error');
    }
}

// Reject student
async function rejectStudent(studentId) {
    const token = localStorage.getItem('authToken');
    
    try {
        const response = await fetch(`${API_BASE_URL}/students/${studentId}/reject/`, {
            method: 'POST',
            headers: {
                'Authorization': `Token ${token}`,
                'Content-Type': 'application/json'
            }
        });
        
        if (response.ok) {
            showNotification('Student rejected', 'info');
            loadAdminDashboard();
        } else {
            showNotification('Failed to reject student', 'error');
        }
    } catch (error) {
        console.error('Rejection error:', error);
        showNotification('Network error', 'error');
    }
}

// Delete student
async function deleteStudent(studentId) {
    if (!confirm('Are you sure you want to delete this student?')) {
        return;
    }
    
    const token = localStorage.getItem('authToken');
    
    try {
        const response = await fetch(`${API_BASE_URL}/students/${studentId}/`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Token ${token}`
            }
        });
        
        if (response.ok) {
            showNotification('Student deleted successfully', 'success');
            loadAdminDashboard();
        } else {
            showNotification('Failed to delete student', 'error');
        }
    } catch (error) {
        console.error('Delete error:', error);
        showNotification('Network error', 'error');
    }
}

// Notification system
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle'}"></i>
        <span>${message}</span>
    `;
    
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 16px 24px;
        background: ${type === 'success' ? '#10a37f' : type === 'error' ? '#ef4444' : '#3b82f6'};
        color: white;
        border-radius: 8px;
        display: flex;
        align-items: center;
        gap: 12px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        z-index: 10000;
        animation: slideIn 0.3s ease;
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Add animation styles
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
`;
document.head.appendChild(style);
