"""
Enhanced Monitoring Tab with real-time matplotlib graphs

Note: Requires matplotlib>=3.7.0 to display graphs.
If matplotlib is not available, shows a fallback message.
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QLabel, QFrame, QGraphicsDropShadowEffect, QGridLayout,
    QSizePolicy
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal


# Try to import matplotlib for graphing
try:
    import matplotlib
    import sys
    if 'pytest' in sys.modules:
        matplotlib.use('Agg')
    else:
        matplotlib.use('QtAgg')  # Use QtAgg backend
    
    from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
    from matplotlib.figure import Figure
    from matplotlib.lines import Line2D
    
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    try:
        matplotlib.use('Qt5Agg')
        from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
        from matplotlib.figure import Figure
        MATPLOTLIB_AVAILABLE = True
    except ImportError:
        MATPLOTLIB_AVAILABLE = False


class ProcessTab(QWidget):
    """Process tab displaying GPU processes"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(15)
        
        # Create process table
        self.process_table = QTableWidget()
        self.process_table.setColumnCount(5)
        self.process_table.setHorizontalHeaderLabels([
            "GPU", "PID", "Type", "Process Name", "Memory Usage"
        ])
        
        # Style the table & allocate tailored column widths
        header = self.process_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.process_table.setColumnWidth(0, 75)
        
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        self.process_table.setColumnWidth(1, 95)
        
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.process_table.setColumnWidth(2, 85)
        
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        self.process_table.setColumnWidth(4, 140)
        
        self.process_table.verticalHeader().setVisible(False)
        self.process_table.setAlternatingRowColors(True)
        self.process_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.process_table.setStyleSheet("""
            QTableWidget {
                background-color: #070a13;
                color: #e2e8f0;
                border: 1px solid rgba(0, 229, 255, 0.25);
                border-radius: 8px;
                gridline-color: #132238;
                font-size: 13px;
            }
            
            QTableWidget::item {
                padding: 8px 10px;
                border-bottom: 1px solid rgba(255, 255, 255, 0.03);
            }
            
            QTableWidget::item:selected {
                background-color: rgba(0, 212, 255, 0.2);
                color: #00e5ff;
            }
            
            QHeaderView::section {
                background-color: #0e1626;
                padding: 10px;
                font-weight: bold;
                color: #00d4ff;
                border: none;
                border-bottom: 1px solid rgba(0, 229, 255, 0.3);
                border-right: 1px solid rgba(255, 255, 255, 0.05);
            }
        """)
        
        self.layout.addWidget(self.process_table)
        
        # Info label
        info_label = QLabel("No processes using GPU detected.")
        info_label.setObjectName("InfoLabel")
        info_label.setStyleSheet("""
            QLabel#InfoLabel {
                color: #8892b0;
                font-style: italic;
                padding: 20px;
                font-size: 14px;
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
            
            # Extract attributes safely
            gpu_id = proc.gpu_id if hasattr(proc, 'gpu_id') else proc.get('gpu_id')
            pid = proc.pid if hasattr(proc, 'pid') else proc.get('pid')
            process_type = proc.process_type if hasattr(proc, 'process_type') else proc.get('process_type')
            process_name = proc.process_name if hasattr(proc, 'process_name') else proc.get('process_name')
            memory_usage = proc.memory_usage if hasattr(proc, 'memory_usage') else proc.get('memory_usage')
            
            # GPU ID
            gpu_item = QTableWidgetItem(f"GPU {gpu_id}")
            gpu_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.process_table.setItem(row, 0, gpu_item)
            
            # PID
            pid_item = QTableWidgetItem(str(pid))
            pid_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.process_table.setItem(row, 1, pid_item)
            
            # Process type
            type_item = QTableWidgetItem(str(process_type))
            type_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.process_table.setItem(row, 2, type_item)
            
            # Process name (with tooltip for full path)
            name_item = QTableWidgetItem(process_name)
            name_item.setToolTip(process_name)
            self.process_table.setItem(row, 3, name_item)
            
            # Memory usage
            mem_str = "N/A"
            if memory_usage is not None:
                mem_str = f"{memory_usage} MiB"
            mem_item = QTableWidgetItem(mem_str)
            mem_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.process_table.setItem(row, 4, mem_item)


class MonitoringTab(QWidget):
    """Monitoring tab displaying historical graphs"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(15)
        
        if not MATPLOTLIB_AVAILABLE:
            # Fallback when matplotlib is not available
            label = QLabel("Matplotlib not installed. Install with: pip install matplotlib>=3.7.0")
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setStyleSheet("""
                QLabel {
                    color: #666666;
                    font-style: italic;
                    padding: 40px;
                    background-color: #1a1a2e;
                    border-radius: 8px;
                    margin: 15px;
                }
            """)
            
            info_label = QLabel(
                "Historical graph monitoring will appear here when matplotlib is installed."
            )
            info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            info_label.setStyleSheet("""
                QLabel {
                    color: #888888;
                    font-size: 14px;
                    padding: 20px;
                }
            """)
            
            self.layout.addWidget(label, 1)
            self.layout.addWidget(info_label)
            return
        
        # Create graph container with grid layout
        self.graph_grid = QGridLayout()
        self.graph_grid.setSpacing(10)
        
        # Storage for history data and session peaks
        self.history_data = {
            'timestamps': [],
            'utilization': [],
            'memory': [],
            'temperature': [],
            'power': []
        }
        self._session_max = {}
        
        # Create graph widgets
        self._create_graphs()
        
        self.layout.addLayout(self.graph_grid)
    
    def _create_graphs(self):
        """Create all the matplotlib graphs"""
        try:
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
        except Exception as e:
            print(f"Warning: Could not create matplotlib graphs: {e}")
            global MATPLOTLIB_AVAILABLE
            MATPLOTLIB_AVAILABLE = False
    
    def update_data(self, history_points, gpus=None):
        """Update graphs with multi-GPU historical series data"""
        if not MATPLOTLIB_AVAILABLE or not history_points:
            return
        
        # Group history points by GPU ID
        by_gpu = {}
        for p in history_points:
            by_gpu.setdefault(p.gpu_id, []).append(p)
            
        # Map GPU names
        gpu_names = {}
        gpu_max_operating_temps = {}
        if gpus:
            for g in gpus:
                gpu_names[g.gpu_id] = f"GPU {g.gpu_id}: {g.name}"
                gpu_max_operating_temps[g.gpu_id] = getattr(g, 'max_operating_temp', None)
                
        # Distinct high-contrast cyber color palette per GPU
        gpu_colors = ['#00e5ff', '#ff6b35', '#00e676', '#d946ef', '#ffb703', '#3b82f6']
        
        plots = [
            ('GPU Utilization', 'Utilization %', 'utilization', 0, 100),
            ('Memory Usage (MiB)', 'Memory (MiB)', 'memory_used', 0, None),
            ('Temperature (°C)', 'Temp (°C)', 'temperature', 20, 110),
            ('Power Usage (W)', 'Power (W)', 'power', 0, None)
        ]
        
        for i, (title, ylabel, val_key, min_default, max_default) in enumerate(plots):
            if i < len(self._canvases):
                canvas = self._canvases[i]
                ax = canvas.ax
                
                ax.clear()
                canvas.fig.subplots_adjust(top=0.78, bottom=0.16, left=0.12, right=0.96)
                
                max_len = 0
                all_y_values = []
                temperature_gpu_entries = []
                
                for gpu_id, g_pts in sorted(by_gpu.items()):
                    if not g_pts:
                        continue
                    x_values = list(range(len(g_pts)))
                    y_values = [p.values.get(val_key, 0) for p in g_pts]
                    
                    if y_values:
                        all_y_values.extend(y_values)
                        max_len = max(max_len, len(x_values))
                        color = gpu_colors[gpu_id % len(gpu_colors)]
                        
                        # Calculate session max peak
                        gpu_max = max(y_values)
                        self._session_max.setdefault(val_key, {})
                        all_time_max = max(gpu_max, self._session_max[val_key].get(gpu_id, 0))
                        self._session_max[val_key][gpu_id] = all_time_max
                        
                        # Format max string based on metric type
                        if val_key == 'temperature':
                            max_str = f"{all_time_max:.0f} °C"
                        elif val_key == 'power':
                            max_str = f"{all_time_max:.0f} W"
                        elif val_key == 'utilization':
                            max_str = f"{all_time_max:.0f}%"
                        else:
                            max_str = f"{int(all_time_max):,} MiB"
                            
                        base_name = gpu_names.get(gpu_id, f"GPU {gpu_id}")
                        label = f"{base_name} (Max: {max_str})"
                        
                        gpu_line, = ax.plot(
                            x_values,
                            y_values,
                            color=color,
                            linewidth=2,
                            label=label,
                            alpha=0.9
                        )

                        if val_key == 'temperature':
                            temperature_title_handle = Line2D(
                                [],
                                [],
                                linestyle='none',
                                marker='none'
                            )
                            temperature_entries = [
                                (temperature_title_handle, base_name),
                                (gpu_line, f"Temp: {all_time_max:.0f} °C")
                            ]
                            memory_y_values = [
                                p.values.get('memory_temperature', 0) for p in g_pts
                                if p.values.get('memory_temperature', 0) is not None
                            ]
                            memory_y_values = [value for value in memory_y_values if value > 0]
                            if memory_y_values:
                                memory_x_values = [
                                    index for index, p in enumerate(g_pts)
                                    if p.values.get('memory_temperature', 0) not in (None, 0)
                                ]
                                memory_peak = max(memory_y_values)
                                memory_line, = ax.plot(
                                    memory_x_values,
                                    memory_y_values,
                                    color=color,
                                    linewidth=2,
                                    linestyle=':',
                                    label=f"Mem Temp (Max: {memory_peak:.0f} °C)",
                                    alpha=0.9
                                )
                                temperature_entries.append(
                                    (memory_line, f"Mem Temp: {memory_peak:.0f} °C")
                                )
                                all_y_values.extend(memory_y_values)
                            else:
                                temperature_entries.append(
                                    (
                                        Line2D([], [], linestyle='none', marker='none'),
                                        "Mem Temp: N/A"
                                    )
                                )
                            max_operating_temp = gpu_max_operating_temps.get(gpu_id)
                            if max_operating_temp is not None:
                                safe_line = ax.axhline(
                                    max_operating_temp,
                                    color=color,
                                    linestyle='--',
                                    linewidth=1.5,
                                    alpha=0.9
                                )
                                temperature_entries.append(
                                    (
                                        safe_line,
                                        f"Safe: {max_operating_temp} °C"
                                    )
                                )
                            else:
                                temperature_entries.append(
                                    (
                                        Line2D([], [], linestyle='none', marker='none'),
                                        "Safe: N/A"
                                    )
                                )
                            temperature_gpu_entries.append(temperature_entries)
                # Configure axes styling
                ax.set_facecolor('#070a13')
                ax.spines['bottom'].set_color('#1e293b')
                ax.spines['top'].set_color('#1e293b')
                ax.spines['left'].set_color('#1e293b')
                ax.spines['right'].set_color('#1e293b')
                ax.tick_params(colors='#8892b0', labelsize=9)
                ax.grid(True, alpha=0.15, color='#00e5ff')
                
                # Axis limits
                if all_y_values:
                    max_y = max(max_y for max_y in all_y_values) * 1.15 if max(all_y_values) > 0 else 100
                    if max_default is not None:
                        max_y = max(max_y, max_default)
                    min_y = min(min_y for min_y in all_y_values) * 0.9 if min(all_y_values) > 0 else min_default
                    ax.set_ylim(min_y, max_y)
                else:
                    ax.set_ylim(min_default, max_default if max_default else 100)
                    
                if max_len > 0:
                    ax.set_xlim(0, max_len - 1 if max_len > 1 else 1)
                    
                ax.set_xlabel('Elapsed Ticks', color='#8892b0', fontsize=10)
                ax.set_ylabel(ylabel, color='#8892b0', fontsize=10)
                
                # Legend
                if val_key == 'temperature':
                        # One row per GPU: transpose the per-GPU entry lists
                        # (name, Temp, Mem Temp, Safe) into column-major order
                        # so that ncol=4 renders each GPU as a single row.
                        legend_handles = []
                        legend_labels = []
                        for col in range(4):
                            for entry in temperature_gpu_entries:
                                handle, label = entry[col]
                                legend_handles.append(handle)
                                legend_labels.append(label)

                        ax.legend(
                            legend_handles,
                            legend_labels,
                            loc='lower center',
                            bbox_to_anchor=(0.5, 1.06),
                            ncol=4,
                            facecolor='#0e1626',
                            edgecolor='#00e5ff',
                            labelcolor='#e2e8f0',
                            fontsize=8,
                            framealpha=0.85,
                            borderaxespad=0,
                            columnspacing=0.3,
                            handlelength=1.0,
                            handletextpad=0.3
                        )
                else:
                    ax.legend(
                        loc='lower center',
                        bbox_to_anchor=(0.5, 1.06),
                        facecolor='#0e1626',
                        edgecolor='#00e5ff',
                        labelcolor='#e2e8f0',
                        fontsize=8,
                        framealpha=0.85,
                        borderaxespad=0,
                        columnspacing=1.5
                    )
                
                canvas.draw()
    
    def clear_data(self):
        """Clear all graph data"""
        for canvas in self._canvases:
            canvas.ax.clear()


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


__all__ = ['ProcessTab', 'MonitoringTab']