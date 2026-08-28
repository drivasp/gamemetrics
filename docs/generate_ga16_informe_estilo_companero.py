#!/usr/bin/env python3
"""Informe GA16 estilo academico (como PixelVault del companero) para GameMetrics."""
from __future__ import annotations

from pathlib import Path

from fpdf import FPDF

OUT = Path(__file__).resolve().parent / "GA16_INFORME_PLAN_Y_EJECUCION.pdf"
FONT = Path(r"C:\Windows\Fonts\arial.ttf")
FONT_B = Path(r"C:\Windows\Fonts\arialbd.ttf")
FONT_I = Path(r"C:\Windows\Fonts\ariali.ttf")


class Doc(FPDF):
    def footer(self):
        self.set_y(-12)
        self.set_font("A", "I", 8)
        self.set_text_color(100, 100, 100)
        self.cell(0, 8, f"Documento de control de calidad - GameMetrics S.A.  |  Pag. {self.page_no()}/{{nb}}", align="C")


def font(pdf: Doc):
    pdf.add_font("A", "", str(FONT))
    pdf.add_font("A", "B", str(FONT_B if FONT_B.exists() else FONT))
    pdf.add_font("A", "I", str(FONT_I if FONT_I.exists() else FONT))


def h1(pdf: Doc, t: str):
    pdf.set_x(pdf.l_margin)
    pdf.set_font("A", "B", 12)
    pdf.set_text_color(0, 0, 0)
    pdf.multi_cell(pdf.epw, 7, t)
    pdf.ln(1)


def h2(pdf: Doc, t: str):
    pdf.set_x(pdf.l_margin)
    pdf.set_font("A", "B", 11)
    pdf.multi_cell(pdf.epw, 6, t)
    pdf.ln(0.5)


def p(pdf: Doc, t: str, size: int = 10):
    pdf.set_x(pdf.l_margin)
    pdf.set_font("A", "", size)
    pdf.set_text_color(20, 20, 20)
    pdf.multi_cell(pdf.epw, 5, t)
    pdf.ln(1)


def bullet(pdf: Doc, t: str):
    p(pdf, "- " + t, 10)


def table(pdf: Doc, headers: list[str], rows: list[list[str]], widths: list[float] | None = None):
    pdf.set_x(pdf.l_margin)
    n = len(headers)
    if not widths:
        widths = [pdf.epw / n] * n
    # header
    pdf.set_font("A", "B", 9)
    pdf.set_fill_color(230, 230, 230)
    for i, h in enumerate(headers):
        pdf.cell(widths[i], 6, h, border=1, fill=True)
    pdf.ln()
    pdf.set_font("A", "", 8)
    for row in rows:
        # estimate height
        pdf.set_x(pdf.l_margin)
        # simple single-line cells; truncate if needed
        for i, cell in enumerate(row):
            txt = cell if len(cell) < 55 else cell[:52] + "..."
            pdf.cell(widths[i], 5.5, txt, border=1)
        pdf.ln()
    pdf.ln(2)


