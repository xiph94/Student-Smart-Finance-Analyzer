STYLE = '''
QWidget {font-family: "Microsoft JhengHei", "Segoe UI"; font-size: 14px; color:#24364b;}
QMainWindow, QWidget#workspace {background:#f1f5f9;}
QWidget#sidebar {background:#14283d;}
QLabel#brand {color:white;font-size:23px;font-weight:700;}
QLabel#subbrand {color:#9fb7cc;font-size:12px;}
QListWidget#navigation {background:transparent;border:0;color:#c4d4e4;outline:0;}
QListWidget#navigation::item {padding:14px 12px;margin:3px;border-radius:8px;}
QListWidget#navigation::item:selected {background:#168578;color:white;}
QListWidget#navigation::item:hover:!selected {background:#29445e;}
QLabel#heading {font-size:26px;font-weight:700;}
QFrame#metric {background:white;border:1px solid #dce5ed;border-radius:12px;}
QLabel#metricLabel {color:#64748b;font-size:13px;}
QLabel#metricValue {font-size:28px;font-weight:700;}
QPushButton {background:#168578;color:white;border:0;border-radius:7px;padding:10px 15px;font-weight:600;}
QPushButton:hover {background:#106d63;}
QPushButton:pressed {background:#0c574f;}
QLineEdit,QComboBox,QDateEdit,QSpinBox {background:white;border:1px solid #cbd5e1;border-radius:6px;padding:8px;min-height:20px;}
QTableWidget {background:white;alternate-background-color:#f6f9fc;border:1px solid #dce5ed;border-radius:8px;gridline-color:#e7edf3;selection-background-color:#d2eee9;selection-color:#14283d;}
QHeaderView::section {background:#e8eff5;color:#475569;border:0;padding:10px;font-weight:600;}
QProgressBar {border:0;background:#dce5ed;border-radius:8px;text-align:center;min-height:22px;}
QProgressBar::chunk {background:#5bb5a6;border-radius:8px;}
QDialog {background:#f1f5f9;}
'''

# Explicit palette prevents dark OS colors from leaking into Qt controls.
def apply_theme(app):
    from PySide6.QtGui import QColor, QPalette
    app.setStyle('Fusion')
    p = QPalette()
    colors = {'Window':'#f1f5f9','WindowText':'#24364b','Base':'#ffffff',
              'AlternateBase':'#f6f9fc','Text':'#24364b','Button':'#ffffff',
              'ButtonText':'#24364b','BrightText':'#ffffff','Highlight':'#168578',
              'HighlightedText':'#ffffff','ToolTipBase':'#ffffff','ToolTipText':'#24364b',
              'PlaceholderText':'#64748b','Light':'#ffffff','Midlight':'#e8eff5',
              'Mid':'#cbd5e1','Dark':'#64748b','Shadow':'#475569','Link':'#106d63'}
    for role, color in colors.items():
        p.setColor(getattr(QPalette.ColorRole, role), QColor(color))
    for role in ('Text','WindowText','ButtonText'):
        p.setColor(QPalette.ColorGroup.Disabled, getattr(QPalette.ColorRole, role), QColor('#94a3b8'))
    app.setPalette(p)
    app.setStyleSheet(STYLE)

STYLE += '''
QComboBox QAbstractItemView, QAbstractItemView {
    background-color:#ffffff; color:#24364b; border:1px solid #cbd5e1;
    selection-background-color:#168578; selection-color:#ffffff; outline:0;
}
QComboBox QAbstractItemView::item {min-height:28px;padding:5px 8px;}
QComboBox QAbstractItemView::item:selected {background:#168578;color:white;}
QComboBox QAbstractItemView::item:hover:!selected {background:#e0f2ef;color:#24364b;}
QLineEdit:focus,QComboBox:focus,QDateEdit:focus,QSpinBox:focus {border:1px solid #168578;}
QLineEdit:disabled,QComboBox:disabled,QDateEdit:disabled,QSpinBox:disabled {background:#e8eff5;color:#94a3b8;}
QPushButton:disabled {background:#cbd5e1;color:#64748b;}
QMenu {background:#ffffff;color:#24364b;border:1px solid #cbd5e1;padding:4px;}
QMenu::item {padding:7px 24px;}
QMenu::item:selected {background:#168578;color:white;}
QMenu::item:disabled {color:#94a3b8;}
QMenu::separator {height:1px;background:#e2e8f0;margin:4px;}
QToolTip {background:#ffffff;color:#24364b;border:1px solid #cbd5e1;padding:5px;}
QCalendarWidget QWidget {background:#ffffff;color:#24364b;}
QCalendarWidget QWidget#qt_calendar_navigationbar {background:#e8eff5;}
QCalendarWidget QToolButton {background:#e8eff5;color:#24364b;padding:5px;}
QCalendarWidget QToolButton:hover {background:#d2eee9;}
QCalendarWidget QAbstractItemView {background:#ffffff;color:#24364b;selection-background-color:#168578;selection-color:white;}
QCalendarWidget QSpinBox {background:#ffffff;color:#24364b;}
QScrollBar:vertical {background:#edf2f7;width:12px;margin:0;}
QScrollBar:horizontal {background:#edf2f7;height:12px;margin:0;}
QScrollBar::handle {background:#a8bacb;border-radius:5px;min-height:24px;min-width:24px;}
QScrollBar::handle:hover {background:#7893a9;}
QScrollBar::add-line,QScrollBar::sub-line {width:0;height:0;}
QScrollBar::add-page,QScrollBar::sub-page {background:transparent;}
QMessageBox,QInputDialog,QFileDialog {background:#f1f5f9;color:#24364b;}
QTextEdit,QPlainTextEdit {background:#ffffff;color:#24364b;border:1px solid #cbd5e1;}
QTableWidget {selection-background-color:#d2eee9;selection-color:#14283d;}
QListWidget#navigation {background:transparent;border:0;color:#c4d4e4;}
QListWidget#navigation::item:selected {background:#168578;color:white;}
'''
