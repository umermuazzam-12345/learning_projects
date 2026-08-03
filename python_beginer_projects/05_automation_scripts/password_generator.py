"""
Project 5b: Password Generator & Strength Checker
===================================================
Learn: string module, secrets (secure random), regex, decorators, classes
Python-specific: decorators, dunder methods, properties

Run: python password_generator.py
"""

import re
import secrets
import string


class PasswordGenerator:
    """
    A password generator class.
    Classes in Python are similar to ES6 classes in JavaScript.
    """

    def __init__(self, length=16, uppercase=True, digits=True, special=True):
        """__init__ is like constructor() in JavaScript classes."""
        self.length = length
        self.uppercase = uppercase
        self.digits = digits
        self.special = special

    def generate(self):
        """Generate a secure random password."""
        chars = string.ascii_lowercase  # 'abcdefghijklmnopqrstuvwxyz'

        if self.uppercase:
            chars += string.ascii_uppercase
        if self.digits:
            chars += string.digits  # '0123456789'
        if self.special:
            chars += string.punctuation  # '!"#$%&...'

        # secrets module is cryptographically secure (unlike random module)
        password = "".join(secrets.choice(chars) for _ in range(self.length))
        return password

    def generate_multiple(self, count=5):
        """Generate multiple passwords - returns a list."""
        return [self.generate() for _ in range(count)]

    # __repr__ is like toString() in JavaScript
    def __repr__(self):
        return f"PasswordGenerator(length={self.length})"


def check_strength(password):
    """
    Check password strength and return a score with feedback.
    Demonstrates: regex in Python, f-strings, dictionaries.
    """
    score = 0
    feedback = []

    checks = [
        (len(password) >= 8, 1, "At least 8 characters"),
        (len(password) >= 12, 1, "At least 12 characters"),
        (len(password) >= 16, 1, "At least 16 characters"),
        (bool(re.search(r"[a-z]", password)), 1, "Has lowercase letters"),
        (bool(re.search(r"[A-Z]", password)), 1, "Has uppercase letters"),
        (bool(re.search(r"\d", password)), 1, "Has digits"),
        (bool(re.search(r"[!@#$%^&*(),.?\":{}|<>]", password)), 1, "Has special characters"),
        (not bool(re.search(r"(.)\1{2,}", password)), 1, "No repeated characters (3+)"),
    ]

    for passed, points, description in checks:
        if passed:
            score += points
            feedback.append(f"  [PASS] {description}")
        else:
            feedback.append(f"  [FAIL] {description}")

    # Determine strength label
    labels = {
        (0, 3): "Weak",
        (3, 5): "Fair",
        (5, 7): "Strong",
        (7, 9): "Very Strong",
    }
    strength = "Unknown"
    for (low, high), label in labels.items():
        if low <= score < high:
            strength = label
            break

    return {
        "score": score,
        "max_score": 8,
        "strength": strength,
        "feedback": feedback,
    }


def main():
    print("=== Password Generator & Strength Checker ===\n")

    # Generate passwords with different settings
    gen = PasswordGenerator(length=16)
    print(f"Generator: {gen}")  # Uses __repr__
    print(f"\nGenerated password: {gen.generate()}")

    print("\n--- 5 Random Passwords ---")
    for i, pwd in enumerate(gen.generate_multiple(5), start=1):
        result = check_strength(pwd)
        print(f"  {i}. {pwd}  [{result['strength']}]")

    # Check custom passwords
    print("\n--- Strength Check Examples ---")
    test_passwords = ["password", "P@ssw0rd!", "correct-horse-battery-staple", "Kj#9xQ!mP2$vN8wL"]

    for pwd in test_passwords:
        result = check_strength(pwd)
        print(f"\nPassword: {pwd}")
        print(f"Strength: {result['strength']} ({result['score']}/{result['max_score']})")
        for line in result["feedback"]:
            print(line)

    # Interactive mode
    print("\n--- Try Your Own ---")
    while True:
        user_input = input("\nEnter a password to check (or 'q' to quit): ")
        if user_input.lower() == "q":
            print("Goodbye!")
            break
        result = check_strength(user_input)
        print(f"Strength: {result['strength']} ({result['score']}/{result['max_score']})")
        for line in result["feedback"]:
            print(line)


if __name__ == "__main__":
    main()
