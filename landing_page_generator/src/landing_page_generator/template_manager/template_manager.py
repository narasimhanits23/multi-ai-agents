import json
import shutil
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import yaml

@dataclass
class TemplateInfo:
    """Template information structure"""
    name: str
    theme: str
    folder: str
    description: str
    category: str
    tags: List[str]
    complexity: str  # simple, medium, complex
    components_count: int
    features: List[str]
    preview_url: Optional[str] = None

class TemplateManager:
    """Advanced template management system"""
    
    def __init__(self, templates_dir: str = "templates", config_file: str = "config/templates.json"):
        self.templates_dir = Path(templates_dir)
        self.config_file = Path(config_file)
        self.templates_cache = {}
        self._load_templates()
    
    def _load_templates(self):
        """Load templates from configuration"""
        try:
            with open(self.config_file, 'r') as f:
                templates_data = json.load(f)
            
            for template_data in templates_data:
                template = TemplateInfo(
                    name=template_data.get('name', ''),
                    theme=template_data.get('theme', ''),
                    folder=template_data.get('folder', ''),
                    description=template_data.get('description', ''),
                    category=template_data.get('category', 'general'),
                    tags=template_data.get('tags', []),
                    complexity=template_data.get('complexity', 'medium'),
                    components_count=template_data.get('components_count', 0),
                    features=template_data.get('features', []),
                    preview_url=template_data.get('preview_url')
                )
                self.templates_cache[template.name] = template
                
        except Exception as e:
            print(f"Error loading templates: {e}")
    
    def get_available_templates(self) -> List[TemplateInfo]:
        """Get all available templates"""
        return list(self.templates_cache.values())
    
    def get_templates_by_category(self, category: str) -> List[TemplateInfo]:
        """Get templates by category"""
        return [t for t in self.templates_cache.values() if t.category == category]
    
    def get_templates_by_complexity(self, complexity: str) -> List[TemplateInfo]:
        """Get templates by complexity level"""
        return [t for t in self.templates_cache.values() if t.complexity == complexity]
    
    def search_templates(self, query: str) -> List[TemplateInfo]:
        """Search templates by name, description, or tags"""
        query = query.lower()
        results = []
        
        for template in self.templates_cache.values():
            if (query in template.name.lower() or 
                query in template.description.lower() or
                any(query in tag.lower() for tag in template.tags)):
                results.append(template)
        
        return results
    
    def get_template_info(self, template_name: str) -> Optional[TemplateInfo]:
        """Get specific template information"""
        return self.templates_cache.get(template_name)
    
    def validate_template(self, template_name: str) -> tuple[bool, str]:
        """Validate if template exists and is properly structured"""
        template = self.get_template_info(template_name)
        if not template:
            return False, f"Template '{template_name}' not found"
        
        template_path = self.templates_dir / template.folder
        if not template_path.exists():
            return False, f"Template folder '{template.folder}' does not exist"
        
        # Check for required files
        required_files = ['package.json', 'src']
        for file in required_files:
            if not (template_path / file).exists():
                return False, f"Required file/directory '{file}' missing in template"
        
        return True, "Template is valid"
    
    def analyze_template_structure(self, template_name: str) -> Dict[str, Any]:
        """Analyze template structure and components"""
        template = self.get_template_info(template_name)
        if not template:
            return {}
        
        template_path = self.templates_dir / template.folder
        analysis = {
            "name": template.name,
            "components": [],
            "pages": [],
            "assets": [],
            "dependencies": {},
            "total_files": 0
        }
        
        try:
            # Analyze src directory
            src_path = template_path / "src"
            if src_path.exists():
                for file_path in src_path.rglob("*"):
                    if file_path.is_file():
                        analysis["total_files"] += 1
                        
                        relative_path = file_path.relative_to(template_path)
                        file_info = {
                            "path": str(relative_path),
                            "size": file_path.stat().st_size,
                            "extension": file_path.suffix
                        }
                        
                        if "components" in str(relative_path):
                            analysis["components"].append(file_info)
                        elif "pages" in str(relative_path) or "app" in str(relative_path):
                            analysis["pages"].append(file_info)
                        elif file_path.suffix in ['.png', '.jpg', '.jpeg', '.svg', '.ico']:
                            analysis["assets"].append(file_info)
            
            # Analyze package.json
            package_json = template_path / "package.json"
            if package_json.exists():
                with open(package_json, 'r') as f:
                    package_data = json.load(f)
                    analysis["dependencies"] = package_data.get("dependencies", {})
                    
        except Exception as e:
            analysis["error"] = str(e)
        
        return analysis
    
    def get_template_preview(self, template_name: str) -> Optional[str]:
        """Get template preview information"""
        template = self.get_template_info(template_name)
        if template and template.preview_url:
            return template.preview_url
        return None
    
    def suggest_template(self, idea_description: str, category: str = None) -> List[TemplateInfo]:
        """Suggest templates based on idea description"""
        # Simple keyword matching for template suggestion
        idea_lower = idea_description.lower()
        
        suggestions = []
        for template in self.templates_cache.values():
            score = 0
            
            # Category matching
            if category and template.category == category:
                score += 3
            
            # Keyword matching
            keywords = {
                'saas': ['saas', 'software', 'app', 'product'],
                'personal': ['personal', 'portfolio', 'resume', 'about'],
                'agency': ['agency', 'service', 'consulting', 'business'],
                'documentation': ['docs', 'documentation', 'guide', 'help'],
                'event': ['event', 'conference', 'meetup', 'workshop']
            }
            
            for category_keywords, category_words in keywords.items():
                if any(word in idea_lower for word in category_words):
                    if template.category == category_keywords:
                        score += 2
                    elif any(word in template.description.lower() for word in category_words):
                        score += 1
            
            if score > 0:
                suggestions.append((template, score))
        
        # Sort by score and return top suggestions
        suggestions.sort(key=lambda x: x[1], reverse=True)
        return [template for template, score in suggestions[:5]]
    
    def create_template_variant(self, template_name: str, variant_name: str, modifications: Dict[str, Any]) -> bool:
        """Create a variant of an existing template"""
        template = self.get_template_info(template_name)
        if not template:
            return False
        
        source_path = self.templates_dir / template.folder
        variant_path = self.templates_dir / f"{template.folder}-{variant_name}"
        
        try:
            # Copy template
            shutil.copytree(source_path, variant_path)
            
            # Apply modifications
            self._apply_template_modifications(variant_path, modifications)
            
            # Update template info
            variant_template = TemplateInfo(
                name=f"{template.name} - {variant_name}",
                theme=template.theme,
                folder=variant_path.name,
                description=f"Variant of {template.name}",
                category=template.category,
                tags=template.tags + [variant_name],
                complexity=template.complexity,
                components_count=template.components_count,
                features=template.features,
                preview_url=template.preview_url
            )
            
            self.templates_cache[variant_template.name] = variant_template
            return True
            
        except Exception as e:
            print(f"Error creating template variant: {e}")
            return False
    
    def _apply_template_modifications(self, template_path: Path, modifications: Dict[str, Any]):
        """Apply modifications to template"""
        # This is a placeholder for template modification logic
        # In a real implementation, this would handle specific modifications
        pass 