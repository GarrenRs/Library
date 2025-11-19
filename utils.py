"""
Utility functions for Najma Library application
"""
import os
import re
from werkzeug.utils import secure_filename
from flask import current_app

def allowed_file(filename, file_type):
    """
    Check if a file has an allowed extension
    
    Args:
        filename (str): The filename to check
        file_type (str): The type of file ('pdf' or 'image')
        
    Returns:
        bool: True if file is allowed, False otherwise
    """
    if not filename:
        return False
        
    # Get allowed extensions from app config
    allowed_extensions = current_app.config.get('ALLOWED_EXTENSIONS', {})
    
    # Check file extension
    ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
    
    if file_type == 'pdf' and ext == 'pdf':
        return True
    elif file_type == 'image' and ext in ['jpg', 'jpeg', 'png', 'gif', 'webp']:
        return True
    
    return False

def check_mimetype(mimetype, file_type):
    """
    Check if a mimetype is allowed
    
    Args:
        mimetype (str): The mimetype to check
        file_type (str): The type of file ('pdf' or 'image')
        
    Returns:
        bool: True if mimetype is allowed, False otherwise
    """
    # Get allowed mimetypes from app config
    allowed_mimetypes = current_app.config.get('ALLOWED_EXTENSIONS', {}).get(file_type, [])
    
    return mimetype in allowed_mimetypes

def safe_filename(filename):
    """
    Create a safe filename with timestamp to prevent collisions
    
    Args:
        filename (str): Original filename
        
    Returns:
        str: Safe filename
    """
    from datetime import datetime
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    safe_name = secure_filename(filename)
    
    # Remove any potentially harmful characters
    safe_name = re.sub(r'[^\w\.-]', '_', safe_name)
    
    # Add timestamp to prevent filename collisions
    name, ext = os.path.splitext(safe_name)
    return f"{name}_{timestamp}{ext}"

def delete_file(filepath):
    """
    Safely delete a file if it exists
    
    Args:
        filepath (str): Path to the file to delete
        
    Returns:
        bool: True if file was deleted, False otherwise
    """
    if os.path.exists(filepath):
        try:
            os.remove(filepath)
            return True
        except (OSError, IOError):
            return False
    return False

def get_file_size_formatted(size_bytes):
    """
    Convert bytes to human-readable format
    
    Args:
        size_bytes (int): Size in bytes
        
    Returns:
        str: Formatted size (e.g., "2.5 MB")
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024 or unit == 'GB':
            if unit == 'B':
                return f"{size_bytes} {unit}"
            return f"{size_bytes/1024:.1f} {unit}"
        size_bytes /= 1024
    
    return f"{size_bytes:.1f} GB"

def validate_email(email):
    """
    Validate email format
    
    Args:
        email (str): Email to validate
        
    Returns:
        bool: True if email is valid, False otherwise
    """
    email_pattern = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    return bool(re.match(email_pattern, email))
