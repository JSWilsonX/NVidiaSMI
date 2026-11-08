"""
Main application window
"""
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTabWidget, QGraphicsDropShadowEffect
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont

from .gpu_card import GPUCard, MultiGPUCards
from .tabs import ProcessTab, MonitoringTab


class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self, config, parent=None):
        super().__init__(parent)
        
        self._config = config
        
        # Setup window properties
        app_name = getattr(config, 'app_name', 'NVIDIA GPU Monitor')
        self.setWindowTitle(app_name)
        self.setMinimumSize(1000, 700)
        self.resize(1200, 900)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Header
        header_widget = self._create_header()
        main_layout.addWidget(header_widget)
        
        # Create tab widget for dashboard and detail pane
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet("""
            QTabWidget::pane {
                background-color: #13131a;
                border: none;
            }
            
            QTabWidget::tab-bar {
                alignment: left;
            }
            
            QTabBar::tab {
                background-color: #0a0a12;
                color: #aaaaaa;
                padding: 10px 25px;
                font-size: 14px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                margin-right: 2px;
            }
            
            QTabBar::tab:selected {
                background-color: #1a1a2e;
                color: #00d4ff;
            }
            
            QTabBar::tab:hover:!selected {
                color: #ffffff;
                background-color: #151525;
            }
        """)
        
        main_layout.addWidget(self.tab_widget, 1)
        
        # Initialize database
        from src.models.gpu_data import GPUDatabase
        self.db = GPUDatabase()

        # Initialize UI
        self._init_dashboard_tab()
        self._init_detail_tabs()
        
        # Initial update on startup (deferred)
        QTimer.singleShot(100, self._update_all)

        # Create timer for updates
        update_interval = getattr(config, 'update_interval_ms', 1000)
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self._update_all)
        self.update_timer.start(update_interval)
    
    def _create_header(self) -> QWidget:
        """Create the header with app name and refresh button"""
        header = QWidget()
        header.setStyleSheet("""
            QWidget {
                background-color: #0a0a12;
                padding: 15px;
                border-bottom: 1px solid #3a3a4a;
            }
        """)
        
        layout = QHBoxLayout(header)
        layout.setContentsMargins(20, 0, 20, 0)
        layout.setSpacing(20)
        
        # App title
        app_name = getattr(self._config, 'app_name', 'NVIDIA GPU Monitor')
        title_label = QLabel(app_name)
        title_label.setStyleSheet("""
            QLabel {
                font-size: 24px;
                font-weight: bold;
                color: #ffffff;
            }
        """)
        
        # Version info
        version_label = QLabel("v1.0.0 | NVIDIA-SMI")
        version_label.setStyleSheet("""
            QLabel {
                font-size: 12px;
                color: #888888;
            }
        """)
        
        layout.addWidget(title_label)
        layout.addStretch()
        layout.addWidget(version_label)
        
        return header
    
    def _init_dashboard_tab(self):
        """Initialize the dashboard tab"""
        dashboard = QWidget()
        dashboard.setStyleSheet("background-color: #13131a;")
        
        layout = QVBoxLayout(dashboard)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Create scroll area for GPU cards
        from PyQt6.QtWidgets import QScrollArea
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")
        
        # Create GPU cards container
        self.gpu_cards = MultiGPUCards()
        scroll_area.setWidget(self.gpu_cards)
        
        layout.addWidget(scroll_area)
        
        self.tab_widget.addTab(dashboard, "📊 Dashboard")
    
    def _init_detail_tabs(self):
        """Initialize the detail tabs (Process and Monitoring)"""
        # Process tab
        self.process_tab = ProcessTab()
        self.tab_widget.addTab(self.process_tab, "⚙️  Processes")
        
        # Monitoring tab
        self.monitoring_tab = MonitoringTab()
        self.tab_widget.addTab(self.monitoring_tab, "📈  Monitoring")
    
    def update_gpus(self, gpus):
        """Update GPU cards with new data"""
        if not gpus:
            return
        
        # Create cards if they don't exist yet
        if not self.gpu_cards.cards:
            for i in range(len(gpus)):
                card = GPUCard(i)
                self.gpu_cards.layout().addWidget(card)
                self.gpu_cards.cards.append(card)
        
        # Update all cards with current GPU info
        for i, gpu in enumerate(gpus):
            if i < len(self.gpu_cards.cards):
                self.gpu_cards.cards[i].set_gpu_name(gpu.name)
                self.gpu_cards.cards[i].update_metrics(gpu)
    
    def update_processes(self, processes):
        """Update process tab with new data"""
        self.process_tab.update_processes(processes)
    
    def _update_all(self):
        """Update all tabs (called by timer and on startup)"""
        try:
            from src.models.nvidia_smi_parser import NVIDIASMIParser
            from src.models.gpu_data import GPUInfo, ProcessInfo, HistoryPoint
            from datetime import datetime

            gpus_raw, processes_raw = NVIDIASMIParser.parse()
            
            gpus = []
            for g_data in gpus_raw:
                gpu_info = GPUInfo(
                    gpu_id=g_data['gpu_id'],
                    name=g_data['name'],
                    bus_id=g_data['bus_id'],
                    display_mode=g_data['display_mode'],
                    fan_speed=g_data.get('fan_speed'),
                    temperature=g_data.get('temperature'),
                    performance_state=g_data.get('performance_state', 'N/A'),
                    power_usage=g_data.get('power_usage'),
                    power_limit=g_data.get('power_limit'),
                    memory_used=g_data['memory_used'],
                    memory_total=g_data['memory_total'],
                    gpu_utilization=g_data.get('gpu_utilization', 0),
                    compute_mode=g_data.get('compute_mode', 'Default'),
                    processes=[]
                )
                gpus.append(gpu_info)
                self.db.add_gpu(gpu_info)
                
                # Add history point
                timestamp = datetime.now()
                point = HistoryPoint(
                    timestamp=timestamp,
                    gpu_id=gpu_info.gpu_id,
                    values={
                        'utilization': gpu_info.gpu_utilization,
                        'memory_used': gpu_info.memory_used,
                        'temperature': gpu_info.temperature if gpu_info.temperature is not None else 0,
                        'power': gpu_info.power_usage if gpu_info.power_usage is not None else 0.0
                    }
                )
                self.db.add_history_point(point)

            processes = []
            for p_data in processes_raw:
                proc_info = ProcessInfo(
                    gpu_id=p_data['gpu_id'],
                    pid=p_data['pid'],
                    process_type=p_data['process_type'],
                    process_name=p_data['process_name'],
                    memory_usage=p_data.get('memory_usage')
                )
                processes.append(proc_info)

            self.update_gpus(gpus)
            self.update_processes(processes)
            
            if hasattr(self, 'monitoring_tab') and hasattr(self.db, 'history'):
                self.monitoring_tab.update_data(self.db.history, self.db.gpus)
                
        except Exception as e:
            print(f"Error updating GPU data: {e}")