# 🧭 OptiCompromise

**Herramienta web interactiva de Optimización Multiobjetivo por Programación de Compromiso ($L_1$, $L_2$ y $L_\infty$)**

**Asignatura:** Introducción al Análisis de Decisiones (IAD) — Facultad de Minas, Universidad Nacional de Colombia (Sede Medellín)  
**Docente:** Patricia Jaramillo Álvarez, PhD  
**Apoyo Académico:** Jaime Andrés Díaz Guerra, MSc

## Autores
- **Fabián Andrés Hurtado Arango** — `fhurtadoa@unal.edu.co`
- **Oscar David Arango García** — `oarangog@unal.edu.co`

---

## Despliegue, Documentación y Uso en Línea
- **Aplicación web (Vercel):** https://opticompromise.vercel.app
- **Video demostrativo (YouTube):** https://www.youtube.com/watch?v=oNYI_yRwU3Q
- **Manual de Usuario (PDF):** disponible directamente desde el pie de página de la aplicación ([ver archivo](web/public/MANUAL_DE_USUARIO_Y_CASOS_DE_USO_OPTICOMPROMISE.pdf)).
- **Plantilla oficial (.xlsx):** descargable desde *Formular → Obtener plantilla (.xlsx)* (incluye las hojas `Guia_Docente` y `Ejemplo_Papel`).
- **Documentación técnica y de respaldo:**
  - [Documento Técnico](docs/documento-tecnico.md) (arquitectura, formulaciones LP/MILP/QP, desempate lexicográfico, manejo de rangos degenerados y tolerancias).
  - [Informe de Validación](docs/informe-validacion.md) (contraste completo de casos mínimos, catálogo precargado y caso nuevo independiente).
  - [Guía de uso](docs/guia-de-uso.md) · [Guía docente](docs/guia-docente-ejercicios.md).

### Ejecución Local y Pruebas Automatizadas
**Requisitos:** Python 3.11+ y Node.js 20+.

1. **Backend (FastAPI + SciPy):**
   ```bash
   python3 -m pip install -r api/requirements-dev.txt
   python3 -m uvicorn api.index:app --host 127.0.0.1 --port 8001
   ```
   *(Para entorno mínimo de producción sin servidor local ni pruebas de PDF, basta `api/requirements.txt`.)*
2. **Frontend (Next.js):**
   ```bash
   cd web
   npm install
   npm run dev -- -p 3001
   ```
   Abrir `http://localhost:3001`.
3. **Suite completa de pruebas (backend + frontend desde la raíz):**
   ```bash
   python3 tests/run_all.py
   ```
   También compatible con `pytest -v` y `python3 -m unittest discover -s tests -v`. Ver detalles en [tests/README.md](tests/README.md).

---

## Métodos Implementados
- **Formulación dual:** editor en **Modo Tabla** y **Modo Algebraico** con vista previa en notación matemática (LaTeX/KaTeX), carga mediante plantilla oficial de **Excel (.xlsx)** y exportación de resultados con **Copiar para informe** (HTML/Markdown), **Excel (.xlsx)** re-importable y **PDF**.
- **Variables y restricciones:** continuas ($\mathbb{R}$), enteras ($\mathbb{Z}$) y binarias ($\{0, 1\}$), con restricciones lineales ($\le$, $\ge$, $=$) y estado explícito del solver (`optimal`, `partial`, `infeasible`, `unbounded`).
- **Matriz de pagos, Ideal y Nadir aproximado:** resolución individual de cada criterio $Z_k(x)$ con desempate lexicográfico escalado; construcción de $Z^*$ (Ideal) y $Z_{\text{peor}}$ (Nadir aproximado) para normalización por rango $R_i = |Z^*_i - Z_{\text{peor}, i}|$ (con respaldo por rango factible alternativo, criterio constante y escala unitaria ante degeneración).
- **Métricas de compromiso:**
  - **$L_1$ (Manhattan):** $\min \sum w_i D_i(x)$ (LP / MILP vía HiGHS).
  - **$L_2$ (Euclidiana):** $\min \sum (w_i D_i(x))^2$ (SLSQP con certificación tangencial / cortes externos MILP + Branch-and-Bound en MIP).
  - **$L_\infty$ (Minimax):** $\min \lambda \text{ s.a. } w_i D_i(x) \le \lambda$ (LP / MILP vía HiGHS con desempate en eficiencia Pareto).
