"""
Unit tests for GPU data models
"""
import pytest
from datetime import datetime


class TestProcessInfo:
    """Test ProcessInfo dataclass"""

    def test_create_process_info(self):
        from src.models.gpu_data import ProcessInfo
        
        proc = ProcessInfo(
            gpu_id=0,
            pid=1234,
            process_type="C+G",
            process_name="test.exe",
            memory_usage=512
        )
        
        assert proc.gpu_id == 0
        assert proc.pid == 1234
        assert proc.process_type == "C+G"
        assert proc.process_name == "test.exe"
        assert proc.memory_usage == 512

    def test_process_info_default_values(self):
        from src.models.gpu_data import ProcessInfo
        
        proc = ProcessInfo(
            gpu_id=0,
            pid=1234,
            process_type="C+G",
            process_name="test.exe",
            memory_usage=None
        )
        
        assert proc.memory_usage is None


class TestGPUInfo:
    """Test GPUInfo dataclass"""

    def test_create_gpu_info(self):
        from src.models.gpu_data import GPUInfo
        
        gpu = GPUInfo(
            gpu_id=0,
            name="Tesla PG500-216",
            bus_id="00000000:04:00.0",
            display_mode="Off",
            fan_speed=50,
            temperature=70,
            performance_state="P0",
            power_usage=100.0,
            power_limit=250.0,
            memory_used=8192,
            memory_total=32768,
            gpu_utilization=45,
            compute_mode="Default",
            memory_temperature=82
        )
        
        assert gpu.gpu_id == 0
        assert gpu.name == "Tesla PG500-216"
        assert gpu.fan_speed == 50
        assert gpu.temperature == 70
        assert gpu.memory_temperature == 82

    def test_gpu_gauge_values(self):
        from src.models.gpu_data import GPUInfo
        
        gpu = GPUInfo(
            gpu_id=0,
            name="RTX 3090",
            bus_id="00000000:0A:00.0",
            display_mode="On",
            fan_speed=50,
            temperature=70,
            performance_state="P0",
            power_usage=125.0,
            power_limit=350.0,
            memory_used=8192,
            memory_total=24576,
            gpu_utilization=45,
            compute_mode="Default"
        )
        
        # Test gauge value calculations
        assert gpu.get_fan_gauge_value() == 50.0
        assert gpu.get_memory_gauge_value() == pytest.approx(33.3, rel=0.1)
        assert gpu.get_power_gauge_value() == pytest.approx(35.7, rel=0.1)

    def test_gpu_temperature_gauge_mapping(self):
        from src.models.gpu_data import GPUInfo
        
        # Test temperature mapping (20°C = 0%, 95°C = 100%)
        gpu = GPUInfo(
            gpu_id=0,
            name="RTX 3090",
            bus_id="00000000:0A:00.0",
            display_mode="On",
            fan_speed=None,
            temperature=20,  # Minimum
            performance_state="N/A",
            power_usage=None,
            power_limit=None,
            memory_used=0,
            memory_total=0,
            gpu_utilization=0,
            compute_mode="Default"
        )
        
        assert gpu.get_temp_gauge_value() == 0.0

    def test_gpu_temperature_gauge_mapping_max(self):
        from src.models.gpu_data import GPUInfo
        
        gpu = GPUInfo(
            gpu_id=0,
            name="RTX 3090",
            bus_id="00000000:0A:00.0",
            display_mode="On",
            fan_speed=50,
            temperature=95,  # Maximum
            performance_state="P0",
            power_usage=200.0,
            power_limit=350.0,
            memory_used=16384,
            memory_total=24576,
            gpu_utilization=100,
            compute_mode="Default"
        )
        
        # With linear mapping: (95-20)/(95-20)*100 = 100%
        assert gpu.get_temp_gauge_value() == 100.0


class TestHistoryPoint:
    """Test HistoryPoint dataclass"""

    def test_create_history_point(self):
        from src.models.gpu_data import HistoryPoint

        point = HistoryPoint(
            timestamp=datetime(2024, 1, 1, 12, 0, 0),
            gpu_id=0,
            values={
                'utilization': 50,
                'memory_used': 8192,
                'temperature': 65,
                'power': 150.0
            }
        )

        assert point.timestamp == datetime(2024, 1, 1, 12, 0, 0)
        assert point.gpu_id == 0
        assert point.values['utilization'] == 50


def _make_gpu(temperature, max_operating_temp=None, name="NVIDIA GeForce RTX 3090"):
    from src.models.gpu_data import GPUInfo

    return GPUInfo(
        gpu_id=0,
        name=name,
        bus_id="00000000:0A:00.0",
        display_mode="On",
        fan_speed=None,
        temperature=temperature,
        performance_state="P0",
        power_usage=None,
        power_limit=None,
        memory_used=0,
        memory_total=0,
        gpu_utilization=0,
        compute_mode="Default",
        memory_temperature=None,
        max_operating_temp=max_operating_temp
    )


