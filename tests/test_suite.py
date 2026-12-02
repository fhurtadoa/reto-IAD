"""Puente unittest para ejecutar las pruebas de api/tests desde la carpeta raíz tests/."""
import importlib.util
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
API_DIR = REPO_ROOT / "api"
API_TESTS_DIR = API_DIR / "tests"

for path in (str(API_DIR), str(API_TESTS_DIR)):
    if path not in sys.path:
        sys.path.insert(0, path)


def load_tests(loader: unittest.TestLoader, standard_tests: unittest.TestSuite, pattern: str | None):
    suite = unittest.TestSuite()
    suite.addTests(standard_tests)
    has_pypdf = importlib.util.find_spec("pypdf") is not None
    for test_file in sorted(API_TESTS_DIR.glob("test_*.py")):
        if test_file.name == "test_excel_export.py" and not has_pypdf:
            class _SkippedExcelExport(unittest.TestCase):
                @unittest.skip("Requiere 'pypdf' (instalar con: pip install -r api/requirements-dev.txt)")
                def test_excel_export_requires_pypdf(self):
                    pass
            suite.addTests(loader.loadTestsFromTestCase(_SkippedExcelExport))
            continue
        module_name = test_file.stem
        suite.addTests(loader.loadTestsFromName(module_name))
    return suite
