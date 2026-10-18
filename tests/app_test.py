"""
Unit tests for application module
"""

import pytest
from src.app import Config


class TestConfig:
    """Tests for configuration management"""
    
    def test_config_default_values(self):
        """Test that config has default values"""
        config = Config()
        
        assert hasattr(config, 'app_name')
        assert hasattr(config, 'update_interval_ms')
        assert hasattr(config, 'max_history_points')
        
        assert config.app_name == "NVIDIA GPU Monitor"
        assert config.update_interval_ms == 1000
        assert config.max_history_points == 300
    
    def test_config_custom_values(self):
        """Test that config can be customized"""
        class CustomConfig(Config):
            def __init__(self):
                super().__init__()
                self.app_name = "Custom Monitor"
                self.update_interval_ms = 500
        
        config = CustomConfig()
        
        assert config.app_name == "Custom Monitor"
        assert config.update_interval_ms == 500
        assert config.max_history_points == 300  # Default
    
    def test_config_from_dict(self):
        """Test that config can be created from dict"""
        data = {
            'app_name': 'My GPU Monitor',
            'update_interval_ms': 2000,
            'max_history_points': 500
        }
        
        config = Config()
        config.__dict__.update(data)
        
        assert config.app_name == "My GPU Monitor"
        assert config.update_interval_ms == 2000
        assert config.max_history_points == 500
    
    def test_config_has_getattr_support(self):
        """Test that config can use getattr with defaults"""
        config = Config()
        
        # Test existing attribute
        assert getattr(config, 'app_name', None) == "NVIDIA GPU Monitor"
        
        # Test non-existing attribute with default
        assert getattr(config, 'non_existing', 'default') == 'default'


class TestGPUMonitorApp:
    """Tests for GPUMonitorApp class"""
    
    def test_app_creates_config(self):
        """Test that app creates config on initialization"""
        from src.app import GPUMonitorApp
        from PyQt6.QtWidgets import QApplication
        
        # Create app instance
        import sys
        if not QApplication.instance():
            app = QApplication(sys.argv)
        
        gpu_app = GPUMonitorApp()
        
        assert hasattr(gpu_app, '_config')
        assert hasattr(gpu_app._config, 'app_name')
