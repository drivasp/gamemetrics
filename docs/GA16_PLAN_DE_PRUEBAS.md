# GA 16 — Plan de Pruebas Exhaustivo  
## GameMetrics S.A. · Construcción del Software · Sexto Semestre

| Campo | Valor |
|-------|--------|
| **Asignatura** | Construcción del Software |
| **Gestión de Aula** | GA 16 |
| **Proyecto** | GameMetrics S.A. |
| **Repositorio** | https://github.com/drivasp/gamemetrics |
| **Stack** | Angular · FastAPI · Kafka · Apache Pinot · SQLite ledger · Docker · Airflow · Playwright |
| **Versión del plan** | 1.0 |
| **Fecha** | 2026-08-23 |

---

## 1. Objetivo del plan

Definir, de forma **inteligente y trazable**, qué se prueba, **dónde** (frontend / backend / datos), **cuándo** (BD vacía vs miles de registros), con qué **criterio de aceptación** y con qué **evidencia**, para:

1. **Crear** un plan de pruebas formal (este documento).  
2. **Ejecutar** el plan (suites automatizadas + checklist manual).  
3. **Resolver** defectos encontrados.  
4. **Mejorar** el diseño de las aplicaciones (ítem GA16, fase posterior a ejecución).

Este plan **no sustituye** la ejecución: es la hoja de ruta. La ejecución debe dejar evidencias (logs, capturas, JSON de resultados, tickets de defecto).

---

## 2. Alcance

### 2.1 Dentro de alcance (IN)

| Capa | Módulos |
|------|---------|
| **Operativo** | Auth, tienda/catálogo, carrito, checkout/wallet, biblioteca, wishlist, marketplace, amigos/regalos (si activos), launcher |
| **Táctico** | Centro de reportes GM-*, panel partner, admin claims/payouts, ETL / Airflow DAGs |
| **Estratégico / BI** | KPIs pre-agregados (GM-C08/C09), dashboard GMV/admin, mapa OE → informes |
| **Financiero** | Ledger SQLite, claims, refunds, webhook idempotency, payouts sandbox |
| **Seguridad** | RBAC backend, empresa auth, aislamiento publisher parcial |
| **No funcionales** | Tiempo de respuesta, timeouts UI, estabilidad Docker, catálogo con ~10⁵–10⁶ filas |

### 2.2 Fuera de alcance (OUT) — no inventar PASS

Workshop, Inventory Steam-like, Trading Cards, DLC/Bundles E2E, Discovery ML, Stripe live/KYC real, rediseño UX completo (salvo ítem GA16 “mejorar diseño” como fase aparte).

### 2.3 Ambientes

| Ambiente | Descripción |
|----------|-------------|
| **A0 — BD vacía / mínima** | Tras wipe controlado o stack limpio: sin usuarios demo, sin ledger, catálogo vacío o casi vacío |
| **A1 — Datos masivos** | Pinot con catálogo grande (p. ej. ~900k juegos), ledger/partners con cientos–miles de filas, reportes/KPI materializados |
| **A2 — Docker integrado** | `docker compose` + opcional `airflow/` en red compartida |

---

## 3. Estrategia de pruebas (inteligencia del plan)

El plan combina **cuatro ejes** para no probar “al azar”:

1. **Riesgo × impacto** — priorizar dinero, auth, ownership, reportes tácticos.  
2. **Doble cara FE/BE** — cada caso crítico tiene aserción UI **y** HTTP/API (o test unitario).  
3. **Estados de datos** — el mismo flujo se ejecuta en **A0 (vacío)** y **A1 (miles)**.  
4. **Automatización primero** — reutilizar suites existentes; checklist manual solo donde aporta valor (UX, diseño, video).

### 3.1 Prioridades

| Prioridad | Significado | Ejemplo |
|-----------|-------------|---------|
| **P0** | Bloquea entrega / dinero / auth | Login 503, doble fulfill, catálogo timeout total |
| **P1** | Funcionalidad core | Compra, wallet, reportes, RBAC |
| **P2** | Secundario / UX | Filtros, placeholders portada, mensajes |
| **P3** | Nice-to-have / no implementado | Workshop, DLC E2E |

### 3.2 Tipos de prueba

