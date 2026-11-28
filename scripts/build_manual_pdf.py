"""
Generador del Manual de Usuario, Casos de Validación y Glosario
para OptiCompromise.
Usa fuentes TrueType DejaVu con cobertura Unicode matemática completa,
capturas reales de la interfaz actual y figuras generadas desde el motor real (api/core/).
"""
import json
import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image as PILImage

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    HRFlowable,
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API_DIR = os.path.join(ROOT_DIR, "api")
EXAMPLES_DIR = os.path.join(ROOT_DIR, "examples")
FIG_DIR = os.path.join(ROOT_DIR, "docs", "figuras")
CAP_DIR = os.path.join(ROOT_DIR, "docs", "capturas")
os.makedirs(FIG_DIR, exist_ok=True)

if API_DIR not in sys.path:
    sys.path.insert(0, API_DIR)

from core.schemas import ModelDefinition
from core.payoff import compute_payoff_matrix
from core.compromise import solve_all_metrics
from core.pareto import compute_pareto_frontier


# =============================================================================
# 1. REGISTRO DE FUENTES UNICODE (DejaVu Sans / Mono de Matplotlib)
# =============================================================================
TTF_DIR = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
pdfmetrics.registerFont(TTFont("DejaVu", os.path.join(TTF_DIR, "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", os.path.join(TTF_DIR, "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("DejaVu-Italic", os.path.join(TTF_DIR, "DejaVuSans-Oblique.ttf")))
pdfmetrics.registerFont(
    TTFont("DejaVu-BoldItalic", os.path.join(TTF_DIR, "DejaVuSans-BoldOblique.ttf"))
    if os.path.exists(os.path.join(TTF_DIR, "DejaVuSans-BoldOblique.ttf"))
    else TTFont("DejaVu-BoldItalic", os.path.join(TTF_DIR, "DejaVuSans-Bold.ttf"))
)
registerFontFamily("DejaVu", normal="DejaVu", bold="DejaVu-Bold", italic="DejaVu-Italic", boldItalic="DejaVu-BoldItalic")

pdfmetrics.registerFont(TTFont("DejaVuMono", os.path.join(TTF_DIR, "DejaVuSansMono.ttf")))
pdfmetrics.registerFont(TTFont("DejaVuMono-Bold", os.path.join(TTF_DIR, "DejaVuSansMono-Bold.ttf")))
registerFontFamily("DejaVuMono", normal="DejaVuMono", bold="DejaVuMono-Bold", italic="DejaVuMono", boldItalic="DejaVuMono-Bold")


# =============================================================================
# 2. GENERACIÓN DE FIGURAS MATEMÁTICAS DESDE EL MOTOR REAL
# =============================================================================
def _load_solve(filename: str):
    with open(os.path.join(EXAMPLES_DIR, filename), "r", encoding="utf-8") as f:
        model = ModelDefinition(**json.load(f))
    payoff = compute_payoff_matrix(model)
    solutions, weights = solve_all_metrics(model, payoff, weights=model.weights)
    pareto = compute_pareto_frontier(model, payoff, num_samples=21)
    return model, payoff, solutions, weights, pareto


def generate_figures():
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.9,
        "grid.color": "#E2E8F0",
        "grid.linestyle": "--",
        "grid.alpha": 0.8,
    })

    # --- FIGURA: Caso Clase 15 (Espacio de Objetivos + Espacio de Decisiones) ---
    m_cel, p_cel, s_cel, _, par_cel = _load_solve("01_celdas_fotovoltaicas.json")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.1), dpi=180)

    px = [p.objectives[0] / 1000.0 for p in par_cel]
    py = [p.objectives[1] for p in par_cel]
    ax1.plot(px, py, color="#E11D48", lw=2.5, label="Unión de muestras Pareto", marker=".", zorder=3)
    ax1.scatter([p_cel.ideal_point[0] / 1000.0], [p_cel.ideal_point[1]], color="#D97706", s=190, marker="*", label="★ Ideal (800k, 200)", zorder=6)
    ax1.scatter([p_cel.anti_ideal_point[0] / 1000.0], [p_cel.anti_ideal_point[1]], color="#BE123C", s=95, marker="X", label="✕ Nadir aprox. (300k, 600)", zorder=6)
    for k, lbl, col, mk in [
        ("L1", "L₁ (600k, 400)", "#2563EB", "s"),
        ("L2", "L₂ (595.1k, 396.7)", "#334155", "o"),
        ("L_inf", "L∞ (572.7k, 381.8)", "#E11D48", "D"),
    ]:
        sol = s_cel[k]
        ax1.scatter([sol.objectives[0] / 1000.0], [sol.objectives[1]], color=col, s=85, marker=mk, edgecolors="#FFFFFF", lw=1, label=lbl, zorder=7)
    ax1.set_title("Clase 15: Espacio de Objetivos (Z₁ vs Z₂)", fontsize=10, fontweight="bold")
    ax1.set_xlabel("Utilidad Total (miles USD)", fontsize=8.5)
    ax1.set_ylabel("Emisión Contaminantes (kg)", fontsize=8.5)
    ax1.grid(True)
    ax1.legend(fontsize=7.2, loc="upper left")

    poly_x = [0, 0, 200, 300, 300, 0]
    poly_y = [100, 200, 200, 100, 0, 100]
    ax2.fill(poly_x, poly_y, facecolor="#0F766E", alpha=0.14, edgecolor="#0F766E", lw=1.8, label="Región Factible")
    for k, lbl, col, mk, ox, oy in [
        ("L1", "L₁ (0, 200)", "#2563EB", "s", 14, -6),
        ("L2", "L₂ (0, 198.4)", "#334155", "o", 14, -20),
        ("L_inf", "L∞ (0, 190.9)", "#E11D48", "D", 14, -34),
    ]:
        sol = s_cel[k]
        vx, vy = sol.variables[m_cel.variables[0].name], sol.variables[m_cel.variables[1].name]
        ax2.scatter([vx], [vy], color=col, s=85, marker=mk, edgecolors="#FFFFFF", lw=1, label=lbl, zorder=7)
        ax2.annotate(lbl, (vx, vy), xytext=(vx + ox, vy + oy), fontsize=7.5, color=col, fontweight="bold")
    ax2.set_title("Clase 15: Espacio de Decisiones (x₁ vs x₂)", fontsize=10, fontweight="bold")
    ax2.set_xlabel("x₁ (Celdas Fotovoltaicas)", fontsize=8.5)
    ax2.set_ylabel("x₂ (Celdas GP)", fontsize=8.5)
    ax2.set_xlim(-15, 320)
    ax2.set_ylim(-10, 225)
    ax2.grid(True)
    ax2.legend(fontsize=7.2, loc="lower right")

    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "clase15_pareto_iso.png"), dpi=180)
    plt.close(fig)

    # --- FIGURA: Triobjetivo 3D (Espacio 3D + Radar) ---
    _, p_tri, s_tri, _, par_tri = _load_solve("04_triobjetivo_3d.json")
    fig = plt.figure(figsize=(10.5, 4.3), dpi=180)
    ax3d = fig.add_subplot(121, projection="3d")
    ax3d.scatter(
        [p.objectives[0] for p in par_tri],
        [p.objectives[1] for p in par_tri],
        [p.objectives[2] for p in par_tri],
        c="#0F766E", s=16, alpha=0.45, label="Muestra Pareto 3D"
    )
    ax3d.scatter([p_tri.ideal_point[0]], [p_tri.ideal_point[1]], [p_tri.ideal_point[2]], c="#D97706", s=150, marker="*", label="★ Ideal (260, 0, 300)")
    ax3d.scatter([p_tri.anti_ideal_point[0]], [p_tri.anti_ideal_point[1]], [p_tri.anti_ideal_point[2]], c="#BE123C", s=80, marker="X", label="✕ Nadir aprox. (0, 280, 0)")
    for k, lbl, col, mk in [("L1", "L₁", "#2563EB", "s"), ("L2", "L₂", "#334155", "o"), ("L_inf", "L∞", "#E11D48", "D")]:
        sol = s_tri[k]
        ax3d.scatter([sol.objectives[0]], [sol.objectives[1]], [sol.objectives[2]], c=col, s=80, marker=mk, label=lbl)
    ax3d.set_title("Sostenibilidad Triobjetivo 3D", fontsize=9.5, fontweight="bold")
    ax3d.set_xlabel("Retorno (kUSD)", fontsize=7.5)
    ax3d.set_ylabel("CO₂ eq", fontsize=7.5)
    ax3d.set_zlabel("Social (pts)", fontsize=7.5)
    ax3d.legend(fontsize=6.5, loc="upper left")

    _, _, s_flo, _, _ = _load_solve("05_flota_vehiculos.json")
    ax_rad = fig.add_subplot(122, polar=True)
    cats = ["Costo", "Autonomía", "T. Carga", "Seguridad"]
    n_cats = len(cats)
    angles = [n / float(n_cats) * 2 * np.pi for n in range(n_cats)] + [0.0]
    ax_rad.set_xticks(angles[:-1])
    ax_rad.set_xticklabels(cats, fontsize=8, fontweight="bold")
    ax_rad.set_ylim(min(0, *(v for sol in s_flo.values() for v in sol.achievement_pct)), 108)
    ax_rad.plot(angles, [100] * (n_cats + 1), lw=1.4, ls="--", color="#D97706", label="Ideal (100%)")
    for k, lbl, col in [("L1", "L₁", "#2563EB"), ("L2", "L₂", "#334155"), ("L_inf", "L∞", "#E11D48")]:
        vals = s_flo[k].achievement_pct.copy()
        vals += [vals[0]]
        ax_rad.plot(angles, vals, lw=2, color=col, label=lbl)
        ax_rad.fill(angles, vals, color=col, alpha=0.10)
    ax_rad.set_title("Flota 4 Objetivos: Radar % Logro", fontsize=9.5, fontweight="bold", y=1.10)
    ax_rad.legend(fontsize=7, loc="upper right", bbox_to_anchor=(1.25, 1.12))

    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "triobjetivo_3d_y_radar.png"), dpi=180)
    plt.close(fig)

    # --- FIGURA: MIP Discreto ---
    _, p_mip, s_mip, _, par_mip = _load_solve("03_mip_produccion.json")
    fig, ax = plt.subplots(figsize=(9.5, 3.6), dpi=180)
    for grp, col, mk, lbl in [("L1", "#2563EB", "^", "Pareto L₁ (MIP)"), ("L2", "#64748B", "o", "Pareto L₂ (B&B)"), ("L_inf", "#E11D48", "D", "Pareto L∞ (MIP)")]:
        pts = [p for p in par_mip if p.metric == grp]
        if pts:
            ax.scatter([p.objectives[0] for p in pts], [p.objectives[1] for p in pts], color=col, marker=mk, s=55, alpha=0.8, label=lbl, zorder=4)
    ax.scatter([p_mip.ideal_point[0]], [p_mip.ideal_point[1]], color="#D97706", s=190, marker="*", label="★ Ideal (1350, 230)", zorder=6)
    ax.scatter([p_mip.anti_ideal_point[0]], [p_mip.anti_ideal_point[1]], color="#BE123C", s=95, marker="X", label="✕ Nadir aprox. (750, 380)", zorder=6)
    ax.scatter([s_mip["L1"].objectives[0]], [s_mip["L1"].objectives[1]], color="#2563EB", s=110, marker="s", edgecolors="#FFFFFF", lw=1.2, label="Solución L₁", zorder=7)
    for metric, label, color, marker in [("L2", "Solución L₂", "#334155", "o"), ("L_inf", "Solución L∞", "#E11D48", "D")]:
        ax.scatter(*s_mip[metric].objectives, color=color, s=110, marker=marker, edgecolors="#FFFFFF", lw=1.2, label=label, zorder=7)
    ax.set_title("Producción mixta (MIP): aproximación discreta de Pareto", fontsize=9.5, fontweight="bold", y=1.22)
    ax.set_xlabel("Rendimiento (USD)", fontsize=8.5)
    ax.set_ylabel("Costo Operativo (USD)", fontsize=8.5)
    ax.grid(True)
    ax.legend(fontsize=7.0, loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=3, frameon=True)
    plt.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "mip_discreto.png"), dpi=180)
    plt.close(fig)


