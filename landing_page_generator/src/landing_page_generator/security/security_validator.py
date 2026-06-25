import re
import os
from pathlib import Path
from typing import Optional, List, Dict, Any
import hashlib
import json

class SecurityValidator:
    """Centralized security validation for the landing page generator"""
    
    ALLOWED_EXTENSIONS = {'.jsx', '.js', '.tsx', '.ts', '.css', '.scss', '.html', '.json', '.md', '.txt', '.yaml', '.yml'}
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    MAX_PATH_LENGTH = 500
    
    @staticmethod
    def validate_path(path: str, base_dir: Path) -> tuple[bool, str]:
        """Validate file path for security"""
        try:
            # Clean path
            clean_path = path.strip().replace("\n", "").replace(" ", "").replace("`", "")
            
            # Check for invalid characters
            if not re.match(r'^[a-zA-Z0-9._/\-]+$', clean_path):
                return False, "Path contains invalid characters"
            
            # Prevent path traversal
            if ".." in clean_path or clean_path.startswith("/"):
                return False, "Path traversal detected"
            
            # Handle relative paths
            if clean_path.startswith("./workdir/"):
                relative_path = clean_path[10:]
            elif clean_path.startswith("./"):
                relative_path = clean_path[2:]
            else:
                relative_path = clean_path
            
            # Create target path
            target_path = base_dir / relative_path
            resolved_path = target_path.resolve()
            
            # Ensure path is within base directory
            if not str(resolved_path).startswith(str(base_dir)):
                return False, "Path resolves outside allowed directory"
            
            # Check path length
            if len(str(resolved_path)) > SecurityValidator.MAX_PATH_LENGTH:
                return False, "Path too long"
            
            return True, str(resolved_path)
            
        except Exception as e:
            return False, f"Path validation error: {str(e)}"
    
    @staticmethod
    def validate_file_extension(file_path: Path) -> tuple[bool, str]:
        """Validate file extension"""
        if file_path.suffix.lower() not in SecurityValidator.ALLOWED_EXTENSIONS:
            return False, f"File extension '{file_path.suffix}' not allowed"
        return True, "Valid extension"
    
    @staticmethod
    def validate_file_size(file_path: Path) -> tuple[bool, str]:
        """Validate file size"""
        try:
            if file_path.exists() and file_path.stat().st_size > SecurityValidator.MAX_FILE_SIZE:
                return False, f"File too large: {file_path.stat().st_size} bytes"
            return True, "Valid file size"
        except Exception as e:
            return False, f"File size validation error: {str(e)}"
    
    @staticmethod
    def sanitize_content(content: str) -> str:
        """Sanitize content to prevent injection attacks"""
        # Remove potential script tags
        content = re.sub(r'<script[^>]*>.*?</script>', '', content, flags=re.IGNORECASE | re.DOTALL)
        
        # Remove potential dangerous attributes
        content = re.sub(r'on\w+\s*=', '', content, flags=re.IGNORECASE)
        
        # Remove potential eval calls
        content = re.sub(r'eval\s*\(', '', content, flags=re.IGNORECASE)
        
        return content
    
    @staticmethod
    def validate_json_structure(data: Any, expected_keys: List[str]) -> tuple[bool, str]:
        """Validate JSON structure"""
        if not isinstance(data, dict):
            return False, "Data is not a dictionary"
        
        for key in expected_keys:
            if key not in data:
                return False, f"Missing required key: {key}"
        
        return True, "Valid JSON structure"
    
    @staticmethod
    def generate_content_hash(content: str) -> str:
        """Generate hash for content verification"""
        return hashlib.sha256(content.encode()).hexdigest()
    
    @staticmethod
    def validate_template_name(template_name: str) -> tuple[bool, str]:
        """Validate template name"""
        if not isinstance(template_name, str):
            return False, "Template name must be a string"
        
        clean_name = template_name.strip()
        
        if not re.match(r'^[a-zA-Z0-9_\-]+$', clean_name):
            return False, "Template name contains invalid characters"
        
        if ".." in clean_name or "/" in clean_name or "\\" in clean_name:
            return False, "Template name cannot contain path traversal characters"
        
        return True, clean_name 