| Tipo | Backend | Frontend |
|------|---------|----------|
| Unitaria / módulo | `backend/tests/*.py` | (opcional) build TypeScript |
| Integración API | OpenAPI smoke, HTTP RBAC | — |
| E2E UI | — | Playwright `e2e/tests/*.spec.ts` |
| Negativa / seguridad | 401/403, refund ajeno, doble compra | Guards, mensajes error |
| Rendimiento ligero | Latencia `/store/games`, KPI vs tradicional | Timeout UI 45s catálogo |
| Regresión | hardening, durable ledger, audit | `audit-cierre` |

---

## 4. Matriz de trazabilidad (OE / nivel → pruebas)

| Nivel | Objetivo / área | IDs de caso (sección 7+) |
|-------|-----------------|--------------------------|
| Operativo | Auth, tienda, compra, wallet | TP-OP-* |
| Táctico | Reportes, partner, ETL/Airflow | TP-TC-* |
| Estratégico | KPIs, dashboard, OE→BI | TP-ES-* |
| Financiero transversal | Ledger, refund, payout | TP-FN-* |
| Datos vacíos | A0 | TP-A0-* |
| Datos masivos | A1 | TP-A1-* |
| Seguridad | RBAC, empresa | TP-SEC-* |

---

## 5. Criterios de entrada y salida

### Entrada (para empezar ejecución)

- [ ] Código en `main` alineado con remoto (incl. TA13 si aplica).  
- [ ] Docker Desktop estable; `docker compose up -d` healthy.  
- [ ] Backend `:8080/docs` 200; frontend `:4000` 200.  
- [ ] Pinot broker healthy; Kafka healthy (si no, auth/presence fallan).  
- [ ] Plan de pruebas leído por el equipo.

### Salida (plan “ejecutado”)

- [ ] ≥ 95% de casos **P0/P1** ejecutados con resultado PASS/FAIL/BLOCKED.  
- [ ] Defectos P0/P1 abiertos o cerrados documentados.  
- [ ] Evidencia: salida de suites + capturas de fallos.  
- [ ] Informe de ejecución (puede ser anexo GA16).

### Suspensión

Si Docker engine 500 / Kafka down / Pinot timeout global → marcar ambiente **BLOCKED**, no fingir FAIL de negocio.

---

## 6. Herramientas y suites existentes (reutilizar)

| Herramienta | Uso en este plan |
|-------------|------------------|
| `backend/tests/test_financial_hardening.py` | P0 financiero |
| `test_durable_ledger.py`, `test_financial_integrity.py` | Ledger |
| `test_audit_negatives.py`, `test_integration_flows.py` | Marketplace / integración |
| `test_rbac_permissions.py`, `test_verification_http_rbac.py` | RBAC FE/BE HTTP |
| `test_e2e_smoke_api.py` | OpenAPI |
| Playwright `audit-cierre`, `operativo`, `fase0-roles`, `fase-dinero-ledger`, `fase-payout-saas` | E2E |
| Airflow UI `:8081` + `run_informe_tradicional.py` | Táctico/estratégico tiempos |
| curl / DevTools Network | Validación FE↔BE |

Comandos de referencia:

```powershell
# Backend
cd backend
python tests/test_financial_hardening.py
python tests/test_durable_ledger.py
python tests/test_rbac_permissions.py
python tests/test_verification_http_rbac.py

# E2E (stack arriba)
cd e2e
npx playwright test audit-cierre --reporter=list
npx playwright test operativo --reporter=list

# Frontend build
cd frontend/videogames-dashboard
npm run build
```

---

## 7. Casos de prueba — OPERATIVO (FE + BE)

Cada caso indica **Frontend**, **Backend** y **datos**.

### TP-OP-01 — Registro de usuario
| | |
|--|--|
| **Prioridad** | P0 |
| **Frontend** | Modal Registrarse → mensaje éxito / sesión; navbar muestra usuario |
| **Backend** | `POST /auth/register` → 200/201 + token; fila en `fact_users` (eventual Pinot) |
| **A0** | PASS si crea primer usuario |
| **A1** | PASS si crea usuario único; email duplicado → 4xx |
| **Aceptación** | Token JWT usable en `/wallet` |

