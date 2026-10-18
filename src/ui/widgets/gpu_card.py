"""
GPU card display widget showing all GPU metrics in a compact format
"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QGraphicsDropShadowEffect
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, pyqtProperty
from PyQt6.QtGui import QColor

from .gauges import CircularGauge
from .progress_bar import ProgressBar


class GPUCard(QFrame):
    """A card widget displaying a single GPU's metrics"""
    
    def __init__(self, gpu_id: int = 0, parent=None):
        super().__init__(parent)
        self._gpu_id = gpu_id
        self._title = f"GPU {gpu_id}"
        self._name = "Unknown"
        
        # Setup the card appearance
        self.setObjectName("GPUCard")
        self.setFrameStyle(QFrame.Shape.StyledPanel | QFrame.Shadow.Raised)
        
        # Create main layout
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(15, 15, 15, 15)
        
        # GPU name header
        name_label = QLabel(self._name)
        name_label.setObjectName("GPUNameLabel")
        name_label.setStyleSheet("""
            QLabel#GPUNameLabel {
                font-size: 14px;
                font-weight: bold;
                color: #00d4ff;
            }
        """)
        main_layout.addWidget(name_label, alignment=Qt.AlignmentFlag.AlignLeft)
        
        # Create metric rows
        metrics_layout = QVBoxLayout()
        metrics_layout.setSpacing(8)
        
        # Row 1: Fan speed gauge and temperature bar
        row1_layout = QHBoxLayout()
        row1_layout.setContentsMargins(0, 0, 0, 0)
        row1_layout.setSpacing(15)
        
        self.fan_gauge = CircularGauge(self)
        self.fan_gauge.setTitle("Fan")
        self.fan_gauge.setUnit("%")
        self.fan_gauge.setValue(0)
        self.fan_gauge.setColor(QColor("#ff6b35"))
        row1_layout.addWidget(self.fan_gauge, 1)
        
        # Temperature bar
        temp_bar = ProgressBar()
        temp_bar.setObjectName("TempBar")
        temp_bar.setLabel("Temperature")
        temp_bar.setUnit("°C")
        temp_bar.setMaxValue(100)
        temp_bar.setValue(25)  # Default value
        temp_bar.setBarColor(QColor("#ff6b35"))
        row1_layout.addWidget(temp_bar, 2)
        
        metrics_layout.addLayout(row1_layout)
        
        # Row 2: Memory usage bar
        self.memory_bar = ProgressBar()
        self.memory_bar.setObjectName("MemoryBar")
        self.memory_bar.setLabel("Memory Usage")
        self.memory_bar.setUnit("")
        self.memory_bar.setMaxValue(100)
        self.memory_bar.setValue(0)
        self.memory_bar.setBarColor(QColor("#7b2cbf"))
        metrics_layout.addWidget(self.memory_bar)
        
        # Row 3: Power gauge and utilization bar
        row3_layout = QHBoxLayout()
        row3_layout.setContentsMargins(0, 0, 0, 0)
        row3_layout.setSpacing(15)
        
        self.power_gauge = CircularGauge(self)
        self.power_gauge.setTitle("Power")
        self.power_gauge.setUnit("%")
        self.power_gauge.setValue(0)
        self.power_gauge.setColor(QColor("#2ed573"))
        row3_layout.addWidget(self.power_gauge, 1)
        
        # Utilization bar
        util_bar = ProgressBar()
        util_bar.setObjectName("UtilBar")
        util_bar.setLabel("GPU Utilization")
        util_bar.setUnit("%")
        util_bar.setMaxValue(100)
        util_bar.setValue(0)
        util_bar.setBarColor(QColor("#00d4ff"))
        row3_layout.addWidget(util_bar, 2)
        
        metrics_layout.addLayout(row3_layout)
        
        # Add all metrics to main layout
        main_layout.addLayout(metrics_layout)
    
    def set_gpu_name(self, name: str):
        """Set the GPU name"""
        self._name = name
        label = self.findChild(QLabel, "GPUNameLabel")
        if label:
            label.setText(name)
    
    def update_metrics(self, gpu_info):
        """Update all gauges and bars with new GPU info"""
        # Update fan gauge (0-100%)
        if gpu_info.fan_speed is not None:
            self.fan_gauge.setValue(gpu_info.fan_speed)
        
        # Update temperature bar
        if gpu_info.temperature is not None:
            temp_bar = self.findChild(ProgressBar, "TempBar")
            if temp_bar:
                temp_bar.setValue(gpu_info.temperature)
        
        # Update memory bar (0-100%)
        if gpu_info.memory_total > 0:
            mem_percent = (gpu_info.memory_used / gpu_info.memory_total) * 100
            self.memory_bar.setValue(mem_percent)
            self.memory_bar.setLabel(f"Memory: {gpu_info.memory_used}/{gpu_info.memory_total} MiB")
        
        # Update power gauge (0-100% of limit)
        if gpu_info.power_limit and gpu_info.power_limit > 0:
            power_percent = (gpu_info.power_usage / gpu_info.power_limit) * 100
            self.power_gauge.setValue(power_percent)
        
        # Update utilization bar
        util_bar = self.findChild(ProgressBar, "UtilBar")
        if util_bar:
            util_bar.setValue(gpu_info.gpu_utilization)


class MultiGPUCards(QWidget):
    """Container for multiple GPU cards"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.cards: list[GPUCard] = []
    
    def set_gpus(self, gpu_list):
        """Update all GPU cards with new data"""
        for i, card in enumerate(self.cards):
            if i < len(gpu_list):
                card.update_metrics(gpu_list[i])
    
    def clear_cards(self):
        """Clear all GPU cards"""
        self.cards.clear()