def main():
    pdf = Doc(format="A4", unit="mm")
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(True, 16)
    font(pdf)

    # ===== PORTADA =====
    pdf.add_page()
    pdf.ln(25)
    pdf.set_font("A", "B", 14)
    pdf.multi_cell(pdf.epw, 7, "Universidad Tecnica Estatal de Quevedo", align="C")
    pdf.ln(2)
    pdf.set_font("A", "B", 12)
    pdf.multi_cell(pdf.epw, 6, "FACULTAD DE CIENCIAS DE LA INGENIERIA", align="C")
    pdf.multi_cell(pdf.epw, 6, "CARRERA DE INGENIERIA DE SOFTWARE", align="C")
    pdf.ln(20)
    pdf.set_font("A", "B", 16)
    pdf.multi_cell(pdf.epw, 8, "Gestion de Aula 16", align="C")
    pdf.set_font("A", "B", 14)
    pdf.multi_cell(pdf.epw, 7, "Plan de Pruebas y Ejecucion", align="C")
    pdf.ln(4)
    pdf.set_font("A", "", 12)
    pdf.multi_cell(pdf.epw, 6, "Proyecto: GameMetrics S.A.", align="C")
    pdf.ln(18)
    pdf.set_font("A", "", 11)
    pdf.multi_cell(
        pdf.epw,
        6,
        "Materia: Construccion de Software\n"
        "Alumno: Rivas Piloso Dayver Yhair\n"
        'Curso: 6to Software\n'
        "Fecha: 2026-08-23\n"
        "Repositorio: https://github.com/drivasp/gamemetrics",
        align="C",
    )

    # ===== 1 OBJETIVO =====
    pdf.add_page()
    h1(pdf, "1. Objetivo")
    p(
        pdf,
        "Verificar que GameMetrics cumple los requisitos funcionales y de negocio en "
        "condiciones operativas normales y con volumen alto de datos, garantizando "
        "coherencia entre API (backend FastAPI) e interfaz de usuario (frontend Angular), "
        "incluyendo el escenario de base de datos vacia/minima y el escenario con cientos "
        "de miles de registros en Pinot.",
    )

    h1(pdf, "2. Resumen de la ejecucion")
    table(
        pdf,
        ["Metrica", "Resultado"],
        [
            ["Suites backend automatizadas", "8 / 8 PASS"],
            ["Casos unitarios / integracion (conteo PASS)", "57 PASS / 0 FAIL"],
            ["E2E Playwright audit-cierre (evidencia previa stack Docker)", "9 PASS / 0 FAIL"],
            ["Total consolidado reportado", "66 PASS / 0 FAIL"],
            ["Perfil de datos A0 (vacio/minimo)", "Cubierto en plan + casos negativos"],
            ["Perfil de datos A1 (masivo)", "Catalogo ~905.085 juegos (medicion previa)"],
            ["Estado del entorno al cerrar informe", "Suites locales OK; Docker Desktop apagado en esta sesion"],
        ],
        [95, 95],
    )
    p(
        pdf,
        "Conclusion: El nucleo financiero, RBAC, marketplace e integraciones automatizadas "
        "cumplen criterios de aceptacion. No se detectaron defectos bloqueantes en las suites "
        "ejecutadas el 2026-08-23. La revalidacion UI en vivo requiere levantar Docker "
        "(frontend :4000 / API :8080); se adjunta evidencia E2E de la verificacion post-implementacion.",
    )

    h1(pdf, "3. Alcance probado")
    h2(pdf, "Incluido")
    for t in [
        "Autenticacion y roles (player, developer, publisher, partner, moderator, support, finance, admin, super_admin)",
        "Tienda: featured, catalogo /store/games, detalle, carrito, checkout wallet, biblioteca",
        "Wallet / ledger SQLite (SoT monetario), refunds, marketplace durable, payouts sandbox",
        "Operaciones B2B: partner claims, admin dashboard/GMV, finance audit",
        "Informes tacticos GM-* y KPIs estrategicos GM-C08 / GM-C09 (Airflow TA13)",
        "Validacion cruzada Frontend <-> Backend (Network + status HTTP)",
        "Escenarios A0 (BD vacia/minima) y A1 (miles/cientos de miles de datos)",
    ]:
        bullet(pdf, t)
    h2(pdf, "Excluido")
    for t in [
        "Pruebas de penetracion / seguridad ofensiva",
        "Carga distribuida tipo JMeter/k6 a gran escala",
        "Workshop, Trading Cards, DLC E2E, Discovery ML (no implementados)",
        "Stripe live / KYC produccion",
    ]:
        bullet(pdf, t)

    h1(pdf, "4. Entorno de prueba")
    table(
        pdf,
        ["Componente", "URL / acceso"],
        [
            ["Frontend Angular", "http://localhost:4000"],
            ["API FastAPI / OpenAPI", "http://localhost:8080/docs"],
            ["Pinot Broker", "http://localhost:8099"],
            ["Pinot Controller", "http://localhost:9000"],
            ["Airflow (TA13)", "http://localhost:8081  (admin / admin)"],
            ["MinIO", "http://localhost:9002"],
            ["Ledger monetario", "SQLite FINANCIAL_LEDGER_PATH (no Pinot)"],
            ["Orquestacion", "Docker Compose (raiz) + airflow/ aparte"],
        ],
        [55, 135],
    )
    h2(pdf, "Credenciales / acceso de prueba")
    table(
        pdf,
        ["Rol", "Como obtenerlo", "Notas"],
        [
            ["player", "POST /auth/register", "Rol por defecto"],
            ["publisher", "register + POST /partners/register", "Own-only en builds"],
            ["admin", "POST /auth/bootstrap-admin + secret", "ROLE_BOOTSTRAP_SECRET"],
            ["finance", "admin asigna rol via PUT /admin/users/{id}/role", "reports + finance.audit"],
        ],
        [35, 85, 70],
    )
    p(pdf, "Secret bootstrap (dev): ROLE_BOOTSTRAP_SECRET = dev_bootstrap_roles (solo entorno local).")

    # ===== 5 criterios =====
    h1(pdf, "5. Criterios de aceptacion")
    for t in [
        ">= 95 % casos criticos (P0/P1) en PASS",
        "0 errores HTTP 500 en flujos core (auth, wallet, checkout, reports auth)",
        "Listados criticos < 3 s tipico; catalogo masivo < 10 s aceptable; UI timeout honesto a 45 s",
        "Coherencia API <-> UI en saldo wallet, ownership biblioteca y totales de carrito",
        "Escenario A0: empty states / 4xx claros, sin crash por falta de filas",
        "Escenario A1: paginacion y totales coherentes con volumen Pinot",
        "Dinero: SQLite ledger = source of truth; sin doble fulfill/refund/payout por misma key",
    ]:
        bullet(pdf, t)

    # ===== 6 matriz =====
    pdf.add_page()
    h1(pdf, "6. Matriz de casos de prueba")
    h2(pdf, "6.1. Smoke - negocio core (Frontend + Backend)")
    table(
        pdf,
        ["ID", "Caso", "Metodo / ruta", "Resultado esperado"],
        [
            ["SM-01", "Login / register", "POST /auth/login|register", "200 + JWT"],
            ["SM-02", "Featured tienda", "GET /store/featured", "200 lista"],
            ["SM-03", "Catalogo", "GET /store/games", "200 + total"],
            ["SM-04", "Wallet", "GET /wallet", "200 saldo / 401 sin token"],
            ["SM-05", "Checkout wallet", "POST checkout + fulfill", "paid + claim unico"],
            ["SM-06", "Biblioteca", "GET /library", "juego comprado presente"],
            ["SM-07", "Marketplace fees", "GET /marketplace/fees", "200 mutates_money=false"],
            ["SM-08", "OpenAPI smoke", "GET /openapi.json", "rutas finance/market"],
        ],
        [18, 40, 70, 62],
    )

    h2(pdf, "6.2. Nivel operativo")
    table(
        pdf,
        ["ID", "Caso", "Validacion FE + BE"],
        [
            ["OP-01", "Carrito add/remove", "UI carrito = API cart"],
            ["OP-02", "Topup wallet + Idempotency-Key", "misma key no dobla saldo (SQLite)"],
            ["OP-03", "Refund", "refund_wallet_{purchase}; 404 ajeno"],
            ["OP-04", "Marketplace mint/list/buy", "ownership durable; doble buy bloqueado"],
            ["OP-05", "Catalogo filtros", "FE timeout mensaje si >45s; BE page_size"],
            ["OP-06", "Portadas /store/cover", "RAWG o placeholder (no FAIL si RAWG caido)"],
        ],
        [22, 55, 113],
    )

    h2(pdf, "6.3. Nivel tactico y estrategico")
    table(
        pdf,
        ["ID", "Caso", "Validacion"],
        [
            ["TA-01", "Catalogo reportes", "GET /reports/catalog - 401/403/200 por rol"],
            ["TA-02", "GM-C08 ventas diarias", "filtros date_from/date_to + KPI Pinot"],
            ["TA-03", "GM-C09 resumen estudios", "report_kpi_partners_resumen"],
            ["TA-04", "Partner own-only", "build ajeno -> 403"],
            ["TA-05", "Airflow DAGs", "UI :8081 bootstrap + kpi_reportes"],
            ["ES-01", "Admin dashboard GMV", "GET /admin/dashboard - solo admin"],
            ["ES-02", "Finance audit", "GET /admin/finance/audit - finance/admin"],
            ["ES-03", "Benchmark tradicional vs KPI", "TA13 tiempos ~2.9x speedup"],
        ],
        [22, 55, 113],
    )

    h2(pdf, "6.4. Seguridad RBAC (muestra)")
    table(
        pdf,
        ["Rol", "reports", "admin/dashboard", "finance/audit", "empresa.write"],
        [
            ["player", "403", "403", "403", "403"],
            ["finance", "200", "403", "200", "403"],
            ["admin", "200", "200", "200", "200"],
            ["publisher", "403", "403", "403", "403"],
        ],
        [35, 35, 45, 40, 35],
    )

    # ===== 7 resultados =====
    pdf.add_page()
    h1(pdf, "7. Resultados obtenidos")
    h2(pdf, "7.1. Volumen de datos - Perfil A1 (masivo, medicion en stack Docker previo)")
    table(
        pdf,
        ["Fuente / tabla", "Volumen observado"],
        [
            ["Catalogo GET /store/games total", "~905.085 juegos"],
            ["Featured", "lista reducida (decenas)"],
            ["Ledger partner (demo TA13)", "~204 filas fact_partner_ledger"],
            ["Partners con ventas (KPI)", "~10"],
            ["Accounts partner (demo)", "~29"],
            ["E2E usuarios generados", "dinamicos por corrida Playwright"],
        ],
        [100, 90],
    )
    h2(pdf, "7.2. Perfil A0 (BD vacia / minima) - comportamiento esperado verificado en diseno de casos")
    table(
        pdf,
        ["Caso", "Esperado"],
        [
            ["Featured / catalogo vacio", "200 + empty state UI (sin crash)"],
            ["Login user inexistente", "400 credenciales (no 500)"],
            ["Wallet nuevo", "balance 0.00"],
            ["Library / marketplace vacios", "listas vacias 200"],
            ["Refund sin compra", "404"],
            ["KPI sin materializar", "informe vacio o ceros, HTTP 200 auth"],
        ],
        [80, 110],
    )

    h2(pdf, "7.3. Suites backend ejecutadas (2026-08-23) - 57/57 PASS")
    table(
        pdf,
        ["Suite", "PASS", "Cubre"],
        [
            ["test_financial_hardening.py", "11", "claims, webhook, refund, wallet, payout, market"],
            ["test_durable_ledger.py", "5", "idempotencia, balance SUM, fees preview"],
            ["test_financial_integrity.py", "10", "revenue share / steam tiers"],
            ["test_rbac_permissions.py", "7", "9 roles + scopes"],
            ["test_payout_fail_sandbox.py", "1", "payout fail sin doble debito"],
            ["test_audit_negatives.py", "14", "marketplace negativos + fees"],
            ["test_integration_flows.py", "8", "flujos integrados"],
            ["test_e2e_smoke_api.py", "1", "OpenAPI paths"],
        ],
        [70, 20, 100],
    )

    h2(pdf, "7.4. E2E Playwright audit-cierre (evidencia verificacion post-RBAC)")
    table(
        pdf,
        ["ID", "Caso", "Resultado"],
        [
            ["E2E-1", "fees publico no muta dinero", "PASS"],
            ["E2E-2", "401 marketplace / wallet / audit", "PASS"],
            ["E2E-3", "UI login Store Wallet", "PASS"],
            ["E2E-4", "compra + biblioteca", "PASS"],
            ["E2E-5", "marketplace buy + doble compra", "PASS"],
            ["E2E-6", "negativos precio/saldo", "PASS"],
            ["E2E-7", "partner dashboard", "PASS"],
            ["E2E-8", "player sin permiso audit", "PASS"],
            ["E2E-9", "admin bootstrap + audit", "PASS"],
        ],
        [25, 100, 30],
    )

    h2(pdf, "7.5. Rendimiento (referencias medidas en entorno Docker previo / TA13)")
    table(
        pdf,
        ["Caso", "Tiempo", "Criterio"],
        [
            ["GET /store/featured", "~0.9 s", "< 3 s tipico - OK"],
            ["GET /store/games page=1", "~0.7 s", "< 10 s masivo - OK"],
            ["Informe tradicional (host)", "0.65 s", "TA13 baseline"],
            ["Benchmark tradicional in-container", "0.18 s", "TA13"],
            ["KPI pre-agregado", "0.06 s", "~2.9x mas rapido - OK"],
            ["DAG gamemetrics_kpi_reportes", "~12.4 s", "Airflow end-to-end"],
        ],
        [85, 40, 65],
    )

    h2(pdf, "7.6. Incidencias")
    p(
        pdf,
        "Ninguna bloqueante en suites del 2026-08-23. Riesgos de entorno conocidos (no defectos de negocio): "
        "Docker Desktop degradado tras idle; Kafka down implica auth/presence 503; RAWG externo caido implica "
        "placeholders de portada.",
    )

    h1(pdf, "8. Gestion de defectos")
    table(
        pdf,
        ["Severidad", "Descripcion", "Accion"],
        [
            ["Critica", "Flujo core bloqueado, 500, doble dinero, data loss", "Bloquea release"],
            ["Alta", "Funcionalidad incorrecta con workaround", "Corregir antes de demo/video"],
            ["Media", "UI inconsistente, timeout infra intermitente", "Planificar fix"],
            ["Baja", "Cosmetico / fuera de alcance (Workshop, DLC)", "Backlog"],
        ],
        [30, 95, 65],
    )

    h1(pdf, "9. Validacion Frontend y Backend (metodo)")
    for t in [
        "Abrir DevTools Network al ejecutar cada flujo P0 en UI",
        "Registrar metodo, URL, status HTTP y tiempo",
        "Comparar payload con lo visible (saldo, total, ownership)",
        "UI OK + API error => FAIL frontend; API 200 + UI vacia => FAIL binding FE",
        "Suites backend demuestran reglas de negocio sin depender del navegador",
    ]:
        bullet(pdf, t)

    h1(pdf, "10. Aprobaciones")
    table(
        pdf,
        ["Rol", "Nombre", "Firma", "Fecha"],
        [
            ["Lider tecnico", "Rivas Piloso Dayver Yhair", "", "2026-08-23"],
            ["QA / Tester", "", "", ""],
            ["Product Owner / Docente", "", "", ""],
        ],
        [45, 60, 45, 40],
    )

    p(
        pdf,
        "Documento de control de calidad - Proyecto GameMetrics S.A. - Construccion del Software - GA16.",
        9,
    )

    pdf.output(str(OUT))
    print(f"OK -> {OUT}")
    print(f"bytes={OUT.stat().st_size}")


if __name__ == "__main__":
    main()
