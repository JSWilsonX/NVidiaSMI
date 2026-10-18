"""
GPU data models for storing and managing GPU information
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


@dataclass
class ProcessInfo:
    """Represents a process using the GPU"""
    gpu_id: int
    pid: int
    process_type: str  # C+G, C, G, etc.
    process_name: str
    memory_usage: Optional[int]  # in MiB


@dataclass
class GPUInfo:
    """Represents a single GPU's information"""
    gpu_id: int
    name: str
    bus_id: str
    display_mode: str
    fan_speed: Optional[int]  # percentage
    temperature: Optional[int]  # Celsius
    performance_state: str  # P0, P1, etc.
    power_usage: Optional[float]  # Watts
    power_limit: Optional[float]  # Watts
    memory_used: int  # MiB
    memory_total: int  # MiB
    gpu_utilization: int  # percentage
    compute_mode: str
    processes: List[ProcessInfo] = field(default_factory=list)
    
    def get_fan_gauge_value(self) -> float:
        """Convert fan speed to gauge value (0-100)"""
        return self.fan_speed if self.fan_speed is not None else 0
    
    def get_temp_gauge_value(self) -> float:
        """Convert temperature to gauge value (0-100 scale for display)"""
        # Map typical GPU temperatures (20-95°C) to 0-100
        if self.temperature is None:
            return 0
        return min(max((self.temperature - 20) * 1.3, 0), 100)
    
    def get_memory_gauge_value(self) -> float:
        """Convert memory usage to gauge value (0-100%)"""
        if self.memory_total == 0:
            return 0
        return (self.memory_used / self.memory_total) * 100
    
    def get_power_gauge_value(self) -> float:
        """Convert power usage to gauge value (0-100%)"""
        if self.power_limit is None or self.power_limit == 0:
            return 0
        return min((self.power_usage / self.power_limit) * 100, 100)


@dataclass
class HistoryPoint:
    """Single point in the historical data"""
    timestamp: datetime
    gpu_id: int
    values: dict  # {'utilization': int, 'memory_used': int, 'temperature': int, 'power': float}


class GPUDatabase:
    """Manages GPU data and history"""
    def __init__(self):
        self.gpus: List[GPUInfo] = []
        self.history: List[HistoryPoint] = []
        self.max_history_points = 300
    
    def add_gpu(self, gpu: GPUInfo):
        """Add or update a GPU"""
        existing = next((g for g in self.gpus if g.gpu_id == gpu.gpu_id), None)
        if existing:
            self.gpus.remove(existing)
        self.gpus.append(gpu)
    
    def add_history_point(self, point: HistoryPoint):
        """Add a history point and maintain history size limit"""
        self.history.append(point)
        # Keep only the most recent points
        if len(self.history) > self.max_history_points:
            self.history = self.history[-self.max_history_points:]