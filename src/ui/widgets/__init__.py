"""
UI widget modules
"""
from .progress_bar import ProgressBar
from .gpu_card import GPUCard, MultiGPUCards
from .tabs import ProcessTab, MonitoringTab
from .main_window import MainWindow

__all__ = [
    'ProgressBar',
    'GPUCard',
    'MultiGPUCards',
    'ProcessTab',
    'MonitoringTab',
    'MainWindow'
]