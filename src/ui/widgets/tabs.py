"""
Tab widgets for process and monitoring tabs
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QLabel, QFrame, QGraphicsDropShadowEffect, QGridLayout
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QTime


class ProcessTab(QWidget):
    """Process tab displaying GPU processes"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(15)
        
        # Create process table
        self.process_table = QTableWidget()
        self.process_table.setColumnCount(6)
        self.process_table.setHorizontalHeaderLabels([
            "GPU", "PID", "Type", "Process Name", "Memory Usage"
        ])
        
        # Style the table
        self.process_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.process_table.verticalHeader().setVisible(False)
        self.process_table.setAlternatingRowColors(True)
        self.process_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.process_table.setStyleSheet("""
            QTableWidget {
                background-color: #1a1a2e;
                color: #e0e0e0;
                border: 1px solid #3a3a4a;
                gridline-color: #2a2a3a;
                font-size: 12px;
            }
            
            QTableWidget::item {
                padding: 5px;
            }
            
            QTableWidget::item:selected {
                background-color: #0a0a12;
                color: #00d4ff;
            }
            
            QHeaderView::section {
                background-color: #2a2a3a;
                padding: 8px;
                font-weight: bold;
                color: #888888;
                border: none;
                border-bottom: 1px solid #3a3a4a;
            }
            
            QTableWidget::horizontalHeader {
                margin-bottom: 0;
            }
        """)
        
        self.layout.addWidget(self.process_table)
        
        # Info label
        info_label = QLabel("No processes using GPU detected.")
        info_label.setObjectName("InfoLabel")
        info_label.setStyleSheet("""
            QLabel#InfoLabel {
                color: #666666;
                font-style: italic;
                padding: 10px;
            }
        """)
        self.info_label = info_label
        self.layout.addWidget(info_label, alignment=Qt.AlignmentFlag.AlignCenter)
    
    def update_processes(self, processes):
        """Update the process table with new data"""
        if not processes:
            self.process_table.setVisible(False)
            self.info_label.setVisible(True)
            return
        
        self.process_table.setVisible(True)
        self.info_label.setVisible(False)
        
        # Clear existing rows
        self.process_table.setRowCount(0)
        
        # Add new processes
        for proc in processes:
            row = self.process_table.rowCount()
            self.process_table.insertRow(row)
            
            # GPU ID
            gpu_item = QTableWidgetItem(str(proc.gpu_id))
            gpu_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.process_table.setItem(row, 0, gpu_item)
            
            # PID
            pid_item = QTableWidgetItem(str(proc.pid))
            pid_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.process_table.setItem(row, 1, pid_item)
            
            # Process type
            type_item = QTableWidgetItem(proc.process_type)
            type_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.process_table.setItem(row, 2, type_item)
            
            # Process name (truncate if too long)
            name_item = QTableWidgetItem(self._truncate_text(proc.process_name, 40))
            self.process_table.setItem(row, 3, name_item)
            
            # Memory usage
            mem_str = "N/A"
            if proc.memory_usage is not None:
                mem_str = f"{proc.memory_usage} MiB"
            mem_item = QTableWidgetItem(mem_str)
            mem_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.process_table.setItem(row, 4, mem_item)
    
    def _truncate_text(self, text: str, max_len: int) -> str:
        """Truncate text to maximum length"""
        if len(text) <= max_len:
            return text
        return text[:max_len-3] + "..."


