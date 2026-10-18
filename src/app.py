"""
Main application class that coordinates data fetching and UI updates
"""
import sys

from PyQt6.QtWidgets import QApplication

from src.models import NVIDIASMIParser, GPUDatabase
from src.utils.config import Config
from src.ui.widgets import MainWindow


class GPUMonitorApp:
    """Main application class"""

    def __init__(self):
        # Create config
        self._config = Config()
        
        # Create data database
        self._database = GPUDatabase()
        self._database.max_history_points = self._config.history_points
        
        # Setup Qt app
        self.app = QApplication(sys.argv)
        self.app.setStyleSheet(self._get_application_stylesheet())
        
        # Create main window
        self.main_window = MainWindow(self._config)
        
        # Initialize data fetch timer
        from PyQt6.QtCore import QTimer
        self.data_timer = QTimer()
        self.data_timer.timeout.connect(self._fetch_and_update_data)
        self.data_timer.start(self._config.update_interval_ms)

    def _get_application_stylesheet(self) -> str:
        """Get the application stylesheet"""
        return """
            QWidget {
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 12px;
            }
            
            QMainWindow {
                background-color: #0a0a12;
            }
            
            QPushButton {
                background-color: #0a0a12;
                color: #e0e0e0;
                border: 1px solid #3a3a4a;
                padding: 8px 16px;
                border-radius: 4px;
            }
            
            QPushButton:hover {
                background-color: #1a1a2e;
                border-color: #00d4ff;
            }
            
            QPushButton:pressed {
                background-color: #050510;
            }
        """

    def _fetch_and_update_data(self):
        """Fetch GPU data and update the UI"""
        try:
            # Parse nvidia-smi output
            gpus, processes = NVIDIASMIParser.parse()
            
            if not gpus:
                return
            
            # Update database with new data
            for gpu in gpus:
                self._database.add_gpu(gpu)
                
                # Create history point
                from src.models import HistoryPoint
                from datetime import datetime
                
                point = HistoryPoint(
                    timestamp=datetime.now(),
                    gpu_id=gpu.gpu_id,
                    values={
                        'utilization': gpu.gpu_utilization,
                        'memory_used': gpu.memory_used,
                        'temperature': gpu.temperature or 0,
                        'power': gpu.power_usage or 0
                    }
                )
                
                self._database.add_history_point(point)
            
            # Update UI
            self.main_window.update_gpus(gpus)
            self.main_window.update_processes(processes)
            
        except Exception as e:
            print(f"Error fetching data: {e}")
    
    def run(self):
        """Run the application"""
        # Show main window with proper visibility settings
        self.main_window.show()
        
        # Force window to update and become visible
        from PyQt6.QtCore import QTimer
        
        @self.main_window.showEvent
        def on_show(event):
            self.main_window.raise_()
            self.main_window.activateWindow()
        
        return self.app.exec()


def main():
    """Main entry point"""
    app = GPUMonitorApp()
    sys.exit(app.run())


if __name__ == '__main__':
    main()