- **Análisis interactivo:** pesos $\sum w_i = 1$ con bloqueo individual (`📌 Fijar peso`), aproximación de frontera de Pareto con semilla reproducible (`pareto_seed` editable cuando hay $\ge 4$ objetivos), análisis de sensibilidad en 21 puntos (2 objetivos), región factible 2D (2 variables), Espacio 3D y Radar de % de logro ($\ge 3$ objetivos).

---

## Resumen de Resultados de Validación

| Caso validado | Dimensión / Pesos | Ideal / Nadir aprox. | Compromisos ($L_1$, $L_2$, $L_\infty$) |
|---|---|---|---|
| **Celdas Fotovoltaicas** *(caso mínimo IAD)* | $2$ cont., $2$ obj., $w=(0{,}50,\; 0{,}50)$ | $(800\,000;\; 200)$ / $(300\,000;\; 600)$ | $L_1=(600\,000;\; 400)$ · $L_2=(595\,081{,}97;\; 396{,}72)$ · $L_\infty=(572\,727{,}27;\; 381{,}82)$ |
| **Transporte Multiobjetivo** *(caso mínimo $\ge 4$ vars)* | $12$ cont., $2$ obj., $w=(0{,}50,\; 0{,}50)$ | $(16\,800;\; 2\,600)$ / $(18\,500;\; 5\,700)$ | $L_1=(17\,400;\; 3\,600)$ · $L_2=(17\,400;\; 3\,600)$ · $L_\infty=(17\,382{,}32;\; 3\,661{,}88)$ |
| **Producción de Papel** *(catálogo IAD)* | $12$ cont., $2$ obj., $w=(0{,}50,\; 0{,}50)$ | $(27\,994{,}26;\; 30\,321{,}42)$ / $(43\,058{,}86;\; 16\,438{,}36)$ | $L_1=(29\,127{,}87;\; 18\,073{,}87)$ · $L_2=(35\,181{,}22;\; 23\,520{,}05)$ · $L_\infty=(35\,279{,}13;\; 23\,607{,}92)$ |
| **Sostenibilidad 3D** *(extensión 3 obj.)* | $3$ obj., $w=(0{,}3333,\; 0{,}3333,\; 0{,}3334)$ | $(260;\; 0;\; 300)$ / $(0;\; 280;\; 0)$ | $L_1=(100;\; 100;\; 300)$ · $L_2=(140;\; 120;\; 260)$ · $L_\infty=(151{,}66;\; 116{,}67;\; 175{,}03)$ |
| **Producción Mixta** *(extensión MIP)* | Cont. + $\mathbb{Z}$ + $\{0,1\}$, $w=(0{,}60,\; 0{,}40)$ | $(1\,350;\; 230)$ / $(750;\; 380)$ | $L_1=(1\,350;\; 380)$ · $L_2=(1\,165{,}38;\; 333{,}85)$ · $L_\infty=(1\,110;\; 320)$ |
| **Flota Eléctrica** *(6 var. continuas, 4 obj.)* | Continuo ($6$ var.), $4$ obj., `seed=42`, $w=(0{,}30,\; 0{,}25,\; 0{,}25,\; 0{,}20)$ | $(2\,128\,255{,}81;\; 31\,500;\; 966{,}67;\; 487{,}97)$ / $(2\,350\,000;\; 24\,565{,}12;\; 1\,375{,}35;\; 475)$ | $D_1=0{,}4786$ · $D_2=0{,}2777$ · $D_\infty=0{,}1601$ |

Detalle completo (incluyendo validaciones contra solución cerrada independiente y matriz de pruebas) en [docs/informe-validacion.md](docs/informe-validacion.md).

---

## Créditos y Licencias de Software Libre
Proyecto licenciado bajo **MIT License** (ver [`LICENSE`](LICENSE)). Utiliza exclusivamente bibliotecas abiertas con licencias compatibles:

- **Frontend:**
  - **Next.js** — Vercel, Inc. (`MIT`)
  - **React y React DOM** — Meta Platforms, Inc. (`MIT`)
  - **Tailwind CSS** — Tailwind Labs (`MIT`) y **TypeScript** — Microsoft (`Apache-2.0`, desarrollo)
  - **Plotly.js y react-plotly.js** — Plotly, Inc. (`MIT`)
  - **KaTeX** — Khan Academy y contribuidores (`MIT`)
  - **SheetJS CE (`xlsx`)** — SheetJS LLC (`Apache-2.0`)
  - **Lucide React** — Eric Fennis y Lucide Contributors (`ISC` y avisos `MIT` derivados de Feather)
