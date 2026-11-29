# 🧭 OptiCompromise

**Herramienta web interactiva de Optimización Multiobjetivo por Programación de Compromiso ($L_1$, $L_2$ y $L_\infty$)**

**Asignatura:** Introducción al Análisis de Decisiones (IAD) — Facultad de Minas, Universidad Nacional de Colombia (Sede Medellín)  
**Docente:** Patricia Jaramillo Álvarez, PhD  
**Apoyo Académico:** Jaime Andrés Díaz Guerra, MSc  

## Autores
- **Fabián Andrés Hurtado Arango** — `fhurtadoa@unal.edu.co`
- **Oscar David Arango García** — `oarangog@unal.edu.co`

---

## Despliegue y Uso en Línea
- **Aplicación web (Vercel):** https://opticompromise.vercel.app
- **Manual de Usuario (PDF):** disponible directamente desde el pie de página de la aplicación ([ver archivo](web/public/MANUAL_DE_USUARIO_Y_CASOS_DE_USO_OPTICOMPROMISE.pdf)).
- **Plantilla oficial (.xlsx):** descargable desde *Formular → Obtener plantilla (.xlsx)* (incluye la hoja `Guia_Docente` y `Ejemplo_Papel`).

### Ejecución Local
**Requisitos:** Python 3.11+ y Node.js 20+.

1. **Backend (FastAPI + SciPy):**
   ```bash
   python3 -m pip install -r api/requirements.txt
   python3 -m uvicorn api.index:app --host 127.0.0.1 --port 8001
   ```
2. **Frontend (Next.js):**
   ```bash
   cd web
   npm install
   npm run dev -- -p 3001
   ```
   Abrir `http://localhost:3001`.

---

## Métodos Implementados
- **Formulación dual:** editor en **Modo Tabla** y **Modo Algebraico** con vista previa en notación matemática (LaTeX/KaTeX), carga mediante plantilla oficial de **Excel (.xlsx)** y exportación de resultados con **Copiar para informe** (HTML/Markdown), **Excel (.xlsx)** re-importable y **PDF**.
- **Variables y restricciones:** continuas ($\mathbb{R}$), enteras ($\mathbb{Z}$) y binarias ($\{0, 1\}$), con restricciones lineales ($\le$, $\ge$, $=$) y estado explícito del solver (`optimal`, `partial`, `infeasible`, `unbounded`).
- **Matriz de pagos, Ideal y Nadir aproximado:** resolución individual de cada criterio $Z_k(x)$ con desempate lexicográfico escalado; construcción de $Z^*$ (Ideal) y $Z_{\text{peor}}$ (Nadir aproximado) para normalización por rango $R_i = |Z^*_i - Z_{\text{peor}, i}|$.
- **Métricas de compromiso:**
  - **$L_1$ (Manhattan):** $\min \sum w_i D_i(x)$ (LP / MILP vía HiGHS).
  - **$L_2$ (Euclidiana):** $\min \sum (w_i D_i(x))^2$ (SLSQP / Branch-and-Bound MIP).
  - **$L_\infty$ (Minimax):** $\min \lambda \text{ s.a. } w_i D_i(x) \le \lambda$ (LP / MILP vía HiGHS) con inspección paso a paso en *Modo Rayos X*.
- **Análisis interactivo:** pesos $\sum w_i = 1$ con bloqueo individual (*pin*), aproximación de frontera de Pareto con semilla reproducible (`pareto_seed`), análisis de sensibilidad en 21 puntos (2 objetivos), región factible 2D (2 variables), Espacio 3D y Radar de % de logro ($\ge 3$ objetivos).

---

## Créditos y Licencias de Software Libre
Proyecto licenciado bajo **MIT License** (ver [`LICENSE`](LICENSE)). Utiliza exclusivamente bibliotecas abiertas:
- **Frontend:** Next.js (`MIT`), React (`MIT`), Tailwind CSS (`MIT`), Plotly.js (`MIT`), KaTeX (`MIT`), SheetJS CE (`Apache-2.0`), Lucide (`ISC`).
- **Backend y reportes:** FastAPI (`MIT`), Pydantic (`MIT`), SciPy / HiGHS & SLSQP (`BSD-3-Clause`), NumPy (`BSD-3-Clause`), OpenPyXL (`MIT`), ReportLab (`BSD`), Pillow (`HPND`), Matplotlib (`PSF`), fuentes DejaVu (`Bitstream Vera / Public Domain`).

---

## Referencias Académicas
- Jaramillo Álvarez, P. (2026). *Notas de clase: Programación Multiobjetivo y Programación de Compromiso*. Introducción al Análisis de Decisiones (IAD), Universidad Nacional de Colombia, Sede Medellín.
- Talleres y ejercicios del curso IAD (Celdas Fotovoltaicas, Transporte Multiobjetivo, Producción de Papel).

---

## Declaración de Uso de Inteligencia Artificial
Se emplearon asistentes de inteligencia artificial (Antigravity / Gemini) como apoyo en la **generación de código**, estructuración de la arquitectura frontend/backend y creación de pruebas automatizadas. Toda la formulación matemática, los casos de validación del curso y los resultados numéricos fueron revisados y verificados directamente por los autores.

---

## Autorización de Uso Académico
Los autores autorizan explícitamente que **OptiCompromise** (junto con su código fuente, plantillas y documentación) sea utilizado, adaptado o integrado con otras herramientas como software de apoyo docente para el curso **Introducción al Análisis de Decisiones (IAD)** y asignaturas afines de la Universidad Nacional de Colombia en semestres siguientes.
