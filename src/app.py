"""
NVIDIA GPU Monitor Application
A desktop application to monitor NVIDIA GPU status with elegant dashboard UI
"""

import os
import sys

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTabWidget, QGraphicsDropShadowEffect
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont, QIcon

# Keep in sync with [project] version in pyproject.toml
__version__ = "1.0.0"


class Config:
    """Application configuration"""
    def __init__(self):
        self.app_name = "NVIDIA GPU Monitor"
        self.update_interval_ms = 1000
        self.history_minutes = 30


class GPUMonitorApp:
    """Main application class"""
    
    def __init__(self):
        print("Initializing GPUMonitorApp...")
        # Reuse an existing QApplication when one is already running (e.g. in
        # tests); creating a second one corrupts Qt's teardown and crashes the
        # process with an access violation.
        self.app = QApplication.instance() or QApplication(sys.argv)

        # Apply dark theme stylesheets
        self._apply_dark_theme()

        # Set the application window icon (optional polish; never fatal)
        self._set_window_icon()
        
        # Load configuration
        self._config = self._load_config()
        
        # Import and create main window
        from src.ui.widgets.main_window import MainWindow
        
        print("Creating main window...")
        self.main_window = MainWindow(self._config)
        print(f"Main window created: {self.main_window}")
    
    def _apply_dark_theme(self):
        """Apply modern elegant blue frame dark theme to the application"""
        self.app.setStyleSheet("""
            QWidget {
                background-color: #070a13;
                color: #e2e8f0;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 13px;
            }
            
            QMainWindow {
                background-color: #070a13;
            }
            
            QTabWidget::pane {
                border: 1px solid rgba(0, 229, 255, 0.2);
                background-color: #070a13;
                border-radius: 8px;
            }
            
            QTabBar::tab {
                background-color: #0e1626;
                color: #8892b0;
                padding: 12px 24px;
                font-weight: bold;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                margin-right: 4px;
                border: 1px solid rgba(0, 229, 255, 0.15);
                border-bottom: none;
            }
            
            QTabBar::tab:selected {
                background-color: #132238;
                color: #00d4ff;
                border: 1px solid rgba(0, 229, 255, 0.5);
                border-bottom: 2px solid #00d4ff;
            }
            
            QTabBar::tab:hover:!selected {
                background-color: #101c30;
                color: #ffffff;
            }
        """)
    
    def _project_root(self) -> str:
        """Directory containing src/ (project root), regardless of CWD."""
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    def _set_window_icon(self):
        """Set the application window icon from assets/icon.ico if present."""
        icon_path = os.path.join(self._project_root(), 'assets', 'icon.ico')
        if not os.path.exists(icon_path):
            return
        try:
            icon = QIcon(icon_path)
            if not icon.isNull():
                self.app.setWindowIcon(icon)
        except Exception as e:
            print(f"Warning: Could not load window icon: {e}")

    def _load_config(self):
        """Load application configuration"""
        import json
        # Anchor to the project root (directory containing src/) so the app
        # finds its config regardless of the current working directory.
        config_path = os.path.join(self._project_root(), 'app_config.json')

        try:
            with open(config_path, 'r') as f:
                data = json.load(f)
                cfg = Config()
                cfg.__dict__.update(data)
                return cfg
        except FileNotFoundError:
            print(f"Warning: Config file {config_path} not found. Using defaults.")
            return Config()
        except Exception as e:
            print(f"Error loading config: {e}")
            return Config()
    
    def run(self):
        """Run the application"""
        # Show main window with proper visibility settings
        print(f"Window created: {self.main_window}")
        self.main_window.show()
        print("Window shown, starting event loop...")
        
        # Return the exit code from app.exec()
        exit_code = self.app.exec()
        print(f"Event loop exited with code: {exit_code}")
        return exit_code


if __name__ == '__main__':
    try:
        sys.exit(GPUMonitorApp().run())
    except KeyboardInterrupt:
        print("\nApplication terminated by user")
        sys.exit(0)