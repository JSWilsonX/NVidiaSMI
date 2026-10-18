"""
Custom gauge widget for displaying GPU metrics
"""
from PyQt6.QtWidgets import QWidget, QFrame
from PyQt6.QtCore import Qt, QRectF, pyqtProperty
from PyQt6.QtGui import QPainter, QColor, QConicalGradient, QRadialGradient, QFontMetrics


class CircularGauge(QWidget):
    """A circular gauge widget for displaying metrics"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._value = 0
        self._min_value = 0
        self._max_value = 100
        self._title = ""
        self._unit = ""
        self._color = QColor("#00d4ff")
        self._secondary_color = QColor("#7b2cbf")
        
        self.setMinimumSize(150, 150)
        self.setMaximumSize(200, 200)
    
    def setValue(self, value: float):
        """Set the gauge value"""
        self._value = max(self._min_value, min(value, self._max_value))
        self.update()
    
    def setRange(self, min_val: float, max_val: float):
        """Set the gauge range"""
        self._min_value = min_val
        self._max_value = max_val
        self.update()
    
    def setTitle(self, title: str):
        """Set the gauge title"""
        self._title = title
        self.update()
    
    def setUnit(self, unit: str):
        """Set the unit display"""
        self._unit = unit
        self.update()
    
    def setColor(self, color: QColor):
        """Set the gauge color"""
        self._color = color
        self.update()
    
    def paintEvent(self, event):
        """Paint the gauge"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Get dimensions
        size = min(self.width(), self.height())
        center_x = self.width() // 2
        center_y = self.height() // 2
        
        # Calculate arc dimensions
        radius = int(size * 0.4)
        outer_radius = int(size * 0.45)
        
        # Draw background arc (gray)
        painter.setPen(Qt.PenStyle.NoPen)
        bg_gradient = QRadialGradient(center_x, center_y, outer_radius)
        bg_gradient.setColorAt(0, QColor("#2a2a3a"))
        bg_gradient.setColorAt(1, QColor("#1a1a2a"))
        
        painter.setBrush(bg_gradient)
        painter.drawEllipse(
            QRectF(center_x - outer_radius, center_y - outer_radius, 
                   outer_radius * 2, outer_radius * 2)
        )
        
        # Calculate angle based on value
        start_angle = -135  # Start from bottom-left
        span_angle = (self._value / self._max_value) * 270  # 270 degree arc
        
        # Draw progress arc with gradient
        arc_gradient = QConicalGradient(center_x, center_y, start_angle + 90)
        
        # Color interpolation based on value
        ratio = (self._value - self._min_value) / (self._max_value - self._min_value)
        
        if ratio < 0.7:
            arc_gradient.setColorAt(0, QColor("#2ed573"))  # Green for low values
            arc_gradient.setColorAt(ratio, QColor("#00d4ff"))  # Blue at current value
        elif ratio < 0.9:
            arc_gradient.setColorAt(0.7, QColor("#ffa502"))  # Orange for medium values
            arc_gradient.setColorAt(0.85, QColor("#ff6b35"))
            arc_gradient.setColorAt(ratio, QColor("#ff4757"))  # Red for high values
        else:
            arc_gradient.setColorAt(0.9, QColor("#ff4757"))  # Red for critical values
        
        painter.setBrush(arc_gradient)
        
        # Draw the main progress arc
        painter.drawArc(
            QRectF(center_x - radius, center_y - radius,
                   radius * 2, radius * 2),
            int(start_angle * 16),
            int(span_angle * 16)
        )
        
        # Draw secondary color for remaining arc (darker version)
        painter.setBrush(QColor("#3a3a4a"))
        painter.drawArc(
            QRectF(center_x - radius, center_y - radius,
                   radius * 2, radius * 2),
            int((start_angle + span_angle) * 16),
            int((270 - span_angle) * 16)
        )
        
        # Draw value text in center
        painter.setFont(self.font())
        painter.setPen(QColor("#ffffff"))
        
        metrics = QFontMetrics(painter.font())
        value_str = f"{self._value:.0f}"
        value_rect = metrics.boundingRect(value_str)
        
        painter.drawText(
            QRectF(center_x - value_rect.width() / 2, 
                   center_y - radius * 0.6 - value_rect.height(),
                   value_rect.width(), value_rect.height()),
            Qt.AlignmentFlag.AlignCenter,
            value_str
        )
        
        # Draw unit below the value
        painter.setFont(self.font())
        painter.setPen(QColor("#aaaaaa"))
        unit_rect = metrics.boundingRect(self._unit)
        painter.drawText(
            QRectF(center_x - unit_rect.width() / 2, 
                   center_y + radius * 0.1,
                   unit_rect.width(), unit_rect.height()),
            Qt.AlignmentFlag.AlignCenter,
            self._unit
        )
        
        # Draw title below the arc
        painter.setFont(self.font())
        painter.setPen(QColor("#888888"))
        title_rect = metrics.boundingRect(self._title)
        painter.drawText(
            QRectF(center_x - title_rect.width() / 2, 
                   center_y + radius * 0.5,
                   title_rect.width(), title_rect.height()),
            Qt.AlignmentFlag.AlignCenter,
            self._title
        )
    
    value = pyqtProperty(float, fget=lambda self: self._value, fset=setValue)