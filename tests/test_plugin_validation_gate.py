"""The CI exception accepts only the withdrawn directory's bin/ warning."""

try:
    import _isolation  # noqa: F401
except ImportError:
    from tests import _isolation  # noqa: F401

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "check-plugin-validation.py"
SPEC = importlib.util.spec_from_file_location("check_plugin_validation", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
GATE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GATE)


def log(warning: str, count: int = 1) -> str:
    return (
        f"‼ Found {count} warning:\n\n  ❯ {warning}\n\nProvides:\n"
        "✘ Validation failed (--strict treats warnings as errors)\n"
    )


class TestPluginValidationGate(unittest.TestCase):
    def test_known_directory_warning_is_accepted(self):
        self.assertTrue(GATE.only_known_warning(log(GATE.KNOWN_WARNING)))

    def test_new_warning_is_rejected(self):
        self.assertFalse(GATE.only_known_warning(log("unknown warning")))

    def test_extra_warning_is_rejected(self):
        self.assertFalse(GATE.only_known_warning(log(GATE.KNOWN_WARNING, count=2)))

    def test_other_validation_failure_is_rejected(self):
        self.assertFalse(GATE.only_known_warning(log(GATE.KNOWN_WARNING).replace(
            "Validation failed (--strict treats warnings as errors)",
            "Validation failed (invalid hook config)",
        )))
