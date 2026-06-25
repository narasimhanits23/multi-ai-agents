import yaml
import json
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime


class TemplateManager:
    """Manages game templates and their metadata"""
    
    def __init__(self, templates_dir: str = "src/game_builder_crew/config"):
        self.templates_dir = Path(templates_dir)
        self.gamedesign_file = self.templates_dir / "gamedesign.yaml"
        self.metadata_file = self.templates_dir / "template_metadata.json"
        
    def load_templates(self) -> Dict[str, Any]:
        """Load all game templates"""
        try:
            with open(self.gamedesign_file, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            return {}
    
    def load_metadata(self) -> Dict[str, Any]:
        """Load template metadata"""
        try:
            with open(self.metadata_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}
    
    def save_templates(self, templates: Dict[str, Any]) -> None:
        """Save templates to YAML file"""
        with open(self.gamedesign_file, 'w', encoding='utf-8') as f:
            yaml.dump(templates, f, default_flow_style=False, indent=2)
    
    def save_metadata(self, metadata: Dict[str, Any]) -> None:
        """Save metadata to JSON file"""
        with open(self.metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
    
    def add_template(self, name: str, description: str, category: str = "general") -> bool:
        """Add a new template with metadata"""
        templates = self.load_templates()
        metadata = self.load_metadata()
        
        if name in templates:
            return False
        
        # Create template structure
        template_content = f"""
# {name.replace('_', ' ').title()} Game Template
# Category: {category}
# Description: {description}
# Created: {datetime.now().isoformat()}

{name}: >
  Create a {description.lower()}
  
  Game Requirements:
  - Implement core game mechanics
  - Add proper user controls
  - Include scoring system
  - Handle game over conditions
  - Add visual feedback
  - Ensure smooth gameplay
  
  Technical Requirements:
  - Use Pygame for graphics
  - Implement proper game loop
  - Add error handling
  - Include comments for code clarity
  - Follow Python best practices
"""
        
        # Add to templates
        templates[name] = template_content
        
        # Add metadata
        metadata[name] = {
            'description': description,
            'category': category,
            'created': datetime.now().isoformat(),
            'last_modified': datetime.now().isoformat(),
            'usage_count': 0
        }
        
        self.save_templates(templates)
        self.save_metadata(metadata)
        return True
    
    def remove_template(self, name: str) -> bool:
        """Remove a template"""
        templates = self.load_templates()
        metadata = self.load_metadata()
        
        if name not in templates:
            return False
        
        del templates[name]
        if name in metadata:
            del metadata[name]
        
        self.save_templates(templates)
        self.save_metadata(metadata)
        return True
    
    def update_template(self, name: str, new_description: str, new_content: str) -> bool:
        """Update an existing template"""
        templates = self.load_templates()
        metadata = self.load_metadata()
        
        if name not in templates:
            return False
        
        templates[name] = new_content
        
        if name in metadata:
            metadata[name]['description'] = new_description
            metadata[name]['last_modified'] = datetime.now().isoformat()
        
        self.save_templates(templates)
        self.save_metadata(metadata)
        return True
    
    def get_template_info(self, name: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a template"""
        templates = self.load_templates()
        metadata = self.load_metadata()
        
        if name not in templates:
            return None
        
        info = {
            'name': name,
            'content': templates[name],
            'metadata': metadata.get(name, {})
        }
        
        return info
    
    def list_templates(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """List all templates with optional category filter"""
        templates = self.load_templates()
        metadata = self.load_metadata()
        
        template_list = []
        for name in templates.keys():
            template_info = {
                'name': name,
                'description': metadata.get(name, {}).get('description', 'No description'),
                'category': metadata.get(name, {}).get('category', 'general'),
                'usage_count': metadata.get(name, {}).get('usage_count', 0),
                'created': metadata.get(name, {}).get('created', 'Unknown'),
                'last_modified': metadata.get(name, {}).get('last_modified', 'Unknown')
            }
            
            if category is None or template_info['category'] == category:
                template_list.append(template_info)
        
        return template_list
    
    def increment_usage(self, name: str) -> None:
        """Increment usage count for a template"""
        metadata = self.load_metadata()
        
        if name in metadata:
            metadata[name]['usage_count'] = metadata[name].get('usage_count', 0) + 1
            self.save_metadata(metadata)
    
    def get_popular_templates(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Get most popular templates"""
        template_list = self.list_templates()
        return sorted(template_list, key=lambda x: x['usage_count'], reverse=True)[:limit]
    
    def search_templates(self, query: str) -> List[Dict[str, Any]]:
        """Search templates by name or description"""
        template_list = self.list_templates()
        query_lower = query.lower()
        
        results = []
        for template in template_list:
            if (query_lower in template['name'].lower() or 
                query_lower in template['description'].lower()):
                results.append(template)
        
        return results
    
    def export_template(self, name: str, export_path: str) -> bool:
        """Export a template to a separate file"""
        template_info = self.get_template_info(name)
        if not template_info:
            return False
        
        export_file = Path(export_path)
        export_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(export_file, 'w', encoding='utf-8') as f:
            yaml.dump({name: template_info['content']}, f, default_flow_style=False, indent=2)
        
        return True
    
    def import_template(self, import_path: str) -> bool:
        """Import a template from a file"""
        try:
            with open(import_path, 'r', encoding='utf-8') as f:
                imported_templates = yaml.safe_load(f)
            
            templates = self.load_templates()
            metadata = self.load_metadata()
            
            for name, content in imported_templates.items():
                if name not in templates:
                    templates[name] = content
                    metadata[name] = {
                        'description': f'Imported template: {name}',
                        'category': 'imported',
                        'created': datetime.now().isoformat(),
                        'last_modified': datetime.now().isoformat(),
                        'usage_count': 0
                    }
            
            self.save_templates(templates)
            self.save_metadata(metadata)
            return True
            
        except Exception:
            return False 