class TestThermalStatusHardwareLimit:
    """Thermal status derived from the hardware-reported max operating temp"""

    def test_idle_status_below_55_percent(self):
        gpu = _make_gpu(temperature=35, max_operating_temp=83)
        thermal = gpu.get_thermal_status()

        assert thermal['status'] == "OPTIMAL • IDLE"
        assert thermal['safe_limit'] == 83
        assert thermal['headroom'] == 48

    def test_normal_status_up_to_85_percent(self):
        gpu = _make_gpu(temperature=65, max_operating_temp=83)
        thermal = gpu.get_thermal_status()

        assert thermal['status'] == "NORMAL"
        assert thermal['headroom'] == 18

    def test_warm_status_between_85_and_limit(self):
        gpu = _make_gpu(temperature=75, max_operating_temp=83)
        thermal = gpu.get_thermal_status()

        assert thermal['status'] == "HEAVY LOAD • WARM"

    def test_throttle_risk_at_or_above_limit(self):
        gpu = _make_gpu(temperature=83, max_operating_temp=83)
        thermal = gpu.get_thermal_status()

        assert thermal['status'] == "THERMAL THROTTLE RISK"
        assert thermal['headroom'] == 0

        gpu_over = _make_gpu(temperature=90, max_operating_temp=83)
        thermal_over = gpu_over.get_thermal_status()
        assert thermal_over['status'] == "THERMAL THROTTLE RISK"
        assert thermal_over['headroom'] == -7

    def test_band_boundaries(self):
        # 0.55 * 83 = 45.65 -> 45 is OPTIMAL, 46 is NORMAL
        assert _make_gpu(45, 83).get_thermal_status()['status'] == "OPTIMAL • IDLE"
        assert _make_gpu(46, 83).get_thermal_status()['status'] == "NORMAL"
        # 0.85 * 83 = 70.55 -> 70 is NORMAL, 71 is WARM
        assert _make_gpu(70, 83).get_thermal_status()['status'] == "NORMAL"
        assert _make_gpu(71, 83).get_thermal_status()['status'] == "HEAVY LOAD • WARM"


class TestThermalStatusFallback:
    """Name-based fallback when the driver does not report a max temp"""

    def test_geforce_fallback(self):
        gpu = _make_gpu(temperature=60, max_operating_temp=None,
                        name="NVIDIA GeForce RTX 3090")
        thermal = gpu.get_thermal_status()

        assert thermal['safe_limit'] == 85
        assert thermal['status'] == "NORMAL • GAMING"
        assert thermal['is_tesla'] is False

    def test_tesla_fallback(self):
        gpu = _make_gpu(temperature=60, max_operating_temp=None,
                        name="Tesla PG500-216")
        thermal = gpu.get_thermal_status()

        assert thermal['safe_limit'] == 83
        assert thermal['status'] == "NORMAL • COMPUTE"
        assert thermal['is_tesla'] is True

    def test_tesla_fallback_throttling(self):
        gpu = _make_gpu(temperature=90, max_operating_temp=None,
                        name="Tesla V100")
        thermal = gpu.get_thermal_status()

        assert thermal['status'] == "THROTTLING RISK"

    def test_none_temperature_treated_as_zero(self):
        gpu = _make_gpu(temperature=None, max_operating_temp=83)
        thermal = gpu.get_thermal_status()

        assert thermal['status'] == "OPTIMAL • IDLE"
        assert thermal['headroom'] == 83


class TestGPUDatabase:
    """Test GPUDatabase class"""

    def test_create_database(self):
        from src.models.gpu_data import GPUDatabase
        
        db = GPUDatabase()
        assert db.gpus == []
        assert db.history == []
        assert db.max_history_points == 300

    def test_add_gpu(self):
        from src.models.gpu_data import GPUInfo, GPUDatabase
        
        db = GPUDatabase()
        
        gpu1 = GPUInfo(
            gpu_id=0,
            name="GPU 1",
            bus_id="0000:01:00.0",
            display_mode="On",
            fan_speed=None,
            temperature=None,
            performance_state="N/A",
            power_usage=None,
            power_limit=None,
            memory_used=0,
            memory_total=0,
            gpu_utilization=0,
            compute_mode="Default"
        )
        
        db.add_gpu(gpu1)
        assert len(db.gpus) == 1
        assert db.gpus[0].gpu_id == 0

    def test_update_existing_gpu(self):
        from src.models.gpu_data import GPUInfo, GPUDatabase
        
        db = GPUDatabase()
        
        gpu1 = GPUInfo(
            gpu_id=0,
            name="GPU 1",
            bus_id="0000:01:00.0",
            display_mode="On",
            fan_speed=None,
            temperature=None,
            performance_state="N/A",
            power_usage=None,
            power_limit=None,
            memory_used=0,
            memory_total=0,
            gpu_utilization=0,
            compute_mode="Default"
        )
        
        db.add_gpu(gpu1)
        assert len(db.gpus) == 1
        
        # Add same GPU with different name (update)
        gpu2 = GPUInfo(
            gpu_id=0,
            name="GPU 1 Updated",
            bus_id="0000:01:00.0",
            display_mode="On",
            fan_speed=None,
            temperature=None,
            performance_state="N/A",
            power_usage=None,
            power_limit=None,
            memory_used=0,
            memory_total=0,
            gpu_utilization=0,
            compute_mode="Default"
        )
        
        db.add_gpu(gpu2)
        assert len(db.gpus) == 1
        assert db.gpus[0].name == "GPU 1 Updated"

    def test_add_history_point(self):
        from src.models.gpu_data import HistoryPoint, GPUDatabase
        
        db = GPUDatabase()
        
        point1 = HistoryPoint(
            timestamp=datetime(2024, 1, 1, 12, 0, 0),
            gpu_id=0,
            values={'utilization': 50}
        )
        
        db.add_history_point(point1)
        assert len(db.history) == 1

    def test_max_history_points(self):
        from src.models.gpu_data import HistoryPoint, GPUDatabase
        
        db = GPUDatabase()
        db.max_history_points = 3
        
        for i in range(5):
            point = HistoryPoint(
                timestamp=datetime(2024, 1, 1, 12, i, 0),
                gpu_id=0,
                values={'utilization': i * 10}
            )
            db.add_history_point(point)
        
        # Should only keep last 3 points
        assert len(db.history) == 3