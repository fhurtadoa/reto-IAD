#!/usr/bin/env python3
"""Ejecutor único de todas las pruebas automatizadas de OptiCompromise (backend Python + frontend Node)."""
from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
API_DIR = REPO_ROOT / "api"
API_TESTS_DIR = API_DIR / "tests"
WEB_DIR = REPO_ROOT / "web"


def run_backend() -> tuple[bool, str]:
    print("=" * 72)
    print("1/2 · Ejecutando pruebas del motor Python (api/tests/)")
    print("=" * 72)

    for path in (str(API_DIR), str(API_TESTS_DIR)):
        if path not in sys.path:
            sys.path.insert(0, path)

    has_pypdf = importlib.util.find_spec("pypdf") is not None
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    skipped_note = ""

    for test_file in sorted(API_TESTS_DIR.glob("test_*.py")):
        if test_file.name == "test_excel_export.py" and not has_pypdf:
            skipped_note = " (test_excel_export.py omitido: instala pypdf con 'pip install -r api/requirements-dev.txt')"
            print(f"[AVISO]{skipped_note}")
            continue
        suite.addTests(loader.loadTestsFromName(test_file.stem))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    ok = result.wasSuccessful()
    summary = f"Backend: {result.testsRun} pruebas ejecutadas, {len(result.failures)} fallos, {len(result.errors)} errores{skipped_note}"
    return ok, summary


def run_frontend() -> tuple[bool, str]:
    print("\n" + "=" * 72)
    print("2/2 · Ejecutando pruebas del frontend (web/tests/)")
    print("=" * 72)

    npm = shutil.which("npm")
    if not npm:
        return False, "Frontend: no se encontró 'npm' en el PATH."
    if not (WEB_DIR / "node_modules").exists():
        return False, "Frontend: falta 'web/node_modules'. Ejecuta primero 'cd web && npm install'."

    env = os.environ.copy()
    proc = subprocess.run([npm, "run", "test:weights"], cwd=str(WEB_DIR), env=env)
    ok = proc.returncode == 0
    return ok, f"Frontend (npm run test:weights): {'OK' if ok else 'FALLÓ'}"


def main() -> int:
    os.chdir(REPO_ROOT)
    ok_api, msg_api = run_backend()
    ok_web, msg_web = run_frontend()

    print("\n" + "=" * 72)
    print("RESUMEN GENERAL DE PRUEBAS")
    print("=" * 72)
    print(f"- {msg_api}")
    print(f"- {msg_web}")
    return 0 if (ok_api and ok_web) else 1


if __name__ == "__main__":
    raise SystemExit(main())
