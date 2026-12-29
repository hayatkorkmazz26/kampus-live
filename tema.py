PEMBE_MOR_TEMA = """
QMainWindow, QWidget {
    background-color: #faf6fb;
    color: #3d2c4a;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 13px;
}

QPushButton {
    background-color: #9b7bb8;
    color: #ffffff;
    border: 1px solid #8a68a8;
    border-radius: 9px;
    padding: 7px 14px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #e38eb2;
    border-color: #d4759d;
}

QPushButton:pressed {
    background-color: #c86d94;
}

QLineEdit, QComboBox {
    background-color: #ffffff;
    color: #3d2c4a;
    border: 1px solid #d8c2e3;
    border-radius: 7px;
    padding: 5px 8px;
}

QLineEdit:focus, QComboBox:focus {
    border: 2px solid #e38eb2;
}

QTableWidget {
    background-color: #ffffff;
    color: #3d2c4a;
    gridline-color: #f0e4f5;
    border: 1px solid #d8c2e3;
    border-radius: 8px;
}

QHeaderView::section {
    background-color: #eadcf2;
    color: #4a315e;
    padding: 6px;
    border: none;
    font-weight: bold;
}

QTableWidget::item:selected {
    background-color: #f5cfe0;
    color: #3d2c4a;
}

QGroupBox {
    background-color: #fffafd;
    border: 1px solid #e2cfe9;
    border-radius: 10px;
    margin-top: 10px;
    padding-top: 12px;
    font-weight: bold;
    color: #7d5799;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
}

QProgressBar {
    background-color: #f1e6f5;
    border: 1px solid #d8c2e3;
    border-radius: 8px;
    text-align: center;
    color: #3d2c4a;
    font-weight: bold;
}

QMessageBox {
    background-color: #faf6fb;
}
"""