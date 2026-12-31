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
        assert hasattr(config, 'history_minutes')

        assert config.app_name == "NVIDIA GPU Monitor"
        assert config.update_interval_ms == 1000
        assert config.history_minutes == 30
    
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
        assert config.history_minutes == 30  # Default
    
    def test_config_from_dict(self):
        """Test that config can be created from dict"""
        data = {
            'app_name': 'My GPU Monitor',
            'update_interval_ms': 2000,
            'history_minutes': 60
        }

        config = Config()
        config.__dict__.update(data)

        assert config.app_name == "My GPU Monitor"
        assert config.update_interval_ms == 2000
        assert config.history_minutes == 60
    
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

    def test_app_sets_window_icon(self):
        """Test that the application window icon is loaded from assets"""
        import os

        from src.app import GPUMonitorApp

        icon_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            'assets', 'icon.ico'
        )

        gpu_app = GPUMonitorApp()

        if not os.path.exists(icon_path):
            pytest.skip("icon.ico asset not present")

        assert not gpu_app.app.windowIcon().isNull()

    def test_version_constant_matches_pyproject(self):
        """The __version__ constant should match the packaging metadata"""
        import os
        import re

        from src.app import __version__

        pyproject = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            'pyproject.toml'
        )
        with open(pyproject, 'r', encoding='utf-8') as f:
            content = f.read()

        match = re.search(r'^version = "([^"]+)"', content, re.MULTILINE)
        assert match is not None
        assert match.group(1) == __version__
