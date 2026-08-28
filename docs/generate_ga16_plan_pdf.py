#!/usr/bin/env python3
"""Genera PDF del Plan de Pruebas GA16 desde el markdown fuente."""
from __future__ import annotations

import re
from pathlib import Path

from fpdf import FPDF

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs" / "GA16_PLAN_DE_PRUEBAS.md"
OUT = ROOT / "docs" / "GA16_PLAN_DE_PRUEBAS.pdf"

# Fuentes Windows con soporte español
FONT_REG = Path(r"C:\Windows\Fonts\arial.ttf")
FONT_BOLD = Path(r"C:\Windows\Fonts\arialbd.ttf")
FONT_ITAL = Path(r"C:\Windows\Fonts\ariali.ttf")


class PlanPDF(FPDF):
    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("ArialBody", "I", 8)
        self.set_text_color(90, 90, 90)
        self.cell(0, 6, "GA 16 — Plan de Pruebas · GameMetrics S.A.", align="L")
        self.ln(8)
        self.set_draw_color(180, 180, 180)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(4)

    def footer(self):
        self.set_y(-12)
        self.set_font("ArialBody", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 8, f"Página {self.page_no()}/{{nb}}", align="C")


def clean(text: str) -> str:
    text = text.replace("→", "->").replace("×", "x").replace("–", "-").replace("—", "-")
    text = text.replace("≥", ">=").replace("≤", "<=").replace("≈", "~")
    text = text.replace("·", "-").replace("“", '"').replace("”", '"').replace("’", "'")
    text = text.replace("…", "...")
    # quitar markdown residual simple
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return text


def write_wrapped(pdf: PlanPDF, text: str, size: int = 10, style: str = ""):
    pdf.set_x(pdf.l_margin)
    pdf.set_font("ArialBody", style, size)
    pdf.set_text_color(20, 20, 20)
    pdf.multi_cell(pdf.epw, 5, clean(text))
    pdf.ln(1)


def main():
    if not FONT_REG.exists():
        raise SystemExit(f"No se encontró fuente: {FONT_REG}")

    md = SRC.read_text(encoding="utf-8")
    pdf = PlanPDF(format="A4", unit="mm")
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_font("ArialBody", "", str(FONT_REG))
    pdf.add_font("ArialBody", "B", str(FONT_BOLD if FONT_BOLD.exists() else FONT_REG))
    pdf.add_font("ArialBody", "I", str(FONT_ITAL if FONT_ITAL.exists() else FONT_REG))
    pdf.add_page()

    # Portada
    pdf.set_font("ArialBody", "B", 20)
    pdf.set_text_color(15, 50, 90)
    pdf.ln(30)
    pdf.multi_cell(0, 10, "Construccion del Software\nGestion de Aula 16", align="C")
    pdf.ln(8)
    pdf.set_font("ArialBody", "B", 16)
    pdf.multi_cell(0, 8, "Plan de Pruebas Exhaustivo", align="C")
    pdf.ln(4)
    pdf.set_font("ArialBody", "", 13)
    pdf.set_text_color(40, 40, 40)
    pdf.multi_cell(0, 7, "GameMetrics S.A.\nFrontend + Backend\nBD vacia y miles de datos", align="C")
    pdf.ln(15)
    pdf.set_font("ArialBody", "", 11)
    pdf.multi_cell(
        0,
        6,
        clean(
            "Repositorio: https://github.com/drivasp/gamemetrics\n"
            "Stack: Angular · FastAPI · Kafka · Pinot · SQLite ledger · Docker · Airflow · Playwright\n"
            "Version del plan: 1.0 · Fecha: 2026-08-23"
        ),
        align="C",
    )
    pdf.ln(20)
    pdf.set_font("ArialBody", "I", 10)
    pdf.set_text_color(80, 80, 80)
    pdf.multi_cell(
        0,
        5,
        clean(
            "Documento formal de plan (crear plan). La ejecucion, resolucion de defectos "
            "y mejora de diseno son fases siguientes del mismo GA 16."
        ),
        align="C",
    )

    pdf.add_page()
    in_code = False
    code_buf: list[str] = []

    for raw in md.splitlines():
        line = raw.rstrip()

        if line.startswith("```"):
            if not in_code:
                in_code = True
                code_buf = []
            else:
                in_code = False
                pdf.set_x(pdf.l_margin)
                pdf.set_fill_color(245, 245, 248)
                pdf.set_font("ArialBody", "", 8)
                block = "\n".join(code_buf) if code_buf else " "
                pdf.multi_cell(pdf.epw, 4, clean(block), fill=True)
                pdf.ln(2)
            continue

        if in_code:
            code_buf.append(line)
            continue

        if not line.strip():
            pdf.ln(2)
            continue

        if line.startswith("# "):
            continue  # titulo ya en portada
        if line.startswith("## "):
            pdf.ln(3)
            pdf.set_x(pdf.l_margin)
            pdf.set_font("ArialBody", "B", 13)
            pdf.set_text_color(15, 50, 90)
            pdf.multi_cell(pdf.epw, 7, clean(line[3:]))
            pdf.ln(1)
            continue
        if line.startswith("### "):
            pdf.set_x(pdf.l_margin)
            pdf.set_font("ArialBody", "B", 11)
            pdf.set_text_color(30, 70, 110)
            pdf.multi_cell(pdf.epw, 6, clean(line[4:]))
            pdf.ln(1)
            continue
        if line.startswith("---"):
            pdf.ln(1)
            continue
        if line.startswith("|") and "---" in line.replace(" ", ""):
            continue
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            cells = [clean(c) for c in cells if c is not None]
            pdf.set_x(pdf.l_margin)
            pdf.set_font("ArialBody", "", 8)
            pdf.set_text_color(25, 25, 25)
            # fila simple como texto para evitar overflow de tablas complejas
            pdf.multi_cell(pdf.epw, 4, " | ".join(cells))
            continue
        if line.startswith("- [") or line.startswith("- "):
            write_wrapped(pdf, "- " + line.lstrip("- ").replace("[ ] ", "").replace("[x] ", "[X] "), 9)
            continue
        if re.match(r"^\d+\.\s", line):
            write_wrapped(pdf, line, 9)
            continue

        write_wrapped(pdf, line, 9)

    pdf.output(str(OUT))
    print(f"OK PDF -> {OUT}")
    print(f"size_bytes={OUT.stat().st_size}")


if __name__ == "__main__":
    main()