### TP-OP-02 — Login válido / inválido
| | |
|--|--|
| **Prioridad** | P0 |
| **Frontend** | Login OK → Store; password mala → error visible (no spinner infinito) |
| **Backend** | `POST /auth/login` 200 o 400; si Pinot down → 503 mensaje cuentas |
| **A0** | Sin usuarios → 400 (no 503 si Pinot up) |
| **A1** | Login admin/player existentes |
| **Aceptación** | No spinner eterno; Network muestra status real |

### TP-OP-03 — Home tienda / featured
| | |
|--|--|
| **Prioridad** | P0 |
| **Frontend** | `/store` muestra carrusel o empty state claro |
| **Backend** | `GET /store/featured` 200 + JSON array |
| **A0** | Array vacío o mensaje “sin juegos” (no crash) |
| **A1** | ≥ 1 juego; latencia &lt; 5s típica |
| **Nota** | Portadas RAWG pueden ser placeholder si RAWG caído — no es FAIL de catálogo |

### TP-OP-04 — Catálogo con filtros
| | |
|--|--|
| **Prioridad** | P0 |
| **Frontend** | `/store/catalog` lista juegos; filtros no rompen UI; mensaje timeout si &gt;45s |
| **Backend** | `GET /store/games?page=1&page_size=12` 200, `total` coherente |
| **A0** | total≈0, empty state |
| **A1** | total grande (cientos de miles); página 1 responde &lt; 3s ideal, &lt; 10s aceptable |
| **Aceptación** | FE y BE alineados (mismo total/page) |

### TP-OP-05 — Detalle de juego
| | |
|--|--|
| **Prioridad** | P1 |
| **Frontend** | Precio, botón carrito/wishlist visibles |
| **Backend** | `GET /store/games/{slug}` 200; 404 slug inexistente |
| **A0/A1** | Según existencia del slug |

### TP-OP-06 — Carrito
| | |
|--|--|
| **Prioridad** | P0 |
| **Frontend** | Add/remove; total visible |
| **Backend** | Endpoints cart (Kafka/Pinot) coherentes con UI |
| **A0** | Carrito vacío no error |
| **A1** | Varios ítems; no duplicar línea indebida |

### TP-OP-07 — Checkout con wallet
| | |
|--|--|
| **Prioridad** | P0 |
| **Frontend** | Pago → success / biblioteca |
| **Backend** | Checkout + `get_balance` SQLite; fulfill claim `fulfill_order_{id}` |
| **A0** | Saldo 0 → rechazo claro |
| **A1** | Compra OK; segunda misma orden no dobla fulfill |
| **Aceptación** | Ownership en library + un solo movimiento wallet por key |

### TP-OP-08 — Wallet topup / balance
| | |
|--|--|
| **Prioridad** | P0 |
| **Frontend** | `/my-wallet` muestra saldo |
| **Backend** | `GET /wallet` 401 sin token; topup exige Idempotency-Key |
| **A0** | Balance 0.00 |
| **A1** | Tras topup, FE = BE (SQLite SoT) |

### TP-OP-09 — Biblioteca / ownership
| | |
|--|--|
| **Prioridad** | P0 |
| **Frontend** | Juego comprado aparece |
| **Backend** | `GET /library` incluye product_id |
| **A0** | Lista vacía |
| **A1** | Múltiples compras |

### TP-OP-10 — Marketplace mint/list/buy
| | |
|--|--|
| **Prioridad** | P1 |
| **Frontend** | Flujo UI o API vía E2E |
| **Backend** | Ownership en `marketplace` durable SQLite; dinero vía wallet |
| **A0** | Sin listings → empty |
| **A1** | Doble buy mismo listing bloqueado; idempotency buy |
| **Suite** | `audit-cierre` test 5; `test_audit_negatives` |

### TP-OP-11 — Wishlist (si ruta activa)
| | |
|--|--|
| **Prioridad** | P2 |
| **Frontend** | Add/remove |
| **Backend** | Endpoints wishlist auth |
| **A0/A1** | Empty vs con ítems |

---

## 8. Casos — FINANCIERO / INTEGRIDAD (P0)

### TP-FN-01 — Claim fulfill idempotente
- BE: `try_claim(fulfill_order_*)` concurrente → 1 ganador.  
- Suite: `test_financial_hardening`.

