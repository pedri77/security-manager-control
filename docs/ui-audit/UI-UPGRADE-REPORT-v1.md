# UI-UPGRADE-REPORT-v1 · security-manager-control

- **Fecha:** 28-11-2026 · **Commit:** `e07ba69` (v0.9.2)
- **Skills:** `ui-upgrade-loop` v2 con la variante `ui-upgrade-loop-html-css` v1 · **Fases:** 0 a 3 (sin cambios en el código)
- **Objetivo de esta pasada:** validar la variante en un segundo proyecto sin framework

## 1. Alcance y stack

| | |
|---|---|
| Stack | HTML estático generado desde Python. El CSS (2 KB) es una cadena en `smc/report_html.py` (`CSS`) más `EXTRA_CSS` en `smc/dashboard.py`; va incrustado en cada página |
| Vistas | 4: panel de clientes, informe por cliente (desde el panel y suelto) y madurez MITRE, generadas con los ejemplos del repositorio |
| Interacción | Solo enlaces; sin formularios ni JavaScript |
| Salidas | Pantalla e impresión a PDF (`@media print`) |
| Contrato de tokens | Parcial: 7 variables de color en `:root`. Sin modo oscuro |

## 2. Puntuación de línea base: 62 / 100

| Dominio | Peso | Nota | Puntos | Evidencia principal |
|---|---|---|---|---|
| Accesibilidad | 20 | 3,5 | 14 | 112 etiquetas P2 por informe con contraste 3,08:1 |
| Jerarquía y layout | 15 | 3,5 | 10,5 | Resumen ejecutivo arriba; informe de 9.500 px sin índice |
| Consistencia de tokens | 15 | 2,5 | 7,5 | 6 colores, 11 espaciados, 3 radios y 6 tamaños de letra como literales |
| Estados | 15 | 3 (parcial) | 9 | Solo se vieron los dos ejemplos; sin probar evaluación vacía ni sin datos |
| Responsive | 10 | 1,5 | 3 | El panel desborda la página a cualquier ancho, también a 1.280 px |
| Tipografía y contenido | 10 | 3 | 6 | Cifras y fechas partidas en dos líneas; identificadores internos a la vista |
| Feedback y motion | 10 | 3,5 | 7 | Documento estático; enlaces con el estilo por defecto del navegador |
| Rendimiento percibido | 5 | 5 | 5 | Un archivo de 32 KB sin recursos externos |

## 3. Hallazgos

### Bloqueantes

| ID | Hallazgo | Dónde | Evidencia |
|---|---|---|---|
| B-01 | Etiqueta P2: texto blanco sobre `#ef6c00`, 3,08:1 a 12 px (se exige 4,5:1) | `.P2` en `report_html.py` | axe `color-contrast`, 112 nodos por informe |
| B-02 | El panel de clientes desborda la página: 1.550 px en un viewport de 1.280 y 1.410 en 375. La tabla de 17 columnas está en un contenedor de 1.000 px sin scroll propio | `.smc{max-width:1000px}` | `MAIN.smc 1410/1000` |
| B-03 | En el informe, 12 de 14 tablas son más anchas que una pantalla de 375 px y arrastran toda la página (624 px) | `.smc table` | medición de desborde |

### Altos

| ID | Hallazgo |
|---|---|
| A-01 | El panel tampoco cabe impreso en A4 vertical (1.386 px en 794): las columnas de la derecha, semáforo incluido, se cortan |
| A-02 | Cifras y fechas se parten: «23.3» y «%» en líneas distintas, «2026-11-» y «02» |
| A-03 | Identificadores internos en la interfaz: `no_implementado`, `TRANSVERSAL`, `RED` |
| A-04 | El informe ocupa 9.500 px (12 páginas en PDF) sin índice ni enlaces a las secciones |

### Medios

| ID | Hallazgo |
|---|---|
| M-01 | Barra ámbar `#f9a825` sobre `#e8ebf0`: 1,65:1. El dato está también en cifra, así que no bloquea, pero la barra apenas se ve |
| M-02 | Separador decimal con punto («23.3 %») y fechas ISO en un documento en español para dirección |
| M-03 | Colores fuera de variables: `#fff` (4 veces), `#e8ebf0`, `#fff8e1`, `#fdecea`, `#ef6c00` |
| M-04 | Tamaño de tabla de 13,5 px y etiquetas de 12 px sin escala |
| M-05 | Sin estilo propio para enlaces ni para el foco |
| M-06 | Al imprimir sin fondos, los avisos pierden su color y solo queda el borde |

### Lo que ya está bien

- Texto principal 14,47:1 y secundario 5,48:1.
- El semáforo lleva texto («Rojo») además de color; la variante ámbar usa texto oscuro.
- Reglas de impresión: sin cortes dentro de tablas y barras con color exacto.
- `lang="es"`, un solo `h1`, cabeceras de tabla con `thead`.

## 4. Plan priorizado

| Lote | Contenido | Hallazgos | Archivos |
|---|---|---|---|
| 1. Accesibilidad | Oscurecer P2 hasta 4,5:1; envolver cada tabla en un contenedor con scroll enfocable | B-01, B-02, B-03 | `report_html.py`, `dashboard.py` |
| 2. Tokens | Colores sueltos a variables; escalas de espaciado, radio y letra | M-03, M-04 | `report_html.py` |
| 3. Panel | Ancho propio para el panel; orientación horizontal al imprimir (`@page`) | A-01 | `dashboard.py` |
| 4. Contenido | Sin salto entre cifra y unidad; etiquetas legibles para estados y marcos; formato numérico y de fecha en español | A-02, A-03, M-02 | `report_html.py`, `dashboard.py` |
| 5. Navegación | Índice con enlaces a secciones al inicio del informe | A-04 | `report_html.py` |
| 6. Pulido | Estilo de enlaces y foco; barra ámbar visible; avisos legibles sin fondo | M-01, M-05, M-06 | `report_html.py` |

El lote 4 cambia textos que comprueban las pruebas (`tests/test_report_html.py`, 800 pruebas en total): hay que actualizarlas en el mismo commit. El lote 5 añade estructura al informe y necesita confirmación.

**Previsión por dominio** (solo lo que tocan los lotes 1 a 4): Accesibilidad 3,5 → 4,5; Tokens 2,5 → 4; Responsive 1,5 → 4; Tipografía 3 → 4. Total estimado: 79. Para pasar de 85 hacen falta también el lote 5 y verificar los estados.

## 5. Qué se verificó y qué no

| Verificado | No verificado |
|---|---|
| 4 vistas a 375, 768 y 1.280 px | Evaluación vacía, cliente sin marcos, textos muy largos |
| axe-core (WCAG A y AA) en las 4 vistas | Informe con todos los módulos opcionales (pentest, IA, PMO) |
| Contraste de los 12 pares de color del CSS | Lector de pantalla |
| Desborde en pantalla y en A4 vertical | Impresión real desde Chrome, Firefox y Safari |
| Generación de PDF (12 páginas) | Las 800 pruebas del proyecto (no se ha cambiado código) |
