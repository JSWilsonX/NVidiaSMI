"""
Configuration management for the GPU monitor app
"""
import json
import os
from typing import Dict, Any


class Config:
    """Manages application configuration"""
    
    def __init__(self, config_path: str = None):
        self._config: Dict[str, Any] = {}
        self._config_path = config_path or os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            'app_config.json'
        )
        
        # Default configuration
        self._default_config = {
            "app_name": "NVIDIA GPU Monitor",
            "update_interval_ms": 1000,
            "history_points": 300,
            "theme": {
                "primary_color": "#00d4ff",
                "secondary_color": "#7b2cbf", 
                "bg_color": "#0a0a12",
                "panel_bg": "#13131a",
                "text_color": "#e0e0e0",
                "danger_color": "#ff4757",
                "warning_color": "#ffa502",
                "success_color": "#2ed573"
            }
        }
        
        self.load()
    
    def load(self):
        """Load configuration from file"""
        if os.path.exists(self._config_path):
            try:
                with open(self._config_path, 'r') as f:
                    loaded_config = json.load(f)
                    # Merge with defaults
                    self._default_config.update(loaded_config)
                    self._config = self._default_config.copy()
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error loading config: {e}. Using default config.")
                self._config = self._default_config.copy()
        else:
            self._config = self._default_config.copy()
    
    def save(self):
        """Save configuration to file"""
        try:
            with open(self._config_path, 'w') as f:
                json.dump(self._config, f, indent=2)
        except IOError as e:
            print(f"Error saving config: {e}")
    
    @property
    def app_name(self) -> str:
        return self._config.get('app_name', 'NVIDIA GPU Monitor')
    
    @property
    def update_interval_ms(self) -> int:
        return self._config.get('update_interval_ms', 1000)
    
    @property
    def history_points(self) -> int:
        return self._config.get('history_points', 300)
    
    @property
    def theme(self) -> Dict[str, str]:
        return self._config.get('theme', self._default_config['theme'])
    
    def get_theme_color(self, color_name: str, default: str = '#ffffff') -> str:
        """Get a specific theme color"""
        return self.theme.get(color_name, default)