### TP-FN-02 — Webhook process_once_async
- BE: evento duplicado no re-ejecuta handler.  
- Cableado en `checkout/router.py`.

### TP-FN-03 — Refund sin doble crédito
- BE: `refund_wallet_{purchase_id}` + claim; compra ajena 404.  
- FE: mensaje 409 si ya reembolsado.

### TP-FN-04 — Wallet sin key aleatoria
- BE: sin `idempotency_key` → ValueError/4xx.  
- Misma key dos veces → un solo crédito.

### TP-FN-05 — Payout key obligatoria
- BE: sin key/reference → error; sandbox_fail no dobla.

### TP-FN-06 — Pinot no decide balance wallet
- BE: `get_balance` = SQLite. Partner available balance puede ser Pinot (documentar PARCIAL, no FAIL falso).

---

## 9. Casos — TÁCTICO

### TP-TC-01 — Centro de reportes autenticado
| | |
|--|--|
| **Frontend** | `/reports` con admin/finance; player redirigido o 403 API |
| **Backend** | `GET /reports/catalog` 401 sin token; 403 player; 200 finance/admin |
| **A0** | Catálogo de reportes lista códigos (metadatos); datos pueden ir vacíos |
| **A1** | GM-C01…C09 con filas |

### TP-TC-02 — GM-C08 ventas diarias + filtros fecha
| | |
|--|--|
| **Frontend** | date_from / date_to cambian resultado |
| **Backend** | Fuente `report_kpi_ventas_diarias` |
| **A0** | Sin KPI → vacío o mensaje |
| **A1** | Tras DAG `gamemetrics_kpi_reportes`, hay filas |

### TP-TC-03 — GM-C09 resumen estudios
| | |
|--|--|
| **Frontend** | Tabla partners/KPIs |
| **Backend** | `report_kpi_partners_resumen` |
| **Comparar** | Tiempo vs informe tradicional (TA13) |

### TP-TC-04 — Partner dashboard own-only
| | |
|--|--|
| **Frontend** | `/my-partner` datos del publisher logueado |
| **Backend** | Build ajeno → 403 |
| **A0** | Sin partner → CTA registro |
| **A1** | Claims/juegos propios |

### TP-TC-05 — Admin claims / payouts
| | |
|--|--|
| **Frontend** | Panel admin |
| **Backend** | `require_roles admin`; finance.audit en endpoint audit |
| **Suite** | fase0-roles, audit-cierre 8–9 |

### TP-TC-06 — Airflow DAGs
| | |
|--|--|
| **UI** | `:8081` lista 4 DAGs; trigger manual bootstrap + kpi |
| **Aceptación** | Tasks success; duración registrada (orden de segundos en demo) |
| **A0** | KPI tables se crean (DDL) |
| **A1** | Load incremental no wipe ventas |

---

## 10. Casos — ESTRATÉGICO / BI

### TP-ES-01 — Dashboard admin GMV
- FE: `/` o admin dashboard (opsGuard).  
- BE: `/admin/dashboard` 200 admin; 403 player.  
- A0: ceros; A1: GMV &gt; 0 si hay ledger.

### TP-ES-02 — Mapa OE → informes visibles
- Verificar en UI que existen informes que cubren OE1–OE4 (catálogo, partners, ETL/Airflow, KPIs).  
- No leer documentos en video; sí navegar pantallas.

### TP-ES-03 — Benchmark tradicional vs pre-agregado
- Ejecutar `run_informe_tradicional.py` y task benchmark Airflow.  
- Registrar tiempos (evidencia TA13).  
- A1 obligatorio (con datos); A0 tiempos triviales pero sin crash.

---

## 11. Casos — SEGURIDAD / RBAC

### TP-SEC-01 — Empresa no pública
- Sin token → 401; player → 403; admin → 200.  
- FE: `/empresa` solo ops/admin.

### TP-SEC-02 — Matriz de roles (mínimo)
Probar contra API (y FE si aplica):

| Rol | reports | admin/dashboard | finance/audit | empresa.write |
|-----|---------|-----------------|---------------|---------------|
| player | 403 | 403 | 403 | 403 |
| finance | 200 | 403 | 200 | 403 |
| admin | 200 | 200 | 200 | 200 |
| publisher | 403 | 403 | 403 | 403 |