- **Backend y generación de reportes:**
  - **FastAPI** — Sebastián Ramírez y contribuidores (`MIT`)
  - **Pydantic** — Samuel Colvin y contribuidores (`MIT`)
  - **NumPy** — NumPy Developers (`BSD-3-Clause`)
  - **SciPy** (`SLSQP` — Dieter Kraft / SciPy Developers) — SciPy Developers (`BSD-3-Clause`)
  - **HiGHS** (vía `scipy.optimize.linprog` / `milp`) — Julian Hall, Qi Huangfu et al. / ERGO-Code (`MIT`)
  - **OpenPyXL** — Eric Gazoni, Charlie Clark y contribuidores (`MIT`)
  - **ReportLab** — Andy Robinson, Robin Becker / ReportLab Inc. (`BSD`)
  - **Pillow** — Jeffrey A. Clark (Alex Clark) y contribuidores (`MIT-CMU / HPND`)
  - **Uvicorn, HTTPX y pypdf** *(desarrollo local y pruebas en `api/requirements-dev.txt`)* — Encode OSS / Tom Christie et al., Martin Thoma y contribuidores (`BSD-3-Clause`)
- **Tipografías y scripts offline de documentación:**
  - **DejaVu Sans** — Bitstream, Inc. / DejaVu Project (`Bitstream Vera / Dominio Público`, ver [`api/fonts/LICENSE_DEJAVU`](api/fonts/LICENSE_DEJAVU))
  - **Geist y Geist Mono** — Vercel, Inc. / Geist Project Authors (`SIL OFL 1.1`, en `web/app/fonts/`)
  - **Matplotlib** — John D. Hunter y Matplotlib Development Team (`PSF-based`), utilizado únicamente de forma offline en `scripts/` para generar ilustraciones del Manual PDF (no forma parte de la aplicación desplegada).

---

## Referencias Académicas y Técnicas
- **Material oficial del curso IAD (Facultad de Minas, UNAL Sede Medellín):**
  - Jaramillo Álvarez, P. (2026). *Optimización Multiobjetivo — Conceptos generales*; *Métodos para MO Continuo: Factores ponderantes*; y *Métodos para MO Continuo: Programación de compromiso* (caso *Planificación de Celdas Fotovoltaicas*). Introducción al Análisis de Decisiones (IAD), Universidad Nacional de Colombia.
  - Talleres y cuadernos de apoyo del curso IAD (apoyo académico: Jaime Andrés Díaz Guerra, MSc): *Formulación de problemas multiobjetivo* (*Producción de papel* y *Problema del transporte*), *Introducción a análisis multiobjetivo*, *Métodos continuos — Producción de papel*, y los cuadernos *Guía de uso de PuLP en Problema del Transporte* y *Programación de Compromiso Multiobjetivo* (`Problema_tte_MO_Compromiso.ipynb`).
- **Documentación técnica de los algoritmos y herramientas de cálculo:**
  - Huangfu, Q., & Hall, J. A. J. (2018). Parallelizing the dual revised simplex method (HiGHS). *Mathematical Programming Computation*, 10(1), 119–142.
  - Virtanen, P. et al. (2020). SciPy 1.0: Fundamental Algorithms for Scientific Computing in Python (`linprog`, `milp`, `SLSQP`). *Nature Methods*, 17, 261–272.
  - Kraft, D. (1988). *A software package for sequential quadratic programming* (SLSQP). DFVLR-FB 88-28.

---

## Declaración de Uso de Inteligencia Artificial
Se emplearon herramientas de inteligencia artificial como apoyo técnico, bajo revisión directa, validación matemática y verificación por parte de los autores:
- **Antigravity / Gemini:** apoyo en la arquitectura general, implementación del núcleo matemático (`api/core/`), exportador PDF, suites de pruebas (`api/tests/`), generación automatizada del Manual PDF (`scripts/build_manual_pdf.py`) y auditorías técnicas.
- **OpenAI Codex:** apoyo en el inventario y transcripción de casos académicos compatibles en `docs/`, diseño e implementación de componentes de interfaz en `web/components/cockpit/` (incluyendo `MethodGuide`, accesibilidad y pruebas de `web/tests/`) y comprobaciones en navegador.

---

## Autorización de Uso Académico
Los autores autorizan explícitamente que **OptiCompromise** (junto con su código fuente, plantillas y documentación) sea utilizado, adaptado o integrado con otras herramientas como software de apoyo docente para el curso **Introducción al Análisis de Decisiones (IAD)** y asignaturas afines de la Universidad Nacional de Colombia en semestres siguientes.
