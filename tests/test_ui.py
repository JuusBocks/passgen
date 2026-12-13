"""Offscreen Qt smoke tests. Neither the system clipboard nor credentials are used."""

import importlib.util
import os
import unittest
from unittest.mock import patch

os.environ["QT_QPA_PLATFORM"] = "offscreen"
HAS_QT = importlib.util.find_spec("PyQt6") is not None
if HAS_QT:
    from PyQt6.QtWidgets import QApplication, QLineEdit
    from passgen.ui.main_window import PasswordGeneratorApp


@unittest.skipUnless(HAS_QT, "Install requirements.txt to run the UI tests")
class WindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.application = QApplication.instance() or QApplication([])

    def setUp(self):
        self.window = PasswordGeneratorApp()
        self.window.show()
        self.application.processEvents()
        self.addCleanup(self.window.close)

    def test_output_masked_by_default_and_invalidated_on_change(self):
        window = self.window
        self.assertFalse(window.copy_btn.isEnabled())
        with patch.object(window.generator, "generate_random", return_value="X" * 16):
            window.generate_btn.click()
        self.assertEqual(window.password_output.echoMode(), QLineEdit.EchoMode.Password)
        self.assertTrue(window.copy_btn.isEnabled())
        window.show_btn.click()
        self.assertEqual(window.password_output.echoMode(), QLineEdit.EchoMode.Normal)
        window.length_spinbox.setValue(18)
        self.assertFalse(window.copy_btn.isEnabled())
        self.assertFalse(window.password_output.text())
        self.assertFalse(window.show_btn.isChecked())

    def test_switch_modes_and_edit_rules(self):
        window = self.window
        window.tabs.setCurrentIndex(1)
        self.assertFalse(window.length_spinbox.isVisible())
        self.assertTrue(window.custom_input.isVisible())
        window.generate_btn.click()
        self.assertIn("requirements", window.notice.text())
        window.custom_input.setPlainText("Exactly 18 characters. No symbols.")
        with patch.object(window.generator, "generate_from_policy", return_value="X" * 18) as generate:
            window.generate_btn.click()
        self.assertEqual(generate.call_args.args[0].min_length, 18)
        self.assertTrue(generate.call_args.args[0].exclude_special)
        self.assertTrue(window.copy_btn.isEnabled())
        window.custom_input.clear()
        self.assertFalse(window.copy_btn.isEnabled())

    def test_no_options_selected(self):
        window = self.window
        for option in window.options:
            option.setChecked(False)
        window.generate_btn.click()
        self.assertIn("at least one", window.notice.text())
        self.assertFalse(window.copy_btn.isEnabled())

    def test_copy_only_after_explicit_click(self):
        window = self.window
        with patch("passgen.ui.main_window.QApplication") as fake:
            with patch.object(window.generator, "generate_random", return_value="X" * 16):
                window.generate_btn.click()
            fake.clipboard.assert_not_called()
            window.copy_btn.click()
            fake.clipboard.return_value.setText.assert_called_once_with("X" * 16)