### TP-SEC-03 — Publisher isolation
- Publisher B no modifica recurso de A (builds).  
- Documentar si reports globales siguen siendo admin/finance only.

### TP-SEC-04 — Endpoints sensibles sin auth
- `/wallet`, `/marketplace/listings`, `/admin/*`, `/reports/*` → 401.

---

## 12. Escenario A0 — Base de datos vacía / mínima (exhaustivo)

**Preparación sugerida (controlada):**

1. Backup si hay datos valiosos.  
2. Usar scripts de wipe demo **solo en entorno local** (`etl/22_wipe_business_demo_data.py` o equivalente documentado).  
3. O stack nuevo sin seed de negocio.  
4. Mantener schemas Pinot creados (DDL) para no confundir “tabla ausente” con “vacío”.

| ID | Caso | FE esperado | BE esperado |
|----|------|-------------|-------------|
| TP-A0-01 | Featured vacío | Empty / sin crash | `[]` o lista vacía 200 |
| TP-A0-02 | Catálogo vacío | “No se encontraron juegos” | total=0 |
| TP-A0-03 | Login user inexistente | Error credenciales | 400 (no 500) |
| TP-A0-04 | Register primer usuario | Sesión OK | 201 + token |
| TP-A0-05 | Wallet nuevo | $0.00 | balance 0 |
| TP-A0-06 | Library vacía | Empty state | `[]` |
| TP-A0-07 | Marketplace sin items | Empty | 200 lista vacía |
| TP-A0-08 | Reportes KPI sin materializar | Tablas vacías / mensaje | 200 body vacío o ceros |
| TP-A0-09 | Admin GMV | Ceros / N/A | 200 sin excepción |
| TP-A0-10 | Airflow bootstrap DDL | — | Tables KPI created |
| TP-A0-11 | Checkout sin stock/catálogo | No compra fantasma | 4xx claro |
| TP-A0-12 | Refund sin purchases | Error | 404 |

**Criterio inteligente A0:** el sistema debe **degradar con gracia** (empty states, 4xx/403 claros), nunca 500 por “no hay filas”.

---

## 13. Escenario A1 — Miles / cientos de miles de datos (exhaustivo)

**Preparación:** stack con catálogo ETL cargado (p. ej. `total` ~900k en `/store/games`), partners/ledger sembrados, DAG KPI corrido.

| ID | Caso | FE | BE | Métrica |
|----|------|----|----|---------|
| TP-A1-01 | Catálogo page 1 | Lista visible &lt; 10s | 200, page_size=12 | Latencia p95 |
| TP-A1-02 | Catálogo page alta | No blank eterno | 200 o empty página | |
| TP-A1-03 | Filtro rating/precio | Resultados coherentes | Query Pinot OK | |
| TP-A1-04 | Búsqueda texto | Sin timeout 45s o mensaje timeout honesto | | |
| TP-A1-05 | Featured bajo carga | Carrusel OK | &lt; 3s | |
| TP-A1-06 | Compra concurrente misma orden | 1 ownership | 1 claim | |
| TP-A1-07 | Reportes con volumen | UI usable | Agregados KPI &lt; 2s | vs tradicional |
| TP-A1-08 | List partner ledger | Partner ve sus datos | | |
| TP-A1-09 | OpenAPI gen con muchos paths | `/docs` carga | | |
| TP-A1-10 | E2E audit-cierre completo | 9/9 | | Regresión |
| TP-A1-11 | Build Angular | Exit 0 | | |
| TP-A1-12 | Memoria Docker estable 30 min idle | No N/A total + Kafka down | Monitoreo | Riesgo infra |

**Criterio inteligente A1:** distinguir **lento aceptable** vs **timeout/roto**; anotar si fallo es Pinot/Docker, no lógica de negocio.

---

## 14. Validación cruzada Frontend ↔ Backend (obligatoria)

Para cada flujo P0, el ejecutor debe completar esta checklist:

