"""
NVIDIA GPU Monitor Application
A desktop application to monitor NVIDIA GPU status with elegant dashboard UI
"""

import sys

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTabWidget, QGraphicsDropShadowEffect
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont


class Config:
    """Application configuration"""
    def __init__(self):
        self.app_name = "NVIDIA GPU Monitor"
        self.update_interval_ms = 1000
        self.max_history_points = 300


class GPUMonitorApp:
    """Main application class"""
    
    def __init__(self):
        print("Initializing GPUMonitorApp...")
        self.app = QApplication(sys.argv)
        
        # Apply dark theme stylesheets
        self._apply_dark_theme()
        
        # Load configuration
        self._config = self._load_config()
        
        # Import and create main window
        from src.ui.widgets.main_window import MainWindow
        
        print("Creating main window...")
        self.main_window = MainWindow(self._config)
        print(f"Main window created: {self.main_window}")
    
    def _apply_dark_theme(self):
        """Apply dark theme to the application"""
        self.app.setStyleSheet("""
            QWidget {
                background-color: #0a0a12;
                color: #e0e0e0;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 13px;
            }
            
            QMainWindow {
                background-color: #0a0a12;
            }
            
            QTabWidget::pane {
                border: 1px solid #1e1e28;
                background-color: #13131a;
                top: -1px;
            }
            
            QTabBar::tab {
                background-color: #1e1e28;
                color: #b0b0c0;
                padding: 10px 20px;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
                margin-right: 2px;
            }
            
            QTabBar::tab:selected {
                background-color: #0d47a1;
                color: #ffffff;
            }
            
            QTabBar::tab:hover {
                background-color: #1976d2;
                color: #ffffff;
            }
        """)
    
    def _load_config(self):
        """Load application configuration"""
        import json
        config_path = 'app_config.json'
        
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