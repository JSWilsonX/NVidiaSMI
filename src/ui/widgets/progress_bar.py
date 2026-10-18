"""
Custom progress bar widget for displaying memory and other metrics
"""
from PyQt6.QtWidgets import QWidget, QLabel
from PyQt6.QtCore import Qt, pyqtProperty
from PyQt6.QtGui import QPainter, QColor


class ProgressBar(QWidget):
    """A styled progress bar widget"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._value = 0
        self._max_value = 100
        self._label_text = ""
        self._unit = ""
        self._bar_color = QColor("#00d4ff")
        
        self.setMinimumHeight(30)
        self.setMaximumHeight(40)
    
    def setValue(self, value: float):
        """Set the progress value"""
        self._value = max(0, min(value, self._max_value))
        self.update()
    
    def setMaxValue(self, max_val: float):
        """Set the maximum value"""
        self._max_value = max_val
        self.update()
    
    def setLabel(self, text: str):
        """Set the label text"""
        self._label_text = text
        self.update()
    
    def setUnit(self, unit: str):
        """Set the unit display"""
        self._unit = unit
        self.update()
    
    def setBarColor(self, color: QColor):
        """Set the bar color"""
        self._bar_color = color
        self.update()
    
    def paintEvent(self, event):
        """Paint the progress bar"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Background rectangle
        bg_rect = self.rect().marginsRemoved(self.contentsMargins())
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#1a1a2a"))
        painter.drawRoundedRect(bg_rect, 5, 5)
        
        # Calculate bar dimensions (with some padding)
        padding = 3
        content_width = bg_rect.width() - padding * 2
        bar_width = int(content_width * (self._value / self._max_value))
        
        if bar_width > 0:
            # Draw progress bar with gradient
            grad_color1 = self._bar_color.lighter(120)
            grad_color2 = self._bar_color
            
            painter.setBrush(grad_color1)
            
            # Create gradient for the bar
            from PyQt6.QtGui import QLinearGradient
            grad = QLinearGradient(bg_rect.left() + padding, 0, 
                                   bg_rect.left() + padding + bar_width, 0)
            grad.setColorAt(0, grad_color1)
            grad.setColorAt(1, grad_color2)
            
            painter.setBrush(grad)
            
            # Draw rounded progress bar
            painter.drawRoundedRect(
                bg_rect.left() + padding,
                bg_rect.top() + padding,
                max(bar_width, 1),
                bg_rect.height() - padding * 2,
                5, 5
            )
        
        # Draw text label on the left
        from PyQt6.QtGui import QFontMetrics
        painter.setPen(QColor("#ffffff"))
        painter.setFont(self.font())
        
        metrics = QFontMetrics(painter.font())
        text_rect = metrics.boundingRect(self._label_text)
        
        painter.drawText(
            bg_rect.left() + padding * 2,
            bg_rect.top(),
            text_rect.width(),
            bg_rect.height(),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            self._label_text
        )
        
        # Draw value on the right
        value_text = f"{self._value:.0f}{self._unit}"
        value_rect = metrics.boundingRect(value_text)
        
        painter.drawText(
            bg_rect.right() - padding * 2 - value_rect.width(),
            bg_rect.top(),
            value_rect.width(),
            bg_rect.height(),
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
            value_text
        )
    
    value = pyqtProperty(float, fget=lambda self: self._value, fset=setValue)