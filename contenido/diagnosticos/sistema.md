# Sistema de diagnóstico de aplicaciones — borrador v0.1 (DataLab)

Nace de hacer el diagnóstico de Trainapp. Todo lo que sigue sale de qué sirvió y qué falló ahí, no de teoría. Parte de una rúbrica técnica ponderada ya usada y le añade lo que le faltó: un plano de negocio, una regla de vigencia de la evidencia y una compuerta de secretos.

## 1. Qué aprendimos de Trainapp

### Lo que fue útil

| Qué | Por qué sirvió |
|---|---|
| **Ejecutar las pruebas, no suponerlas** | Pasaron de «no verificado» a 2.644/2.649, y el análisis de los 5 fallos (4 frágiles, 1 borde real de reloj) dio hallazgos accionables. Sin ejecutar habría habido 175 archivos «que existen» y nada más |
| **Nota con topes** (secreto o vulnerabilidad crítica ⇒ máximo 5) | Impide que una app con la llave de la base expuesta saque 7 por tener buena arquitectura. El tope fue lo más comunicativo del informe |
| **Rúbrica con anclas (3/5/7/9)** | Permitió defender cada puntaje y repetirlo en otra fecha |
| **Tabla «Cómo mejorar → efecto en el puntaje»** | Convierte el informe en lista de trabajo; el dueño ve que +1 sale de «subir Next» |
| **Evidencia automática barata**: `npm audit`, tamaño de archivos (`archivos_mas_largos`), conteo de archivos de prueba, ausencia de CI, `git log` convencional | Tardan segundos, son reproducibles y encontraron las 3 pantallas de 3.000–6.500 líneas y el 44 % de commits |
| **Leer los contratos propios del equipo** (`docs/flows`, `docs/produccion`) | Ahí estaban los bloqueantes de verdad (Términos sin publicar, sin respaldo automático, crons sin programar). Ningún escáner los ve |
| **`npm audit` con el detalle de rangos** | Mostró que Next 14.2.35 existe y cierra el *bypass* de middleware, pero no las críticas de RCE (rango ≤15.5.27): cambió el orden de las acciones |
| **Una nota por plano y semáforo para el negocio** | El negocio no tiene una nota numérica honesta; un semáforo por compuerta se defiende solo |

### Lo que falló o engañó

| Qué | Lección |
|---|---|
| **Primer informe sobre la rama equivocada** (`main`, 724 commits atrás, SQLite sin auth) | Obligatorio: `git fetch`, comparar ramas y registrar rama + commit. Ya está en el paso 0 de la skill; mantener |
| **El recolector no vio un secreto real y dio 10 falsos positivos** | El patrón de «credencial asignada» marca tokens de invitación y plantillas; no lee `AGENTS.md`/docs/`.md` buscando cadenas de conexión. Hay que buscar a mano URIs con contraseña en docs y revisar cada hallazgo |
| **`recolectar.py` no mide nada del negocio** | Cobro, legal, respaldo, soporte y demanda eran los bloqueantes reales y quedaron fuera de la rúbrica |
| **Marcas TODO falsas** (19; casi todas eran un enum o la palabra «todo») | Ajustar la búsqueda a comentarios, no a cadenas |
| **Pruebas con base**: sin Docker, hubo que usar `embedded-postgres` con UTF8; 4 pruebas fallan en paralelo por contar filas globales | Documentar el procedimiento de arranque; correr en aislado lo que falle antes de concluir |
| **Verificar con fuentes oficiales lo que el escáner infiere** | `npm audit` listó un aviso «crítico» de middleware que las páginas oficiales de Next no confirman (allí figura como moderado y en otras versiones), y un aviso «en servidores con Windows» que no existe en ellas. Regla: toda afirmación sobre una vulnerabilidad cita el aviso oficial o se marca como derivada de la herramienta |
| **Leer las normas y no resumirlas de memoria** | Ley 1581 y Circular 005 de 2017 se pudieron leer en copias oficiales alternativas cuando el sitio principal no respondía; el decreto de registro no. Cada exigencia lleva su artículo y lo no leído queda como tarea |
| **Clasificar pendientes por muestra y criterio** | Los 950 pendientes de producción no se pueden priorizar contando palabras clave: una muestra leída a mano dio la proporción por tipo (bloqueante, despliegue, mejora, informativo) |
| **Estado «Hecho» tomado del equipo** | Sirve como mapa, no como prueba: el mapa de flujos tenía hallazgos viejos que dieron respuestas equivocadas. Citar siempre como «declarado» salvo que se ejecute |
| **Informes sobre la misma app con notas distintas** (4,2 vs 5,0) | Sin regla de vigencia, el lector no sabe cuál manda. Cada informe nuevo dice qué reemplaza |
| **Rúbricas aplicadas a un pipeline** (el worker de agentes) | `calificar.py` es para apps; el worker se calificó por criterio propio sin nota global. Una rúbrica distinta para «procesos de desarrollo» sería reutilizable |