1. Abrir DevTools → Network.  
2. Ejecutar acción UI.  
3. Anotar método, URL, status, tiempo.  
4. Comparar payload con lo mostrado en pantalla (saldo, total, nombre juego).  
5. Si UI OK pero API 4xx/5xx → **FAIL FE** (falsos positivos UI).  
6. Si API 200 pero UI vacía → **FAIL FE binding**.  
7. Si ambos fallan → **FAIL BE** (o ambiente).

Plantilla de evidencia por caso:

```
Caso: TP-OP-08
Fecha:
Ambiente: A0 / A1
FE: PASS/FAIL — captura
BE: PASS/FAIL — status + ms
Network: GET /wallet → 200, 45ms, balance=12.50
Notas:
```

---

## 15. Plan de ejecución sugerido (orden)

| Día / fase | Actividad |
|------------|-----------|
| 1 | Ambiente A2 up; smoke OpenAPI + featured + login register |
| 1 | Suites P0 financieras + RBAC HTTP |
| 2 | Playwright audit-cierre + operativo |
| 2 | Escenario A0 (wipe controlado) + 12 casos A0 |
| 3 | Escenario A1 catálogo masivo + reportes + Airflow KPI |
| 3 | Matriz seguridad roles |
| 4 | Triage defectos P0/P1 → fix → retest |
| 5 | (GA16) Mejoras de diseño UI según hallazgos visuales |
| 5 | Informe de ejecución + PDF actualización |

---

## 16. Gestión de defectos

| Severidad | Definición | SLA sugerido |
|-----------|------------|--------------|
| S1 | Dinero duplicado, auth roto global, data loss | Fix inmediato |
| S2 | Flujo core roto (compra, reportes admin) | Mismo ciclo |
| S3 | UX, placeholders, timeouts intermitentes infra | Documentar + fix si estable |
| S4 | Cosmético / fuera de alcance | Backlog |

Campos mínimos: ID, caso TP-*, severidad, FE/BE, ambiente A0/A1, pasos, esperado/obtenido, estado.

---

## 17. Criterios de aceptación del ítem “Plan de pruebas” (GA16)

El entregable de **plan** se considera completo si incluye:

- [x] Objetivo, alcance, estrategia  
- [x] Validación **frontend y backend** explícita  
- [x] Escenarios **BD vacía** y **miles de datos**  
- [x] Casos priorizados P0–P3 con aceptación  
- [x] Trazabilidad a operativo / táctico / estratégico  
- [x] Suites y comandos reales del repo  
- [x] Criterios entrada/salida y gestión de defectos  

La **ejecución** y la **mejora de diseño** son pasos siguientes del mismo GA16.

---

## 18. Riesgos conocidos (no marcar como bug de negocio sin evidencia)

1. Docker Desktop degradado tras idle (stats N/A, Kafka exit).  
2. RAWG caído → placeholders de portada.  
3. Pinot lag → login 503 o datos eventuales.  
4. Partner balance aún lee Pinot (PARCIAL SoT).  
5. UI dark puede chocar con rúbrica visual de videos (diseño).

---

## 19. Anexos — Inventario de suites

| Suite | Capa | Prioridad cobertura |
|-------|------|---------------------|
| test_financial_hardening | BE financiero | P0 |
| test_durable_ledger | BE ledger | P0 |
| test_financial_integrity | BE splits | P1 |
| test_audit_negatives | BE market/neg | P0 |
| test_integration_flows | BE integración | P0 |
| test_rbac_permissions | BE unit RBAC | P0 |
| test_verification_http_rbac | BE HTTP live | P0 |
| test_payout_fail_sandbox | BE payout | P1 |
| test_e2e_smoke_api | BE OpenAPI | P1 |
| Playwright audit-cierre | FE+API | P0 |
| Playwright operativo | FE | P0 |
| Playwright fase0-roles | FE/API roles | P1 |
| Playwright fase-dinero-ledger | FE/API $ | P0 |
| npm run build | FE compile | P1 |

---

## 20. Firma / control de cambios

| Versión | Fecha | Autor | Cambio |
|---------|-------|-------|--------|
| 1.0 | 2026-08-23 | GameMetrics / GA16 | Plan inicial exhaustivo FE/BE + A0/A1 |

---

*Documento generado para Construcción del Software — Gestión de Aula 16. Convertir a PDF para entrega.*
