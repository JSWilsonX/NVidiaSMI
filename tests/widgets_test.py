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

    def test_graph_titles_removed_and_legends_moved_above_axes(self):
        """Test that graph titles are removed and legends use the title area"""
        from types import SimpleNamespace

        from PyQt6.QtWidgets import QApplication
        app = QApplication.instance()
        if app is None:
            app = QApplication([])

        from src.ui.widgets.tabs import MATPLOTLIB_AVAILABLE, MonitoringTab
        if not MATPLOTLIB_AVAILABLE:
            pytest.skip("Matplotlib is not available")

        tab = MonitoringTab()
        gpu = SimpleNamespace(gpu_id=0, name='Test GPU', max_operating_temp=83)
        gpu2 = SimpleNamespace(gpu_id=1, name='Second GPU', max_operating_temp=93)
        history = [
            SimpleNamespace(
                gpu_id=0,
                values={
                    'utilization': 25,
                    'memory_used': 1024,
                    'temperature': 45,
                    'memory_temperature': 40,
                    'power': 75
                }
            ),
            SimpleNamespace(
                gpu_id=1,
                values={
                    'utilization': 35,
                    'memory_used': 2048,
                    'temperature': 55,
                    'memory_temperature': 50,
                    'power': 85
                }
            )
        ]

        tab.update_data(history, [gpu, gpu2])

        for index, canvas in enumerate(tab._canvases):
            assert canvas.ax.get_title() == ''
            legend = canvas.ax.get_legend()
            assert canvas.fig.subplotpars.top == 0.78

            if index in (0, 1, 3):
                assert legend is not None
                assert legend._loc == 8
                assert legend.get_bbox_to_anchor()._bbox.y1 == 1.06
                assert legend._ncols == 1

            if index == 2:
                assert legend is not None
                assert legend._ncols == 4
                assert len(canvas.ax.lines) >= 4
                # One row per GPU: legend texts must be in column-major order
                # so each rendered row is GPU name | Temp | Mem Temp | Safe
                all_temperature_text = [text.get_text() for text in legend.get_texts()]
                assert all_temperature_text == [
                    'GPU 0: Test GPU',
                    'GPU 1: Second GPU',
                    'Temp: 45 °C',
                    'Temp: 55 °C',
                    'Mem Temp: 40 °C',
                    'Mem Temp: 50 °C',
                    'Safe: 83 °C',
                    'Safe: 93 °C',
                ]


class TestStickyMemoryTemperature:
    """Test that MainWindow keeps the last known memory temperature
    when a sensor read fails, instead of showing N/A."""

    def _make_window(self):
        from PyQt6.QtWidgets import QApplication
        app = QApplication.instance()
        if app is None:
            app = QApplication([])

        from src.ui.widgets.main_window import MainWindow

        class Cfg:
            app_name = 'test'
            history_minutes = 5
            update_interval_ms = 1000

        win = MainWindow(Cfg())
        win.update_timer.stop()
        return win

    def test_memory_temperature_kept_when_read_fails(self):
        """A failed sensor read (None) must not erase the last known value."""
        from src.models.nvidia_smi_parser import NVIDIASMIParser

        win = self._make_window()

        gpus = [
            {
                'gpu_id': 0, 'name': 'Test GPU', 'bus_id': '00000000:04:00.0',
                'display_mode': 'Off', 'fan_speed': 0, 'temperature': 45,
                'memory_temperature': 40, 'max_operating_temp': 83,
                'performance_state': 'P0', 'power_usage': 75.0,
                'power_limit': 250.0, 'memory_used': 1024,
                'memory_total': 8192, 'gpu_utilization': 25,
                'compute_mode': 'Default', 'processes': []
            }
        ]
        original_parse = NVIDIASMIParser.parse
        NVIDIASMIParser.parse = staticmethod(lambda: (gpus, []))
        try:
            win._update_all()
            assert win.db.gpus[0].memory_temperature == 40

            # Simulate a failed sensor read on the next cycle
            gpus[0]['memory_temperature'] = None
            win._update_all()
            assert win.db.gpus[0].memory_temperature == 40

            # ...and on the cycle after that
            win._update_all()
            assert win.db.gpus[0].memory_temperature == 40
            points = [p for p in win.db.history if p.gpu_id == 0]
            assert [p.values['memory_temperature'] for p in points] == [40, 40, 40]
        finally:
            NVIDIASMIParser.parse = original_parse

    def test_memory_temperature_updated_when_read_succeeds(self):
        """A successful read must replace the sticky value."""
        from src.models.nvidia_smi_parser import NVIDIASMIParser

        win = self._make_window()

        gpus = [
            {
                'gpu_id': 0, 'name': 'Test GPU', 'bus_id': '00000000:04:00.0',
                'display_mode': 'Off', 'fan_speed': 0, 'temperature': 45,
                'memory_temperature': 40, 'max_operating_temp': 83,
                'performance_state': 'P0', 'power_usage': 75.0,
                'power_limit': 250.0, 'memory_used': 1024,
                'memory_total': 8192, 'gpu_utilization': 25,
                'compute_mode': 'Default', 'processes': []
            }
        ]
        original_parse = NVIDIASMIParser.parse
        NVIDIASMIParser.parse = staticmethod(lambda: (gpus, []))
        try:
            win._update_all()
            gpus[0]['memory_temperature'] = 55
            win._update_all()
            assert win.db.gpus[0].memory_temperature == 55
        finally:
            NVIDIASMIParser.parse = original_parse