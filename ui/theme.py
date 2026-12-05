LIGHT = {
    "bg": "#F3F5F7", "surface": "#FFFFFF", "text": "#1D2935",
    "muted": "#667482", "line": "#DFE5EA", "primary": "#0F4C5C",
    "primary_hover": "#176477", "accent": "#E7AD21", "danger": "#C84B4B",
    "success": "#27845F", "sidebar": "#0A3540", "sidebar_text": "#E6F0F2"
}
DARK = {
    "bg": "#151D25", "surface": "#202B36", "text": "#E8EEF3",
    "muted": "#A0AFBC", "line": "#354452", "primary": "#26788A",
    "primary_hover": "#328FA3", "accent": "#E7B84C", "danger": "#E16B6B",
    "success": "#50B58A", "sidebar": "#101820", "sidebar_text": "#E6F0F2"
}


def stylesheet(theme: dict) -> str:
    t = theme
    return f"""
    QWidget {{ background:{t['bg']}; color:{t['text']}; font-family:'Vazirmatn','Tahoma'; font-size:10pt; }}
    QMainWindow, QDialog {{ background:{t['bg']}; }}
    QFrame#Card {{ background:{t['surface']}; border:1px solid {t['line']}; border-radius:14px; }}
    QLabel#PageTitle {{ font-size:19pt; font-weight:700; }}
    QLabel#Muted {{ color:{t['muted']}; }}
    QPushButton {{ background:{t['primary']}; color:white; border:0; border-radius:9px;
                   padding:9px 16px; min-height:20px; font-weight:600; }}
    QPushButton:hover {{ background:{t['primary_hover']}; }}
    QPushButton:disabled {{ background:{t['line']}; color:{t['muted']}; }}
    QPushButton[variant="secondary"] {{ background:{t['surface']}; color:{t['text']}; border:1px solid {t['line']}; }}
    QPushButton[variant="danger"] {{ background:{t['danger']}; }}
    QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit {{
        background:{t['surface']}; border:1px solid {t['line']}; border-radius:9px;
        padding:8px 10px; selection-background-color:{t['primary']}; min-height:20px;
    }}
    QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QTextEdit:focus {{ border:1px solid {t['primary']}; }}
    QTableWidget, QTableView {{ background:{t['surface']}; alternate-background-color:{t['bg']};
        border:1px solid {t['line']}; border-radius:11px; gridline-color:{t['line']}; }}
    QHeaderView::section {{ background:{t['primary']}; color:white; border:0; padding:9px; font-weight:600; }}
    QTableWidget::item {{ padding:6px; }}
    QScrollBar:vertical {{ width:10px; background:transparent; margin:2px; }}
    QScrollBar::handle:vertical {{ background:{t['line']}; border-radius:5px; min-height:25px; }}
    QCheckBox {{ spacing:8px; }}
    """
