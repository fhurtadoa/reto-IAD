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

    title_style = ParagraphStyle("TitleV4", parent=styles["Normal"], fontName="DejaVu-Bold", fontSize=24, leading=29, textColor=colors.HexColor("#0F172A"), spaceAfter=4)
    subtitle_style = ParagraphStyle("SubV4", parent=styles["Normal"], fontName="DejaVu-Bold", fontSize=11, leading=15, textColor=colors.HexColor("#E11D48"), spaceAfter=10)
    h1_style = ParagraphStyle("H1V4", parent=styles["Normal"], fontName="DejaVu-Bold", fontSize=13, leading=17, textColor=colors.HexColor("#0F172A"), spaceBefore=8, spaceAfter=4, keepWithNext=True)
    h2_style = ParagraphStyle("H2V4", parent=styles["Normal"], fontName="DejaVu-Bold", fontSize=10.2, leading=14, textColor=colors.HexColor("#E11D48"), spaceBefore=7, spaceAfter=3, keepWithNext=True)
    body_style = ParagraphStyle("BodyV4", parent=styles["Normal"], fontName="DejaVu", fontSize=8.7, leading=12.8, textColor=colors.HexColor("#1E293B"), spaceAfter=5)
    bullet_style = ParagraphStyle("BulletV4", parent=styles["Normal"], fontName="DejaVu", fontSize=8.5, leading=12.4, textColor=colors.HexColor("#1E293B"), leftIndent=12, spaceAfter=3)
    th_style = ParagraphStyle("THV4", parent=styles["Normal"], fontName="DejaVu-Bold", fontSize=7.8, leading=10, textColor=colors.white, alignment=1)
    td_style = ParagraphStyle("TDV4", parent=styles["Normal"], fontName="DejaVu", fontSize=7.8, leading=10.6, textColor=colors.HexColor("#0F172A"))
    td_bold = ParagraphStyle("TDBV4", parent=styles["Normal"], fontName="DejaVu-Bold", fontSize=7.8, leading=10.6, textColor=colors.HexColor("#0F172A"))
    code_style = ParagraphStyle("CodeV4", parent=styles["Normal"], fontName="DejaVuMono", fontSize=7.4, leading=10.2, textColor=colors.HexColor("#0F172A"))
    cap_style = ParagraphStyle("CapV4", parent=styles["Normal"], fontName="DejaVu-Italic", fontSize=7.7, leading=10, textColor=colors.HexColor("#475569"), alignment=1, spaceBefore=3, spaceAfter=7)
    box_style = ParagraphStyle("BoxV4", parent=styles["Normal"], fontName="DejaVu", fontSize=8.2, leading=12.0, textColor=colors.HexColor("#0F172A"))

    story = []

    # =========================================================================
    # PORTADA LIMPIA (SIN FOTO) + AVISO INICIAL + NOTA DOCENTE ARRIBA
    # =========================================================================
    story.append(Spacer(1, 14))
    story.append(Paragraph("UNIVERSIDAD NACIONAL DE COLOMBIA — FACULTAD DE MINAS", ParagraphStyle("UH", fontName="DejaVu-Bold", fontSize=9.2, leading=12, textColor=colors.HexColor("#E11D48"))))
    story.append(Paragraph("INTRODUCCIÓN AL ANÁLISIS DE DECISIONES (IAD) · MANUAL DE USUARIO", ParagraphStyle("DH", fontName="DejaVu", fontSize=8.2, leading=11, textColor=colors.HexColor("#64748B"), spaceAfter=10)))
    story.append(HRFlowable(width="100%", thickness=2.2, color=colors.HexColor("#E11D48"), spaceAfter=14))

    story.append(Paragraph("OptiCompromise", title_style))
    story.append(Paragraph("Manual de Usuario: Cómo Formular, Resolver e Interpretar Modelos Multiobjetivo", subtitle_style))
    story.append(Paragraph(
        "Guía práctica paso a paso para definir problemas de decisión lineal continuos, enteros o mixtos (MIP), ajustar preferencias entre criterios en conflicto, analizar la frontera eficiente y exportar resultados mediante <b>Programación de Compromiso (L₁, L₂ y L∞)</b>.",
        body_style,
    ))
    story.append(Spacer(1, 8))

    meta_rows = [
        [Paragraph("<b>Asignatura</b>", td_bold), Paragraph("Introducción al Análisis de Decisiones (IAD) — Sede Medellín", td_style)],
        [Paragraph("<b>Docente / Apoyo</b>", td_bold), Paragraph("Patricia Jaramillo Álvarez, PhD  |  Jaime Andrés Díaz Guerra, MSc", td_style)],
        [Paragraph("<b>Autores</b>", td_bold), Paragraph("Fabián Andrés Hurtado Arango · Oscar David Arango García", td_style)],
        [Paragraph("<b>Alcance</b>", td_bold), Paragraph("Modelos lineales y enteros mixtos (MIP) con 2 o más objetivos, restricciones ≤, ≥, = y pesos interactivos", td_style)],
    ]
    t_meta = Table(meta_rows, colWidths=[115, 401])
    t_meta.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
        ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#CBD5E1")),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 14))

    story.append(_info_box(
        "<b>Para comenzar en 30 segundos:</b> Al abrir la aplicación verás un mensaje de bienvenida y el formulario en blanco en <b>Formular</b>. Puedes crear un ejercicio desde cero en <b>Modo Tabla</b> o <b>Modo Algebraico</b>, subir tu archivo con <b>Cargar ejercicio (.xlsx)</b>, o usar <b>Ejemplos</b> en el pie de página para abrir cualquiera de los 6 casos precargados.",
        box_style, bg="#FFF1F2", border="#E11D48"
    ))
    story.append(Spacer(1, 10))

    story.append(_info_box(
        "<b>Nota para docentes y monitores:</b> Si deseas crear talleres, exámenes o variantes personalizadas por estudiante en Excel, <b>la guía completa de estructura de columnas, filas válidas, reglas de formato y un ejemplo resuelto está incluida dentro del propio archivo de plantilla</b> (pulsa <b>Formular → Obtener plantilla (.xlsx)</b> y abre las hojas <b>Guia_Docente</b> y <b>Ejemplo_Papel</b>).",
        box_style, bg="#F0FDFA", border="#0F766E"
    ))
    story.append(Spacer(1, 14))

    toc_rows = [
        [Paragraph("<b>Contenido del Manual</b>", th_style), Paragraph("<b>Qué aprenderás</b>", th_style)],
        [Paragraph("<b>1. Mapa de la Interfaz</b>", td_bold), Paragraph("Ubicación numerada de cada panel, pestaña y botón de la pantalla principal.", td_style)],
        [Paragraph("<b>2. Construir o Cargar un Modelo</b>", td_bold), Paragraph("Cómo abrir ejemplos, formular en Modo Tabla o Modo Algebraico e importar la plantilla oficial (.xlsx).", td_style)],
        [Paragraph("<b>3. Pesos e Interpretación</b>", td_bold), Paragraph("Ajuste de preferencias (Σw = 1), gráficas 2D/3D/Radar/Sensibilidad y pestaña Ver método.", td_style)],
        [Paragraph("<b>4. Copiar y Exportar</b>", td_bold), Paragraph("Salida lista para informes (Copiar), libro Excel re-importable y reporte PDF.", td_style)],
        [Paragraph("<b>5. Problemas Frecuentes</b>", td_bold), Paragraph("Soluciones rápidas ante modelos infactibles, no acotados o errores de formato al cargar.", td_style)],
        [Paragraph("<b>6. Casos Precargados y Glosario</b>", td_bold), Paragraph("Ejemplos de referencia con sus gráficas, tabla de resultados y glosario de conceptos.", td_style)],
    ]
    t_toc = Table(toc_rows, colWidths=[165, 351])
    t_toc.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#111524")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor("#CBD5E1")),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ("TOPPADDING", (0, 0), (-1, -1), 4.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
    ]))
    story.append(t_toc)
    story.append(PageBreak())

    # =========================================================================
    # SECCIÓN 1: MAPA VISUAL NUMERADO DE LA INTERFAZ
    # =========================================================================
    story.append(Paragraph("1. Mapa de la Interfaz", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#E11D48"), spaceAfter=6))
    story.append(Paragraph(
        "Identifica en la imagen cada zona numerada del <b>1 al 7</b> y consulta debajo qué hace cada botón o panel:",
        body_style,
    ))

    cap_map = os.path.join(CAP_DIR, "opticompromise-mapa.jpg")
    if os.path.exists(cap_map):
        story.append(_scaled_image(cap_map, max_width=516, max_height=345))
        story.append(Paragraph("Figura 1: Mapa numerado de la interfaz principal de OptiCompromise.", cap_style))

    story.append(Paragraph(
        "<b>1. Cabecera y tema claro/oscuro:</b> Muestra el título del ejercicio, la descripción, la fuente académica, el conteo de variables/objetivos/restricciones y el botón de la esquina derecha para alternar entre tema claro y oscuro.<br/>"
        "<b>2. Pestañas de trabajo:</b> Cambian entre <b>Formular</b> (crear, editar o cargar el modelo), <b>Ver método</b> (matriz de pagos y normalización) y <b>Explorar resultados</b> (pesos, gráficas y exportaciones).<br/>"
        "<b>3. Píldora de estado:</b> Indica en tiempo real si el modelo actual está <b>Óptimo</b>, <b>Resultado parcial</b> (cuando alguna métrica queda como <i>Factible sin certificado</i>), <b>Infactible</b>, <b>No acotado</b>, <b>Borrador sin aplicar</b> (en Modo Algebraico) o si requiere corregir un <b>Error</b>.<br/>"
        "<b>4. Botones de salida:</b> Permiten copiar las tablas al portapapeles (<b>Copiar para informe</b>), descargar el libro completo (<b>Excel (.xlsx)</b>) o generar el reporte paginado (<b>PDF</b>).<br/>"
        "<b>5. Panel Preferencias:</b> Controla los pesos <i>wᵢ</i> (Σ<i>wᵢ</i> = 1) mediante deslizadores o entrada numérica, con botones <b>Fijar peso</b> e <b>Igualar pesos</b>.<br/>"
        "<b>6. Lienzo interactivo y vistas:</b> Cambia entre <b>Objetivos 2D</b>, <b>Sensibilidad de pesos</b>, <b>Región Factible (2D)</b>, <b>Espacio 3D</b> y <b>Radar (% Logro)</b>, con botón de descarga <b>PNG</b> y casillas para activar o ocultar capas.<br/>"
        "<b>7. Pie de página:</b> Acceso directo a este <b>Manual de usuario</b> y al menú emergente <b>Ejemplos</b> con los 6 casos precargados.",
        bullet_style,
    ))
    story.append(PageBreak())

    # =========================================================================
    # SECCIÓN 2: PASO A PASO — CONSTRUIR O CARGAR UN MODELO
    # =========================================================================
    story.append(Paragraph("2. Cómo Construir o Cargar un Modelo (Paso a Paso)", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#E11D48"), spaceAfter=6))

    story.append(Paragraph("2.1 Opción A — Abrir un caso de ejemplo precargado", h2_style))
    story.append(Paragraph(
        "Haz clic en <b>Ejemplos</b> en el pie de página (zona <b>7</b> del mapa) y elige cualquiera de los 6 casos listos (<i>Celdas Fotovoltaicas</i>, <i>Transporte</i>, <i>Triobjetivo 3D</i>, <i>Producción Mixta MIP</i>, <i>Flota de Vehículos</i> o <i>Producción de Papel</i>). El modelo se carga en <b>Formular</b> listo para revisarlo y pulsar <b>Resolver</b>.",
        body_style,
    ))

    story.append(Paragraph("2.2 Opción B — Formular en Modo Tabla", h2_style))
    story.append(Paragraph(
        "1. Entra a la pestaña <b>Formular</b> y pulsa <b>Nuevo modelo</b> (o edita el ejercicio cargado).<br/>"
        "2. En <b>Variables</b>, define nombre (ej. <font face='DejaVuMono'>x1</font>), tipo (<b>Continua</b>, <b>Entera</b> o <b>Binaria</b>) y cotas <b>Mín</b> y <b>Máx</b> (dejar Mín o Máx vacío indica cota libre −∞ / +∞).<br/>"
        "3. En <b>Funciones Objetivo</b>, define 2 o más criterios, elige <b>Max</b> o <b>Min</b> y escribe los coeficientes de cada variable.<br/>"
        "4. En <b>Restricciones Lineales</b>, agrega las restricciones con operador <b>≤</b>, <b>≥</b> o <b>=</b> y su lado derecho.<br/>"
        "5. Revisa las ecuaciones generadas en la <b>Vista Previa Matemática (LaTeX / KaTeX)</b> y pulsa el botón rojo <b>Resolver</b>.",
        bullet_style,
    ))
    cap_formular = os.path.join(CAP_DIR, "opticompromise-formular.jpg")
    if os.path.exists(cap_formular):
        story.append(_scaled_image(cap_formular, max_width=500, max_height=290))
        story.append(Paragraph("Figura 2: Modo Tabla completo — Variables, Funciones Objetivo, Restricciones Lineales y Vista Previa Matemática (LaTeX).", cap_style))

    story.append(PageBreak())
    story.append(Paragraph("2.3 Opción C — Formular en Modo Algebraico y barra de archivos", h2_style))
    story.append(Paragraph(
        "En la parte superior de <b>Formular</b> están los botones de archivo (<b>Obtener plantilla (.xlsx)</b>, <b>Cargar ejercicio</b> y <b>Nuevo modelo</b>) y el selector <b>Modo Algebraico</b> para escribir el modelo directamente en texto:",
        body_style,
    ))
    story.append(Paragraph(
        "• <b>Objetivos:</b> una línea por objetivo, p. ej. <font face='DejaVuMono'>Max Z1 (Utilidad) = 1000*x1 + 3000*x2</font> o <font face='DejaVuMono'>Min Z2 (Costo) = x1 + 1/2*x2</font> (escribe fracciones como <font face='DejaVuMono'>1/2*x2</font> sin paréntesis y sin constantes sueltas en objetivos).<br/>"
        "• <b>Restricciones:</b> escribe <font face='DejaVuMono'>s.a.</font> (o <font face='DejaVuMono'>sujeto a:</font> / <font face='DejaVuMono'>s.t.</font>) seguido de una restricción por línea con <font face='DejaVuMono'>&lt;=</font>, <font face='DejaVuMono'>&gt;=</font>, <font face='DejaVuMono'>=</font>, <font face='DejaVuMono'>==</font> o <font face='DejaVuMono'>≤</font>/<font face='DejaVuMono'>≥</font> (admite coma decimal, etiqueta opcional <font face='DejaVuMono'>Nombre:</font> y variables en ambos lados, ej. <font face='DejaVuMono'>2x1 &lt;= x2 + 10</font>).<br/>"
        "• <b>Aplicar cambios:</b> al editar aparece <b>Borrador sin aplicar</b> (bloqueando temporalmente carga, modelo nuevo y ejemplos). Pulsa <b>Aplicar Ecuaciones y Resolver</b> —que valida, resuelve y muestra un aviso flotante temporal sugiriendo pasar a <b>Explorar resultados</b> para ver la frontera de Pareto— o cambia a <b>Ver método</b> / <b>Explorar resultados</b> (o usa <b>Descartar borrador</b>). Las variables nuevas conservan nombres previos o por defecto y orden de aparición; si requieres variables ℤ/{0,1} o cotas distintas, ajústalas en <b>Modo Tabla</b>.",
        bullet_style,
    ))
    cap_alg = os.path.join(CAP_DIR, "opticompromise-algebraico.jpg")
    if os.path.exists(cap_alg):
        story.append(_scaled_image(cap_alg, max_width=500, max_height=310))
        story.append(Paragraph("Figura 3: Barra de archivos (.xlsx, Cargar, Nuevo), editor en Modo Algebraico, Aplicar Ecuaciones y Vista Previa Matemática.", cap_style))

    story.append(Paragraph("2.4 Opción D — Plantilla oficial de Excel (.xlsx)", h2_style))
    story.append(Paragraph(
        "• <b>Obtener plantilla (.xlsx):</b> descarga la plantilla oficial en Excel (incluye la hoja <i>Modelo</i> para llenar, <i>Guia_Docente</i> con instrucciones detalladas y <i>Ejemplo_Papel</i>).<br/>"
        "• <b>Cargar ejercicio:</b> importa libros oficiales <b>.xlsx</b> (hoja <i>Modelo</i>) completos y con fórmulas evaluadas.<br/>"
        "• <b>Respaldar o compartir:</b> tras resolver en <b>Explorar resultados</b>, puedes descargar el reporte <b>Excel (.xlsx)</b>, el cual incluye nuevamente la hoja <i>Modelo</i> lista para volver a cargarse desde <b>Formular</b>.",
        bullet_style,
    ))
    story.append(PageBreak())

    # =========================================================================
    # SECCIÓN 3: CONFIGURAR PREFERENCIAS, RESOLVER E INTERPRETAR RESULTADOS
    # =========================================================================
    story.append(Paragraph("3. Configurar Pesos, Resolver e Interpretar Resultados", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#E11D48"), spaceAfter=6))

    story.append(Paragraph("3.1 Ajustar preferencias (Pesos Σw = 1)", h2_style))
    story.append(Paragraph(
        "En el panel izquierdo de <b>Explorar resultados</b> mueve el deslizador o escribe directamente el peso de cada objetivo (admite punto o coma decimal). Pulsa <b>Fijar peso</b> para bloquear un valor mientras ajustas los demás; los pesos libres se reescalan automáticamente para conservar suma <b>1.000</b>. El botón <b>Igualar pesos</b> reparte <i>1/q</i> entre todos los objetivos (si hay pines incompatibles fijados, te pedirá desbloquearlos antes). En modelos de 4 o más objetivos aparece <b>Semilla de la frontera</b> para fijar y reproducir el muestreo de Pareto sin cambiar los compromisos de un vector de pesos dado.",
        body_style,
    ))

    cap_pref = os.path.join(CAP_DIR, "opticompromise-preferencias.jpg")
    if os.path.exists(cap_pref):
        story.append(_scaled_image(cap_pref, max_width=230, max_height=220))
        story.append(Paragraph("Figura 4: Panel Preferencias en Explorar resultados (deslizadores, entrada numérica, Fijar peso e Igualar pesos).", cap_style))

    story.append(Paragraph("3.2 Vistas disponibles en Explorar resultados", h2_style))
    story.append(Paragraph(
        "• <b>Objetivos 2D:</b> ubica el Punto Ideal (★), el Nadir aproximado (✕), las soluciones <b>L₁</b>, <b>L₂</b> y <b>L∞</b>, la <b>Frontera Pareto</b> aproximada (haz clic en cualquier punto muestreado para aplicar sus pesos, o desbloquea antes si hay pines incompatibles fijados), la <b>Zona Factible</b> y las <b>Curvas de Isodistancia</b>.",
        bullet_style,
    ))
    cap_obj2d = os.path.join(CAP_DIR, "opticompromise-objetivos2d.jpg")
    if os.path.exists(cap_obj2d):
        story.append(_scaled_image(cap_obj2d, max_width=485, max_height=215))
        story.append(Paragraph("Figura 5: Vista Objetivos 2D (Ideal, Nadir aproximado, Zona Factible y muestras de Pareto).", cap_style))

    sens_block = [
        Paragraph(
            "• <b>Sensibilidad de pesos</b> (2 objetivos): evalúa 21 combinaciones de pesos entre 0 y 1 y compara la desviación al ideal de L₁, L₂ y L∞.<br/>"
            "• <b>Región Factible (2D)</b> (2 variables): muestra el polígono factible en el espacio de decisiones (<i>x₁</i> vs <i>x₂</i>), incluyendo malla discreta para modelos enteros o binarios.",
            bullet_style,
        ),
    ]
    cap_sens = os.path.join(CAP_DIR, "opticompromise-sensibilidad.jpg")
    cap_reg = os.path.join(CAP_DIR, "opticompromise-region2d.jpg")
    if os.path.exists(cap_sens) and os.path.exists(cap_reg):
        t_sr = Table(
            [[
                _scaled_image(cap_sens, max_width=252, max_height=175),
                _scaled_image(cap_reg, max_width=252, max_height=175),
            ]],
            colWidths=[258, 258],
            style=TableStyle([
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 2),
                ("RIGHTPADDING", (0, 0), (-1, -1), 2),
            ]),
        )
        sens_block.append(t_sr)
        sens_block.append(Paragraph("Figura 6: Sensibilidad de pesos en 21 puntos (izq.) y Región Factible en espacio de decisiones (der.).", cap_style))
    story.append(KeepTogether(sens_block))

    trid_block = [
        Paragraph(
            "• <b>Espacio 3D</b> y <b>Radar (% Logro)</b> (≥ 3 objetivos): permiten rotar la frontera en 3D y comparar el % de logro simultáneo de todas las métricas.",
            bullet_style,
        ),
    ]
    cap_3d = os.path.join(CAP_DIR, "opticompromise-3d.jpg")
    cap_rad = os.path.join(CAP_DIR, "opticompromise-radar.jpg")
    if os.path.exists(cap_3d) and os.path.exists(cap_rad):
        t_3r = Table(
            [[
                _scaled_image(cap_3d, max_width=252, max_height=180),
                _scaled_image(cap_rad, max_width=252, max_height=180),
            ]],
            colWidths=[258, 258],
            style=TableStyle([
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 2),
                ("RIGHTPADDING", (0, 0), (-1, -1), 2),
            ]),
        )
        trid_block.append(t_3r)
        trid_block.append(Paragraph("Figura 7: Espacio 3D en Triobjetivo (izq.) y gráfico Radar de % de logro en Flota de 4 objetivos (der.).", cap_style))
    story.append(KeepTogether(trid_block))

    story.append(Paragraph(
        "• <b>Tablas numéricas:</b> debajo del gráfico muestra la <b>Comparación de soluciones</b> (valores Zᵢ, % Logro y distancia Dₚ) y los <b>Valores de las variables</b>.",
        bullet_style,
    ))
    cap_tabs = os.path.join(CAP_DIR, "opticompromise-tablas.jpg")
    if os.path.exists(cap_tabs):
        story.append(_scaled_image(cap_tabs, max_width=500, max_height=220))
        story.append(Paragraph("Figura 8: Tablas comparativas de desempeño por métrica y decisiones óptimas por variable.", cap_style))

    story.append(PageBreak())
    story.append(Paragraph("3.3 Entender el cálculo en Ver método", h2_style))
    story.append(Paragraph(
        "La pestaña <b>Ver método</b> presenta la <b>Matriz de Pagos</b> (<i>q × q</i>), donde cada fila corresponde a optimizar un objetivo individual por separado. La diagonal conforma el <b>Punto Ideal (Z*)</b> y el peor valor por columna define el <b>Nadir aproximado</b>. Debajo muestra la normalización por rango (si el rango de pagos es degenerado o casi cero, usa automáticamente el rango factible alternativo, marca el criterio como constante o aplica escala unitaria si no hay rango verificable), la matriz normalizada de desviaciones Dᵢ y la comparación entre L₁, L₂ y L∞.",
        body_style,
    ))
    cap_method = os.path.join(CAP_DIR, "opticompromise-metodo.jpg")
    if os.path.exists(cap_method):
        story.append(_scaled_image(cap_method, max_width=505, max_height=310))
        story.append(Paragraph("Figura 9: Pestaña Ver método — Matriz de pagos, Ideal/Nadir aproximado y Normalización por rango.", cap_style))
    cap_method_met = os.path.join(CAP_DIR, "opticompromise-metodo-metricas.jpg")
    if os.path.exists(cap_method_met):
        story.append(_scaled_image(cap_method_met, max_width=505, max_height=180))
        story.append(Paragraph("Figura 10: Pestaña Ver método — Fórmulas y distancias calculadas para L₁, L₂ y L∞.", cap_style))
    story.append(PageBreak())

    # =========================================================================
    # SECCIÓN 4: COPIAR Y EXPORTAR RESULTADOS
    # =========================================================================
    story.append(Paragraph("4. Copiar y Exportar Resultados", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#E11D48"), spaceAfter=6))
    story.append(Paragraph(
        "En la esquina superior derecha de <b>Explorar resultados</b> dispones de tres salidas (más descarga <b>PNG</b> dentro de cada gráfico):",
        body_style,
    ))
    story.append(Paragraph(
        "• <b>Copiar para informe:</b> copia al portapapeles las tablas completas (pesos, matriz de pagos, ideal/nadir, distancias, objetivos y variables) en formato HTML y Markdown listo para Word, Google Docs o Notion.<br/>"
        "• <b>Excel (.xlsx):</b> descarga un libro con <i>Resumen_Ejecutivo</i>, <i>Matriz_de_Pagos</i>, <i>Soluciones_Compromiso</i>, <i>Frontera_Pareto</i>, imágenes de cada gráfica aplicable y una hoja <b>Modelo</b> estandarizada re-importable desde <b>Formular</b>.<br/>"
        "• <b>PDF:</b> genera un reporte paginado con la formulación matemática, tablas de resultados y gráficas del modelo.",
        bullet_style,
    ))
    story.append(Spacer(1, 8))

    # =========================================================================
    # SECCIÓN 5: SOLUCIÓN DE PROBLEMAS FRECUENTES
    # =========================================================================
    story.append(Paragraph("5. Solución de Problemas Frecuentes", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#E11D48"), spaceAfter=6))
    err_rows = [
        [Paragraph("<b>Mensaje / Situación</b>", th_style), Paragraph("<b>Causa probable y cómo solucionarlo</b>", th_style)],
        [Paragraph("<b>Ventana de formato inválido al cargar archivo</b>", td_bold), Paragraph("El archivo <b>.xlsx</b> tiene un error de formato o de cálculo (extensión distinta a .xlsx, falta hoja <i>Modelo</i>, fórmulas sin valor cacheado o con error como <font face='DejaVuMono'>#DIV/0!</font>, pesos que no suman 1, variables repetidas o <i>Mín &gt; Máx</i>). Tu modelo actual se conserva intacto.", td_style)],
        [Paragraph("<b>Modelo infactible</b>", td_bold), Paragraph("No existe ningún punto que cumpla todas las restricciones y cotas a la vez. Revisa en <b>Formular</b> si hay sentidos invertidos (<font face='DejaVuMono'>≤</font> vs <font face='DejaVuMono'>≥</font>) o cotas incompatibles.", td_style)],
        [Paragraph("<b>Modelo no acotado</b>", td_bold), Paragraph("Al menos un objetivo puede mejorar indefinidamente. Agrega restricciones o fija una cota superior <b>Máx</b> a las variables.", td_style)],
        [Paragraph("<b>Borrador sin aplicar</b>", td_bold), Paragraph("Editaste ecuaciones en <b>Modo Algebraico</b> sin confirmar. Pulsa <b>Aplicar Ecuaciones y Resolver</b> (o <b>Descartar borrador</b>).", td_style)],
        [Paragraph("<b>Quiero volver al último caso bueno</b>", td_bold), Paragraph("Si una edición invalida el modelo, pulsa <b>Restaurar último modelo válido</b> para recuperar al instante la formulación y pesos anteriores.", td_style)],
    ]
    t_err = Table(err_rows, colWidths=[150, 366])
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
    story.append(PageBreak())

    # =========================================================================
    # SECCIÓN 6: CASOS PRECARGADOS Y GLOSARIO
    # =========================================================================
    story.append(Paragraph("6. Casos Precargados y Glosario", h1_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#E11D48"), spaceAfter=6))

    story.append(Paragraph("6.1 Casos precargados y flujo guiado", h2_style))
    story.append(Paragraph(
        "<b>Caso base — Planificación de Celdas Fotovoltaicas:</b> Decide cuántas unidades fabricar de dos tipos de celdas (<i>x₁, x₂</i> con cotas 0 ≤ <i>x₁</i> ≤ 300 y 0 ≤ <i>x₂</i> ≤ 200) para maximizar la utilidad económica (1000<i>x₁</i> + 3000<i>x₂</i>) y minimizar contaminantes (<i>x₁</i> + 2<i>x₂</i>), sujeto a capacidad de ensamble (<i>x₁</i> + <i>x₂</i> ≤ 400) e ingreso mínimo (1000<i>x₁</i> + 3000<i>x₂</i> ≥ 300.000). Al resolver con pesos iguales (0.5, 0.5), la app traza la región factible (Figura 11, der.) y ubica sobre el espacio de objetivos (izq.) el Ideal (800k, 200), el Nadir (300k, 600) y tres compromisos distintos: <b>L₁</b> elige el vértice (0, 200), <b>L₂</b> suaviza en (0, 198.4) y <b>L∞</b> iguala el logro de ambos criterios en 54.55 % en (0, 190.9).",
        body_style,
    ))

    story.append(_scaled_image(os.path.join(FIG_DIR, "clase15_pareto_iso.png"), max_width=500, max_height=190))
    story.append(Paragraph("Figura 11: Caso Celdas Fotovoltaicas — Espacio de objetivos (izq.) y región factible en decisiones (der.).", cap_style))

    story.append(KeepTogether([
        Paragraph(
            "<b>Casos con 3 y 4 objetivos — Sostenibilidad 3D y Flota Eléctrica:</b> Al abrir un ejercicio con 3 o más criterios desde <b>Ejemplos</b>, el sistema habilita el <b>Espacio 3D</b> rotatorio (Figura 12, izq.: retorno económico, CO₂ eq y beneficio social) y el <b>Radar (% Logro)</b> (der.: costo, autonomía, tiempo de carga y seguridad de flota), donde se aprecia visualmente qué solución logra el equilibrio más parejo respecto al ideal (100 %).",
            body_style,
        ),
        _scaled_image(os.path.join(FIG_DIR, "triobjetivo_3d_y_radar.png"), max_width=500, max_height=180),
        Paragraph("Figura 12: Vista 3D en Triobjetivo (izq.) y Radar de % de logro en Flota de 4 criterios (der.).", cap_style),
    ]))
    story.append(KeepTogether([
        Paragraph(
            "<b>Caso entero mixto (MIP) — Producción Mixta:</b> Combina una variable continua (<i>x₁</i>), una entera (<i>x₂</i> ∈ ℤ) y una binaria de activación (<i>y₁</i> ∈ {0, 1}). Al haber saltos discretos, la aproximación de Pareto se representa como puntos individuales factibles en lugar de una curva continua (Figura 13).",
            body_style,
        ),
        _scaled_image(os.path.join(FIG_DIR, "mip_discreto.png"), max_width=495, max_height=165),
        Paragraph("Figura 13: Aproximación discreta de Pareto en Producción Mixta MIP (variables continuas, enteras y binarias).", cap_style),
    ]))
    story.append(Paragraph(
        "<b>Modelos biobjetivo de mayor escala — Transporte y Producción de papel:</b> Los ejercicios precargados <i>Transporte · Taller 3</i> (minimizar costo vs riesgo global) y <i>Producción de papel · Taller IAD</i> (minimizar costo vs maximizar calidad) cuentan ambos con 12 variables y 7 restricciones, y siguen el mismo flujo en <b>Explorar resultados</b> (Objetivos 2D, Sensibilidad de pesos y tabla de las 12 variables).",
        body_style,
    ))

    story.append(Paragraph("6.2 Resumen de los 6 casos precargados", h2_style))
    val_rows = [
        [Paragraph("<b>Caso</b>", th_style), Paragraph("<b>Ideal / Nadir aprox.</b>", th_style), Paragraph("<b>L₁</b>", th_style), Paragraph("<b>L₂</b>", th_style), Paragraph("<b>L∞</b>", th_style)],
    ]

    def values(data):
        return "(" + ", ".join(f"{value:,.2f}" for value in data) + ")"

    for filename, name in [
        ("01_celdas_fotovoltaicas.json", "Celdas · Clase 15"),
        ("02_problema_transporte.json", "Transporte · Taller 3"),
        ("06_produccion_papel.json", "Producción de papel · Taller IAD"),
        ("04_triobjetivo_3d.json", "Sostenibilidad 3D"),
        ("03_mip_produccion.json", "Producción mixta"),
        ("05_flota_vehiculos.json", "Flota eléctrica"),
    ]:
        with open(os.path.join(EXAMPLES_DIR, filename), encoding="utf-8") as file:
            model = ModelDefinition.model_validate_json(file.read())
        payoff = compute_payoff_matrix(model)
        solutions, weights = solve_all_metrics(model, payoff, model.weights)
        w_label = f"({', '.join(f'{w:.4f}' for w in weights)})" if any(abs(round(w, 2) - w) > 1e-6 for w in weights) else values(weights)
        row = [
            Paragraph(f"<b>{name}</b><br/>w = {w_label}", td_style),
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
        ("Normalización por Rango", "Cociente entre la brecha al ideal y el rango de referencia R_i (de pagos o rango factible alternativo cuando el de pagos es nulo) para comparar objetivos con distintas unidades y escalas."),
        ("Grado de Logro (Z'_i)", "Porcentaje de satisfacción respecto al ideal: Z'_i(x) = 100 · (1 − D_i(x)) %. Vale 100 % en el ideal y 0 % en el nadir aproximado cuando la escala usa el rango de la matriz de pagos."),
        ("Métrica L₁ (Manhattan)", "Suma de brechas ponderadas ∑ w_i D_i(x). Permite compensación directa entre criterios."),
        ("Métrica L₂ (Euclidiana)", "Raíz de la suma de cuadrados de las brechas ponderadas √(∑ (w_i D_i(x))²)."),
        ("Métrica L∞ (Minimax / λ*)", "Minimiza la mayor brecha ponderada λ = max_i [w_i · D_i(x)] buscando equilibrio entre objetivos."),
        ("Frontera Eficiente de Pareto", "Conjunto de soluciones factibles no dominadas: no se puede mejorar ningún objetivo sin empeorar al menos otro."),
        ("Curvas de Isodistancia", "Contornos de igual distancia ponderada respecto al ideal en los dos ejes elegidos."),
        ("Distancia agregada (D)", "Valor numérico mínimo de la función de compromiso (D₁, D₂ o D∞) reportado en las tablas comparativas para un vector de pesos w."),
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