# =============================================================================
# 3. DECORACIÓN DE PÁGINAS DEL PDF
# =============================================================================
class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        if self._pageNumber == 1:
            return
        self.saveState()
        self.setFont("DejaVu", 7.5)
        self.setFillColor(colors.HexColor("#64748B"))
        self.drawString(48, 754, "OptiCompromise — Manual de Usuario")
        self.drawRightString(612 - 48, 754, "Programación de Compromiso Multiobjetivo")
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.6)
        self.line(48, 748, 612 - 48, 748)
        self.line(48, 44, 612 - 48, 44)
        self.drawString(48, 33, "Facultad de Minas — Universidad Nacional de Colombia (Sede Medellín)")
        self.drawRightString(612 - 48, 33, f"Página {self._pageNumber} de {page_count}")
        self.restoreState()


def _scaled_image(path: str, max_width: float, max_height: float | None = None) -> Image:
    with PILImage.open(path) as im:
        w, h = im.size
    scale = max_width / float(w)
    if max_height is not None and h * scale > max_height:
        scale = max_height / float(h)
    return Image(path, width=w * scale, height=h * scale)


def _info_box(text: str, box_style: ParagraphStyle, bg="#F8FAFC", border="#CBD5E1"):
    return Table(
        [[Paragraph(text, box_style)]],
        colWidths=[516],
        style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(bg)),
            ("BOX", (0, 0), (-1, -1), 0.9, colors.HexColor(border)),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ]),
    )


