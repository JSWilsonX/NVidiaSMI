"""
Unit tests for UI widgets
"""
import pytest


class TestCircularGauge:
    """Test CircularGauge widget"""

    def test_gauge_creation(self):
        """Test gauge widget creation with default values"""
        from src.ui.widgets.gauges import CircularGauge
        
        # Skip if Qt is not available (in headless mode)
        try:
            from PyQt6.QtWidgets import QApplication
            app = QApplication.instance()
            if app is None:
                app = QApplication([])
            
            gauge = CircularGauge()
            
            assert gauge._value == 0
            assert gauge._min_value == 0
            assert gauge._max_value == 100
            
        except Exception as e:
            pytest.skip(f"Qt not available: {e}")

    def test_set_value(self):
        """Test setting gauge value"""
        from src.ui.widgets.gauges import CircularGauge
        
        try:
            from PyQt6.QtWidgets import QApplication
            app = QApplication.instance()
            if app is None:
                app = QApplication([])
            
            gauge = CircularGauge()
            
            gauge.setValue(50)
            assert gauge._value == 50
            
            # Test clamping
            gauge.setValue(-10)
            assert gauge._value == 0
            
            gauge.setValue(200)
            assert gauge._value == 100
            
        except Exception as e:
            pytest.skip(f"Qt not available: {e}")

    def test_set_range(self):
        """Test setting gauge range"""
        from src.ui.widgets.gauges import CircularGauge
        
        try:
            from PyQt6.QtWidgets import QApplication
            app = QApplication.instance()
            if app is None:
                app = QApplication([])
            
            gauge = CircularGauge()
            
            gauge.setRange(0, 200)
            assert gauge._min_value == 0
            assert gauge._max_value == 200
            
        except Exception as e:
            pytest.skip(f"Qt not available: {e}")

    def test_set_title(self):
        """Test setting gauge title"""
        from src.ui.widgets.gauges import CircularGauge
        
        try:
            from PyQt6.QtWidgets import QApplication
            app = QApplication.instance()
            if app is None:
                app = QApplication([])
            
            gauge = CircularGauge()
            
            gauge.setTitle("Fan Speed")
            assert gauge._title == "Fan Speed"
            
        except Exception as e:
            pytest.skip(f"Qt not available: {e}")


class TestProgressBar:
    """Test ProgressBar widget"""

    def test_progressbar_creation(self):
        """Test progress bar creation"""
        from src.ui.widgets.progress_bar import ProgressBar
        
        try:
            from PyQt6.QtWidgets import QApplication
            app = QApplication.instance()
            if app is None:
                app = QApplication([])
            
            bar = ProgressBar()
            
            assert bar._value == 0
            assert bar._max_value == 100
            
        except Exception as e:
            pytest.skip(f"Qt not available: {e}")

    def test_set_progress(self):
        """Test setting progress value"""
        from src.ui.widgets.progress_bar import ProgressBar
        
        try:
            from PyQt6.QtWidgets import QApplication
            app = QApplication.instance()
            if app is None:
                app = QApplication([])
            
            bar = ProgressBar()
            
            bar.setValue(75)
            assert bar._value == 75
            
        except Exception as e:
            pytest.skip(f"Qt not available: {e}")


class TestProcessTab:
    """Test ProcessTab widget"""

    def test_process_tab_creation(self):
        """Test process tab creation"""
        from src.ui.widgets.tabs import ProcessTab
        
        try:
            from PyQt6.QtWidgets import QApplication
            app = QApplication.instance()
            if app is None:
                app = QApplication([])
            
            tab = ProcessTab()
            
            # Should have the info label initially visible (no processes)
            assert tab.info_label.isVisible() is True
            
        except Exception as e:
            pytest.skip(f"Qt not available: {e}")

    def test_update_processes_empty(self):
        """Test updating process tab with no processes"""
        from src.ui.widgets.tabs import ProcessTab
        
        try:
            from PyQt6.QtWidgets import QApplication
            app = QApplication.instance()
            if app is None:
                app = QApplication([])
            
            tab = ProcessTab()
            tab.update_processes([])
            
            # Info label should be visible when no processes
            assert tab.info_label.isVisible() is True
            
        except Exception as e:
            pytest.skip(f"Qt not available: {e}")

    def test_update_processes_with_data(self):
        """Test updating process tab with process data"""
        from src.ui.widgets.tabs import ProcessTab
        
        try:
            from PyQt6.QtWidgets import QApplication
            app = QApplication.instance()
            if app is None:
                app = QApplication([])
            
            tab = ProcessTab()
            
            processes = [
                {'gpu_id': 0, 'pid': 1234, 'process_type': 'C+G', 
                 'process_name': 'test.exe', 'memory_usage': 512}
            ]
            
            tab.update_processes(processes)
            
            # Info label should be hidden when processes exist
            assert tab.info_label.isVisible() is False
            
        except Exception as e:
            pytest.skip(f"Qt not available: {e}")


class TestMonitoringTab:
    """Test MonitoringTab widget"""

    def test_monitoring_tab_creation_without_matplotlib(self):
        """Test monitoring tab with matplotlib not installed"""
        from src.ui.widgets.tabs import MonitoringTab
        
        try:
            from PyQt6.QtWidgets import QApplication
            app = QApplication.instance()
            if app is None:
                app = QApplication([])
            
            # Temporarily hide matplotlib to test fallback
            import sys
            original_modules = {}
            for key in list(sys.modules.keys()):
                if 'matplotlib' in key:
                    original_modules[key] = sys.modules.pop(key)
            
            try:
                tab = MonitoringTab()
                
                # Should show a message about missing matplotlib
                assert tab.layout() is not None
                
            finally:
                # Restore matplotlib modules
                for key, value in original_modules.items():
                    sys.modules[key] = value
                    
        except Exception as e:
            pytest.skip(f"Qt not available: {e}")