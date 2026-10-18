"""
Utility functions for the GPU monitor app
"""
import subprocess
from datetime import datetime


def format_time(value: float) -> str:
    """Format time in seconds to readable string"""
    if value < 60:
        return f"{value:.1f}s"
    elif value < 3600:
        return f"{value/60:.1f}m"
    else:
        return f"{value/3600:.1f}h"


def format_memory(value: int) -> str:
    """Format memory in MiB to readable string"""
    if value < 1024:
        return f"{value}MiB"
    elif value < 1024 * 1024:
        return f"{value/1024:.1f}GiB"
    else:
        return f"{value/(1024*1024):.1f}TiB"


def format_temperature(value: float) -> str:
    """Format temperature in Celsius"""
    return f"{value:.0f}°C"


def format_percentage(value: float, decimals: int = 1) -> str:
    """Format a value as percentage"""
    return f"{min(max(value, 0), 100):.{decimals}f}%"


def get_nvidia_smi_output() -> str:
    """Run nvidia-smi and return output"""
    try:
        result = subprocess.run(
            ['nvidia-smi'],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            return result.stdout
        return ""
    except Exception:
        return ""


def get_timestamp() -> datetime:
    """Get current timestamp"""
    return datetime.now()