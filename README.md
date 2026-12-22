# DataLab

Laboratorio de apps. Reúne los proyectos en curso y el método con el que se diagnostican.

## Contenido

| Documento | Qué es |
|---|---|
| `contenido/diagnosticos/trainapp-2026-12-21.md` | Diagnóstico técnico y de negocio de Trainapp (Vértice) |
| `contenido/diagnosticos/worker-2026-12-22.md` | Diagnóstico del worker que construye las apps, visto como motor general |
| `contenido/diagnosticos/sistema.md` | Sistema de diagnóstico de aplicaciones (borrador) |
| `contenido/camiones/RFC-001-camiones.md` | Plan inicial de un producto de gestión y facturación para dueños de camiones |

## Estructura

- `contenido/`: los documentos en Markdown, que son la fuente.
- `web/`: plantilla, estilos y script de la página, y `construir_html.py`, que la genera.
- `salida/`: el HTML generado (`DataLab.html` y la variante `DataLab-morado.html`).
- `MISIONES.md`: foco activo.

## Generar el HTML

```
python web/construir_html.py            # salida/DataLab.html
python web/construir_html.py --morado   # salida/DataLab-morado.html
```

Requiere Python con el paquete `markdown`. Los estilos de marca se leen de la ruta definida en `MARCA_DIST`, dentro del script.
