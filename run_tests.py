import sys
import subprocess

if __name__ == "__main__":
    try:
        # Prefer pytest if available
        import pytest  # noqa: F401
        sys.exit(subprocess.call([sys.executable, "-m", "pytest", "-q"]))
    except ImportError:
        # Fallback to unittest discovery
        import unittest
        suite = unittest.defaultTestLoader.discover("tests")
        runner = unittest.TextTestRunner(verbosity=2)
        result = runner.run(suite)
        sys.exit(0 if result.wasSuccessful() else 1)
