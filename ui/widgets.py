from PySide6.QtCore import Qt, QEvent
from PySide6.QtWidgets import QWidget, QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit, QAbstractButton


class EnterAsTabFilter:
    """Attach to form widgets; Enter moves focus forward, never triggers a default submit."""
    TYPES = (QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox)

    def __init__(self, root: QWidget):
        self.root = root
        for widget in root.findChildren(QWidget):
            if isinstance(widget, self.TYPES):
                widget.installEventFilter(self)
                if isinstance(widget, QLineEdit):
                    widget.returnPressed.disconnect() if widget.receivers(widget.returnPressed) else None

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Type.KeyPress and event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if isinstance(watched, QComboBox) and watched.isPopupVisible():
                return False
            watched.focusNextChild()
            self.root.focusNextChild()
            return True
        return False
