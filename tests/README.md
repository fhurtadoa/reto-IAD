# Suite de Pruebas Automatizadas de OptiCompromise

Esta carpeta ofrece un punto de entrada único para ejecutar de una sola vez todas las pruebas unitarias y de validación matemática del proyecto (sin necesidad de agentes, navegador ni visión por computador).

## Requisitos previos

1. Dependencias de desarrollo del backend (incluye `httpx` y `pypdf` para verificar también los PDF/Excel generados):
   ```bash
   python3 -m pip install -r api/requirements-dev.txt
   ```
2. Dependencias del frontend:
   ```bash
   cd web && npm install && cd ..
   ```

## Ejecutar todas las pruebas de una sola vez

Desde la raíz del repositorio:

```bash
python3 tests/run_all.py
```

Este comando ejecuta automáticamente:
1. **Motor matemático, API, exportación Excel y PDF (`api/tests/`):** 14 módulos Python (`test_validation_clase15.py`, `test_validation_transporte.py`, `test_validacion_original_iad.py`, `test_triobjetivo.py`, `test_sensitivity.py`, `test_edge_cases.py`, `test_audit_regressions.py`, `test_excel_export.py`, entre otros).
2. **Parser algebraico, importador `.xlsx`, gestión de pesos y figuras (`web/tests/`):** `import.test.cjs`, `reports.test.cjs` y `weights.test.mjs`.

## Otros comandos compatibles desde la raíz

- **Solo backend vía `unittest`:**
  ```bash
  python3 -m unittest discover -s tests -v
  ```
- **Solo backend vía `pytest`** (configurado en `pytest.ini`):
  ```bash
  pytest -v
  ```
- **Solo frontend:**
  ```bash
  cd web && npm run test:weights
  ```