# Import matplotlib after checking availability
try:
    import matplotlib
    matplotlib.use('Agg')
    
    from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
    from matplotlib.figure import Figure
    
    class MplCanvas(FigureCanvas):
        """Matplotlib canvas widget for Qt"""
        
        def __init__(self, parent=None, width=5, height=4, dpi=100):
            self.fig = Figure(figsize=(width, height), dpi=dpi)
            super(MplCanvas, self).__init__(self.fig)
            
            # Set dark background
            self.fig.patch.set_facecolor('#1a1a2e')
            self.ax = self.fig.add_subplot(111)
            self.ax.set_facecolor('#1a1a2e')
            self.ax.spines['bottom'].set_color('#3a3a4a')
            self.ax.spines['top'].set_color('#3a3a4a')
            self.ax.spines['left'].set_color('#3a3a4a')
            self.ax.spines['right'].set_color('#3a3a4a')
            self.ax.tick_params(colors='#aaaaaa', grid_color='#2a2a3a')
            self.ax.grid(True, alpha=0.1)
            
            # Set transparent labels
            for label in self.ax.get_xticklabels() + self.ax.get_yticklabels():
                label.set_color('#888888')
        
        def clear(self):
            """Clear the plot"""
            self.ax.clear()
            self.fig.patch.set_facecolor('#1a1a2e')
            self.ax.set_facecolor('#1a1a2e')
            self.ax.spines['bottom'].set_color('#3a3a4a')
            self.ax.spines['top'].set_color('#3a3a4a')
            self.ax.spines['left'].set_color('#3a3a4a')
            self.ax.spines['right'].set_color('#3a3a4a')
            self.ax.tick_params(colors='#aaaaaa', grid_color='#2a2a3a')
            self.ax.grid(True, alpha=0.1)
            for label in self.ax.get_xticklabels() + self.ax.get_yticklabels():
                label.set_color('#888888')
    
    class MonitoringTab(QWidget):
        """Monitoring tab displaying historical graphs"""
        
        def __init__(self, parent=None):
            super().__init__(parent)
            
            self.layout = QVBoxLayout(self)
            self.layout.setContentsMargins(0, 0, 0, 0)
            self.layout.setSpacing(15)
            
            # Create graph container with grid layout
            self.graph_grid = QGridLayout()
            self.graph_grid.setSpacing(10)
            
            # Storage for history data
            self.history_data = {
                'timestamps': [],
                'utilization': [],
                'memory': [],
                'temperature': [],
                'power': []
            }
            
            # Create graph widgets
            self._create_graphs()
            
            self.layout.addLayout(self.graph_grid)
        
        def _create_graphs(self):
            """Create all the matplotlib graphs"""
            config = [
                ('GPU Utilization', '#00d4ff'),
                ('Memory Usage (MiB)', '#7b2cbf'),
                ('Temperature (°C)', '#ff6b35'),
                ('Power Usage (W)', '#2ed573')
            ]
            
            self._canvases = []
            
            for i, (title, color) in enumerate(config):
                frame = QFrame()
                frame.setObjectName("GraphFrame")
                frame.setStyleSheet(f"""
                    QFrame#GraphFrame {{
                        background-color: #1a1a2e;
                        border-radius: 8px;
                        border: 1px solid #3a3a4a;
                    }}
                """)
                
                layout = QVBoxLayout(frame)
                layout.setContentsMargins(10, 10, 10, 10)
                layout.setSpacing(5)
                
                # Title
                title_label = QLabel(title)
                title_label.setStyleSheet(f"""
                    QLabel {{
                        font-weight: bold;
                        color: {color};
                        font-size: 13px;
                    }}
                """)
                layout.addWidget(title_label, alignment=Qt.AlignmentFlag.AlignLeft)
                
                # Create canvas for this graph
                canvas = MplCanvas(self, width=5, height=3, dpi=80)
                canvas.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
                
                # Store canvas and color for updates
                canvas.graph_color = color
                canvas.graph_title = title
                
                layout.addWidget(canvas, 1)
                
                row = i // 2
                col = i % 2
                self.graph_grid.addWidget(frame, row, col)
                
                self._canvases.append(canvas)
        
        def update_data(self, history_points):
            """Update graphs with new data"""
            if not history_points or len(history_points) < 2:
                return
            
            import numpy as np
            
            # Extract data
            timestamps = [p.timestamp for p in history_points]
            values = {
                'utilization': [p.values.get('utilization', 0) for p in history_points],
                'memory': [p.values.get('memory_used', 0) for p in history_points],
                'temperature': [p.values.get('temperature', 0) for p in history_points],
                'power': [p.values.get('power', 0) for p in history_points]
            }
            
            # Update each canvas
            plots = [
                ('GPU Utilization', 'Utilization %', '#00d4ff'),
                ('Memory Usage (MiB)', 'Memory (MiB)', '#7b2cbf'),
                ('Temperature (°C)', 'Temperature (°C)', '#ff6b35'),
                ('Power Usage (W)', 'Power (W)', '#2ed573')
            ]
            
            for i, ((title, ylabel, color)) in enumerate(plots):
                if i < len(self._canvases):
                    canvas = self._canvases[i]
                    ax = canvas.ax
                    
                    # Clear and plot
                    ax.clear()
                    
                    x_values = list(range(len(timestamps)))
                    y_values = values.get(ylabel.split()[0].lower(), [0] * len(x_values))
                    
                    if y_values:
                        ax.plot(x_values, y_values, color=color, linewidth=2)
                        
                        # Set axis limits
                        max_y = max(y_values) * 1.1 if y_values else 100
                        min_y = min(y_values) * 0.9 if y_values and min(y_values) > 0 else 0
                        
                        ax.set_xlim(0, len(timestamps))
                        ax.set_ylim(min_y, max(max_y, min_y + 1))
                        
                        # Labels
                        ax.set_xlabel('Time (s)', color='#888888')
                        ax.set_ylabel(ylabel, color='#888888')
                        
                        # Title
                        title = title.split('(')[0].strip() if '(' in title else title
                        ax.set_title(title, fontsize=12, color=color)
                        
                        canvas.draw()
        
        def clear_data(self):
            """Clear all graph data"""
            for canvas in self._canvases:
                canvas.ax.clear()

except ImportError:
    # Fallback if matplotlib is not available
    class MonitoringTab(QWidget):
        """Monitoring tab with fallback display"""
        
        def __init__(self, parent=None):
            super().__init__(parent)
            
            layout = QVBoxLayout(self)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.setSpacing(15)
            
            # Create placeholder
            label = QLabel("Matplotlib not available. Install matplotlib>=3.7.0 for real-time graphs.")
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setStyleSheet("""
                QLabel {
                    color: #888888;
                    font-style: italic;
                    padding: 40px;
                }
            """)
            
            layout.addWidget(label, 1)
        
        def update_data(self, history_points):
            """Update method stub"""
            pass
        
        def clear_data(self):
            """Clear method stub"""
            pass


__all__ = ['ProcessTab', 'MonitoringTab']