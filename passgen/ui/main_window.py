"""Desktop UI. Each mode owns its controls; neither needs a network connection."""

from PyQt6.QtWidgets import (
    QApplication, QCheckBox, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QMainWindow,
    QPlainTextEdit, QPushButton, QSpinBox, QTabWidget, QVBoxLayout, QWidget,
)

from passgen.core.generator import PasswordGenerator
from passgen.core.parser import PolicyParser

STYLE = """
QWidget { background: #f4f7fa; color: #122a43; font-size: 14px; }
QLabel { background: transparent; }
QLabel#title { font-size: 30px; font-weight: 700; }
QLabel#offline { background: #dbf4ec; color: #076247; padding: 5px 10px;
                 font-size: 12px; border-radius: 11px; font-weight: 600; }
QLabel#caption, QLabel#notice { color: #566b7d; font-size: 13px; }
QLabel#field { font-weight: 600; }
QTabWidget::pane { background: white; border: 1px solid #cbd7e1; border-radius: 10px; }
QTabBar::tab { background: #f4f7fa; color: #506579; padding: 10px 17px;
               border-bottom: 3px solid transparent; font-weight: 600; }
QTabBar::tab:selected { color: #006d60; border-color: #007c6a; }
QTabBar::tab:focus { color: #073e55; }
QWidget#panel, QCheckBox { background: white; border-radius: 10px; }
QCheckBox { spacing: 8px; }
QLineEdit, QPlainTextEdit, QSpinBox { background: white; border: 1px solid #b8c8d5;
             padding: 8px; border-radius: 7px; color: #112840; selection-background-color: #087c6c; }
QLineEdit:focus, QPlainTextEdit:focus, QSpinBox:focus { border-color: #007c6a; }
QLineEdit#output { padding: 10px 12px; font-size: 16px; }
QPushButton { background: white; color: #163552; border: 1px solid #b8c8d5;
              font-weight: 600; padding: 10px 18px; border-radius: 8px; }
QPushButton:hover { background: #e9f1f6; }
QPushButton:focus { border-color: #00685d; }
QPushButton:disabled { color: #728297; background: #eef2f6; }
QPushButton#generate { background: #006f62; border-color: #006f62; color: white; }
QPushButton#generate:hover { background: #005a4f; }
QPushButton#generate:focus { border-color: #17385a; }
"""

HINT = "Copying places the password on your system clipboard."


def label(text, role):
    widget = QLabel(text)
    widget.setObjectName(role)
    return widget


class PasswordGeneratorApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.generator = PasswordGenerator()
        self.policy_parser = PolicyParser()
        self.setWindowTitle("Passgen · Password generator")
        self.setStyleSheet(STYLE)
        self.resize(560, 490)
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(28, 22, 28, 22)
        layout.setSpacing(12)

        header = QHBoxLayout()
        header.addWidget(label("Passgen", "title"))
        header.addStretch()
        header.addWidget(label("●  Offline", "offline"))
        layout.addLayout(header)
        layout.addWidget(label("Choose character types or paste a site's password rules.", "caption"))

        self.tabs = QTabWidget()
        self.tabs.addTab(self.quick_panel(), "Quick generate")
        self.tabs.addTab(self.rules_panel(), "Custom instructions")
        layout.addWidget(self.tabs, 1)

        layout.addWidget(label("Password", "field"))
        output = QHBoxLayout()
        self.password_output = QLineEdit()
        self.password_output.setObjectName("output")
        self.password_output.setAccessibleName("Generated password")
        self.password_output.setReadOnly(True)
        self.password_output.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_output.setPlaceholderText("Generate a password to get started")
        output.addWidget(self.password_output, 1)
        self.show_btn = QPushButton("Show")
        self.show_btn.setCheckable(True)
        self.show_btn.toggled.connect(self.toggle_password)
        output.addWidget(self.show_btn)
        layout.addLayout(output)

        buttons = QHBoxLayout()
        self.generate_btn = QPushButton("Generate password")
        self.generate_btn.setObjectName("generate")
        self.generate_btn.clicked.connect(self.generate_password)
        self.copy_btn = QPushButton("Copy to clipboard")
        self.copy_btn.clicked.connect(self.copy_to_clipboard)
        buttons.addWidget(self.generate_btn, 1)
        buttons.addWidget(self.copy_btn)
        layout.addLayout(buttons)
        self.notice = label(HINT, "notice")
        self.notice.setWordWrap(True)
        layout.addWidget(self.notice)

        self.tabs.currentChanged.connect(self.clear_result)
        self.custom_input.textChanged.connect(self.clear_result)
        self.length_spinbox.valueChanged.connect(self.clear_result)
        for option in self.options:
            option.toggled.connect(self.clear_result)
        self.clear_result()

    def quick_panel(self):
        panel = QWidget()
        panel.setObjectName("panel")
        layout = QGridLayout(panel)
        layout.setContentsMargins(20, 14, 20, 14)
        layout.setColumnStretch(0, 1)
        layout.setColumnStretch(1, 1)
        self.length_spinbox = QSpinBox()
        self.length_spinbox.setRange(8, 128)
        self.length_spinbox.setValue(16)
        self.length_spinbox.setAccessibleName("Password length")
        layout.addWidget(label("Length", "field"), 0, 0)
        layout.addWidget(self.length_spinbox, 0, 1)
        self.options = []
        for i, name in enumerate(("Uppercase (A–Z)", "Lowercase (a–z)", "Numbers (0–9)", "Symbols (!@#…)")):
            option = QCheckBox(name)
            option.setChecked(True)
            self.options.append(option)
            layout.addWidget(option, 1 + i // 2, i % 2)
        return panel

    def rules_panel(self):
        panel = QWidget()
        panel.setObjectName("panel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 14, 20, 14)
        layout.addWidget(label("Password requirements", "field"))
        self.custom_input = QPlainTextEdit()
        self.custom_input.setAccessibleName("Password requirements")
        self.custom_input.setPlaceholderText("Exactly 18 characters. Uppercase, lowercase, numbers. No symbols.")
        layout.addWidget(self.custom_input)
        layout.addWidget(label("Use simple English rules. Check the result against the site.", "caption"))
        return panel

    def toggle_password(self, visible):
        mode = QLineEdit.EchoMode
        self.password_output.setEchoMode(mode.Normal if visible else mode.Password)
        self.show_btn.setText("Hide" if visible else "Show")

    def clear_result(self):
        self.password_output.clear()
        self.show_btn.setChecked(False)
        self.show_btn.setEnabled(False)
        self.copy_btn.setEnabled(False)
        self.generate_btn.setText("Generate from rules" if self.tabs.currentIndex() else "Generate password")
        self.notice.setStyleSheet("")
        self.notice.setText(HINT)

    def generate_password(self):
        self.clear_result()
        try:
            if self.tabs.currentIndex():
                text = self.custom_input.toPlainText().strip()
                if not text:
                    raise ValueError("Enter the site's password requirements first.")
                policy = self.policy_parser.parse(text)
                password = self.generator.generate_from_policy(policy)
            else:
                flags = [option.isChecked() for option in self.options]
                password = self.generator.generate_random(self.length_spinbox.value(), *flags)
        except ValueError as exc:
            self.notice.setStyleSheet("color: #a43516; font-weight: 600;")
            self.notice.setText(str(exc))
            return
        self.password_output.setText(password)
        self.show_btn.setEnabled(True)
        self.copy_btn.setEnabled(True)

    def copy_to_clipboard(self):
        if self.password_output.text():
            QApplication.clipboard().setText(self.password_output.text())
            self.notice.setStyleSheet("color: #006357; font-weight: 600;")
            self.notice.setText("Copied. Clipboard managers may retain this password.")
