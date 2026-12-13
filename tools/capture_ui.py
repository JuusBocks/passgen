"""Render the real widgets offscreen. Never generate, copy, or persist a password."""

import os
from pathlib import Path
from unittest.mock import patch

os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ["QT_SCALE_FACTOR"] = "2"

from PyQt6.QtWidgets import QApplication, QLineEdit
from passgen.ui.main_window import PasswordGeneratorApp

OUTPUT = Path(__file__).resolve().parents[1] / "docs" / "images"


def main():
    app = QApplication([])
    app.setStyle("Fusion")
    window = PasswordGeneratorApp()
    window.show()
    OUTPUT.mkdir(parents=True, exist_ok=True)

    def capture(name):
        app.processEvents()
        field = window.password_output
        if field.echoMode() != QLineEdit.EchoMode.Password or "X" in field.displayText():
            raise RuntimeError("Output must be masked before capture.")
        if not window.grab().save(str(OUTPUT / f"{name}.png")):
            raise OSError("Could not write the widget capture.")

    capture("quick")
    window.tabs.setCurrentIndex(1)
    window.custom_input.setPlainText(
        "Exactly 18 characters. Include uppercase, lowercase and numbers. No symbols."
    )
    with patch.object(window.generator, "generate_from_policy", return_value="X" * 18):
        window.generate_btn.click()
    if len(window.password_output.displayText()) != 18:
        raise RuntimeError("Unexpected demo length.")
    capture("instructions")
    with patch("passgen.ui.main_window.QApplication") as fake:
        window.copy_btn.click()
        fake.clipboard.return_value.setText.assert_called_once_with("X" * 18)
        capture("copy")
    window.tabs.setCurrentIndex(0)
    for option in window.options:
        option.setChecked(False)
    window.generate_btn.click()
    capture("validation")
    window.close()


if __name__ == "__main__":
    main()
