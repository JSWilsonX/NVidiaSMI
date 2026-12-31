"""
Main application window
"""
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTabWidget, QGraphicsDropShadowEffect, QComboBox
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
        history_minutes = getattr(config, 'history_minutes', 30)
        points_per_minute = int(60000 / getattr(config, 'update_interval_ms', 1000))
        max_history_points = history_minutes * points_per_minute
        self.db = GPUDatabase(max_history_points=max_history_points)

        # Last known memory temperatures per GPU, used when a sensor read
        # fails so the UI keeps showing the previous value instead of N/A
        self._last_memory_temps = {}

        # Initialize UI
        self._init_dashboard_tab()
        self._init_detail_tabs()
        
        # Open on the Monitoring tab by default (tab order stays: Dashboard, Processes, Monitoring)
        self.tab_widget.setCurrentWidget(self.monitoring_tab)
        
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
        
        # History selection dropdown
        self.history_selector = QComboBox()
        self.history_selector.addItems(["5 minutes", "15 minutes", "30 minutes", "60 minutes"])
        self.history_selector.setCurrentText("30 minutes")
        self.history_selector.setStyleSheet("""
            QComboBox {
                background-color: #1a1a2e;
                color: #00d4ff;
                border: 1px solid #3a3a4a;
                border-radius: 5px;
                padding: 5px 15px;
                font-size: 12px;
                min-width: 100px;
            }
            QComboBox:hover {
                border-color: #00d4ff;
            }
            QComboBox::drop-down {
                background-color: #1a1a2e;
                border-left: 1px solid #3a3a4a;
                border-top-right-radius: 5px;
                border-bottom-right-radius: 5px;
                padding-right: 10px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid #8892b0;
            }
            QComboBox QAbstractItemView {
                background-color: #1a1a2e;
                color: #e2e8f0;
                selection-background-color: #00d4ff;
                selection-color: #ffffff;
            }
        """)
        self.history_selector.currentIndexChanged.connect(self._on_history_change)
        
        layout.addWidget(self.history_selector)
        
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
                    memory_temperature=g_data.get('memory_temperature'),
                    max_operating_temp=g_data.get('max_operating_temp'),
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

                # Keep the last known memory temperature when a sensor read
                # fails, so the UI shows the previous value instead of N/A
                if gpu_info.memory_temperature is not None:
                    self._last_memory_temps[gpu_info.gpu_id] = gpu_info.memory_temperature
                elif gpu_info.gpu_id in self._last_memory_temps:
                    gpu_info.memory_temperature = self._last_memory_temps[gpu_info.gpu_id]

                # Add history point
                timestamp = datetime.now()
                point = HistoryPoint(
                    timestamp=timestamp,
                    gpu_id=gpu_info.gpu_id,
                    values={
                        'utilization': gpu_info.gpu_utilization,
                        'memory_used': gpu_info.memory_used,
                        'temperature': gpu_info.temperature if gpu_info.temperature is not None else 0,
                        'memory_temperature': gpu_info.memory_temperature if gpu_info.memory_temperature is not None else 0,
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

    def _on_history_change(self):
        """Handle history selection change and update database max points"""
        selected_text = self.history_selector.currentText()
        minutes_map = {
            "5 minutes": 5,
            "15 minutes": 15,
            "30 minutes": 30,
            "60 minutes": 60
        }
        history_minutes = minutes_map.get(selected_text, 30)

        # Calculate points per minute based on update interval
        update_interval = getattr(self._config, 'update_interval_ms', 1000)
        points_per_minute = int(60000 / update_interval)
        max_history_points = history_minutes * points_per_minute

        self.db.max_history_points = max_history_points

        # Clear and reload history with new limit
        if len(self.db.history) > max_history_points:
            self.db.history = self.db.history[-max_history_points:]
        
        # Refresh monitoring tab data
        if hasattr(self, 'monitoring_tab'):
            self.monitoring_tab.update_data(self.db.history, self.db.gpus)