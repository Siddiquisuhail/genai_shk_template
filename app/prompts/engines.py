"""
Prompt template engine using Jinja2.

This module provides template rendering and management functionality.
"""

import os
from pathlib import Path
from typing import Any, Dict, List, Optional
from dataclasses import dataclass

from jinja2 import Environment, FileSystemLoader, Template
from jinja2.exceptions import TemplateError

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class PromptTemplate:
    """Prompt template information."""
    name: str
    template: str
    description: Optional[str] = None
    variables: List[str] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.variables is None:
            self.variables = []
        if self.metadata is None:
            self.metadata = {}


class PromptEngine:
    """Jinja2-based prompt template engine."""
    
    def __init__(self, templates_path: Optional[str] = None):
        self.templates_path = templates_path or settings.prompt_templates_path
        self.templates_dir = Path(self.templates_path)
        self.templates_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize Jinja2 environment
        self.env = Environment(
            loader=FileSystemLoader(str(self.templates_dir)),
            autoescape=False,
            trim_blocks=True,
            lstrip_blocks=True
        )
        
        # Template cache
        self._template_cache: Dict[str, Template] = {}
        
        logger.info(f"Prompt engine initialized with templates path: {self.templates_path}")
    
    def render(self, template_name: str, **variables: Any) -> Optional[str]:
        """Render a template with variables."""
        try:
            template = self._get_template(template_name)
            if template is None:
                logger.error(f"Template '{template_name}' not found")
                return None
            
            rendered = template.render(**variables)
            logger.info(f"Rendered template '{template_name}' successfully")
            return rendered
            
        except TemplateError as e:
            logger.error(f"Template rendering error for '{template_name}': {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error rendering template '{template_name}': {e}")
            return None
    
    def _get_template(self, template_name: str) -> Optional[Template]:
        """Get a template from cache or load it."""
        if template_name in self._template_cache:
            return self._template_cache[template_name]
        
        try:
            # Add .j2 extension if not present
            if not template_name.endswith('.j2'):
                template_name = f"{template_name}.j2"
            
            template = self.env.get_template(template_name)
            self._template_cache[template_name] = template
            return template
            
        except Exception as e:
            logger.error(f"Failed to load template '{template_name}': {e}")
            return None
    
    def list_templates(self) -> List[str]:
        """List all available templates."""
        try:
            templates = []
            for file_path in self.templates_dir.glob("*.j2"):
                templates.append(file_path.stem)  # Remove .j2 extension
            return templates
        except Exception as e:
            logger.error(f"Failed to list templates: {e}")
            return []
    
    def get_template_info(self, template_name: str) -> Optional[PromptTemplate]:
        """Get information about a template."""
        try:
            template = self._get_template(template_name)
            if template is None:
                return None
            
            # Extract variables from template
            variables = list(template.module.__annotations__.keys()) if hasattr(template.module, '__annotations__') else []
            
            # Try to extract description from template content
            description = None
            template_content = template.source
            if template_content:
                lines = template_content.split('\n')
                for line in lines:
                    if line.strip().startswith('#') and 'description' in line.lower():
                        description = line.strip('#').strip()
                        break
            
            return PromptTemplate(
                name=template_name,
                template=template_content,
                description=description,
                variables=variables,
                metadata={}
            )
            
        except Exception as e:
            logger.error(f"Failed to get template info for '{template_name}': {e}")
            return None
    
    def create_template(self, name: str, content: str, description: Optional[str] = None) -> bool:
        """Create a new template."""
        try:
            # Add .j2 extension if not present
            if not name.endswith('.j2'):
                name = f"{name}.j2"
            
            template_path = self.templates_dir / name
            
            # Add description as comment if provided
            if description:
                content = f"# {description}\n{content}"
            
            # Write template file
            template_path.write_text(content, encoding='utf-8')
            
            # Clear cache for this template
            if name in self._template_cache:
                del self._template_cache[name]
            
            logger.info(f"Created template '{name}' successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create template '{name}': {e}")
            return False
    
    def delete_template(self, name: str) -> bool:
        """Delete a template."""
        try:
            # Add .j2 extension if not present
            if not name.endswith('.j2'):
                name = f"{name}.j2"
            
            template_path = self.templates_dir / name
            
            if not template_path.exists():
                logger.warning(f"Template '{name}' does not exist")
                return False
            
            # Delete template file
            template_path.unlink()
            
            # Clear cache for this template
            if name in self._template_cache:
                del self._template_cache[name]
            
            logger.info(f"Deleted template '{name}' successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete template '{name}': {e}")
            return False
    
    def clear_cache(self) -> None:
        """Clear the template cache."""
        self._template_cache.clear()
        logger.info("Template cache cleared")


# Global prompt engine instance
prompt_engine = PromptEngine() 