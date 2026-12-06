from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont, QFontDatabase
from pathlib import Path


class Theme:
    """iOS 26 Liquid Glass - Black & White Theme System"""
    
    # iOS 26 Liquid Glass Color Palette
    BG_DARK = '#08090B'
    GLASS_WHITE = 'rgba(255, 255, 255, 0.10)'
    GLASS_WHITE_HOVER = 'rgba(255, 255, 255, 0.15)'
    GLASS_BORDER = 'rgba(255, 255, 255, 0.20)'
    TEXT_WHITE = '#FFFFFF'
    TEXT_MUTED = 'rgba(255, 255, 255, 0.60)'
    
    # Status Colors
    SUCCESS = '#32C98A'
    DANGER = '#F05252'
    WARNING = '#F0A43A'
    
    # Light Theme Colors (High Contrast)
    BG_LIGHT = '#F5F5F7'
    CARD_LIGHT = '#FFFFFF'
    TEXT_DARK = '#1D1D1F'
    BORDER_LIGHT = 'rgba(0, 0, 0, 0.10)'
    
    _current_theme = 'dark'
    
    @staticmethod
    def apply_light_theme(app: QApplication):
        """Apply Light Theme (High Contrast Black & White)"""
        Theme._current_theme = 'light'
        
        qss = f'''
        * {{
            font-family: "Vazirmatn", "Segoe UI", Tahoma, Arial;
            font-size: 11pt;
            color: {Theme.TEXT_DARK};
        }}
        
        QMainWindow {{
            background-color: {Theme.BG_LIGHT};
        }}
        
        QPushButton {{
            background-color: {Theme.TEXT_DARK};
            color: {Theme.TEXT_WHITE};
            border: none;
            border-radius: 10px;
            padding: 12px 24px;
            min-height: 36px;
            font-weight: 500;
        }}
        
        QPushButton:hover {{
            background-color: rgba(29, 29, 31, 0.80);
        }}
        
        QPushButton:pressed {{
            background-color: rgba(29, 29, 31, 0.60);
        }}
        
        QPushButton[class="accent"] {{
            background-color: {Theme.WARNING};
            color: {Theme.TEXT_DARK};
        }}
        
        QPushButton[class="accent"]:hover {{
            background-color: rgba(240, 164, 58, 0.85);
        }}
        
        QPushButton[class="danger"] {{
            background-color: {Theme.DANGER};
            color: {Theme.TEXT_WHITE};
        }}
        
        QPushButton[class="danger"]:hover {{
            background-color: rgba(240, 82, 82, 0.85);
        }}
        
        QPushButton[class="secondary"] {{
            background-color: rgba(29, 29, 31, 0.10);
            color: {Theme.TEXT_DARK};
        }}
        
        QPushButton[class="secondary"]:hover {{
            background-color: rgba(29, 29, 31, 0.15);
        }}
        
        QLineEdit, QTextEdit, QComboBox, QSpinBox {{
            background-color: {Theme.CARD_LIGHT};
            color: {Theme.TEXT_DARK};
            border: 1px solid {Theme.BORDER_LIGHT};
            border-radius: 8px;
            padding: 8px 12px;
            min-height: 32px;
        }}
        
        QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QSpinBox:focus {{
            border: 2px solid {Theme.TEXT_DARK};
            background-color: {Theme.CARD_LIGHT};
        }}
        
        QComboBox::drop-down {{
            border: none;
            padding-right: 8px;
        }}
        
        QComboBox QAbstractItemView {{
            background-color: {Theme.CARD_LIGHT};
            color: {Theme.TEXT_DARK};
            selection-background-color: rgba(29, 29, 31, 0.10);
            selection-color: {Theme.TEXT_DARK};
            border: 1px solid {Theme.BORDER_LIGHT};
            border-radius: 8px;
        }}
        
        QTableWidget, QTableView {{
            background-color: {Theme.CARD_LIGHT};
            color: {Theme.TEXT_DARK};
            border: 1px solid {Theme.BORDER_LIGHT};
            border-radius: 12px;
            gridline-color: {Theme.BORDER_LIGHT};
            selection-background-color: rgba(29, 29, 31, 0.10);
            selection-color: {Theme.TEXT_DARK};
        }}
        
        QTableWidget::item, QTableView::item {{
            padding: 8px;
            color: {Theme.TEXT_DARK};
        }}
        
        QHeaderView::section {{
            background-color: rgba(29, 29, 31, 0.05);
            color: {Theme.TEXT_DARK};
            padding: 12px;
            border: none;
            border-bottom: 1px solid {Theme.BORDER_LIGHT};
            font-weight: 600;
        }}
        
        QLabel {{
            color: {Theme.TEXT_DARK};
        }}
        
        QLabel[class="title"] {{
            font-size: 24pt;
            font-weight: 700;
            color: {Theme.TEXT_DARK};
            letter-spacing: -0.5px;
        }}
        
        QLabel[class="subtitle"] {{
            font-size: 16pt;
            font-weight: 600;
            color: {Theme.TEXT_DARK};
        }}
        
        QFrame[class="card"] {{
            background-color: {Theme.CARD_LIGHT};
            border-radius: 16px;
            border: 1px solid {Theme.BORDER_LIGHT};
            padding: 20px;
        }}
        
        QFrame[class="sidebar"] {{
            background-color: {Theme.TEXT_DARK};
        }}
        
        QListWidget {{
            background-color: {Theme.CARD_LIGHT};
            color: {Theme.TEXT_DARK};
            border: 1px solid {Theme.BORDER_LIGHT};
            border-radius: 12px;
            padding: 4px;
        }}
        
        QListWidget::item {{
            color: {Theme.TEXT_DARK};
            border-radius: 8px;
            padding: 10px;
            margin: 2px;
        }}
        
        QListWidget::item:selected {{
            background-color: rgba(29, 29, 31, 0.10);
            color: {Theme.TEXT_DARK};
        }}
        
        QListWidget::item:hover {{
            background-color: rgba(29, 29, 31, 0.05);
        }}
        
        QScrollBar:vertical {{
            border: none;
            background: transparent;
            width: 10px;
            border-radius: 5px;
        }}
        
        QScrollBar::handle:vertical {{
            background: rgba(29, 29, 31, 0.20);
            border-radius: 5px;
            min-height: 30px;
        }}
        
        QScrollBar::handle:vertical:hover {{
            background: rgba(29, 29, 31, 0.30);
        }}
        
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
        
        QScrollBar:horizontal {{
            border: none;
            background: transparent;
            height: 10px;
            border-radius: 5px;
        }}
        
        QScrollBar::handle:horizontal {{
            background: rgba(29, 29, 31, 0.20);
            border-radius: 5px;
            min-width: 30px;
        }}
        
        QDialog {{
            background-color: {Theme.BG_LIGHT};
        }}
        
        QMessageBox {{
            background-color: {Theme.BG_LIGHT};
        }}
        '''
        
        app.setStyleSheet(qss)
    
    @staticmethod
    def apply_dark_theme(app: QApplication):
        """Apply iOS 26 Liquid Glass Dark Theme"""
        Theme._current_theme = 'dark'
        
        qss = f'''
        * {{
            font-family: "Vazirmatn", "Segoe UI", Tahoma, Arial;
            font-size: 11pt;
            color: {Theme.TEXT_WHITE};
        }}
        
        QMainWindow {{
            background-color: {Theme.BG_DARK};
        }}
        
        QPushButton {{
            background-color: {Theme.GLASS_WHITE};
            color: {Theme.TEXT_WHITE};
            border: 1px solid {Theme.GLASS_BORDER};
            border-radius: 10px;
            padding: 12px 24px;
            min-height: 36px;
            font-weight: 500;
        }}
        
        QPushButton:hover {{
            background-color: {Theme.GLASS_WHITE_HOVER};
            border: 1px solid rgba(255, 255, 255, 0.30);
        }}
        
        QPushButton:pressed {{
            background-color: rgba(255, 255, 255, 0.08);
        }}
        
        QPushButton[class="accent"] {{
            background-color: {Theme.WARNING};
            color: {Theme.BG_DARK};
            border: none;
        }}
        
        QPushButton[class="accent"]:hover {{
            background-color: rgba(240, 164, 58, 0.85);
        }}
        
        QPushButton[class="danger"] {{
            background-color: {Theme.DANGER};
            color: {Theme.TEXT_WHITE};
            border: none;
        }}
        
        QPushButton[class="danger"]:hover {{
            background-color: rgba(240, 82, 82, 0.85);
        }}
        
        QPushButton[class="secondary"] {{
            background-color: rgba(255, 255, 255, 0.05);
            color: {Theme.TEXT_WHITE};
            border: 1px solid rgba(255, 255, 255, 0.10);
        }}
        
        QPushButton[class="secondary"]:hover {{
            background-color: rgba(255, 255, 255, 0.08);
        }}
        
        QLineEdit, QTextEdit, QComboBox, QSpinBox {{
            background-color: {Theme.GLASS_WHITE};
            color: {Theme.TEXT_WHITE};
            border: 1px solid {Theme.GLASS_BORDER};
            border-radius: 8px;
            padding: 8px 12px;
            min-height: 32px;
        }}
        
        QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QSpinBox:focus {{
            border: 2px solid rgba(255, 255, 255, 0.40);
            background-color: rgba(255, 255, 255, 0.12);
        }}
        
        QComboBox::drop-down {{
            border: none;
            padding-right: 8px;
        }}
        
        QComboBox QAbstractItemView {{
            background-color: rgba(20, 20, 25, 0.95);
            color: {Theme.TEXT_WHITE};
            selection-background-color: {Theme.GLASS_WHITE_HOVER};
            selection-color: {Theme.TEXT_WHITE};
            border: 1px solid {Theme.GLASS_BORDER};
            border-radius: 8px;
        }}
        
        QTableWidget, QTableView {{
            background-color: {Theme.GLASS_WHITE};
            color: {Theme.TEXT_WHITE};
            border: 1px solid {Theme.GLASS_BORDER};
            border-radius: 12px;
            gridline-color: rgba(255, 255, 255, 0.08);
            selection-background-color: rgba(255, 255, 255, 0.15);
            selection-color: {Theme.TEXT_WHITE};
        }}
        
        QTableWidget::item, QTableView::item {{
            padding: 8px;
            color: {Theme.TEXT_WHITE};
        }}
        
        QHeaderView::section {{
            background-color: rgba(255, 255, 255, 0.05);
            color: {Theme.TEXT_WHITE};
            padding: 12px;
            border: none;
            border-bottom: 1px solid {Theme.GLASS_BORDER};
            font-weight: 600;
        }}
        
        QLabel {{
            color: {Theme.TEXT_WHITE};
        }}
        
        QLabel[class="title"] {{
            font-size: 24pt;
            font-weight: 700;
            color: {Theme.TEXT_WHITE};
            letter-spacing: -0.5px;
        }}
        
        QLabel[class="subtitle"] {{
            font-size: 16pt;
            font-weight: 600;
            color: {Theme.TEXT_WHITE};
        }}
        
        QFrame[class="card"] {{
            background-color: {Theme.GLASS_WHITE};
            border-radius: 16px;
            border: 1px solid {Theme.GLASS_BORDER};
            padding: 20px;
        }}
        
        QFrame[class="sidebar"] {{
            background-color: rgba(0, 0, 0, 0.30);
            border-right: 1px solid {Theme.GLASS_BORDER};
        }}
        
        QListWidget {{
            background-color: {Theme.GLASS_WHITE};
            color: {Theme.TEXT_WHITE};
            border: 1px solid {Theme.GLASS_BORDER};
            border-radius: 12px;
            padding: 4px;
        }}
        
        QListWidget::item {{
            color: {Theme.TEXT_WHITE};
            border-radius: 8px;
            padding: 10px;
            margin: 2px;
        }}
        
        QListWidget::item:selected {{
            background-color: {Theme.GLASS_WHITE_HOVER};
            color: {Theme.TEXT_WHITE};
        }}
        
        QListWidget::item:hover {{
            background-color: rgba(255, 255, 255, 0.08);
        }}
        
        QScrollBar:vertical {{
            border: none;
            background: transparent;
            width: 10px;
            border-radius: 5px;
        }}
        
        QScrollBar::handle:vertical {{
            background: rgba(255, 255, 255, 0.20);
            border-radius: 5px;
            min-height: 30px;
        }}
        
        QScrollBar::handle:vertical:hover {{
            background: rgba(255, 255, 255, 0.30);
        }}
        
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
        
        QScrollBar:horizontal {{
            border: none;
            background: transparent;
            height: 10px;
            border-radius: 5px;
        }}
        
        QScrollBar::handle:horizontal {{
            background: rgba(255, 255, 255, 0.20);
            border-radius: 5px;
            min-width: 30px;
        }}
        
        QDialog {{
            background-color: {Theme.BG_DARK};
        }}
        
        QMessageBox {{
            background-color: {Theme.BG_DARK};
        }}
        '''
        
        app.setStyleSheet(qss)
    
    @staticmethod
    def toggle_theme(app: QApplication):
        """Toggle between light and dark themes"""
        if Theme._current_theme == 'light':
            Theme.apply_dark_theme(app)
        else:
            Theme.apply_light_theme(app)
