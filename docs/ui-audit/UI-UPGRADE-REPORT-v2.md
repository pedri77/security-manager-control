# UI-UPGRADE-REPORT-v2 · security-manager-control

- **Fecha:** 28-11-2026 · **Rama:** `ui-upgrade-v1` sobre `e07ba69` (v0.9.2)
- **Skills:** `ui-upgrade-loop` v2 con la variante `ui-upgrade-loop-html-css` v2 · **Fases:** 4 a 6, iteración 1 de 3
- **Línea base:** [UI-UPGRADE-REPORT-v1](UI-UPGRADE-REPORT-v1.md) · **Evidencia:** `resultados-v1.json` y `resultados-v2.json`

## 1. Resultado: de 62 a 81,5 sobre 100

| Dominio | Peso | Antes | Después | Puntos | Qué cambió |
|---|---|---|---|---|---|
| Accesibilidad | 20 | 3,5 | 4,5 | 14 → 18 | 0 violaciones de axe (antes 112 por informe); tablas desplazables con teclado; foco propio |
| Jerarquía y layout | 15 | 3,5 | 4 | 10,5 → 12 | Índice con enlaces a las secciones |
| Consistencia de tokens | 15 | 2,5 | 4,5 | 7,5 → 13,5 | Ningún color literal fuera de `:root`; escalas de espaciado, radio y letra |
| Estados | 15 | 3 (parcial) | 3 (parcial) | 9 → 9 | Sin cambios: siguen sin probarse evaluaciones vacías o incompletas |
| Responsive | 10 | 1,5 | 4 | 3 → 8 | Ninguna página desborda a 375, 768 ni 1.280 px; panel apaisado al imprimir |
| Tipografía y contenido | 10 | 3 | 4 | 6 → 8 | Cifras y fechas sin partir; estados legibles |
| Feedback y motion | 10 | 3,5 | 4 | 7 → 8 | Estilo de enlaces y de foco |
| Rendimiento percibido | 5 | 5 | 5 | 5 → 5 | Sin cambios |

**Condición de salida: no alcanzada.** Hay 0 bloqueantes y 0 violaciones automáticas, pero la nota queda en 81,5 (umbral 85) y la mejora en 19,5 puntos (umbral 20). Lo que falta es el dominio Estados, que no se ha podido puntuar entero. La nota la pone quien ha hecho los cambios.

## 2. Hallazgos del informe v1

| ID | Estado | Nota |
|---|---|---|
| B-01 Contraste de la etiqueta P2 | Resuelto | `#c2410c`, 5,18:1 |
| B-02 El panel desborda la página | Resuelto | Contenedor con scroll propio y ancho máximo de 1.600 px |
| B-03 Tablas del informe en móvil | Resuelto | El mismo contenedor, en las 14 tablas |
| A-01 Panel cortado en A4 vertical | Resuelto | Se imprime apaisado y cabe en una página |
| A-02 Cifras y fechas partidas | Resuelto | |
| A-03 Identificadores internos | Resuelto en parte | Estados de controles y acciones. `TRANSVERSAL` y `RED` siguen igual: son nombres de marco que usa también la CLI |
| A-04 Informe sin índice | Resuelto | Con tres o más secciones |
| M-01 Barra ámbar poco visible | Resuelto | Borde de 3:1 en el carril |
| M-02 Formato de número y fecha | Sin cambios | Pasar a «23,3 %» y «2 nov 2026» es una decisión de producto |
| M-03, M-04 Literales | Resuelto | |
| M-05 Enlaces y foco | Resuelto | |
| M-06 Avisos sin fondo al imprimir | Sin cambios | Conservan el borde de color, que basta para distinguirlos |

**Encontrado durante la verificación:** al imprimir, el semáforo del panel quedaba en texto blanco sobre blanco. Ya estaba así antes de esta rama; corregido.

## 3. Cambios por commit

| Commit | Lote | Archivos |
|---|---|---|
| `fix(report): contraste de la etiqueta P2 y tablas que no desbordan la página` | 1 | `report_html.py`, `dashboard.py` |
| `refactor(report): colores, espaciado, radios y letra en variables CSS` | 2 | `report_html.py`, `dashboard.py` |
| `fix(dashboard): el panel de clientes usa el ancho disponible y se imprime apaisado` | 3 | `dashboard.py` |
| `fix(report): cifras y fechas sin partir, y estados legibles` | 4 | `report_html.py`, `dashboard.py` |
| `feat(report): índice con enlaces a las secciones del informe` | 5 | `report_html.py`, 4 archivos de pruebas, `README.md` |
| `fix(report): estilo de enlaces y foco, barras visibles y semáforo impreso` | 6 | `report_html.py`, `dashboard.py` |

## 4. A revisar con cuidado

1. **Relajación de una comprobación de seguridad.** Tres pruebas exigían que todo `href` empezara por `https://`. El índice añade enlaces `#sec-N`, así que ahora admiten además ese patrón exacto. Las anclas las genera el código, nunca los datos, y la prueba de `javascript:` sigue en pie. Va en su propio commit (lote 5) para poder revertirlo sin tocar el resto.
2. **Cada tabla recibe el foco.** Sin JavaScript no se puede saber si una tabla desborda, así que todas son una parada de tabulador: 14 en un informe. Es el precio de poder desplazarlas con el teclado.
3. **Cifra de pruebas del README.** Pasa de 800 a 807 porque una prueba del proyecto lo exige.
4. **Mensajes de commit.** Siguen el formato convencional que usa `release-please`; el lote 5 es `feat` y generará versión menor.

## 5. Pendiente para la iteración 2

| Prioridad | Qué | Por qué |
|---|---|---|
| Alta | Generar y revisar una evaluación vacía, un cliente sin marcos, textos muy largos y el informe con todos los módulos opcionales | Es lo que falta para puntuar Estados y llegar a 85 |
| Media | En el panel, el semáforo es la última de 17 columnas y a 1.280 px queda fuera de la vista hasta desplazar | Es el dato más importante de la fila; moverlo al principio cambia el orden de columnas |
| Media | Formato de número y fecha en español | Decisión de producto |
| Baja | `soa.py` y `visor.py` tienen su propio CSS y no usan estas variables | Fuera del alcance de esta pasada |

## 6. Qué se verificó y qué no

| Verificado | No verificado |
|---|---|
| `pytest`: 1.719 correctas (1.712 antes más 7 nuevas) y `smc validate` | Lector de pantalla |
| axe-core en las 4 vistas a 375, 768 y 1.280 px: 0 violaciones | Firefox y Safari, en pantalla y al imprimir |
| Sin desborde de página en ningún ancho | Evaluaciones distintas de los dos ejemplos |
| PDF: panel en una página A4 apaisada con el semáforo en color; informe en 12 páginas | Informe con pentest, purple team, IA y PMO |
| Foco visible y ancla del índice | Declaración de aplicabilidad (`soa.py`) y visor 3D |