## 2. Principios

1. **Evidencia primero, juicio después.** Cada puntaje cita archivo, número o salida de comando.
2. **Verificar > declarar.** Cada hallazgo lleva una etiqueta: ✅ ejecutado hoy · 🟡 ejecutado antes sobre el mismo commit · 🔵 leído en el código · ⚪ declarado por el equipo · ❔ no verificado.
3. **Lo no verificado se dice y no se castiga** (una carencia del evaluador no es defecto de la app).
4. **Los secretos nunca se transcriben.** Solo archivo, línea y tipo; el informe se comparte.
5. **Dos planos con herramientas distintas:** técnico = nota ponderada; negocio = semáforo de compuertas.
6. **Acciones por plazo, no por severidad pura:** «esta semana / antes del primer cobro / después», cada una con esfuerzo.

## 3. Plano técnico: rúbricas

Se conserva la rúbrica de `evaluar-app` (1–10, anclas 3/5/7/9, pesos por perfil, topes) y se amplían las dimensiones que Trainapp mostró necesarias:

| Rúbrica | Peso web | Evidencia automática | Lo que necesita juicio |
|---|---|---|---|
| Funcionalidad | 25 | pruebas ejecutadas, build, tsc, cobertura si existe | flujos de punta a punta, estados vacíos/error, celular |
| Seguridad | 25 | `npm audit`, secretos (incluyendo `.md`), `.env` rastreado, uso de helpers de autorización por archivo | sesión, autorización por acción, validación en fronteras, datos sensibles |
| Calidad | 20 | tamaño de archivos, linter, CI, % commits convencionales, TODO reales | legibilidad, deuda |
| Arquitectura | 20 | migraciones, carpetas, ADRs | capas reales, acoplamiento a proveedor |
| Observabilidad | 10 | señales: Sentry, `/health`, logger, alertas, crons | si alguien se entera cuando algo falla |

**Propuestas nuevas (v0.2):**
- **Operabilidad** (pasa de 10 % de observabilidad a incluir): respaldo automático y restauración probada, despliegue documentado, rotación de secretos.
- **Datos y privacidad** como rúbrica propia cuando la app guarde datos sensibles (salud, fotos, finanzas): consentimiento, retención, transferencia internacional, términos.
- **Topes** (se mantienen): secreto expuesto o crítica ⇒ 5. Añadir: *sin respaldo restaurable con datos reales* ⇒ 6.
- **Perfil `proceso-agentico`** para evaluar pipelines de desarrollo con agentes (volumen, calidad de lo que se mezcla, revisión humana, costo, mantenibilidad del propio worker). Esqueleto: el informe del worker de Vértice.

## 4. Plano de negocio: compuertas (semáforo)

No hay nota numérica. Cada compuerta es 🟢 / 🟡 / 🔴 con la evidencia que la sostiene. «¿Se puede vender hoy?» se contesta con la combinación.

