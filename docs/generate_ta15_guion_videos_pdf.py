"""Genera PDF: guion de los 3 videos de TA 15 — Sistema Operativo / Tactico / Estrategico.

Sigue el mismo patron que generate_guion_video_eval01.py (MOSTRAR/DECIR,
teleprompter), extendido a 3 videos (30 + 15 + 15 min) con analisis
exhaustivo de que mostrar en cada uno.
"""
from __future__ import annotations

from pathlib import Path

from fpdf import FPDF

OUT = Path(__file__).resolve().parent / "TA15_Guion_3_Videos_GameMetrics.pdf"
FONT_DIR = Path(r"C:\Windows\Fonts")
FN = "ArialGM"


class ScriptPDF(FPDF):
    def header(self):
        if self.page_no() == 1:
            return
        self.set_x(self.l_margin)
        self.set_font(FN, "I", 8)
        self.set_text_color(100, 100, 100)
        self.cell(0, 6, "GameMetrics S.A. | TA 15 | Guion 3 videos (Operativo 30 / Tactico 15 / Estrategico 15)", align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def footer(self):
        self.set_y(-14)
        self.set_x(self.l_margin)
        self.set_font(FN, "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 8, f"Pagina {self.page_no()}/{{nb}}", align="C")


def uw(pdf: FPDF) -> float:
    return pdf.w - pdf.l_margin - pdf.r_margin


def h1(pdf: FPDF, text: str):
    pdf.set_x(pdf.l_margin)
    pdf.set_font(FN, "B", 14)
    pdf.set_text_color(20, 40, 70)
    pdf.multi_cell(uw(pdf), 8, text)
    pdf.ln(2)


def h2(pdf: FPDF, text: str):
    pdf.set_x(pdf.l_margin)
    pdf.set_font(FN, "B", 11.5)
    pdf.set_text_color(30, 80, 120)
    pdf.multi_cell(uw(pdf), 7, text)
    pdf.ln(1)


def h3(pdf: FPDF, text: str):
    pdf.set_x(pdf.l_margin)
    pdf.set_font(FN, "B", 10)
    pdf.set_text_color(60, 60, 60)
    pdf.multi_cell(uw(pdf), 6, text)


def body(pdf: FPDF, text: str):
    pdf.set_x(pdf.l_margin)
    pdf.set_font(FN, "", 10)
    pdf.set_text_color(20, 20, 20)
    pdf.multi_cell(uw(pdf), 5.5, text)
    pdf.ln(1)


def say(pdf: FPDF, text: str):
    pdf.set_x(pdf.l_margin)
    pdf.set_font(FN, "B", 9)
    pdf.set_text_color(140, 40, 40)
    pdf.multi_cell(uw(pdf), 5.3, "DECIR: " + text)
    pdf.ln(1)


def show(pdf: FPDF, text: str):
    pdf.set_x(pdf.l_margin)
    pdf.set_font(FN, "B", 9)
    pdf.set_text_color(20, 100, 60)
    pdf.multi_cell(uw(pdf), 5.3, "MOSTRAR: " + text)
    pdf.ln(1)


def warn(pdf: FPDF, text: str):
    pdf.set_x(pdf.l_margin)
    pdf.set_font(FN, "B", 9)
    pdf.set_text_color(170, 90, 0)
    pdf.multi_cell(uw(pdf), 5.3, "! " + text)
    pdf.ln(1)


def box(pdf: FPDF, title: str, lines: list[str], fill=(245, 248, 252)):
    w = uw(pdf)
    pdf.set_x(pdf.l_margin)
    pdf.set_fill_color(*fill)
    pdf.set_font(FN, "B", 10)
    pdf.set_text_color(20, 40, 70)
    pdf.multi_cell(w, 6, title, fill=True)
    pdf.set_font(FN, "", 9)
    pdf.set_text_color(30, 30, 30)
    for ln in lines:
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(w, 5, ln, fill=True)
    pdf.ln(3)


def video_block(pdf: FPDF, minutes: str, titulo: str, mostrar: str, decir: str):
    """Un bloque de guion: rango de tiempo + titulo + que mostrar + que decir."""
    pdf.set_x(pdf.l_margin)
    pdf.set_font(FN, "B", 10.5)
    pdf.set_text_color(15, 45, 80)
    pdf.multi_cell(uw(pdf), 6.5, f"[{minutes}] {titulo}")
    show(pdf, mostrar)
    say(pdf, decir)
    pdf.ln(2)


def main():
    pdf = ScriptPDF(format="A4")
    pdf.add_font(FN, "", str(FONT_DIR / "arial.ttf"))
    pdf.add_font(FN, "B", str(FONT_DIR / "arialbd.ttf"))
    pdf.add_font(FN, "I", str(FONT_DIR / "ariali.ttf"))
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.set_margins(18, 18, 18)
    pdf.add_page()

    # ── Portada / resumen ────────────────────────────────────────────────
    pdf.set_font(FN, "B", 18)
    pdf.set_text_color(15, 35, 70)
    pdf.ln(6)
    pdf.set_x(pdf.l_margin)
    pdf.cell(uw(pdf), 10, "GUION PARA 3 VIDEOS", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(FN, "B", 13)
    pdf.cell(uw(pdf), 8, "Construccion del Software - TA 15 (Grupal)", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font(FN, "", 11)
    pdf.cell(uw(pdf), 7, "GameMetrics S.A. | Sexto semestre", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    box(
        pdf,
        "Los 3 videos y su duracion objetivo",
        [
            "1) SISTEMA OPERATIVO ..................... ~30 minutos",
            "2) SISTEMA TACTICO ....................... ~15 minutos",
            "3) SISTEMA ESTRATEGICO ................... ~15 minutos",
            "Total combinado: ~60 minutos de grabacion en 3 archivos separados.",
        ],
    )

    box(
        pdf,
        "Reglas explicitas del enunciado (leer antes de grabar)",
        [
            "1. NO fondos negros por defecto ni diseno generico -- graba en TEMA CLARO",
            "   (ver seccion 'Antes de grabar'). El toggle sol/luna esta en el navbar.",
            "2. NO diseno igual al de otros grupos -- GameMetrics tiene marca propia:",
            "   paleta Steam (azul/verde) en tienda, indigo en admin/dashboard, carmesi",
            "   en login/perfil. Mostrar el logo y los 3 estilos como prueba de que NO",
            "   es una copia generica.",
            "3. NO mostrar absolutamente NADA de documentacion (nada de PDF, README,",
            "   diapositivas, Word). Los 3 videos son 100% pantalla del sistema vivo",
            "   funcionando -- clicks reales, datos reales, nada leido de un documento.",
        ],
        fill=(255, 246, 230),
    )

    body(
        pdf,
        "Como usar este PDF: es un teleprompter. En cada bloque, MOSTRAR dice que "
        "pantalla/accion hacer y DECIR es lo que se narra mientras se hace. Los tiempos "
        "son orientativos -- si tu equipo habla mas lento, esta bien pasarse un poco "
        "(el enunciado pide videos LARGOS, no cortos).",
    )

    # ── Pagina 2: checklist + marco conceptual ───────────────────────────
    pdf.add_page()
    h1(pdf, "0. Antes de grabar (checklist para los 3 videos)")
    body(
        pdf,
        "1. Docker arriba: frontend (:4000), backend (:8080), Pinot, Kafka, Airflow "
        "(carpeta airflow/, :8081) si vas a grabar el video Estrategico.\n"
        "2. Activa TEMA CLARO antes de empezar (icono sol/luna en el navbar, arriba a "
        "la derecha) -- es la prueba visual de diseno personalizado que pide el profesor.\n"
        "3. Ten un usuario admin listo (o crea uno) y un usuario jugador normal para las "
        "partes de tienda/compra.\n"
        "4. Carga datos demo si hace falta: Semana 1 del catalogo, tablas comercio, y "
        "para el video Estrategico corre antes 'gamemetrics_kpi_reportes' una vez en "
        "Airflow para tener numeros frescos en pantalla.\n"
        "5. Cronometro visible en una esquina de la grabacion.\n"
        "6. Pestanas del navegador preparadas de antemano para no perder tiempo escribiendo "
        "URLs en vivo (ver lista de rutas en cada video).",
    )

    h1(pdf, "1. Marco conceptual: por que 3 sistemas distintos")
    body(
        pdf,
        "La piramide clasica de sistemas de informacion en una organizacion tiene 3 "
        "niveles, y GameMetrics ya esta construido para mostrar los 3 con pantallas reales "
        "y distintas (no el mismo modulo repetido con otro nombre):",
    )
    box(
        pdf,
        "OPERATIVO (TPS - Transaction Processing System)",
        [
            "Las transacciones del dia a dia: registrar, comprar, jugar, reembolsar,",
            "reclamar un juego, abrir un ticket. Cada accion escribe un evento nuevo",
            "(via Kafka) hacia Apache Pinot. Es el nivel mas grande: casi TODA la app.",
        ],
    )
    box(
        pdf,
        "TACTICO (MIS - Management Information System)",
        [
            "Control por departamento: listados (informes simples) y agregaciones",
            "por area (informes compuestos) -- el Centro de Reportes, ya clasificado",
            "por departamento en TA11 (Administracion, Ventas, Analytics BI, B2B, Soporte).",
        ],
    )
    box(
        pdf,
        "ESTRATEGICO (BI / DSS - Decision Support System)",
        [
            "Vision ejecutiva: KPIs pre-agregados, orquestacion automatica del pipeline",
            "(Airflow), y los 4 objetivos estrategicos (Balanced Scorecard OE1-OE4) del",
            "README. Aqui se decide, no se opera.",
        ],
    )

    # ══════════════════════════════════════════════════════════════════
    # VIDEO 1 — SISTEMA OPERATIVO (30 min)
    # ══════════════════════════════════════════════════════════════════
    pdf.add_page()
    pdf.set_font(FN, "B", 16)
    pdf.set_text_color(15, 35, 70)
    pdf.set_x(pdf.l_margin)
    pdf.cell(uw(pdf), 10, "VIDEO 1 — SISTEMA OPERATIVO  (~30 minutos)", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    box(
        pdf,
        "Distribucion de tiempo (21 bloques, suma ~31.5 min)",
        [
            "0:00-1:00    Intro + identidad visual propia",
            "1:00-2:30    Registro / Login",
            "2:30-4:00    Home de tienda",
            "4:00-5:30    Catalogo + filtros",
            "5:30-8:00    Ficha de juego + resenas + foro",
            "8:00-9:00    Wishlist",
            "9:00-10:30   Carrito",
            "10:30-12:30  Checkout / pago",
            "12:30-14:00  Wallet (cartera)",
            "14:00-17:00  Biblioteca + launcher + logros",
            "17:00-18:30  Reembolso",
            "18:30-20:00  Regalos",
            "20:00-21:00  Amigos",
            "21:00-21:30  Notificaciones",
            "21:30-22:30  Family Sharing",
            "22:30-23:30  Soporte (ticket)",
            "23:30-25:30  Portal Partner / Publisher",
            "25:30-27:00  Marketplace P2P",
            "27:00-29:00  Admin: aprobar claim + payout",
            "29:00-30:30  Panel ETL: disparar una carga",
            "30:30-31:30  Cierre",
        ],
    )

    h2(pdf, "Que es un 'sistema operativo' aqui")
    body(
        pdf,
        "Es TODO lo que genera una transaccion nueva en el sistema: cada boton que un "
        "jugador, un publisher o un admin presiona y que crea o cambia un registro. "
        "No es un informe de solo lectura -- es la operacion diaria de la plataforma.",
    )

    video_block(
        pdf, "0:00-1:00", "Intro + identidad visual",
        "Home de la tienda en TEMA CLARO. Logo GameMetrics S.A. visible en el navbar.",
        "Somos el equipo de GameMetrics S.A., una plataforma de venta y distribucion de "
        "videojuegos estilo Steam. Este primer video muestra el nivel OPERATIVO: todas las "
        "transacciones diarias de jugadores, publishers y administradores. Nuestro diseno es "
        "propio: paleta azul y verde en la tienda, indigo en el panel administrativo, y un "
        "toggle de tema claro/oscuro que aplicamos a todo el sistema.",
    )
    video_block(
        pdf, "1:00-2:30", "Registro / Login",
        "Boton 'Iniciar sesion' -> pestana Registrarse -> crear cuenta nueva -> confirmar login.",
        "Registro con email y contrasena, autenticacion JWT valida 7 dias. El modal de login "
        "tiene su propio estilo carmesi, distinto del resto de la app -- otra prueba de que "
        "cada zona del sistema tiene identidad propia, no un unico template gris.",
    )
    video_block(
        pdf, "2:30-4:00", "Home de tienda",
        "/store -- carrusel spotlight (trailers al pasar el mouse), secciones Nuevos "
        "lanzamientos, Mas populares, Gratis para jugar.",
        "La home consulta el catalogo analitico cargado por el pipeline ETL: mas de un millon "
        "de titulos disponibles. Cada seccion es una consulta distinta a Apache Pinot.",
    )
    video_block(
        pdf, "4:00-5:30", "Catalogo + filtros",
        "/store/catalog -- busqueda por nombre, filtro de genero, filtro de precio (gratis/"
        "pago), orden por rating.",
        "El catalogo es paginado sobre el dataset completo. Los filtros de genero y "
        "plataforma vienen de las tablas de dimension que arma el ETL.",
    )
    video_block(
        pdf, "5:30-8:00", "Ficha de juego + resenas + foro",
        "Abrir un juego -> precio y descuento -> juegos similares -> pestana de resenas -> "
        "foro comunitario del juego.",
        "La ficha muestra precio calculado por rating/metacritic, juegos similares, y "
        "resenas VERIFICADAS: solo quien compro el juego puede opinar. El foro es "
        "comunidad real sobre ese titulo.",
    )
    video_block(
        pdf, "8:00-9:00", "Wishlist",
        "Anadir el juego a la lista de deseos -> ir a /profile -> pestana Lista de deseos.",
        "La wishlist se guarda en Pinot en tiempo real (fact_wishlist) via Kafka, ligada "
        "al usuario.",
    )
    video_block(
        pdf, "9:00-10:30", "Carrito",
        "Anadir 1-2 juegos al carrito -> abrir /my-cart -> ver contador emergente 'Ver mi "
        "carro (N)'.",
        "El carrito persiste por usuario. El contador se actualiza en vivo en el navbar "
        "apenas se agrega un producto.",
    )
    video_block(
        pdf, "10:30-12:30", "Checkout / pago",
        "/payment -- pagar con tarjeta sandbox (sin datos reales) o con saldo de la "
        "Cartera GameMetrics -> pantalla de exito -> redirige a biblioteca.",
        "Ofrecemos pago sandbox sin necesidad de configurar Stripe, y pago con la cartera "
        "interna. Ambos caminos funcionan al 100% para la demo.",
    )
    video_block(
        pdf, "12:30-14:00", "Wallet (cartera)",
        "/my-wallet -- recargar con un monto fijo ($5/$20/$50) -> ver historial de "
        "movimientos.",
        "La cartera funciona como Steam Wallet: recarga simulada, saldo disponible para "
        "compras y regalos, historial completo.",
    )
    video_block(
        pdf, "14:00-17:00", "Biblioteca + launcher + logros",
        "/my-library -- Instalar un juego (descarga ZIP real con progreso por bytes y "
        "verificacion SHA-256) -> panel de logros -> tiempo jugado -> Desinstalar "
        "(conserva progreso).",
        "El launcher simulado descarga un ZIP real desde MinIO (object storage), verifica "
        "su integridad con SHA-256, y registra logros desbloqueados por el jugador.",
    )
    video_block(
        pdf, "17:00-18:30", "Reembolso",
        "Desde la biblioteca, boton Reembolso -> wizard de 3 pasos -> confirmar -> saldo "
        "devuelto a la cartera.",
        "Politica de 14 dias como Steam. El reembolso genera un evento nuevo en el ledger "
        "y devuelve el dinero a la cartera del jugador, no a la tarjeta.",
    )
    video_block(
        pdf, "18:30-20:00", "Regalos",
        "Desde una ficha de juego, boton Regalar -> elegir un amigo -> /my-gifts para ver "
        "inbox y enviados -> aceptar un regalo.",
        "El sistema de regalos permite enviar un juego a un amigo directamente desde la "
        "cartera o pago sandbox, con inbox de pendientes.",
    )
    video_block(
        pdf, "20:00-21:00", "Amigos",
        "/my-friends -- enviar solicitud de amistad -> aceptar desde otra cuenta -> "
        "listado de amigos.",
        "Red social basica: solicitudes, aceptacion, listado -- base para regalos y "
        "family sharing.",
    )
    video_block(
        pdf, "21:00-21:30", "Notificaciones",
        "Campana en el navbar -> abrir dropdown de notificaciones (regalos, amigos, "
        "cambios de precio).",
        "Las notificaciones llegan en tiempo casi real por los mismos eventos de Kafka.",
    )
    video_block(
        pdf, "21:30-22:30", "Family Sharing",
        "/my-family -- crear un grupo familiar -> invitar miembro -> compartir biblioteca.",
        "Hasta 6 miembros pueden compartir juegos ya comprados, igual que Steam Family "
        "Sharing.",
    )
    video_block(
        pdf, "22:30-23:30", "Soporte (ticket)",
        "/my-support -- crear un ticket nuevo con asunto y prioridad -> verlo en la lista.",
        "Cada ticket queda registrado en fact_support_tickets, con prioridad y estado, "
        "listo para que Atencion al Cliente lo gestione (esto se retoma en el video "
        "Tactico).",
    )
    video_block(
        pdf, "23:30-25:30", "Portal Partner / Publisher",
        "/my-partner -- reclamar un juego del catalogo (ownership claim) -> ver estado "
        "pending -> ver ganancias e historial de payouts recibidos.",
        "Los estudios externos reclaman sus juegos como en Steamworks. GameMetrics revisa "
        "y aprueba -- eso se ve en la parte de Admin de este mismo video.",
    )
    video_block(
        pdf, "25:30-27:00", "Marketplace P2P",
        "/my-marketplace -- publicar un item a la venta -> ver listados activos de otros "
        "usuarios.",
        "Mercado entre jugadores, similar al Community Market de Steam, con sus propias "
        "tablas de auditoria.",
    )
    video_block(
        pdf, "27:00-29:00", "Admin: aprobar claim + payout",
        "/admin -- aprobar el claim del publisher creado antes -> registrar un payout "
        "(liquidacion) manual o Stripe Connect.",
        "Estas dos acciones son operativas: cada aprobacion y cada payout escribe un "
        "evento nuevo en fact_partner_games / fact_partner_payouts / ledger.",
    )
    video_block(
        pdf, "29:00-30:30", "Panel ETL: disparar una carga",
        "/ (Dashboard) -- boton 'Cargar Semana N' o 'Recargar Empresa' -> ver el log de "
        "ejecucion en vivo cambiando de EN ESPERA a OK.",
        "Este panel ejecuta manualmente los scripts ETL. En el video Estrategico veran la "
        "version automatizada y programada de esto mismo con Apache Airflow.",
    )
    video_block(
        pdf, "30:30-31:30", "Cierre",
        "Volver a la home de la tienda.",
        "Con esto cerramos el nivel operativo: registro, tienda completa, comercio, "
        "biblioteca, social, soporte, partners y administracion operativa. Cada accion que "
        "vieron escribio un evento real hacia nuestra base analitica, Apache Pinot.",
    )

    # ══════════════════════════════════════════════════════════════════
    # VIDEO 2 — SISTEMA TACTICO (15 min)
    # ══════════════════════════════════════════════════════════════════
    pdf.add_page()
    pdf.set_font(FN, "B", 16)
    pdf.set_text_color(15, 35, 70)
    pdf.set_x(pdf.l_margin)
    pdf.cell(uw(pdf), 10, "VIDEO 2 — SISTEMA TACTICO  (~15 minutos)", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    box(
        pdf,
        "Distribucion de tiempo (8 bloques, suma ~14.5 min)",
        [
            "0:00-1:00    Intro: que es 'tactico' aqui",
            "1:00-2:30    Centro de Reportes: overview + tema + busqueda",
            "2:30-5:00    5 informes simples (por departamento)",
            "5:00-8:00    3 informes compuestos originales (economia B2B)",
            "8:00-10:00   4 informes compuestos de catalogo (semana/genero/plataforma/top)",
            "10:00-12:30  LOS 2 NUEVOS: KPI pre-agregados + filtro de fecha",
            "12:30-13:30  Exportar CSV / PDF",
            "13:30-14:30  Cierre: mapa departamentos -> informes",
        ],
    )

    h2(pdf, "Que es 'tactico' aqui")
    body(
        pdf,
        "Es el control por departamento: cada area de GameMetrics (Administracion, Ventas y "
        "Marketing, Analytics BI, Distribucion B2B, Atencion al Cliente) tiene informes "
        "SIMPLES (listados directos, sin agregacion) e informes COMPUESTOS (agregaciones "
        "OLAP sobre Apache Pinot). Esta clasificacion ya esta documentada por departamento "
        "en el proyecto (TA 11) -- aqui se demuestra en vivo, no se lee el documento.",
    )

    video_block(
        pdf, "0:00-1:00", "Intro",
        "/reports -- Centro de Reportes, tema claro activo.",
        "Este video muestra el nivel TACTICO: el Centro de Reportes de GameMetrics, con 22 "
        "informes organizados por departamento -- 13 simples y 9 compuestos. Cada uno "
        "responde una pregunta de control especifica de un area de la empresa.",
    )
    video_block(
        pdf, "1:00-2:30", "Overview + buscador + toggle de tema",
        "Mostrar las tarjetas de informes simples y compuestos. Escribir algo en el "
        "buscador (ej. 'ventas') para filtrar en vivo. Tocar el toggle sol/luna para "
        "alternar claro/oscuro sobre esta misma pantalla.",
        "El Centro de Reportes tiene buscador en vivo por codigo, titulo, area o pregunta. "
        "Y responde al mismo interruptor de tema que el resto del sistema -- diseno propio, "
        "no una plantilla generica de un solo color.",
    )
    video_block(
        pdf, "2:30-5:00", "5 informes simples (uno por departamento)",
        "GM-S01 (cola de claims, Administracion) -> GM-S04 (empleados, Administracion) -> "
        "GM-S07 (campanas de marketing, Ventas) -> GM-S09 (featured activos, Ventas) -> "
        "GM-S12 (juegos por estudio, con filtro de partner, Distribucion B2B).",
        "Un informe simple responde con un listado directo, casi sin agregacion: consultas "
        "operativas de control para cada departamento. Noten el filtro de estado en S01 y "
        "el filtro de partner en S12.",
    )
    video_block(
        pdf, "5:00-8:00", "3 informes compuestos originales (economia B2B)",
        "GM-C01 (resumen economico: GMV/comision/adeudo) -> GM-C02 (ganancias por estudio, "
        "elegir un partner) -> GM-C03 (ranking de estudios).",
        "Estos tres agregan fact_partner_ledger: suman, agrupan y cruzan datos -- ya no son "
        "listados, son calculo real sobre la base columnar Pinot. Aqui se ve el valor del "
        "ETL: sin transformacion previa (split 70/30, estados), esta agregacion no seria "
        "confiable.",
    )
    video_block(
        pdf, "8:00-10:00", "4 informes compuestos de catalogo",
        "GM-C04 (volumen por semana) -> GM-C05 (por genero, cambiar el selector de semana) "
        "-> GM-C06 (por plataforma) -> GM-C07 (top 10 por calificacion).",
        "Estos cuatro agregan el catalogo analitico fact_videogames por semana ETL -- "
        "Analytics BI usa esto para monitorear como crece y se distribuye el catalogo.",
    )
    video_block(
        pdf, "10:00-12:30", "Los 2 informes nuevos: KPI pre-agregados",
        "GM-C09 'Resumen de estudios (KPI pre-agregado)' -- mismos KPIs que GM-C03 pero "
        "servidos desde una tabla ya calculada. Luego GM-C08 'Ventas diarias (KPI "
        "pre-agregado)' -- usar el filtro NUEVO de rango de fechas (Desde/Hasta) y mostrar "
        "el grafico de linea.",
        "Estos dos son la version tactica avanzada: en vez de calcular todo en cada clic, "
        "leen una tabla ya pre-agregada por un pipeline automatizado -- lo van a ver "
        "funcionar en el video Estrategico con Apache Airflow. GM-C08 estrena el primer "
        "filtro de rango de fechas del sistema.",
    )
    video_block(
        pdf, "12:30-13:30", "Exportar CSV / PDF",
        "Desde cualquier informe compuesto, boton Exportar CSV (abrir el archivo 2-3 "
        "segundos) y Exportar PDF (vista de impresion).",
        "Todo informe se puede exportar para llevarlo a una reunion de direccion -- ese es "
        "el uso tactico real: decisiones de control periodicas por departamento.",
    )
    video_block(
        pdf, "13:30-14:30", "Cierre",
        "Volver a /reports, vista completa del catalogo de 22 informes.",
        "Resumen: 13 informes simples y 9 compuestos, cubriendo Administracion, Ventas y "
        "Marketing, Analytics BI, Distribucion B2B y Atencion al Cliente. Todo consultado "
        "en vivo contra Apache Pinot. Con esto cerramos el nivel tactico.",
    )

    # ══════════════════════════════════════════════════════════════════
    # VIDEO 3 — SISTEMA ESTRATEGICO (15 min)
    # ══════════════════════════════════════════════════════════════════
    pdf.add_page()
    pdf.set_font(FN, "B", 16)
    pdf.set_text_color(15, 35, 70)
    pdf.set_x(pdf.l_margin)
    pdf.cell(uw(pdf), 10, "VIDEO 3 — SISTEMA ESTRATEGICO  (~15 minutos)", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    box(
        pdf,
        "Distribucion de tiempo (8 bloques, suma 15 min)",
        [
            "0:00-1:30    Intro: que es 'estrategico' aqui",
            "1:30-3:30    Los 4 objetivos estrategicos (OE1-OE4) con pantallas reales",
            "3:30-6:00    Apache Airflow: los 4 DAGs programados",
            "6:00-8:30    Disparar un DAG en vivo y ver su ejecucion",
            "8:30-10:00   El resultado: informes KPI alimentados por Airflow",
            "10:00-12:30  Benchmark: informe tradicional vs. pre-agregado",
            "12:30-14:00  Dashboard ejecutivo (GMV, partners, payouts)",
            "14:00-15:00  Cierre: relacion con los 4 OE",
        ],
    )

    h2(pdf, "Que es 'estrategico' aqui")
    body(
        pdf,
        "Es la vision ejecutiva: no se opera ni se controla un departamento, se decide sobre "
        "el negocio completo. GameMetrics define 4 objetivos estrategicos (Balanced "
        "Scorecard, documentados en el README del proyecto) y los sostiene con un "
        "orquestador real -- Apache Airflow -- que materializa KPIs automaticamente en vez "
        "de calcularlos manualmente cada vez.",
    )

    video_block(
        pdf, "0:00-1:30", "Intro",
        "Dashboard raiz o Centro de Reportes, tema claro.",
        "Este ultimo video muestra el nivel ESTRATEGICO de GameMetrics: los 4 objetivos de "
        "negocio, el orquestador Apache Airflow que automatiza nuestro pipeline de datos, y "
        "los indicadores ejecutivos que de ahi se alimentan.",
    )
    video_block(
        pdf, "1:30-3:30", "Los 4 objetivos estrategicos (OE1-OE4)",
        "Ir mostrando en pantalla, uno por uno: tienda/registro (OE1), API/resenas/regalos "
        "(OE2), Docker/panel ETL (OE3), Centro de Reportes con KPIs (OE4).",
        "OE1, penetracion de mercado digital: registro, tienda, wishlist. OE2, "
        "escalabilidad comercial: API abierta, resenas verificadas, regalos. OE3, "
        "infraestructura cloud: todo el stack corre contenerizado en Docker con un pipeline "
        "ETL propio. OE4, inteligencia de negocio centralizada: modelo en estrella y KPIs "
        "en Apache Pinot -- eso es lo que vamos a profundizar ahora.",
    )
    video_block(
        pdf, "3:30-6:00", "Apache Airflow: los 4 DAGs programados",
        "Abrir localhost:8081 (usuario admin) -> vista de lista de DAGs: "
        "gamemetrics_bootstrap_ddl (manual), gamemetrics_etl_catalogo_videogames "
        "(diario), gamemetrics_etl_comercial_realtime (cada 6 horas), "
        "gamemetrics_kpi_reportes (cada hora).",
        "Airflow es el temporizador que orquesta nuestro ETL: cada DAG tiene una hoja de "
        "ruta y una frecuencia propia. El de catalogo corre una vez al dia, el comercial "
        "cada 6 horas agregando ventas nuevas sin borrar nada, y el de KPIs cada hora "
        "recalculando los indicadores ejecutivos.",
    )
    video_block(
        pdf, "6:00-8:30", "Disparar un DAG en vivo",
        "Clic en 'gamemetrics_kpi_reportes' -> boton Trigger -> vista Grid/Gantt mientras "
        "corren sus tareas (extract, transform, load, benchmark) -> mostrar que termino en "
        "success con su duracion.",
        "Disparamos el DAG manualmente para verlo correr en tiempo real: extrae los datos "
        "crudos del ledger, los transforma agregando por estudio y por dia, y los carga en "
        "tablas ya pre-calculadas. Toda esta corrida quedo registrada con su tiempo exacto "
        "de ejecucion.",
    )
    video_block(
        pdf, "8:30-10:00", "El resultado: informes KPI alimentados por Airflow",
        "/reports/GM-C09 y /reports/GM-C08 -- mismos informes del video Tactico, ahora "
        "explicados como la salida directa del DAG que acaban de correr.",
        "Estos dos informes no calculan nada al momento: leen las tablas que Airflow "
        "acaba de actualizar. Esa es la diferencia entre un informe tactico comun y uno "
        "estrategico: el segundo esta listo para decidir al instante.",
    )
    video_block(
        pdf, "10:00-12:30", "Benchmark: informe tradicional vs. pre-agregado",
        "Mostrar (en terminal o en el propio informe) los tiempos medidos: informe "
        "tradicional recalculando en caliente sobre el ledger crudo vs. la misma "
        "informacion leida de la tabla pre-agregada por Airflow.",
        "Medimos ambos caminos: el informe tradicional, recalculando sobre filas crudas "
        "cada vez que alguien lo abre, tardo mas que leer la tabla ya pre-agregada por "
        "Airflow -- varias veces mas rapido, y la diferencia crece mientras mas datos haya. "
        "Ese es el argumento estrategico central: pre-calcular con ETL en vez de recalcular "
        "en caliente en cada consulta.",
    )
    video_block(
        pdf, "12:30-14:00", "Dashboard ejecutivo (GMV, partners, payouts)",
        "/admin -- KPIs de cabecera: GMV total, ingresos GameMetrics, adeudado a "
        "publishers, partners activos.",
        "Esta es la vista de mas alto nivel: cuanto mueve la plataforma, cuanto gana "
        "GameMetrics por comision, y cuanto se le debe a los estudios -- la foto ejecutiva "
        "completa del negocio en una sola pantalla.",
    )
    video_block(
        pdf, "14:00-15:00", "Cierre",
        "Volver a la vista de los 4 objetivos o al Dashboard.",
        "Con esto cerramos el nivel estrategico: 4 objetivos de negocio, un orquestador "
        "real con Airflow, KPIs pre-agregados medibles y mas rapidos, y un panel ejecutivo "
        "de cabecera. Los 3 videos juntos muestran GameMetrics completo: operacion diaria, "
        "control tactico por departamento, y decision estrategica de negocio. Gracias.",
    )

    # ── Hoja rapida final ─────────────────────────────────────────────
    pdf.add_page()
    h1(pdf, "Hoja rapida (imprimir y tener al lado al grabar)")

    box(
        pdf,
        "VIDEO 1 — OPERATIVO (~30 min) — rutas en orden",
        [
            "/store  /store/catalog  /store/game/:slug  /profile  /my-cart  /payment",
            "/my-wallet  /my-library  /my-gifts  /my-friends  /my-family  /my-support",
            "/my-partner  /my-marketplace  /admin  /  (Dashboard/Panel ETL)",
        ],
    )
    box(
        pdf,
        "VIDEO 2 — TACTICO (~15 min) — codigos de informe en orden",
        [
            "Simples: GM-S01, GM-S04, GM-S07, GM-S09, GM-S12",
            "Compuestos: GM-C01, GM-C02, GM-C03, GM-C04, GM-C05, GM-C06, GM-C07",
            "Nuevos KPI pre-agregados: GM-C09 (estudios), GM-C08 (ventas diarias + filtro fecha)",
        ],
    )
    box(
        pdf,
        "VIDEO 3 — ESTRATEGICO (~15 min) — puntos clave",
        [
            "OE1-OE4 (README): mercado digital, escalabilidad, infra cloud, BI centralizada",
            "Airflow localhost:8081 -- 4 DAGs: bootstrap_ddl, etl_catalogo (diario),",
            "  etl_comercial (6h), kpi_reportes (hourly) -- disparar kpi_reportes en vivo",
            "Benchmark tradicional vs. pre-agregado -- mas rapido con Airflow",
            "/admin -- panel ejecutivo GMV/comision/adeudo/partners",
        ],
    )
    box(
        pdf,
        "Recordatorios criticos",
        [
            "- TEMA CLARO activo antes de grabar (no fondo negro por defecto).",
            "- Cero documentacion en pantalla: nada de PDF/README/diapositivas.",
            "- Si algo falla en vivo, pasa al siguiente punto -- no te detengas a depurar.",
            "- Videos largos esta bien (el enunciado lo pide); mejor mostrar de mas que de menos.",
        ],
        fill=(255, 246, 230),
    )

    pdf.output(str(OUT))
    print(f"OK -> {OUT}")


if __name__ == "__main__":
    main()
