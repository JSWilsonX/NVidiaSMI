"""
UI widget modules
"""
from .gauges import CircularGauge
from .progress_bar import ProgressBar
from .gpu_card import GPUCard, MultiGPUCards
from .tabs import ProcessTab, MonitoringTab
from .main_window import MainWindow

__all__ = [
    'CircularGauge',
    'ProgressBar', 
    'GPUCard',
    'MultiGPUCards',
    'ProcessTab',
    'MonitoringTab',
    'MainWindow'
]