| Compuerta | 🟢 cuando… | 🔴 cuando… |
|---|---|---|
| **Producto** | flujos principales de punta a punta, probados | el flujo principal falla o no se ha probado |
| **Cobro** (si el modelo de negocio lo incluye) | existe cómo se le cobra al cliente y cómo se mide lo que paga (aunque sea manual y escrito) | precio decidido sin mecanismo. Se marca «fuera de alcance» si el dueño decide que no se gestiona (caso Trainapp, 2026-12-21) |
| **Economía** | costo fijo + variable conocido; punto de equilibrio dentro de lo alcanzable en 12 meses | sin cálculo de costos o sin plan para cubrir la pérdida inicial (🟡 = cálculo hecho, pérdida inicial conocida y asumida) |
| **Legal y datos** | términos, política, autorización de datos y cumplimiento revisados por un abogado | datos sensibles sin términos ni política |
| **Respaldo** | respaldo automático y restauración probada | solo manual o sin probar |
| **Alertas** | alguien se entera de una caída en minutos | nadie se entera |
| **Seguridad** | sin secretos expuestos ni críticas | cualquiera de los dos |
| **Soporte y puesta en marcha** | alguien puede incorporar un cliente en un día | cada cliente requiere trabajo artesanal sin tiempo asignado |
| **Demanda** | ≥ 3 clientes distintos con uso medido (🟡 = 1–2 casos o sin métricas) | ningún cliente real usándolo |
| **Titularidad y equipo** | propiedad del código y roles escritos | sin definir quién es dueño de qué |

### Nota y veredicto (regla explícita)

El plano de negocio no produce un número; produce un veredicto con esta regla:

| Veredicto | Condición |
|---|---|
| **Venta abierta** | 0 compuertas en 🔴 |
| **Piloto pagado** (1–5 clientes conocidos, cobro manual) | 🔴 solo en Cobro, Demanda o Economía; **Seguridad, Legal, Respaldo y Alertas al menos en 🟡** |
| **No vender todavía** | 🔴 en Seguridad o en Legal (con datos sensibles), o en Respaldo/Alertas |

El diagrama muestra cómo se combinan los dos planos: la nota técnica y el semáforo de negocio llegan a un veredicto, y una compuerta crítica en rojo lo bloquea sin importar la nota.

```mermaid
flowchart TD
  T["Plano técnico: nota ponderada con topes"] --> V{"Veredicto"}
  N["Plano de negocio: semáforo de compuertas"] --> V
  V -->|"Rojo en Seguridad, Legal, Respaldo o Alertas"| X["No vender todavía"]
  V -->|"Rojas solo en Cobro, Demanda o Economía"| P["Piloto pagado"]
  V -->|"Ninguna roja"| O["Venta abierta"]
```

Aplicado a Trainapp (2026-12-21): Seguridad 🔴, Legal 🔴, Respaldo 🔴, Alertas 🔴, Cobro fuera de alcance, Economía 🟡 → **No vender todavía a clientes nuevos; piloto pagado en cuanto esas cuatro pasen a 🟡** (acciones de «Esta semana»). Es lo que dice el informe. Venta abierta exige además cobro, demanda y celular real en verde.

Entradas del plano de negocio: precios y competencia (con fecha y fuente), costos de infraestructura, lista de pendientes de producción, y una conversación de 30 minutos con quien opera el producto (no solo leer documentos).

## 5. Evidencias automáticas (kit)

| Evidencia | Comando / fuente | Útil | Notas |
|---|---|---|---|
| Rama y commit | `git fetch`, `git branch -a -vv`, `git rev-list --count` | Muy | Evita evaluar el código equivocado |
| Cambios desde el último informe | `git diff --stat <commit viejo> HEAD -- src prisma tests package*.json` | Muy | Decide si se reutiliza la batería de pruebas |
| Dependencias | `npm audit --omit=dev --json` (leer `via` y `range`) | Muy | Ver si hay parche en la misma línea mayor (`npm view <paquete> versions`) |
| Secretos | patrón del recolector + `grep` de URIs con contraseña en `*.md`, `.env*`, Dockerfile, CI | Media | El recolector solo no basta |
| Pruebas | ejecutar la batería; si hay base, levantar Docker o `embedded-postgres` | Muy | Re-correr en aislado lo que falle |
| tsc / lint / build | `npm run typecheck`, `lint`, `build` | Media | Confirman que existe un «juez» |
| Tamaño de archivos | `recolectar.py` (`archivos_mas_largos`) | Media | Barato e indicativo de deuda |
| CI | existencia de workflows, últimas corridas | Muy | Su ausencia explica varios puntos bajos |
| Observabilidad | señales por archivo (revisar a mano) | Media | Hay falsos positivos |
| Pendientes de producción | contar `- [ ]` en docs de salida a producción | Media | Mide volumen, no prioridad |
| Cobro/modelo | buscar modelos y conteos de negocio en el esquema | Muy (negocio) | Encontró el hueco de cobro de plataforma |
| Precios y costos | docs del propio proyecto + calculadoras de proveedores | Media | Fechar las cifras |

