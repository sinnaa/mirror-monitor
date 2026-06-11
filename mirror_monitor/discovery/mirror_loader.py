"""
Mirror discovery and loading module - Part A (Sina)

Responsible for loading mirror configurations from JSON and providing
access to Iranian and global mirrors per package manager.
"""

import json
import os
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class Mirror:
    """Represents a package mirror with its metadata and test endpoint."""
    name: str
    url: str
    country: str
    description: str
    test_endpoint: str
    
    def is_iranian(self) -> bool:
        """Check if this is an Iranian domestic mirror."""
        return self.country == "IR"


class MirrorLoader:
    """
    Loads and manages mirror configurations for different package managers.
    
    Supports filtering by Iranian-only mode for network shutdown scenarios.
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize the mirror loader.
        
        Args:
            config_path: Path to mirrors.json config file. If None, uses default location.
        """
        if config_path is None:
            config_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                'config', 'mirrors.json'
            )
        
        self.config_path = config_path
        self.config = self._load_config()
    
    def _load_config(self) -> Dict:
        """Load mirror configuration from JSON file."""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            raise FileNotFoundError(
                f"Mirror configuration not found at {self.config_path}"
            )
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in mirror config: {e}")
    
    def get_mirrors(
        self,
        package_manager: str,
        iran_only: bool = False
    ) -> List[Mirror]:
        """
        Get list of mirrors for a specific package manager.
        
        Args:
            package_manager: One of 'pip', 'npm', 'apt'
            iran_only: If True, return only Iranian domestic mirrors
        
        Returns:
            List of Mirror objects, Iranian mirrors listed first
        
        Raises:
            ValueError: If package_manager is not supported
        """
        if package_manager not in self.config:
            raise ValueError(
                f"Unsupported package manager: {package_manager}. "
                f"Supported: {list(self.config.keys())}"
            )
        
        pm_config = self.config[package_manager]
        mirrors = []
        
        # Always add Iranian mirrors first (primary)
        for mirror_data in pm_config.get('iranian_mirrors', []):
            mirrors.append(Mirror(**mirror_data))
        
        # Add global mirrors unless iran_only mode is active
        if not iran_only:
            for mirror_data in pm_config.get('global_mirrors', []):
                mirrors.append(Mirror(**mirror_data))
        
        return mirrors
    
    def get_supported_package_managers(self) -> List[str]:
        """Get list of supported package manager names."""
        return [key for key in self.config.keys() if key != 'metadata']
    
    def get_metadata(self) -> Dict:
        """Get configuration metadata."""
        return self.config.get('metadata', {})
