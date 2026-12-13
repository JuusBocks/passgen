"""Generate a password from an explicit set of character groups."""

import secrets
import string

from passgen.constants import ALLOWED_SPECIAL_CHARS
from passgen.core.policy import PasswordPolicy


class PasswordGenerator:
    def __init__(self, allowed_special_chars: str | None = None):
        self.allowed_special_chars = (
            ALLOWED_SPECIAL_CHARS if allowed_special_chars is None else allowed_special_chars
        )

    def generate_random(
        self, length: int, include_uppercase: bool, include_lowercase: bool,
        include_numbers: bool, include_special: bool,
    ) -> str:
        if not any((include_uppercase, include_lowercase, include_numbers, include_special)):
            raise ValueError("Select at least one character type.")
        return self.generate_from_policy(PasswordPolicy(
            min_length=length, max_length=length,
            require_uppercase=include_uppercase, require_lowercase=include_lowercase,
            require_digit=include_numbers, require_special=include_special,
        ))

    def generate_from_policy(self, policy: PasswordPolicy) -> str:
        minimum = max(8, policy.min_length if policy.min_length is not None else 8)
        maximum = min(128, policy.max_length if policy.max_length is not None else 128)
        if minimum > maximum:
            raise ValueError("Choose a consistent length between 8 and 128 characters.")
        length = min(maximum, max(16, minimum))
        if policy.min_length is not None and policy.max_length is not None:
            length = maximum
        symbols = policy.allowed_special
        if symbols is None:
            symbols = self.allowed_special_chars

        categories = (
            (policy.require_uppercase, policy.exclude_uppercase, string.ascii_uppercase),
            (policy.require_lowercase, policy.exclude_lowercase, string.ascii_lowercase),
            (policy.require_digit, policy.exclude_digits, string.digits),
            (policy.require_special, policy.exclude_special, symbols),
        )
        explicit = any(required for required, _, _ in categories)
        banned = set(policy.disallowed_characters)
        if policy.no_spaces:
            banned.add(" ")
        groups = []
        for required, excluded, characters in categories:
            if required and excluded:
                raise ValueError("A required character type is also excluded.")
            if excluded or (explicit and not required):
                continue
            group = "".join(ch for ch in characters if ch not in banned)
            if required and not group:
                raise ValueError("A required character type has no permitted characters.")
            if group:
                groups.append(group)
        if not groups:
            raise ValueError("No characters are permitted by these rules.")

        # Meet all selected categories, then sample the rest from their union.
        alphabet = "".join(groups)
        result = [secrets.choice(group) for group in groups]
        result.extend(secrets.choice(alphabet) for _ in range(length - len(groups)))
        secrets.SystemRandom().shuffle(result)
        return "".join(result)
