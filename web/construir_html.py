"""Genera DataLab.html: un solo archivo con una pestaña por documento de la iniciativa."""

import argparse
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import markdown

RAIZ = Path(__file__).resolve().parent.parent
MARCA_DIST = Path(r"C:\Users\jmart\Documents\Proyectos\JuanFeDS\centro_control\marca\dist")
SALIDA = RAIZ / "salida" / "DataLab.html"
SALIDA_MORADO = RAIZ / "salida" / "DataLab-morado.html"
HUE_MARCA = 295
HUE_SENAL = 335
SENAL_LIMA = """
:root, [data-theme='light'] {
  --marca-senal-relleno: oklch(0.88 0.19 118);
  --marca-senal-sobre-relleno: oklch(0.22 0.04 295);
  --marca-senal-fuerte: oklch(0.88 0.19 118);
  --marca-senal-sobre-fuerte: oklch(0.22 0.04 295);
  --marca-senal-texto-grande: oklch(0.5 0.13 125);
  --marca-senal-suave: oklch(0.95 0.07 118);
  --marca-senal-sobre-suave: oklch(0.38 0.1 125);
  --marca-senal-medio: oklch(0.6 0.16 125);
  --marca-senal-sobre-ancla: oklch(0.9 0.19 118);
}
.dark, [data-theme='dark'] {
  --marca-senal-relleno: oklch(0.88 0.19 118);
  --marca-senal-sobre-relleno: oklch(0.22 0.04 295);
  --marca-senal-fuerte: oklch(0.88 0.19 118);
  --marca-senal-sobre-fuerte: oklch(0.22 0.04 295);
  --marca-senal-texto-grande: oklch(0.88 0.19 118);
  --marca-senal-suave: oklch(0.3 0.07 125);
  --marca-senal-sobre-suave: oklch(0.9 0.15 118);
  --marca-senal-medio: oklch(0.88 0.19 118);
  --marca-senal-sobre-ancla: oklch(0.9 0.19 118);
}
"""
EXTENSIONES = ["tables", "toc", "fenced_code", "sane_lists", "attr_list"]


@dataclass(frozen=True)
class Pestana:
    """Una pestaña del documento y el archivo Markdown del que sale."""

    identificador: str
    titulo: str
    rotulo: str
    archivo: Path
    nombre: str
    descripcion: str
    resultado: str
    tono: str = ""


PESTANAS = [
    Pestana(
        "trainapp", "Trainapp", "Diagnóstico", RAIZ / "contenido" / "diagnosticos" / "trainapp-2026-12-21.md",
        "Trainapp (Vértice)",
        "Qué tan lista está hoy, qué falta para el primer cliente y qué deuda técnica pesa.",
        "Sirve para un piloto pequeño. La venta abierta espera a cerrar seguridad, legal, respaldo y alertas.",
        "--marca-estado-aviso",
    ),
    Pestana(
        "camiones", "Camiones", "RFC", RAIZ / "contenido" / "camiones" / "RFC-001-camiones.md",
        "Camiones",
        "Producto de gestión y facturación para dueños de 1 a 15 camiones en Colombia.",
        "El núcleo de la idea ya existe en el mercado. El plan propone validar con un piloto qué lo diferenciaría.",
    ),
    Pestana(
        "worker", "Worker", "Diagnóstico", RAIZ / "contenido" / "diagnosticos" / "worker-2026-12-22.md",
        "Worker (fábrica de apps)",
        "El sistema que construye las apps con agentes, evaluado como motor general.",
        "Entrega mucho, pero hoy no sirve tal cual como motor general: seguridad y mantenimiento son sus puntos débiles.",
        "--marca-estado-aviso",
    ),
    Pestana(
        "sistema", "Sistema de diagnóstico", "Borrador", RAIZ / "contenido" / "diagnosticos" / "sistema.md",
        "Sistema de diagnóstico",
        "Método reutilizable para evaluar cualquier app.",
        "Un plano técnico con rúbricas y un plano de negocio con un semáforo de 10 compuertas de venta.",
        "--marca-borde-fuerte",
    ),
]


def pestanas_disponibles() -> list[Pestana]:
    """Devuelve las pestañas cuyo documento ya existe."""
    return [pestana for pestana in PESTANAS if pestana.archivo.exists()]


def leer(ruta: Path) -> str:
    """Lee un archivo de texto en UTF-8."""
    return ruta.read_text(encoding="utf-8")


def limpiar_marcas(texto: str) -> str:
    """Quita la leyenda de fuentes y las marcas [V], [S] y [N]; en celdas solo con [N] deja un aviso."""
    aviso = '<span class="sin-verificar">sin verificar</span>'
    texto = re.sub(r"## Cómo leer las marcas.*?\n---\n", "", texto, flags=re.S)
    texto = re.sub(r"\|\s*\[N\]\s*\|", f"| {aviso} |", texto)
    texto = re.sub(r"\|\s*\[N\];\s*", "| ", texto)
    texto = re.sub(r"\*\*\[N\]\.\*\*\s*", "", texto)
    texto = re.sub(r"\s*\*\*\[[VSN]\](?:/\[[VSN]\])*\*\*", "", texto)
    return re.sub(r"\s*\[[VSN]\](?:/\[[VSN]\])*", "", texto)


