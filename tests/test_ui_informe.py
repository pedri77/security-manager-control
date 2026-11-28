"""Contrato de interfaz del informe y del panel: contraste, tablas, índice y contenido legible."""
import re
from datetime import date
from pathlib import Path

from smc.dashboard import EXTRA_CSS, generar
from smc.report_html import CSS, _est, _indice, _td, run_html

EJEMPLOS = Path(__file__).resolve().parent.parent / "assessments" / "examples"
AYTO = EJEMPLOS / "ejemplo-ayuntamiento.yaml"
HOY = date(2026, 11, 28)


def _lum(h: str) -> float:
    h = h.lstrip("#")
    h = "".join(c * 2 for c in h) if len(h) == 3 else h
    canales = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in canales]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def _contraste(a: str, b: str) -> float:
    x, y = sorted((_lum(a), _lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def _vars() -> dict[str, str]:
    return dict(re.findall(r"(--[a-z0-9-]+):(#[0-9a-fA-F]{3,6})", CSS))


def test_texto_sobre_etiquetas_y_fondos_cumple_aa():
    v = _vars()
    pares = [("--on-color", "--bad"), ("--on-color", "--p2"), ("--on-color", "--mut"), ("--on-color", "--ok"),
             ("--ink", "--mid"), ("--ink", "--bg"), ("--mut", "--bg"), ("--mut", "--surface"),
             ("--link", "--surface"), ("--link", "--bg"), ("--bad", "--surface")]
    malos = [(a, b, round(_contraste(v[a], v[b]), 2)) for a, b in pares if _contraste(v[a], v[b]) < 4.5]
    assert not malos, malos


def test_sin_colores_literales_fuera_de_root():
    for css in (CSS, EXTRA_CSS):
        cuerpo = re.sub(r":root\{[^}]*\}", "", css)
        assert not re.findall(r"#[0-9a-fA-F]{3,8}\b", cuerpo)


def test_cada_tabla_va_en_un_contenedor_con_scroll_y_foco(tmp_path):
    html = run_html(AYTO, HOY)
    assert html.count("<table") > 5
    assert html.count("<table") == html.count('<div class="tabla" tabindex="0" role="region" aria-label="Tabla: ')
    res = generar(EJEMPLOS, tmp_path / "panel", HOY)
    idx = (tmp_path / "panel" / "index.html").read_text(encoding="utf-8")
    assert res.filas and idx.count("<table") == idx.count('<div class="tabla"') == 1
    assert '<main class="smc ancho">' in idx and "@page apaisada{size:A4 landscape" in idx


def test_cifras_y_fechas_no_se_parten():
    assert _td("23.3 %") == '<td class="nw">23.3 %</td>'
    assert _td("2.38 / 5") == '<td class="nw">2.38 / 5</td>'
    assert _td("2026-11-02") == '<td class="nw">2026-11-02</td>'
    assert _td("—") == "<td>—</td>"
    assert _td("Continuidad de negocio") == "<td>Continuidad de negocio</td>"


def test_estados_legibles_y_escapados():
    assert _est("no_implementado") == "No implementado"
    assert _est("parcial") == "Parcial"
    assert _est(None) == ""
    assert "<" not in _est("<b>x_y</b>")
    html = run_html(AYTO, HOY)
    assert "No implementado" in html and ">no_implementado<" not in html


def test_indice_enlaza_cada_seccion():
    html = run_html(AYTO, HOY)
    ids = re.findall(r'<h2 id="(sec-\d+)">', html)
    enlaces = re.findall(r'<a href="#(sec-\d+)">', html)
    assert len(ids) >= 3 and ids == enlaces
    assert '<nav class="indice" aria-label="Índice del informe">' in html


def test_indice_no_aparece_con_pocas_secciones_y_no_inventa_html():
    indice, cuerpo = _indice("<h2>Uno</h2><p>x</p><h2>Dos</h2>")
    assert indice == "" and 'id="sec-2"' in cuerpo
    indice, _ = _indice("<h2>A &amp; B</h2><h2>C <code>d</code></h2><h2>E</h2>")
    assert "A &amp; B" in indice and "<code>" not in indice


def test_indice_no_reintroduce_html_escapado():
    """SMC-013 T1: un título con marcado escapado sigue escapado en el índice."""
    malo = "&lt;img src=x onerror=alert(1)&gt; &quot;x&quot;"
    indice, cuerpo = _indice(f"<h2>{malo}</h2><h2>B</h2><h2>C</h2>")
    assert malo in indice and "<img" not in indice and "<img" not in cuerpo
    assert re.findall(r'href="([^"]*)"', indice) == ["#sec-1", "#sec-2", "#sec-3"]


def test_anclas_solo_salen_del_contador():
    """SMC-013 T2: ningún texto del título llega al href ni al id; solo el número de orden."""
    indice, cuerpo = _indice('<h2>javascript:alert(1)</h2><h2>" onclick="x</h2><h2>#sec-99</h2>')
    assert re.findall(r'href="([^"]*)"', indice) == ["#sec-1", "#sec-2", "#sec-3"]
    assert re.findall(r'<h2 id="([^"]*)">', cuerpo) == ["sec-1", "sec-2", "sec-3"]


def test_nombre_de_la_tabla_va_escapado():
    """SMC-013 T3: las cabeceras pasan por escape antes de llegar al atributo aria-label."""
    from smc.report_html import _envolver
    html = _envolver("<table></table>", ['<b>"x" onfocus="y'])
    assert "<b>" not in html and 'onfocus="y' not in html and "&quot;" in html
    assert html.count('aria-label="') == 1 and html.endswith("<table></table></div>")


def test_patrones_no_se_disparan_con_entradas_grandes():
    """SMC-013 T5: índice y celdas con entradas largas terminan y dan el resultado esperado."""
    indice, cuerpo = _indice("".join(f"<h2>S{i}</h2>" for i in range(3000)))
    assert indice.count("<li>") == 3000 and 'id="sec-3000"' in cuerpo
    assert _td("1" * 200000 + " x") .startswith("<td>") and _td("9" * 200000).startswith('<td class="nw">')