## 6. Formato del informe

Un `.md` por diagnóstico, nombrado `<app>-AAAA-MM-DD.md`, fuera del repo evaluado cuando se quiere no ensuciarlo.

1. Encabezado: rama, commit evaluado, qué informes reemplaza o complementa, aviso de secretos.
2. **Conclusiones** (5 líneas).
3. **¿Se puede vender hoy?** (veredicto + semáforo).
4. **Acciones priorizadas** por plazo, con esfuerzo y razón.
5. Plano técnico (tabla de notas, qué cambió desde el informe anterior, evidencia vigente).
6. Plano de negocio (cobro, economía, listo para vender, riesgos).
7. **Limitaciones** (qué no se verificó y por qué).

Reglas: sin valores de secretos; cada afirmación con su etiqueta de verificación; fechas absolutas; un informe nuevo dice qué reemplaza; versión HTML resumida para socios.

## 7. Procedimiento (v0.1)

El diagrama recorre el procedimiento de punta a punta, desde fijar el código evaluado hasta entregar el informe, e indica dónde se vuelve a correr una prueba que falla.

```mermaid
flowchart TD
  A["1. Rama y commit evaluados"] --> B["2. Recolectar evidencia y buscar secretos en docs"]
  B --> C["3. Ejecutar instalación, tipos, lint, build, pruebas y auditoría"]
  C --> D{"¿Falla alguna prueba?"}
  D -->|"Sí"| E["Re-correr en aislado y analizar la causa"]
  E --> F
  D -->|"No"| F["4. Leer producto, contratos y docs de producción"]
  F --> G["5. Puntuar el plano técnico con anclas"]
  G --> H["6. Pasar el semáforo de negocio"]
  H --> I["7. Lista de acciones por plazo"]
  I --> J["8. Redactar el informe y revisar que no haya secretos"]
```


1. Rama y commit (`git fetch`; comparar ramas; si ya hubo informe, `git diff --stat`).
2. Recolectar evidencia sin ejecutar; añadir búsqueda manual de secretos en docs.
3. Ejecutar validaciones (instalar, tipos, lint, build, pruebas, `npm audit`). Si algo no corre, preguntar antes de rendirse.
4. Leer: producto (`PRODUCT.md`/`README`), contratos de flujos, docs de producción, informes previos.
5. Puntuar el plano técnico con anclas; calcular con `calificar.py`.
6. Pasar el semáforo de negocio y buscar el hueco de cobro y de legal.
7. Armar la lista de acciones por plazo.
8. Redactar el informe y revisar que no contenga secretos.

## 8. Huecos y siguientes pasos

- Convertir esto en una skill `diagnosticar-app` (o ampliar `evaluar-app`) con el plano de negocio y la etiqueta de verificación.
- Añadir al recolector: búsqueda de URIs con contraseña en `*.md`, TODO solo en comentarios, detección de cobro/suscripciones en el esquema.
- Definir pesos para las rúbricas nuevas (Operabilidad, Datos y privacidad) con una segunda app (Camiones u otra) antes de fijarlos.
- Por decidir: ¿el diagnóstico se vende como servicio de DataLab? (formato de entrega al cliente, qué se anonimiza, tarifa). Sin definir.