def build_pdf(output_path: str):
    generate_figures()

    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        leftMargin=48,
        rightMargin=48,
        topMargin=54,
        bottomMargin=52,
    )
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle("TitleV3", parent=styles["Normal"], fontName="DejaVu-Bold", fontSize=23, leading=28, textColor=colors.HexColor("#0F172A"), spaceAfter=4)
    subtitle_style = ParagraphStyle("SubV3", parent=styles["Normal"], fontName="DejaVu-Bold", fontSize=11, leading=15, textColor=colors.HexColor("#E11D48"), spaceAfter=10)
    h1_style = ParagraphStyle("H1V3", parent=styles["Normal"], fontName="DejaVu-Bold", fontSize=13, leading=17, textColor=colors.HexColor("#0F172A"), spaceBefore=8, spaceAfter=4, keepWithNext=True)
    h2_style = ParagraphStyle("H2V3", parent=styles["Normal"], fontName="DejaVu-Bold", fontSize=10.2, leading=14, textColor=colors.HexColor("#E11D48"), spaceBefore=7, spaceAfter=3, keepWithNext=True)
    body_style = ParagraphStyle("BodyV3", parent=styles["Normal"], fontName="DejaVu", fontSize=8.7, leading=12.8, textColor=colors.HexColor("#1E293B"), spaceAfter=5)
    bullet_style = ParagraphStyle("BulletV3", parent=styles["Normal"], fontName="DejaVu", fontSize=8.5, leading=12.4, textColor=colors.HexColor("#1E293B"), leftIndent=12, spaceAfter=3)
    th_style = ParagraphStyle("THV3", parent=styles["Normal"], fontName="DejaVu-Bold", fontSize=7.8, leading=10, textColor=colors.white, alignment=1)
    td_style = ParagraphStyle("TDV3", parent=styles["Normal"], fontName="DejaVu", fontSize=7.8, leading=10.6, textColor=colors.HexColor("#0F172A"))
    td_bold = ParagraphStyle("TDBV3", parent=styles["Normal"], fontName="DejaVu-Bold", fontSize=7.8, leading=10.6, textColor=colors.HexColor("#0F172A"))
    code_style = ParagraphStyle("CodeV3", parent=styles["Normal"], fontName="DejaVuMono", fontSize=7.4, leading=10.2, textColor=colors.HexColor("#0F172A"))
    cap_style = ParagraphStyle("CapV3", parent=styles["Normal"], fontName="DejaVu-Italic", fontSize=7.7, leading=10, textColor=colors.HexColor("#475569"), alignment=1, spaceBefore=3, spaceAfter=7)
    box_style = ParagraphStyle("BoxV3", parent=styles["Normal"], fontName="DejaVu", fontSize=8.2, leading=12.0, textColor=colors.HexColor("#0F172A"))

    story = []

    # =========================================================================
    # PORTADA LIMPIA
    # =========================================================================
    story.append(Spacer(1, 10))
    story.append(Paragraph("UNIVERSIDAD NACIONAL DE COLOMBIA — FACULTAD DE MINAS", ParagraphStyle("UH", fontName="DejaVu-Bold", fontSize=9.2, leading=12, textColor=colors.HexColor("#E11D48"))))
    story.append(Paragraph("INTRODUCCIÓN AL ANÁLISIS DE DECISIONES (IAD) · MANUAL DE USUARIO", ParagraphStyle("DH", fontName="DejaVu", fontSize=8.2, leading=11, textColor=colors.HexColor("#64748B"), spaceAfter=10)))
    story.append(HRFlowable(width="100%", thickness=2.2, color=colors.HexColor("#E11D48"), spaceAfter=12))

    story.append(Paragraph("OptiCompromise", title_style))
    story.append(Paragraph("Manual de Usuario: Cómo Formular, Resolver e Interpretar Modelos Multiobjetivo", subtitle_style))
    story.append(Paragraph(
        "Guía práctica paso a paso para definir problemas de decisión lineal continuos, enteros o mixtos (MIP), ajustar preferencias entre criterios en conflicto, analizar la frontera eficiente y exportar resultados mediante <b>Programación de Compromiso (L₁, L₂ y L∞)</b>.",
        body_style,
    ))
    story.append(Spacer(1, 6))

    meta_rows = [
        [Paragraph("<b>Asignatura</b>", td_bold), Paragraph("Introducción al Análisis de Decisiones (IAD) — Sede Medellín", td_style)],
        [Paragraph("<b>Docente / Apoyo</b>", td_bold), Paragraph("Patricia Jaramillo Álvarez, PhD  |  Jaime Andrés Díaz Guerra, MSc", td_style)],
        [Paragraph("<b>Autores</b>", td_bold), Paragraph("Fabián Andrés Hurtado Arango · Oscar David Arango Garcia", td_style)],
        [Paragraph("<b>Alcance</b>", td_bold), Paragraph("Modelos lineales y enteros mixtos (MIP) con 2 o más objetivos, restricciones ≤, ≥, = y pesos interactivos", td_style)],
    ]
    t_meta = Table(meta_rows, colWidths=[115, 401])
    t_meta.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
        ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#CBD5E1")),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 10))

    cap_desktop = os.path.join(CAP_DIR, "opticompromise-escritorio.jpg")
    story.append(_scaled_image(cap_desktop, max_width=516, max_height=315))
    story.append(Paragraph("Figura 1: Vista principal de OptiCompromise en escritorio (pestañas de trabajo, panel de preferencias, gráfico interactivo y exportaciones).", cap_style))
    story.append(Spacer(1, 4))
    story.append(_info_box(
        "<b>Para comenzar en 30 segundos:</b> Al abrir la aplicación se carga automáticamente el caso <i>Planificación de Celdas Fotovoltaicas</i>. Puedes mover los deslizadores de <b>Preferencias</b> a la izquierda para ver cómo cambian las soluciones en vivo, o ir al menú <b>Ejemplos</b> en el pie de página para abrir cualquiera de los 6 casos precargados.",
        box_style, bg="#FFF1F2", border="#E11D48"
    ))
    story.append(PageBreak())

    # =========================================================================
    # SECCIÓN 1: MAPA RÁPIDO DE LA INTERFAZ
    # =========================================================================
    story.append(Paragraph("1. Mapa Rápido de la Interfaz", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#E11D48"), spaceAfter=6))
    story.append(Paragraph(
        "La pantalla está organizada en tres pestañas principales en la parte superior y un pie de página fijo con utilidades de consulta:",
        body_style,
    ))
    map_rows = [
        [Paragraph("<b>Zona</b>", th_style), Paragraph("<b>Para qué sirve</b>", th_style)],
        [Paragraph("<b>Cabecera superior</b>", td_bold), Paragraph("Muestra el título del ejercicio activo, descripción, fuente académica, el conteo de variables/objetivos/restricciones y el botón de <b>Tema claro / oscuro</b>.", td_style)],
        [Paragraph("<b>Pestaña Formular</b>", td_bold), Paragraph("Permite crear un modelo desde cero, importar archivos (<b>.xlsx</b>, <b>.csv</b>, <b>.json</b>), descargar la plantilla oficial, guardar tu modelo en <b>.json</b> y editar variables, objetivos y restricciones en <b>Modo Tabla</b> o <b>Modo Algebraico</b>.", td_style)],
        [Paragraph("<b>Pestaña Ver método</b>", td_bold), Paragraph("Muestra paso a paso cómo calcula el motor: la <b>Matriz de Pagos</b>, el Punto Ideal, el Nadir aproximado, la normalización por rango y el detalle algebraico de las restricciones Minimax (<b>Modo Rayos X L∞</b>).", td_style)],
        [Paragraph("<b>Pestaña Explorar resultados</b>", td_bold), Paragraph("Reúne el panel <b>Preferencias</b> (pesos), los gráficos interactivos (2D, Sensibilidad, Región Factible, Espacio 3D, Radar), las tablas comparativas y los botones de exportación (<b>Copiar</b>, <b>Excel</b>, <b>PDF</b>).", td_style)],
        [Paragraph("<b>Píldora de estado</b>", td_bold), Paragraph("A la derecha de las pestañas indica en todo momento si el modelo está <b>Óptimo</b>, <b>Factible</b>, <b>Borrador sin aplicar</b> o si hay un <b>Error</b> que corregir.", td_style)],
        [Paragraph("<b>Pie de página</b>", td_bold), Paragraph("Acceso rápido a este <b>Manual de usuario</b> y al menú desplegable <b>Ejemplos</b> con los 6 casos precargados.", td_style)],
    ]
    t_map = Table(map_rows, colWidths=[125, 391])
    t_map.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#111524")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor("#CBD5E1")),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t_map)
    story.append(Spacer(1, 8))

    # =========================================================================
    # SECCIÓN 2: PASO A PASO — CONSTRUIR O CARGAR UN MODELO
    # =========================================================================
    story.append(Paragraph("2. Cómo Construir o Cargar un Modelo (Paso a Paso)", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#E11D48"), spaceAfter=6))

    story.append(Paragraph("2.1 Opción A — Abrir un caso de ejemplo precargado", h2_style))
    story.append(Paragraph(
        "Haz clic en <b>Ejemplos</b> en el pie de página y selecciona cualquiera de los 6 modelos listos (<i>Celdas Fotovoltaicas</i>, <i>Transporte</i>, <i>Triobjetivo 3D</i>, <i>Producción Mixta MIP</i>, <i>Flota de Vehículos</i> o <i>Producción de Papel</i>). El modelo se carga y se resuelve automáticamente.",
        body_style,
    ))

    story.append(Paragraph("2.2 Opción B — Formular en Modo Tabla", h2_style))
    story.append(Paragraph(
        "1. Entra a <b>Formular</b> y pulsa <b>Nuevo modelo</b> (o edita el actual).<br/>"
        "2. En <b>Variables</b>, define cada variable con su nombre (ej. <font face='DejaVuMono'>x1</font>), tipo (<b>Continua ℝ</b>, <b>Entera ℤ</b> o <b>Binaria {0,1}</b>) y cotas <b>Mín</b> y <b>Máx</b> (deja Máx vacío si no tiene cota superior).<br/>"
        "3. En <b>Objetivos</b>, agrega 2 o más criterios, elige <b>Maximizar</b> o <b>Minimizar</b> y escribe los coeficientes numéricos de cada variable.<br/>"
        "4. En <b>Restricciones</b>, agrega las restricciones lineales con operador <b>≤</b>, <b>≥</b> o <b>=</b> y su lado derecho (RHS).<br/>"
        "5. Verifica el modelo en la <b>Vista Previa Matemática (LaTeX)</b> abajo y pulsa el botón rojo <b>Resolver</b>.",
        bullet_style,
    ))
    cap_formular = os.path.join(CAP_DIR, "opticompromise-formular.jpg")
    if os.path.exists(cap_formular):
        story.append(_scaled_image(cap_formular, max_width=490, max_height=225))
        story.append(Paragraph("Figura 2: Pestaña Formular en Modo Tabla (botones de plantilla/carga/guardado, metadatos y definición de variables).", cap_style))

    story.append(PageBreak())
    story.append(Paragraph("2.3 Opción C — Formular en Modo Algebraico", h2_style))
    story.append(Paragraph(
        "Si prefieres escribir ecuaciones directamente como en el tablero, selecciona <b>Modo Algebraico</b> dentro de <b>Formular</b>:",
        body_style,
    ))
    story.append(Paragraph(
        "• <b>Objetivos:</b> escribe una línea por objetivo, por ejemplo <font face='DejaVuMono'>Max Z1 (Utilidad) = 1000*x1 + 3000*x2</font> o <font face='DejaVuMono'>Min Z2 (Costo) = x1 + 1/2*x2</font>. <i>Nota:</i> escribe fracciones como <font face='DejaVuMono'>1/2*x2</font> (sin paréntesis) y no incluyas constantes independientes en los objetivos.<br/>"
        "• <b>Restricciones:</b> escribe <font face='DejaVuMono'>s.a.</font> (o <font face='DejaVuMono'>sujeto a:</font>) y luego una restricción por línea con <font face='DejaVuMono'>&lt;=</font>, <font face='DejaVuMono'>&gt;=</font>, <font face='DejaVuMono'>=</font>, <font face='DejaVuMono'>==</font> o símbolos <font face='DejaVuMono'>≤</font>/<font face='DejaVuMono'>≥</font> (acepta coma decimal y variables en ambos lados, ej. <font face='DejaVuMono'>2x1 &lt;= x2 + 10</font>).<br/>"
        "• <b>Aplicar cambios:</b> mientras editas el texto aparece la píldora <b>Borrador sin aplicar</b>. Pulsa <b>Aplicar Ecuaciones y Resolver</b> para validar las ecuaciones y resolver (o <b>Descartar borrador</b> para cancelar). Si necesitas cambiar tipos ℤ/{0,1} o cotas, hazlo en <b>Modo Tabla</b>.",
        bullet_style,
    ))
    cap_alg = os.path.join(CAP_DIR, "opticompromise-algebraico.jpg")
    if os.path.exists(cap_alg):
        story.append(_scaled_image(cap_alg, max_width=490, max_height=225))
        story.append(Paragraph("Figura 3: Editor en Modo Algebraico con las ecuaciones del modelo lineal.", cap_style))

    story.append(Paragraph("2.4 Opción D — Importar y guardar archivos (.xlsx, .csv, .json)", h2_style))
    story.append(Paragraph(
        "• <b>Obtener plantilla (.xlsx):</b> descarga la plantilla oficial en Excel. Diligencia la hoja <b>Modelo</b> con tus variables, objetivos y restricciones y cárgala luego con <b>Cargar ejercicio</b>.<br/>"
        "• <b>Cargar ejercicio:</b> admite libros <b>.xlsx</b> (lee la hoja <i>Modelo</i>), archivos <b>.csv</b> (separados por coma <font face='DejaVuMono'>,</font> o punto y coma <font face='DejaVuMono'>;</font> de Excel en español) y archivos <b>.json</b>.<br/>"
        "• <b>Guardar (.json):</b> descarga en cualquier momento la formulación actual para conservarla o compartirla.",
        bullet_style,
    ))
    story.append(Spacer(1, 3))
    story.append(_info_box(
        "<b>Nota para docentes y monitores:</b> Si deseas crear talleres, exámenes o variantes personalizadas por estudiante en Excel, <b>la guía completa de estructura de columnas, filas válidas, reglas de formato y un ejemplo resuelto está incluida dentro del propio archivo de plantilla</b> (pulsa <b>Obtener plantilla (.xlsx)</b> y abre las hojas <b>Guia_Docente</b> y <b>Ejemplo_Papel</b>).",
        box_style, bg="#F0FDFA", border="#0F766E"
    ))
    story.append(PageBreak())

    # =========================================================================
    # SECCIÓN 3: CONFIGURAR PREFERENCIAS, RESOLVER E INTERPRETAR RESULTADOS
    # =========================================================================
    story.append(Paragraph("3. Configurar Pesos, Resolver e Interpretar Resultados", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#E11D48"), spaceAfter=6))

    story.append(Paragraph("3.1 Ajustar preferencias (Pesos Σw = 1)", h2_style))
    story.append(Paragraph(
        "En el panel izquierdo de <b>Explorar resultados</b> puedes mover el deslizador o escribir directamente el peso de cada objetivo (admite punto o coma decimal). Pulsa <b>Fijar peso</b> para bloquear un valor mientras ajustas los demás; los pesos libres se reescalan automáticamente para mantener la suma igual a <b>1.000</b>. El botón <b>Igualar pesos</b> asigna pesos iguales (<i>1/q</i>) a todos los objetivos (si hay pines incompatibles fijados, te pedirá desbloquearlos primero).",
        body_style,
    ))

    story.append(Paragraph("3.2 Vistas disponibles en Explorar resultados", h2_style))
    story.append(Paragraph(
        "• <b>Objetivos 2D:</b> muestra el Punto Ideal (★), el Nadir aproximado (✕), las soluciones <b>L₁</b>, <b>L₂</b> y <b>L∞</b>, la <b>Frontera Pareto</b> aproximada (puedes hacer clic en los puntos muestreados para inspeccionarlos o aplicar sus pesos), la <b>Zona Factible</b> y las <b>Curvas de Isodistancia</b> (con su guía explicativa).<br/>"
        "• <b>Sensibilidad de pesos</b> (modelos de 2 objetivos): evalúa 21 combinaciones de pesos entre 0 y 1 y compara cómo varía la desviación al ideal en L₁, L₂ y L∞.<br/>"
        "• <b>Región Factible (2D)</b> (modelos de 2 variables): dibuja el conjunto factible en el espacio de decisiones (<i>x₁</i> vs <i>x₂</i>), incluyendo malla discreta cuando hay variables enteras o binarias.<br/>"
        "• <b>Espacio 3D</b> y <b>Radar (% Logro)</b> (modelos con ≥ 3 objetivos): permiten rotar la frontera en tres ejes y comparar el porcentaje de logro simultáneo de todas las métricas.<br/>"
        "• <b>Tablas numéricas:</b> debajo del gráfico encuentras la <b>Comparación de soluciones</b> (valor de cada objetivo, % de logro y distancia agregada Dₚ) y los <b>Valores óptimos por variable</b>.",
        bullet_style,
    ))

    cap_method = os.path.join(CAP_DIR, "opticompromise-metodo.jpg")
    cap_3d = os.path.join(CAP_DIR, "opticompromise-3d.jpg")
    if os.path.exists(cap_method) and os.path.exists(cap_3d):
        t_caps = Table(
            [[
                _scaled_image(cap_method, max_width=252, max_height=180),
                _scaled_image(cap_3d, max_width=252, max_height=180),
            ]],
            colWidths=[258, 258],
            style=TableStyle([
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 2),
                ("RIGHTPADDING", (0, 0), (-1, -1), 2),
            ]),
        )
        story.append(t_caps)
        story.append(Paragraph("Figura 4: Pestaña Ver método con la Matriz de pagos (izq.) y vista Espacio 3D en Explorar resultados (der.).", cap_style))

    story.append(Paragraph("3.3 Entender el cálculo en Ver método", h2_style))
    story.append(Paragraph(
        "La pestaña <b>Ver método</b> muestra la <b>Matriz de Pagos</b> (<i>q × q</i>), donde cada fila corresponde a optimizar un único objetivo en solitario. La diagonal forma el <b>Punto Ideal (Z*)</b> y el peor valor observado por columna define el <b>Nadir aproximado</b>. A partir de su diferencia se calcula el rango de normalización y, en el acordeón inferior (<b>Modo Rayos X</b>), puedes inspeccionar las restricciones exactas del problema Minimax L∞ con los datos de tu modelo.",
        body_style,
    ))

    # =========================================================================
    # SECCIÓN 4: COPIAR Y EXPORTAR RESULTADOS
    # =========================================================================
    story.append(Paragraph("4. Copiar y Exportar Resultados", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#E11D48"), spaceAfter=6))
    story.append(Paragraph(
        "En la esquina superior derecha de <b>Explorar resultados</b> dispones de tres botones de salida y de descarga <b>PNG</b> dentro del propio gráfico:",
        body_style,
    ))
    story.append(Paragraph(
        "• <b>Copiar para informe:</b> copia al portapapeles las tablas completas (pesos, matriz de pagos, ideal/nadir, distancias, objetivos y variables) en formato HTML y Markdown listo para pegar en Word, Google Docs o Notion.<br/>"
        "• <b>Excel (.xlsx):</b> genera un libro con las hojas <i>Resumen_Ejecutivo</i>, <i>Matriz_de_Pagos</i>, <i>Soluciones_Compromiso</i>, <i>Frontera_Pareto</i>, imágenes de cada gráfica aplicable y una hoja <b>Modelo</b> estandarizada que puedes volver a cargar en OptiCompromise.<br/>"
        "• <b>PDF (.pdf):</b> descarga un informe completo paginado con la formulación matemática, resultados numéricos y todas las gráficas correspondientes al modelo.",
        bullet_style,
    ))
    story.append(PageBreak())

    # =========================================================================
    # SECCIÓN 5: SOLUCIÓN DE PROBLEMAS FRECUENTES
    # =========================================================================
    story.append(Paragraph("5. Solución de Problemas Frecuentes", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#E11D48"), spaceAfter=6))
    err_rows = [
        [Paragraph("<b>Mensaje / Situación</b>", th_style), Paragraph("<b>Causa probable y cómo solucionarlo</b>", th_style)],
        [Paragraph("<b>Modelo infactible</b>", td_bold), Paragraph("No existe ningún punto que cumpla todas las restricciones y cotas simultáneamente. Revisa en <b>Formular</b> si hay sentidos invertidos (<font face='DejaVuMono'>≤</font> vs <font face='DejaVuMono'>≥</font>) o cotas mínimas mayores que máximas.", td_style)],
        [Paragraph("<b>Modelo no acotado</b>", td_bold), Paragraph("Al menos un objetivo puede crecer o disminuir indefinidamente. Agrega restricciones que limiten el sistema o asigna una cota superior <b>Máx</b> a las variables.", td_style)],
        [Paragraph("<b>Borrador sin aplicar</b>", td_bold), Paragraph("Editaste ecuaciones en <b>Modo Algebraico</b> sin confirmar. Pulsa <b>Aplicar Ecuaciones y Resolver</b> (o <b>Descartar borrador</b> si quieres volver atrás).", td_style)],
        [Paragraph("<b>Error al cargar Excel con fórmulas</b>", td_bold), Paragraph("El libro contiene fórmulas sin valor numérico guardado. Abre el archivo en Excel/LibreOffice y guárdalo normalmente antes de cargarlo (o pega valores numéricos).", td_style)],
        [Paragraph("<b>Quiero volver al último caso bueno</b>", td_bold), Paragraph("Cuando una edición invalida el modelo, aparece el botón <b>Restaurar último modelo válido</b> para recuperar al instante la formulación y pesos anteriores.", td_style)],
    ]
    t_err = Table(err_rows, colWidths=[145, 371])
    t_err.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#111524")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor("#CBD5E1")),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t_err)
    story.append(Spacer(1, 8))

    # =========================================================================
    # SECCIÓN 6: FUNDAMENTO MATEMÁTICO, CASOS DE VALIDACIÓN Y GLOSARIO
    # =========================================================================
    story.append(Paragraph("6. Fundamento Matemático, Casos Precargados y Glosario", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#E11D48"), spaceAfter=6))

    story.append(Paragraph("6.1 Métricas de compromiso L₁, L₂ y L∞", h2_style))
    story.append(Paragraph(
        "Para cada criterio <i>i</i>, se calcula la desviación normalizada al ideal <i>D_i(x) = |Z*_i − Z_i(x)| / R_i</i> (con rango <i>R_i = |Z*_i − Z_peor,i|</i>) y el porcentaje de logro <b>100 · (1 − D_i(x)) %</b>:",
        body_style,
    ))
    met_rows = [
        [Paragraph("<b>Métrica</b>", th_style), Paragraph("<b>Formulación</b>", th_style), Paragraph("<b>Interpretación</b>", th_style)],
        [Paragraph("<b>L₁ (Manhattan)</b>", td_bold), Paragraph("min ∑ w_i · D_i(x)", code_style), Paragraph("Compensatoria / utilitarista: busca la mejor suma ponderada; suele ubicarse en vértices.", td_style)],
        [Paragraph("<b>L₂ (Euclidiana)</b>", td_bold), Paragraph("min ∑ (w_i · D_i(x))²", code_style), Paragraph("Penaliza más las desviaciones grandes, produciendo soluciones intermedias balanceadas.", td_style)],
        [Paragraph("<b>L∞ (Minimax)</b>", td_bold), Paragraph("min λ  s.a. w_i · D_i(x) ≤ λ", code_style), Paragraph("Equitativa: minimiza la peor brecha ponderada entre todos los criterios.", td_style)],
    ]
    t_met = Table(met_rows, colWidths=[95, 165, 256])
    t_met.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#111524")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor("#CBD5E1")),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t_met)
    story.append(Spacer(1, 6))

    story.append(_scaled_image(os.path.join(FIG_DIR, "clase15_pareto_iso.png"), max_width=500, max_height=195))
    story.append(Paragraph("Figura 5: Caso base Celdas Fotovoltaicas — Espacio de objetivos con muestras Pareto (izq.) y región factible (der.).", cap_style))

    story.append(PageBreak())
    story.append(_scaled_image(os.path.join(FIG_DIR, "triobjetivo_3d_y_radar.png"), max_width=500, max_height=195))
    story.append(Paragraph("Figura 6: Visualización 3D del caso Triobjetivo (izq.) y gráfico Radar de % de logro para Flota de 4 objetivos (der.).", cap_style))
    story.append(_scaled_image(os.path.join(FIG_DIR, "mip_discreto.png"), max_width=495, max_height=175))
    story.append(Paragraph("Figura 7: Aproximación discreta de Pareto en el caso Producción Mixta MIP (variables continuas, enteras y binarias).", cap_style))

    story.append(Paragraph("6.2 Resumen de los 6 casos precargados", h2_style))
    val_rows = [
        [Paragraph("<b>Caso</b>", th_style), Paragraph("<b>Ideal / Nadir aprox.</b>", th_style), Paragraph("<b>L₁</b>", th_style), Paragraph("<b>L₂</b>", th_style), Paragraph("<b>L∞</b>", th_style)],
    ]

    def values(data):
        return "(" + ", ".join(f"{value:,.2f}" for value in data) + ")"

    for filename, name in [
        ("01_celdas_fotovoltaicas.json", "Celdas · Clase 15"),
        ("02_problema_transporte.json", "Transporte · Taller 3"),
        ("06_produccion_papel.json", "Papel · Taller 3 (n = 6)"),
        ("04_triobjetivo_3d.json", "Sostenibilidad 3D"),
        ("03_mip_produccion.json", "Producción mixta"),
        ("05_flota_vehiculos.json", "Flota eléctrica"),
    ]:
        with open(os.path.join(EXAMPLES_DIR, filename), encoding="utf-8") as file:
            model = ModelDefinition.model_validate_json(file.read())
        if filename == "06_produccion_papel.json":
            model.constraints[3].rhs = 83
            model.weights = [0.56, 0.44]
        payoff = compute_payoff_matrix(model)
        solutions, weights = solve_all_metrics(model, payoff, model.weights)
        row = [
            Paragraph(f"<b>{name}</b><br/>w = {values(weights)}", td_style),
            Paragraph(f"{values(payoff.ideal_point)}<br/>{values(payoff.anti_ideal_point)}", td_style),
        ]
        for sol in solutions.values():
            state = "" if sol.status == "optimal" else "<br/>Sin certificado"
            row.append(Paragraph(f"Z = {values(sol.objectives)}<br/>D = {sol.aggregate_distance:.4f}{state}", td_style))
        val_rows.append(row)

    t_val = Table(val_rows, colWidths=[106, 98, 104, 104, 104])
    t_val.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#111524")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor("#CBD5E1")),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    story.append(t_val)

    story.append(PageBreak())
    story.append(Paragraph("6.3 Glosario de conceptos", h2_style))
    glossary = [
        ("Programación de Compromiso", "Metodología multicriterio que selecciona la solución factible más cercana al Punto Ideal según una métrica de distancia Lp y un vector de pesos w."),
        ("Matriz de Pagos (Payoff Matrix)", "Tabla cuadrada q×q cuya fila k contiene los valores de todos los objetivos evaluados en el óptimo individual x*(k) del k-ésimo objetivo."),
        ("Punto Ideal (Z*)", "Vector formado por el mejor desempeño individual de cada objetivo (diagonal de la matriz de pagos). Es inalcanzable simultáneamente cuando hay conflicto."),
        ("Nadir aproximado (Z_peor)", "Peor valor observado por columna en la matriz de pagos. El nadir teórico toma los peores valores entre las soluciones eficientes; el anti-ideal los toma sobre toda la región factible."),
        ("Normalización por Rango", "Cociente entre la brecha al ideal y el rango de referencia R_i para comparar objetivos con distintas unidades y escalas."),
        ("Grado de Logro (Z'_i)", "Porcentaje de satisfacción respecto al ideal: Z'_i(x) = 100 · (1 − D_i(x)) %. Vale 100 % en el ideal y 0 % en el nadir aproximado cuando el rango es positivo."),
        ("Métrica L₁ (Manhattan)", "Suma de brechas ponderadas ∑ w_i D_i(x). Permite compensación directa entre criterios."),
        ("Métrica L₂ (Euclidiana)", "Raíz de la suma de cuadrados de las brechas ponderadas √(∑ (w_i D_i(x))²)."),
        ("Métrica L∞ (Minimax / λ*)", "Minimiza la mayor brecha ponderada λ = max_i [w_i · D_i(x)] buscando equilibrio entre objetivos."),
        ("Frontera Eficiente de Pareto", "Conjunto de soluciones factibles no dominadas: no se puede mejorar ningún objetivo sin empeorar al menos otro."),
        ("Curvas de Isodistancia", "Contornos de igual distancia ponderada respecto al ideal en los dos ejes elegidos."),
        ("Programación Entera Mixta (MIP)", "Modelo que combina variables continuas (ℝ) con variables enteras (ℤ) o binarias ({0, 1})."),
    ]
    gl_rows = [[Paragraph(f"<b>{term}</b>", td_bold), Paragraph(defn, td_style)] for term, defn in glossary]
    t_gl = Table(gl_rows, colWidths=[145, 371])
    t_gl.setStyle(TableStyle([
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor("#CBD5E1")),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(t_gl)

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"✓ Manual PDF generado: {output_path}")


if __name__ == "__main__":
    public_pdf = os.path.join(ROOT_DIR, "web", "public", "MANUAL_DE_USUARIO_Y_CASOS_DE_USO_OPTICOMPROMISE.pdf")
    os.makedirs(os.path.dirname(public_pdf), exist_ok=True)
    build_pdf(public_pdf)