def separar_titulo(texto: str) -> tuple[str, str]:
    """Devuelve el primer encabezado de nivel 1 y el resto del texto."""
    coincidencia = re.match(r"\s*#\s+(.+?)\s*\n", texto)
    if not coincidencia:
        return "", texto
    return coincidencia.group(1), texto[coincidencia.end():]


def convertir(texto: str) -> tuple[str, list[dict]]:
    """Convierte Markdown a HTML y devuelve también los encabezados de nivel 2."""
    conversor = markdown.Markdown(extensions=EXTENSIONES)
    cuerpo = conversor.convert(texto)
    cuerpo = re.sub(r'<pre><code class="language-mermaid">(.*?)</code></pre>', r'<pre class="mermaid">\1</pre>', cuerpo, flags=re.S)
    cuerpo = re.sub(r"<table>.*?</table>", lambda tabla: f'<div class="tabla">{tabla.group(0)}</div>', cuerpo, flags=re.S)
    encabezados = [
        item
        for raiz in conversor.toc_tokens
        for item in (raiz["children"] if raiz["level"] == 1 else [raiz])
        if item["level"] == 2
    ]
    return cuerpo, encabezados


def construir_panel(pestana: Pestana) -> str:
    """Arma el panel de una pestaña con su cabecera, índice y cuerpo."""
    titulo, texto = separar_titulo(limpiar_marcas(leer(pestana.archivo)))
    cuerpo, encabezados = convertir(texto)
    indice = "".join(f'<a href="#{item["id"]}" data-salto>{item["name"]}</a>' for item in encabezados)
    return f"""
<main id="{pestana.identificador}" class="panel" role="tabpanel" hidden>
  <div class="m-ancho documento">
    <div class="documento__cabecera">
      <span class="m-rotulo">{pestana.rotulo}</span>
      <h1>{titulo or pestana.titulo}</h1>
    </div>
    <nav class="indice" aria-label="En esta página"><span class="m-rotulo">En esta página</span>{indice}</nav>
    <article class="prosa">{cuerpo}</article>
  </div>
</main>"""


def a_paleta_morada(css: str) -> str:
    """Desplaza los matices azules de la marca a morado; la señal se redefine aparte en SENAL_LIMA."""

    def desplazar(coincidencia: re.Match) -> str:
        luminosidad, croma, matiz = coincidencia.groups()
        valor = float(matiz)
        if 255 <= valor <= 270:
            valor = HUE_MARCA
        elif 300 <= valor <= 310:
            valor = HUE_SENAL
        return f"oklch({luminosidad} {croma} {valor})"

    return re.sub(r"oklch\(([\d.]+) ([\d.]+) ([\d.]+)\)", desplazar, css)


def construir_tarjetas() -> str:
    """Arma las tarjetas de la portada, una por pestaña disponible."""
    tarjetas = []
    for pestana in pestanas_disponibles():
        tono = f' style="--m-tono:var({pestana.tono})"' if pestana.tono else ""
        tarjetas.append(
            f'<button class="m-tarjeta m-tarjeta--clicable" data-ir="{pestana.identificador}" type="button">'
            f'<div class="m-tarjeta__meta"><span class="m-pildora"{tono}>{pestana.rotulo}</span></div>'
            f'<div class="m-tarjeta__titulo">{pestana.nombre}</div>'
            f'<div class="m-tarjeta__texto">{pestana.descripcion}</div>'
            f'<div class="m-tarjeta__destacado"><b>Resultado</b>{pestana.resultado}</div>'
            "</button>"
        )
    return "".join(tarjetas)


def construir_pagina(morado: bool = False) -> str:
    """Ensambla la plantilla, los estilos de la marca y los paneles."""
    estilos_marca = leer(MARCA_DIST / "marca.css")
    if morado:
        estilos_marca = a_paleta_morada(estilos_marca) + SENAL_LIMA
    reemplazos = {
        "{{MARCA_CSS}}": estilos_marca,
        "{{MARCA_COMPONENTES_CSS}}": leer(MARCA_DIST / "marca-componentes.css"),
        "{{ESTILO_CSS}}": leer(RAIZ / "web" / "estilo.css"),
        "{{SCRIPT_JS}}": leer(RAIZ / "web" / "script.js"),
        "{{PESTANAS}}": '<button class="m-pestana" data-pestana="inicio" aria-selected="true">Inicio</button>'
        + "".join(
            f'<button class="m-pestana" data-pestana="{p.identificador}" aria-selected="false">{p.titulo}</button>'
            for p in pestanas_disponibles()
        ),
        "{{TARJETAS}}": construir_tarjetas(),
        "{{PANELES}}": "".join(construir_panel(p) for p in pestanas_disponibles()),
        "{{FECHA}}": date.today().isoformat(),
    }
    pagina = leer(RAIZ / "web" / "plantilla.html")
    for marcador, valor in reemplazos.items():
        pagina = pagina.replace(marcador, valor)
    return pagina


def main() -> None:
    """Escribe DataLab.html, o la variante morada con --morado, en salida/."""
    analizador = argparse.ArgumentParser()
    analizador.add_argument("--morado", action="store_true", help="genera DataLab-morado.html")
    argumentos = analizador.parse_args()
    destino = SALIDA_MORADO if argumentos.morado else SALIDA
    destino.write_text(construir_pagina(morado=argumentos.morado), encoding="utf-8")
    print(f"Generado {destino}")


if __name__ == "__main__":
    main()
