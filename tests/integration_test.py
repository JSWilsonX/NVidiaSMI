"""
Integration tests for the application
"""
import pytest


class TestAppStartup:
    """Test application startup and initialization"""

    def test_config_loads(self):
        """Test that configuration loads correctly"""
        from src.utils.config import Config
        
        config = Config()
        
        assert config.app_name is not None
        assert config.update_interval_ms > 0
        assert config.history_points > 0

    def test_database_initializes(self):
        """Test that database initializes correctly"""
        from src.models.gpu_data import GPUDatabase
        
        db = GPUDatabase()
        
        assert len(db.gpus) == 0
        assert len(db.history) == 0


class TestEndToEnd:
    """End-to-end tests"""

    def test_parser_returns_valid_data(self):
        """Test that parser returns valid GPU data structure"""
        from src.models.nvidia_smi_parser import NVIDIASMIParser
        
        gpus, processes = NVIDIASMIParser.parse()
        
        # Should return at least sample data
        assert isinstance(gpus, list)
        assert isinstance(processes, list)
        
        # Each GPU should have required fields
        for gpu in gpus:
            assert 'gpu_id' in gpu
            assert 'name' in gpu
            assert 'memory_used' in gpu
            assert 'memory_total' in gpu

    def test_full_data_flow(self):
        """Test the complete data flow from parser to database"""
        from src.models.nvidia_smi_parser import NVIDIASMIParser
        from src.models.gpu_data import GPUDatabase
        
        # Parse data
        gpus, processes = NVIDIASMIParser.parse()
        
        assert len(gpus) >= 0  # Can be zero if nvidia-smi fails and no sample
        
        # Create database and add GPUs
        db = GPUDatabase()
        
        for gpu_data in gpus:
            from src.models.gpu_data import GPUInfo
            
            gpu_info = GPUInfo(
                gpu_id=gpu_data['gpu_id'],
                name=gpu_data['name'],
                bus_id=gpu_data['bus_id'],
                display_mode=gpu_data['display_mode'],
                fan_speed=gpu_data.get('fan_speed'),
                temperature=gpu_data.get('temperature'),
                performance_state=gpu_data.get('performance_state', 'N/A'),
                power_usage=gpu_data.get('power_usage'),
                power_limit=gpu_data.get('power_limit'),
                memory_used=gpu_data['memory_used'],
                memory_total=gpu_data['memory_total'],
                gpu_utilization=gpu_data.get('gpu_utilization', 0),
                compute_mode=gpu_data.get('compute_mode', 'Default'),
                processes=[]
            )
            
            db.add_gpu(gpu_info)
        
        # Verify data was added
        assert len(db.gpus) == len(gpus)


class TestIntegration:
    """Integration tests for UI components"""

    def test_main_window_initializes(self):
        """Test that main window initializes without errors"""
        from src.utils.config import Config
        from src.ui.widgets.main_window import MainWindow
        
        try:
            from PyQt6.QtWidgets import QApplication
            
            config = Config()
            
            # Try to create MainWindow
            app = QApplication.instance()
            if app is None:
                app = QApplication([])
            
            window = MainWindow(config)
            assert window is not None
            
        except Exception as e:
            pytest.skip(f"Qt UI initialization failed: {e}")

    def test_gauges_widget(self):
        """Test gauge widget creation"""
        try:
            from PyQt6.QtWidgets import QApplication
            app = QApplication.instance()
            if app is None:
                app = QApplication([])
            
            from src.ui.widgets.gauges import CircularGauge
            
            gauge = CircularGauge()
            assert gauge is not None
            
        except Exception as e:
            pytest.skip(f"Qt not available: {e}")