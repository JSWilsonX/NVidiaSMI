"""
GPU card display widget showing all GPU metrics in a compact format
"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QGraphicsDropShadowEffect, QGridLayout
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, pyqtProperty
from PyQt6.QtGui import QColor, QFont

from .progress_bar import ProgressBar


class GPUCard(QFrame):
    """A modern glassmorphic card displaying a single GPU's telemetry metrics"""
    
    def __init__(self, gpu_id: int = 0, parent=None):
        super().__init__(parent)
        self._gpu_id = gpu_id
        self._title = f"GPU {gpu_id}"
        self._name = "Unknown"
        
        # Setup card appearance - Cyber Blue Frame aesthetic
        self.setObjectName("GPUCard")
        self.setStyleSheet("""
            QFrame#GPUCard {
                background-color: #0e1626;
                border: 1px solid rgba(0, 229, 255, 0.4);
                border-radius: 12px;
                margin: 4px;
            }
        """)
        
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 229, 255, 30))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)
        
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(14)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header_layout = QHBoxLayout()
        header_layout.setSpacing(10)
        
        self.badge_label = QLabel(f"GPU {gpu_id}")
        self.badge_label.setStyleSheet("""
            QLabel {
                background-color: rgba(0, 212, 255, 0.15);
                color: #00d4ff;
                font-weight: bold;
                font-size: 11px;
                padding: 4px 10px;
                border-radius: 6px;
                border: 1px solid rgba(0, 212, 255, 0.3);
            }
        """)
        header_layout.addWidget(self.badge_label)
        
        self.name_label = QLabel(self._name)
        self.name_label.setObjectName("GPUNameLabel")
        self.name_label.setStyleSheet("""
            QLabel#GPUNameLabel {
                font-size: 16px;
                font-weight: bold;
                color: #ffffff;
                letter-spacing: 0.5px;
            }
        """)
        header_layout.addWidget(self.name_label, 1)
        
        self.meta_label = QLabel("PCIe | WDDM")
        self.meta_label.setStyleSheet("color: #8892b0; font-size: 11px;")
        header_layout.addWidget(self.meta_label)
        
        main_layout.addLayout(header_layout)
        
        # Hero Grid: Temperature & Power panels
        hero_grid = QGridLayout()
        hero_grid.setSpacing(15)
        
        # Temperature Hero Panel
        temp_frame = QFrame()
        temp_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(26, 37, 61, 0.6);
                border: 1px solid rgba(255, 107, 53, 0.3);
                border-radius: 10px;
                padding: 12px;
            }
        """)
        temp_layout = QVBoxLayout(temp_frame)
        temp_layout.setSpacing(6)
        temp_layout.setContentsMargins(10, 10, 10, 10)
        
        temp_top = QHBoxLayout()
        temp_title = QLabel("🔥 TEMPERATURE")
        temp_title.setStyleSheet("color: #ff6b35; font-weight: bold; font-size: 11px;")
        temp_top.addWidget(temp_title)
        temp_top.addStretch()
        
        self.temp_status_pill = QLabel("OPTIMAL")
        self.temp_status_pill.setStyleSheet("""
            QLabel {
                background-color: rgba(0, 230, 118, 0.2);
                color: #00e676;
                font-size: 10px;
                font-weight: bold;
                padding: 2px 6px;
                border-radius: 4px;
            }
        """)
        temp_top.addWidget(self.temp_status_pill)
        temp_layout.addLayout(temp_top)
        
        temp_val_row = QHBoxLayout()
        self.temp_val_label = QLabel("-- °C")
        self.temp_val_label.setStyleSheet("color: #ffffff; font-size: 24px; font-weight: bold;")
        temp_val_row.addWidget(self.temp_val_label)
        temp_val_row.addStretch()
        
        self.temp_headroom_label = QLabel("Headroom: --")
        self.temp_headroom_label.setStyleSheet("color: #8892b0; font-size: 11px;")
        temp_val_row.addWidget(self.temp_headroom_label)
        self.memory_temp_label = QLabel("Mem: --")
        self.memory_temp_label.setStyleSheet("color: #d946ef; font-size: 11px;")
        temp_val_row.addWidget(self.memory_temp_label)
        temp_layout.addLayout(temp_val_row)
        
        self.temp_bar = ProgressBar()
        self.temp_bar.setObjectName("TempBar")
        self.temp_bar.setMaxValue(110)
        self.temp_bar.setValue(0)
        self.temp_bar.setBarColor(QColor("#ff6b35"))
        temp_layout.addWidget(self.temp_bar)
        
        hero_grid.addWidget(temp_frame, 0, 0)
        
        # Power Hero Panel
        power_frame = QFrame()
        power_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(26, 37, 61, 0.6);
                border: 1px solid rgba(46, 213, 115, 0.3);
                border-radius: 10px;
                padding: 12px;
            }
        """)
        power_layout = QVBoxLayout(power_frame)
        power_layout.setSpacing(6)
        power_layout.setContentsMargins(10, 10, 10, 10)
        
        power_top = QHBoxLayout()
        power_title = QLabel("⚡ POWER TELEMETRY")
        power_title.setStyleSheet("color: #2ed573; font-weight: bold; font-size: 11px;")
        power_top.addWidget(power_title)
        power_top.addStretch()
        
        self.power_pct_pill = QLabel("0.0% TDP")
        self.power_pct_pill.setStyleSheet("""
            QLabel {
                background-color: rgba(46, 213, 115, 0.2);
                color: #2ed573;
                font-size: 10px;
                font-weight: bold;
                padding: 2px 6px;
                border-radius: 4px;
            }
        """)
        power_top.addWidget(self.power_pct_pill)
        power_layout.addLayout(power_top)
        
        power_val_row = QHBoxLayout()
        self.power_val_label = QLabel("-- W / -- W")
        self.power_val_label.setStyleSheet("color: #ffffff; font-size: 24px; font-weight: bold;")
        power_val_row.addWidget(self.power_val_label)
        power_layout.addLayout(power_val_row)
        
        self.power_bar = ProgressBar()
        self.power_bar.setObjectName("PowerBar")
        self.power_bar.setMaxValue(100)
        self.power_bar.setValue(0)
        self.power_bar.setBarColor(QColor("#2ed573"))
        power_layout.addWidget(self.power_bar)
        
        hero_grid.addWidget(power_frame, 0, 1)
        main_layout.addLayout(hero_grid)
        
        # Secondary Metrics Row: VRAM & Utilization
        secondary_layout = QHBoxLayout()
        secondary_layout.setSpacing(15)
        
        self.memory_bar = ProgressBar()
        self.memory_bar.setObjectName("MemoryBar")
        self.memory_bar.setLabel("VRAM Usage")
        self.memory_bar.setUnit("")
        self.memory_bar.setMaxValue(100)
        self.memory_bar.setValue(0)
        self.memory_bar.setBarColor(QColor("#7b2cbf"))
        secondary_layout.addWidget(self.memory_bar, 1)
        
        self.util_bar = ProgressBar()
        self.util_bar.setObjectName("UtilBar")
        self.util_bar.setLabel("Core Util")
        self.util_bar.setUnit("%")
        self.util_bar.setMaxValue(100)
        self.util_bar.setValue(0)
        self.util_bar.setBarColor(QColor("#00d4ff"))
        secondary_layout.addWidget(self.util_bar, 1)
        
        main_layout.addLayout(secondary_layout)
    
    def set_gpu_name(self, name: str):
        """Set the GPU name"""
        self._name = name
        if hasattr(self, 'name_label'):
            self.name_label.setText(name)
    
    def update_metrics(self, gpu_info):
        """Update telemetry cards and progress bars with live GPU info"""
        if gpu_info.temperature is not None:
            self.temp_val_label.setText(f"{gpu_info.temperature} °C")
            self.temp_bar.setValue(gpu_info.temperature)
            
            thermal = gpu_info.get_thermal_status()
            self.temp_status_pill.setText(thermal['status'])
            self.temp_status_pill.setStyleSheet(f"""
                QLabel {{
                    background-color: {thermal['color']}22;
                    color: {thermal['color']};
                    font-size: 10px;
                    font-weight: bold;
                    padding: 2px 6px;
                    border-radius: 4px;
                    border: 1px solid {thermal['color']}55;
                }}
            """)
            self.temp_headroom_label.setText(f"Headroom: +{thermal['headroom']}°C to Safe ({thermal['safe_limit']}°C)")

        if gpu_info.memory_temperature is not None:
            self.memory_temp_label.setText(f"Mem: {gpu_info.memory_temperature} °C")
        else:
            self.memory_temp_label.setText("Mem: N/A")
        
        if gpu_info.power_usage is not None and gpu_info.power_limit is not None and gpu_info.power_limit > 0:
            self.power_val_label.setText(f"{gpu_info.power_usage:.0f} W / {gpu_info.power_limit:.0f} W")
            power_pct = min((gpu_info.power_usage / gpu_info.power_limit) * 100, 100.0)
            self.power_bar.setValue(power_pct)
            self.power_pct_pill.setText(f"{power_pct:.1f}% TDP")
        else:
            self.power_val_label.setText("N/A")
            self.power_bar.setValue(0)
            self.power_pct_pill.setText("N/A")
            
        if gpu_info.memory_total > 0:
            mem_percent = (gpu_info.memory_used / gpu_info.memory_total) * 100
            self.memory_bar.setValue(mem_percent)
            self.memory_bar.setLabel(f"VRAM: {gpu_info.memory_used} / {gpu_info.memory_total} MiB")
            
        if hasattr(self, 'util_bar'):
            self.util_bar.setValue(gpu_info.gpu_utilization)
            
        if hasattr(self, 'meta_label'):
            fan_str = f"Fan: {gpu_info.fan_speed}%" if gpu_info.fan_speed is not None else "Fan: Enclosure/Passive"
            self.meta_label.setText(f"Bus: {gpu_info.bus_id} • {gpu_info.display_mode} • {fan_str}")


class MultiGPUCards(QWidget):
    """Container that keeps its GPU cards in sync with the current GPU list"""

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(0, 0, 0, 0)

        self.cards: list[GPUCard] = []

    def set_gpus(self, gpu_list):
        """Create, update, or remove cards so they match gpu_list exactly.

        Cards are keyed by position; when the GPU list shrinks (e.g. an eGPU
        disconnects) the surplus cards are destroyed instead of lingering with
        stale data.
        """
        # Create cards on demand
        while len(self.cards) < len(gpu_list):
            card = GPUCard(len(self.cards))
            self.layout().addWidget(card)
            self.cards.append(card)

        # Remove surplus cards
        while len(self.cards) > len(gpu_list):
            card = self.cards.pop()
            self.layout().removeWidget(card)
            card.setParent(None)
            card.deleteLater()

        # Update names and metrics
        for card, gpu in zip(self.cards, gpu_list):
            card.set_gpu_name(gpu.name)
            card.update_metrics(gpu)

    def clear_cards(self):
        """Remove all cards from the container"""
        for card in self.cards:
            self.layout().removeWidget(card)
            card.setParent(None)
            card.deleteLater()
        self.cards.clear()