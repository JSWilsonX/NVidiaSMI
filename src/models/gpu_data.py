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
    memory_temperature: Optional[int] = None  # Memory/junction Celsius
    max_operating_temp: Optional[int] = None  # NVIDIA Max Operating Temperature
    processes: List[ProcessInfo] = field(default_factory=list)

    def get_fan_gauge_value(self) -> float:
        """Convert fan speed to gauge value (0-100)"""
        return self.fan_speed if self.fan_speed is not None else 0.0

    def get_temp_gauge_value(self) -> float:
        """Convert temperature to gauge value (0-100 scale for display)"""
        # Map typical GPU temperatures (20-95°C) to 0-100
        if self.temperature is None:
            return 0.0
        # Linear mapping: (temp - min) / (max - min) * 100, clamped to [0, 100]
        value = ((self.temperature - 20) / (95 - 20)) * 100
        return max(0.0, min(100.0, value))

    def get_memory_gauge_value(self) -> float:
        """Convert memory usage to gauge value (0-100%)"""
        if self.memory_total == 0:
            return 0.0
        return (self.memory_used / self.memory_total) * 100

    def get_power_gauge_value(self) -> float:
        """Convert power usage to gauge value (0-100%)"""
        if self.power_limit is None or self.power_limit == 0:
            return 0.0
        return min((self.power_usage / self.power_limit) * 100, 100.0)
    def get_thermal_status(self) -> dict:
        """Get thermal status and breakpoints.

        Prefers the hardware-reported max operating temperature (NVML) so the
        status matches the limit shown on the Monitoring chart. Falls back to
        name-based defaults when the driver does not report a limit.
        """
        temp = self.temperature if self.temperature is not None else 0
        name_lower = self.name.lower()
        is_tesla = 'tesla' in name_lower or 'v100' in name_lower or 'pg500' in name_lower

        if self.max_operating_temp is not None:
            # Hardware-reported limit: derive status bands from it.
            safe_limit = self.max_operating_temp
            throttle_limit = safe_limit
            if temp <= 0.55 * safe_limit:
                status, color = "OPTIMAL • IDLE", "#00f0ff"
            elif temp <= 0.85 * safe_limit:
                status, color = "NORMAL", "#00e676"
            elif temp < safe_limit:
                status, color = "HEAVY LOAD • WARM", "#ffab00"
            else:
                status, color = "THERMAL THROTTLE RISK", "#ff1744"
        else:
            safe_limit, throttle_limit, status, color = self._fallback_thermal_limits(temp)

        headroom = safe_limit - temp
        return {
            'status': status,
            'color': color,
            'headroom': headroom,
            'safe_limit': safe_limit,
            'throttle_limit': throttle_limit,
            'is_tesla': is_tesla
        }

    def _fallback_thermal_limits(self, temp: int) -> tuple:
        """Name-based thermal breakpoints for GPUs that don't report a max temp."""
        name_lower = self.name.lower()
        is_tesla = 'tesla' in name_lower or 'v100' in name_lower or 'pg500' in name_lower

        if is_tesla:
            # Tesla V100 breakpoints
            safe_limit = 83
            throttle_limit = 87
            if temp <= 45:
                status, color = "OPTIMAL • IDLE", "#00f0ff"
            elif temp <= 75:
                status, color = "NORMAL • COMPUTE", "#00e676"
            elif temp < throttle_limit:
                status, color = "ELEVATED • WARM", "#ffab00"
            else:
                status, color = "THROTTLING RISK", "#ff1744"
        else:
            # RTX 3090 / GeForce breakpoints
            safe_limit = 85
            throttle_limit = 105
            if temp <= 50:
                status, color = "OPTIMAL • IDLE", "#00f0ff"
            elif temp <= 75:
                status, color = "NORMAL • GAMING", "#00e676"
            elif temp < throttle_limit:
                status, color = "HEAVY LOAD • WARM", "#ffab00"
            else:
                status, color = "THERMAL THROTTLE", "#ff1744"

        return safe_limit, throttle_limit, status, color


@dataclass
class HistoryPoint:
    """Single point in the historical data"""
    timestamp: datetime
    gpu_id: int
    values: dict  # Includes utilization, memory_used, temperature, memory_temperature, and power


class GPUDatabase:
    """Manages GPU data and history"""

    def __init__(self, max_history_points=300):
        self.gpus = []
        self.history = []
        self.max_history_points = max_history_points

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

