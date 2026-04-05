"""
Project utilities for TF-IDF-based duplication checking.
"""
import os
import pickle
import logging
import numpy as np
from typing import Dict, List, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from django.conf import settings

logger = logging.getLogger(__name__)

_project_vectorizer = None
_project_vectorizer_fitted = False


def get_project_vectorizer() -> Optional[TfidfVectorizer]:
    """Get or create the TF-IDF vectorizer for projects."""
    global _project_vectorizer, _project_vectorizer_fitted
    
    if _project_vectorizer is None:
        model_path = settings.BASE_DIR / 'models' / 'project_vectorizer.pkl'
        if os.path.exists(model_path):
            try:
                with open(model_path, 'rb') as f:
                    _project_vectorizer = pickle.load(f)
                _project_vectorizer_fitted = True
                logger.info("Loaded project vectorizer from disk")
            except Exception as e:
                logger.error(f"Error loading project vectorizer: {e}")
        
        if _project_vectorizer is None:
            _project_vectorizer = TfidfVectorizer(
                max_features=3000,
                stop_words='english',
                ngram_range=(1, 2),
                min_df=1,
                max_df=0.95
            )
    
    return _project_vectorizer


def train_project_vectorizer() -> bool:
    """Train the project vectorizer on all approved projects."""
    global _project_vectorizer, _project_vectorizer_fitted
    
    from apps.projects.models import Project
    
    projects = Project.objects.filter(status='approved')
    texts = []
    
    for project in projects:
        texts.append(f"{project.title} {project.abstract}")
    
    if len(texts) < 2:
        logger.warning("Not enough projects to train vectorizer")
        return False
    
    try:
        _project_vectorizer = TfidfVectorizer(
            max_features=3000,
            stop_words='english',
            ngram_range=(1, 2),
            min_df=1,
            max_df=0.95
        )
        _project_vectorizer.fit(texts)
        _project_vectorizer_fitted = True
        
        # Save vectorizer to disk
        model_path = settings.BASE_DIR / 'models' / 'project_vectorizer.pkl'
        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        with open(model_path, 'wb') as f:
            pickle.dump(_project_vectorizer, f)
        
        logger.info(f"Project vectorizer trained on {len(texts)} projects")
        return True
    except Exception as e:
        logger.error(f"Error training project vectorizer: {e}")
        return False


def check_project_duplication(
    title: str,
    abstract: str,
    threshold: float = 0.7,
    exclude_project_id: Optional[int] = None
) -> Dict:
    """
    Check if a project is similar to existing approved projects.
    
    Args:
        title: Project title
        abstract: Project abstract
        threshold: Similarity threshold (0.0 to 1.0)
        exclude_project_id: Project ID to exclude from comparison (for updates)
    
    Returns:
        Dictionary with similarity results
    """
    from apps.projects.models import Project
    
    vectorizer = get_project_vectorizer()
    
    # Train if not fitted
    if vectorizer is None or not _project_vectorizer_fitted:
        if not train_project_vectorizer():
            return {
                'similarity_score': 0.0,
                'is_similar': False,
                'threshold': threshold,
                'similar_projects': [],
                'risk_level': 'unknown',
                'total_projects_checked': 0
            }
        vectorizer = get_project_vectorizer()
    
    # Get all approved projects
    projects = Project.objects.filter(status='approved')
    if exclude_project_id:
        projects = projects.exclude(id=exclude_project_id)
    
    if not projects.exists():
        return {
            'similarity_score': 0.0,
            'is_similar': False,
            'threshold': threshold,
            'similar_projects': [],
            'risk_level': 'low',
            'total_projects_checked': 0
        }
    
    try:
        # Combine title and abstract for comparison
        new_text = f"{title} {abstract}"
        new_vector = vectorizer.transform([new_text])
        
        # Calculate similarities
        similarities = []
        similar_projects = []
        
        for project in projects:
            if project.title_vector and project.abstract_vector:
                # Load vectors from JSON
                project_title_vector = np.array(project.title_vector).reshape(1, -1)
                project_abstract_vector = np.array(project.abstract_vector).reshape(1, -1)
                
                # Calculate combined similarity (weighted)
                title_sim = cosine_similarity(new_vector, project_title_vector)[0][0]
                abstract_sim = cosine_similarity(new_vector, project_abstract_vector)[0][0]
                combined_sim = 0.4 * title_sim + 0.6 * abstract_sim
                
                similarities.append(combined_sim)
                
                if combined_sim >= threshold:
                    similar_projects.append({
                        'id': project.id,
                        'title': project.title,
                        'similarity_score': float(combined_sim),
                        'student': project.student.username,
                        'department': project.get_department_display()
                    })
            else:
                # Fallback: calculate on the fly
                project_text = f"{project.title} {project.abstract}"
                project_vector = vectorizer.transform([project_text])
                sim = cosine_similarity(new_vector, project_vector)[0][0]
                similarities.append(sim)
                
                if sim >= threshold:
                    similar_projects.append({
                        'id': project.id,
                        'title': project.title,
                        'similarity_score': float(sim),
                        'student': project.student.username,
                        'department': project.get_department_display()
                    })
        
        if not similarities:
            max_similarity = 0.0
        else:
            max_similarity = max(similarities)
        
        # Determine risk level
        if max_similarity >= 0.8:
            risk_level = 'high'
        elif max_similarity >= 0.6:
            risk_level = 'medium'
        else:
            risk_level = 'low'
        
        # Sort similar projects by similarity score
        similar_projects.sort(key=lambda x: x['similarity_score'], reverse=True)
        
        return {
            'similarity_score': float(max_similarity),
            'is_similar': max_similarity >= threshold,
            'threshold': threshold,
            'similar_projects': similar_projects[:5],  # Top 5 similar projects
            'risk_level': risk_level,
            'total_projects_checked': projects.count()
        }
    
    except Exception as e:
        logger.error(f"Error checking project duplication: {e}")
        return {
            'similarity_score': 0.0,
            'is_similar': False,
            'threshold': threshold,
            'similar_projects': [],
            'risk_level': 'error',
            'total_projects_checked': projects.count(),
            'error': str(e)
        }


def regenerate_project_vectors() -> bool:
    """Regenerate all project vectors after vectorizer retraining."""
    from apps.projects.models import Project
    
    vectorizer = get_project_vectorizer()
    if vectorizer is None or not _project_vectorizer_fitted:
        logger.warning("Vectorizer not fitted, cannot regenerate vectors")
        return False
    
    projects = Project.objects.all()
    updated_count = 0
    
    for project in projects:
        try:
            title_vec = vectorizer.transform([project.title])
            project.title_vector = title_vec.toarray()[0].tolist()
            
            abstract_vec = vectorizer.transform([project.abstract])
            project.abstract_vector = abstract_vec.toarray()[0].tolist()
            
            project.save(update_fields=['title_vector', 'abstract_vector'])
            updated_count += 1
        except Exception as e:
            logger.error(f"Error regenerating vectors for project {project.id}: {e}")
    
    logger.info(f"Regenerated vectors for {updated_count} projects")
    return True
