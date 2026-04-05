"""
URL configuration for college_assistant project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView
from django.views.static import serve
import os

def serve_frontend(request, path=''):
    """Serve the frontend index.html for all non-API routes."""
    frontend_path = os.path.join(settings.BASE_DIR, 'frontend', 'index.html')
    if os.path.exists(frontend_path):
        with open(frontend_path, 'r') as f:
            from django.http import HttpResponse
            return HttpResponse(f.read(), content_type='text/html')
    from django.http import Http404
    raise Http404("Frontend not found")

urlpatterns = [
    path('admin/', admin.site.urls),
    # API routes
    path('api/auth/', include('apps.authentication.urls')),
    path('api/ai/', include('apps.ai_engine.urls')),
    path('api/projects/', include('apps.projects.urls')),
    path('api/multimodal/', include('apps.multimodal.urls')),
    path('api/students/', include('apps.students.urls')),
    path('api/administration/', include('apps.administration.urls')),
    path('api/systems/', include('apps.college_systems.urls')),
    path('api/documents/', include('apps.documents.urls')),
    # Serve frontend static files
    path('frontend/<path:path>', serve, {
        'document_root': os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'frontend'),
    }),
    # Serve frontend app at root
    path('', serve_frontend),
    path('<path:path>', serve_frontend),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
