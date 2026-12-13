"""Deterministic synthetic cases. Never print, copy or save generated values."""

from copy import deepcopy
from itertools import product
import string
import unittest
from unittest.mock import patch

from passgen.constants import ALLOWED_SPECIAL_CHARS
from passgen.core.generator import PasswordGenerator
from passgen.core.parser import PolicyParser
from passgen.core.policy import PasswordPolicy


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.generator = PasswordGenerator()
        self.parser = PolicyParser()
        fixture = patch("passgen.core.generator.secrets.choice", side_effect=lambda group: group[0])
        fixture.start()
        self.addCleanup(fixture.stop)

    def test_each_checkbox_combination(self):
        groups = (string.ascii_uppercase, string.ascii_lowercase, string.digits, ALLOWED_SPECIAL_CHARS)
        for flags in product([True, False], repeat=4):
            with self.subTest(selection=flags):
                if not any(flags):
                    with self.assertRaises(ValueError):
                        self.generator.generate_random(16, *flags)
                    continue
                result = self.generator.generate_random(16, *flags)
                self.assertEqual(len(result), 16)
                for enabled, chars in zip(flags, groups):
                    self.assertEqual(bool(set(chars).intersection(result)), enabled)

    def test_length_boundaries(self):
        for length in [8, 128]:
            self.assertEqual(len(self.generator.generate_random(length, *([True] * 4))), length)
        for length in [0, 7, 129]:
            with self.assertRaises(ValueError):
                self.generator.generate_random(length, *([True] * 4))

    def test_custom_rules(self):
        text = "Exactly 18 characters. Include uppercase, lowercase and numbers. No symbols."
        result = self.generator.generate_from_policy(self.parser.parse(text))
        self.assertTrue(result.isalnum())
        self.assertEqual(len(result), 18)
        for predicate in (str.isdigit, str.isupper, str.islower):
            self.assertTrue(any(map(predicate, result)))

    def test_minimum_not_confused_with_character_count(self):
        policy = self.parser.parse("At least one digit and minimum 20 characters")
        self.assertEqual(policy.min_length, 20)

    def test_length_range_and_default(self):
        for text, expected in [
            ("Between twelve and twenty characters", 20),
            ("8–12 characters", 12), ("Minimum 18 characters", 18),
            ("Maximum 13 characters", 13), ("No symbols", 16),
        ]:
            self.assertEqual(len(self.generator.generate_from_policy(self.parser.parse(text))), expected)

    def test_incompatible_rules_fail_closed(self):
        for text in [
            "Minimum 24 characters. Maximum 16 characters.",
            "Exactly 0 characters.",
            "No symbols. No uppercase. No lowercase. No digits.",
            "Allowed symbols: !. No exclamation.",
        ]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.generator.generate_from_policy(self.parser.parse(text))

    def test_policy_is_reusable(self):
        policy = self.parser.parse("No digits. No symbols.")
        before = deepcopy(policy)
        self.assertTrue(self.generator.generate_from_policy(policy).isalpha())
        self.assertEqual(policy, before)

    def test_explicit_symbol_lists(self):
        for text in ["Allowed symbols: !@#", "Allowed symbols: [!@#]", "Allowed symbols: ! @ #"]:
            self.assertEqual(self.parser.parse(text).allowed_special, "!@#")

    def test_no_special_means_no_special(self):
        for text in ["No special characters", "Do not use symbols", "Exclude punctuation"]:
            policy = self.parser.parse(text)
            self.assertTrue(policy.exclude_special)
            self.assertFalse(policy.require_special)
            self.assertTrue(self.generator.generate_from_policy(policy).isalnum())

    def test_conflicting_categories_rejected(self):
        with self.assertRaises(ValueError):
            self.generator.generate_from_policy(PasswordPolicy(require_digit=True, exclude_digits=True))
