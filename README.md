# College AI Assistant

A Django-based student support platform that combines a structured knowledge base, document intelligence, and project workflows in one deployable application.

## Highlights

- Intelligent FAQ and document matching with TF-IDF and cosine similarity
- REST APIs with authentication, profiles, and role-aware workflows
- Project submissions with duplicate-content checks
- Document processing and multimodal utilities with optional OCR support
- Administration tools for FAQs, knowledge, approvals, and user management
- Docker Compose deployment with PostgreSQL, Redis, Celery, and Nginx support

## Technology

**Backend:** Python, Django, Django REST Framework, Celery  
**AI/NLP:** scikit-learn TF-IDF, cosine similarity, document extraction  
**Data and infrastructure:** PostgreSQL, Redis, Docker, Nginx, Gunicorn  
**Frontend:** HTML, CSS, JavaScript

## Quick start

```bash
git clone https://github.com/sarvesh2003dev/finalyearproj.git
cd finalyearproj
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env  # Windows
python manage.py migrate
python manage.py runserver
```

For the complete Windows and Docker workflows, see [SETUP.md](SETUP.md) and [RUN_WINDOWS.md](RUN_WINDOWS.md).

## Repository layout

```
apps/                 Django applications and domain logic
college_assistant/    Project settings, URLs, Celery, and WSGI
frontend/              Static web interfaces
requirements.txt       Core Python dependencies
requirements-advanced-ocr.txt  Optional OCR dependencies
Dockerfile             Container image
docker-compose.yml     Local multi-service deployment
```

## Configuration and safety

Secrets belong in `.env`; use `.env.example` as the template. Local databases, uploads, logs, model artifacts, virtual environments, and other machine-generated files are intentionally excluded from version control.

## License

See the repository license and project documentation for usage terms.

