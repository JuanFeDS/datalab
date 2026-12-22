# RFC-001 — Camiones: software de gestión y facturación para dueños de 1 a 15 camiones

- **Fecha:** 2026-12-22

Este documento describe un posible producto de software para propietarios de camiones de carga en Colombia, revisa qué tan sólida es la idea frente a lo que ya existe en el mercado y propone un plan para comprobarla con un piloto pequeño. Está escrito para quien no conoce el sector: los términos propios del transporte de carga y de la facturación en Colombia se explican la primera vez que aparecen.

---

## 1. Resumen ejecutivo

**La idea.** Muchos propietarios de uno a quince camiones en Colombia trabajan "tercerizados": no tienen su propia empresa de transporte, sino que ponen su vehículo al servicio de una empresa habilitada que consigue la carga. Cada viaje genera un documento oficial, el *manifiesto de carga*, con los datos que el propietario necesita para cobrar: placa, conductor, flete, anticipos y retenciones de impuestos. Hoy esos datos suelen digitarse a mano en portales de pago o de facturación, y el control de qué viajes ya se cobraron se lleva en cuadernos, hojas de Excel y conversaciones de WhatsApp. La propuesta inicial, surgida en una reunión con un contacto del sector el 11 de noviembre de 2026, era un servicio al que el propietario o el conductor envía por WhatsApp la foto o el PDF del manifiesto; el sistema lee los datos, arma un borrador, el propietario lo aprueba con un botón y, si corresponde, se emite la factura electrónica.

**Lo que muestra la verificación.** La revisión de fuentes oficiales y de los sitios de la competencia dejó cuatro conclusiones que cambian el planteamiento:

1. **El núcleo de la idea ya existe.** Quadre, un servicio colombiano de contabilidad para transporte de carga, ofrece por $39.900 al mes por camión un asistente de WhatsApp llamado Sara que registra el viaje a partir de la foto del manifiesto, además de liquidación del conductor, control de cartera (lo que los clientes deben) y facturación electrónica incluida en el precio ([quadre.app](https://quadre.app)). Leer manifiestos por WhatsApp y facturar, por sí solo, no distingue a un producto nuevo.
2. **Cobrar por documento no es competitivo.** La propuesta inicial contemplaba cobrar unos $4.000 a $5.000 por documento procesado. Flete, otro competidor, vende paquetes de 150 documentos electrónicos por $200.000, es decir, unos $1.333 cada uno ([flete.com.co](https://flete.com.co)), y Quadre no cobra por documento.
3. **El RNDC sí tiene un servicio web oficial, pero está dirigido a empresas de transporte, no al dueño del camión.** El RNDC es el sistema del Ministerio de Transporte donde se registran todos los despachos de carga del país. Su servicio web permite consultar manifiestos, cumplidos y facturas, pero se accede con las credenciales de una empresa de transporte. El manual vigente del RNDC indica que los propietarios consultan sus manifiestos por el portal interactivo RNDC Transportador, sin servicio web propio.
4. **No siempre es el dueño del camión quien factura.** Según la Resolución 20263040016075 de 2026, la empresa de transporte registra en el RNDC la factura electrónica del flete a quien contrató la carga; el propietario solo debe facturarle a la empresa y registrar el «Valor a Pagar» si está obligado por ley, y si no lo está, la factura es opcional y la empresa le emite un documento que respalda el pago. Un propietario de un solo camión suele quedar por debajo del tope que lo obliga a facturar.

**Qué queda.** Con esto, el proyecto no se sostiene como "un Quadre más barato". Lo que podría diferenciarlo son seis hipótesis que el documento propone comprobar: ofrecer el producto a través de empresas de transporte que ya tienen acceso oficial al RNDC, comparar la rentabilidad de cada viaje con el flete mínimo legal y avisar cuando se paga por debajo, automatizar el seguimiento de cobros atrasados con cálculo de mora, vigilar el tope a partir del cual el propietario queda obligado a facturar, entregar un resumen anual de retenciones recuperables y avisar los vencimientos de documentos del vehículo y del conductor. Ninguno de los tres competidores revisados publica integración con el RNDC, aunque no encontrarlo en sus sitios no prueba que no la tengan.

**Recomendación.** Antes de construir, hacer un piloto estrecho de seis semanas con el padre de un contacto del sector (propietario de cinco camiones) y con la empresa Rodar Carga, que parte de una prueba simple: que el propietario use Quadre y Flete con sus datos reales durante 30 días y se documente qué problema le queda sin resolver. Si el piloto no muestra un dolor que esos productos no cubren, lo prudente es archivar la misión o cambiar de enfoque.

---

## 2. Problema y usuario

### 2.1 Cómo funciona un viaje tercerizado

Para entender el problema conviene recorrer un viaje típico. Una empresa o persona que necesita mover mercancía (el *generador de la carga*) contrata a una empresa de transporte habilitada por el Ministerio de Transporte. Esa empresa asigna el viaje a un camión que a menudo pertenece a un tercero, el *propietario*, y que maneja un *conductor*, que puede ser el mismo propietario o un empleado suyo. Para cada despacho la empresa expide dos documentos electrónicos y los registra en el RNDC (Registro Nacional de Despachos de Carga):

- la **remesa**, que describe la mercancía transportada, y
- el **manifiesto de carga**, que describe el viaje: vehículo, conductor, ruta, el valor del flete que se le paga al propietario, los anticipos ya entregados y las retenciones de impuestos que se descuentan (retención en la fuente y ReteICA, un impuesto municipal de industria y comercio retenido en la fuente).

Cuando el viaje termina, la empresa registra el *cumplido*, que confirma la entrega y habilita el cobro del saldo. El **flete** es el precio del servicio de transporte; el **saldo** es lo que resta después de descontar anticipos y retenciones.

El siguiente diagrama muestra el recorrido completo de un viaje tercerizado, desde que se contrata hasta que cada parte cobra.

```mermaid
sequenceDiagram
    participant G as Generador de la carga
    participant E as Empresa de transporte
    participant R as RNDC
    participant P as Propietario
    participant C as Conductor
    G->>E: Contrata el transporte
    E->>R: Registra remesa y manifiesto
    E->>P: Asigna el viaje a su camión
    P->>C: Pone el camión y el conductor
    C->>G: Entrega la carga
    E->>R: Registra el cumplido
    E->>G: Factura el flete
    G->>R: Acepta la factura
    G->>E: Paga el flete
    E->>P: Paga el saldo del manifiesto
```

Conviene notar que el propietario queda al final de la cadena: cobra solo cuando la empresa ha cobrado o cuando vence el plazo de pago, y por eso necesita saber en qué paso va cada viaje. El orden de los pasos de facturación y aceptación está en la Resolución 20263040016075 de 2026 ([manual del RNDC](https://plc.mintransporte.gov.co/RNDC/Manuales/Manuales-Empresas-de-transporte)): la empresa de transporte registra en el RNDC el XML de la factura validado por la DIAN, y quien contrató la carga debe aceptarla dentro de cinco días hábiles; vencido ese plazo, el RNDC la acepta de forma automática si el flete cumple el mínimo del SICE-TAC. El generador también puede rechazarla.

### 2.2 El dolor del propietario

Con ese esquema, el propietario debe cobrar a la empresa lo que le corresponde, llevar la cuenta de qué viajes ya cobró y cuáles no, liquidar al conductor (su parte del flete más los gastos que este pagó de su bolsillo, como combustible y peajes), cumplir con las retenciones y, si está obligado, emitir factura electrónica. Según lo relatado en la reunión de origen, hoy eso se resuelve digitando a mano los datos del manifiesto en portales como Mis Facturas o en la DIAN, anotando en cuadernos los viajes cobrados y recibiendo documentos por WhatsApp que luego se pierden. Mis Facturas es, según su sitio, un proveedor tecnológico de facturación electrónica ([misfacturas.com.co](https://misfacturas.com.co/Publico)); su relación con el flujo de manifiestos se precisa en la sección 4.1.5.

Un dato de la misma reunión ilustra la magnitud: con unos 25 manifiestos al mes, procesarlos a mano tomaba una hora y media, y con un script casero de quien relató el caso bajaba a 30 minutos. Es un testimonio único, no una medición.

### 2.3 Qué obliga hoy a facturar rápido

Dos cambios regulatorios recientes aumentan la presión sobre quienes participan en el viaje. Según una guía legal publicada por Quadre ([factura electrónica en el transporte de carga](https://quadre.app/recursos/factura-electronica-transporte-de-carga)), desde febrero de 2024 las empresas de transporte deben registrar su factura electrónica en el RNDC, y desde enero de 2025 quien contrató la carga debe aceptarla allí. Todo esto quedó compilado en la Resolución 20263040016075 del 29 de abril de 2026, que figura en el portal oficial del RNDC ([manuales y guías](https://plc.mintransporte.gov.co/RNDC/Manuales/Manuales-Empresas-de-transporte)). Según su texto, las remesas cumplidas hace más de cinco días hábiles (o más de los días pactados) sin el flete registrado en la factura electrónica no pueden superar el 20 % de las cumplidas en los últimos 30 días; si se supera, el sistema no permite expedir remesas nuevas, lo que detiene el negocio. El mismo 20 % rige para los cumplidos de manifiesto pendientes.

Por otra parte, según la misma fuente secundaria ([guía sobre el Decreto 1017 de 2025](https://quadre.app/recursos/decreto-1017-contratacion-directa)), ese decreto fija un plazo de cinco días hábiles para pagar el flete después de recibida la carga y establece el valor de referencia del sistema SICE-TAC como piso. El texto del decreto ([Decreto 1017 de 2025](https://sidn.ramajudicial.gov.co/SIDN//NORMATIVA/TEXTOS_COMPLETOS/5_DECRETOS/DECRETOS%202025/Decreto%201017%20de%202025.pdf)) lo confirma: el artículo 2.2.1.7.6.6 ordena al generador pagar el flete a la empresa dentro de los cinco días hábiles siguientes al recibo de la carga, salvo pacto en contrario; los servicios adicionales (cargue, descargue, horas de espera) se pagan al propietario en el mismo término, y el obligado que se atrase le debe un interés a la tasa máxima legal del artículo 884 del Código de Comercio. El artículo 2.2.1.7.6.2 prohíbe pagar por debajo de los costos eficientes del SICE-TAC, y el RNDC solo permite expedir el manifiesto si el «Valor a Pagar» es como mínimo ese costo.

La consecuencia es que la presión por facturar rápido recae primero sobre la empresa de transporte. Para el propietario, el problema más cercano es otro: cobrar a tiempo, saber cuánto se le debe y cuánto le queda después de gastos.

### 2.4 Usuario

El usuario principal es el **propietario de entre 2 y 15 camiones**, tercerizado con una o varias empresas, que lleva las cuentas él mismo o con ayuda de un familiar. El caso concreto disponible es el de un propietario con cinco camiones, padre de la persona que originó la idea. Es un único caso y no una muestra.

Un segundo perfil es el **conductor propietario de un solo camión**. Es menos probable que pague por un software y, como se explica a continuación, es el más propenso a no estar obligado a facturar.

Un tercer actor es la **empresa de transporte habilitada**, como Rodar Carga, que agrupa a decenas de propietarios afiliados. No es el usuario original de la idea, pero podría ser un canal de distribución, y por eso se incluye como hipótesis a validar.

### 2.5 Quién está obligado a facturar

Según la guía de Quadre ya citada, una persona natural que solo presta servicios excluidos de IVA (el transporte de carga lo es, de acuerdo con el artículo 476, numeral 9, del Estatuto Tributario) no está obligada a emitir factura electrónica si sus ingresos brutos y sus consignaciones bancarias del año anterior o del actual son inferiores a 3.500 UVT. La UVT es la unidad de valor tributario que la DIAN actualiza cada año; según Quadre, ese tope equivale a unos $183,3 millones en 2026. Las consignaciones cuentan completas: si la empresa gira el flete íntegro y el propietario paga con ese dinero el combustible y los peajes, todo pasa por su cuenta y suma al tope aunque no sea ganancia.

En la práctica, un propietario de un camión suele quedar por debajo del tope y uno de tres camiones suele superarlo. De ahí se desprende que el segmento que realmente necesita emitir facturas es el de unos 3 a 15 camiones. La proporción por número de camiones es una estimación de Quadre; la regla que la sustenta está en el parágrafo 3 del artículo 437 del Estatuto Tributario ([normograma de la DIAN](https://normograma.dian.gov.co/dian/compilacion/docs/estatuto_tributario.htm)) y en el artículo 1.6.1.4.3 del Decreto 1625 de 2016 ([texto](https://estatuto.co/dur/1.6.1.4.3)), que exime de facturar a las personas naturales que cumplen todas las condiciones de no responsable del IVA. Entre ellas están ingresos brutos inferiores a 3.500 UVT, un solo establecimiento, ningún contrato individual igual o superior a ese valor y consignaciones por actividades gravadas inferiores al mismo tope. La UVT 2026 es $52.374 ([Resolución DIAN 000238 de 2025](https://normograma.dian.gov.co/dian/compilacion/docs/resolucion_dian_0238_2025.htm)), de modo que el tope es de $183.309.000. Como la condición de consignaciones se refiere a las provenientes de actividades gravadas y el transporte de carga es un servicio excluido, el contador del piloto debe definir si los fletes cuentan para ese límite.

El siguiente diagrama resume quién emite cada documento según la situación del propietario.

```mermaid
flowchart TD
    A["Flete de un viaje con empresa de transporte"] --> B["La empresa de transporte factura el flete al generador de la carga"]
    A --> C{"¿El propietario supera el tope de 3.500 UVT?"}
    C -->|"Sí, está obligado"| D["El propietario factura a la empresa el valor a pagar del manifiesto"]
    C -->|"No, no está obligado"| E["La empresa emite al propietario un documento soporte"]
```

El producto solo necesita emitir facturas en la rama del propietario obligado; en la otra rama basta con registrar y conciliar el documento soporte que recibe.

---

## 3. Competencia y propuesta de valor

### 3.1 Qué ofrecen hoy

Existen en Colombia al menos tres productos dirigidos a este mismo usuario. **Quadre** es una sociedad por acciones simplificada con sede en Madrid (Cundinamarca); **Flete** lo opera una persona natural en Pereira; **MyFleete** es un tercer servicio, del que solo se obtuvo información indirecta. La siguiente tabla resume lo que cada uno publica.

| | **Quadre** | **Flete** | **MyFleete** |
|---|---|---|---|
| Precio mensual | $39.900 por camión (1 a 5 camiones), $34.900 (6 a 15), $29.900 (16 a 50). Solo se cobran camiones con viajes en el mes; el pago anual da dos meses gratis | $24.900 por vehículo activo (control de gastos) | $29.900 por vehículo al mes, sin contratos ([myfleete.com](https://myfleete.com)) |
| Prueba gratuita | 30 días, sin tarjeta | 30 días, sin tarjeta | 15 días gratis ([myfleete.com](https://myfleete.com)) |
| Facturación electrónica | Incluida en todos los planes: factura de venta, documento soporte, nómina electrónica y notas crédito y débito | Se compra aparte en paquetes anuales: 150 documentos por $200.000; 400 por $240.000; 1.600 por $300.000; 2.500 por $360.000. Usa Factus como proveedor según Flete | Según Flete, no publica facturación electrónica y solo hace cuentas de cobro en PDF |
| WhatsApp | Asistente Sara: lee fotos de manifiestos y recibos, entiende audios y responde consultas | Sofía, asistente por WhatsApp: crea el viaje con la foto o el PDF del manifiesto y el cliente o proveedor con su RUT, y no crea nada hasta que el usuario responde SÍ ([flete.com.co](https://flete.com.co/funciones/)) | Sin asistente, según Flete |
| Liquidación del conductor | Sí (porcentaje, valor fijo o mixto), con PDF | Sí | Parcial, según Flete |
| Facturas de proveedores | Se reciben por un correo propio de la empresa, con PDF y XML | Sí, con eventos RADIAN en paquetes aparte desde 24 documentos por $72.000 al año | No publicado |
| Integración con el RNDC | No publicada | No publicada | No publicada |

Conviene aclarar algunos términos de la tabla. El **documento soporte** es el documento que emite quien compra a una persona no obligada a facturar, para poder deducir ese gasto; en este caso lo emite la empresa de transporte al propietario. **RADIAN** es el registro de la DIAN donde se anotan los eventos de una factura electrónica (acuse de recibo, aceptación, reclamo), que sirve para negociarla como título valor. La **nómina electrónica** es el documento equivalente para el pago a empleados con contrato laboral.

### 3.2 Cómo leer las fuentes

Los precios y funciones de Quadre y de Flete provienen de sus propios sitios, lo que los hace confiables como descripción de lo que cada uno ofrece, aunque no como evaluación de su calidad. Las comparativas "Flete vs Quadre" y "Flete vs MyFleete" las escribió Flete, que se atribuye la ventaja en 14 de 32 y en 19 de 29 aspectos respectivamente, por lo que se leen como material comercial. Quadre afirma tener más de 7.500 transportadores registrados y más de $1.600 millones en fletes registrados; son cifras autodeclaradas que la propia empresa publica. En el caso de MyFleete, su sitio es una aplicación que carga su contenido por script; de su código se lee el precio de $29.900 por vehículo al mes, la prueba gratuita de 15 días y un conjunto de funciones centrado en viajes, gastos, ingresos, utilidad, cuentas por cobrar y rentabilidad por vehículo. La comparación se limita a estos tres productos, que se dirigen al mismo usuario; los sistemas de gestión para empresas de transporte y los servicios de rastreo GPS atienden a otro cliente y quedan fuera del análisis.

### 3.3 Qué podría diferenciar al producto

Lo que no diferencia: leer manifiestos por foto, registrar viajes, liquidar conductores, controlar cartera y facturar. Quadre ya lo ofrece y cobra por ello un precio que todos los demás tienen que igualar o mejorar.

Quedan seis hipótesis, ordenadas de mayor a menor solidez. Todas son supuestos por validar en el piloto, no hechos comprobados.

1. **Distribuir a través de empresas de transporte, con un portal de autoservicio para sus propietarios.** Una empresa habilitada, como Rodar Carga, tiene acceso oficial al servicio web del RNDC y puede consultar sus manifiestos, cumplidos y facturas. Se le podría ofrecer a sus propietarios afiliados un panel con "mis viajes, mi cumplido, cuándo me pagan", sin que digiten nada. Para la empresa, el beneficio adicional sería reducir las llamadas y mensajes de propietarios que preguntan si ya se les pagó. Sería una venta a través de la empresa hacia sus propietarios. El competidor sería el sistema interno que la empresa use hoy, o nada. Que Rodar Carga tenga ese acceso y quiera un panel para sus propietarios es la primera pregunta de la validación con la empresa (sección 9.1.2). Es la hipótesis más difícil de copiar para los competidores actuales, porque depende de un acuerdo con la empresa y no solo de funciones de software, pero también es la que hoy tiene menos respaldo, porque depende de la respuesta de la empresa en la validación.
2. **Rentabilidad real por viaje y por placa, comparada con el piso del SICE-TAC.** El SICE-TAC es el sistema oficial que calcula los costos eficientes de transportar una carga y, según el decreto mencionado, el flete no debería ser inferior. El Ministerio publica la consulta del SICE-TAC también por servicio web ([manuales del RNDC](https://plc.mintransporte.gov.co/RNDC/Manuales/Manuales-Empresas-de-transporte)). La idea tiene dos niveles: un aviso automático cuando le pagan al propietario por debajo de ese piso, y un cálculo de utilidad por viaje (flete, menos la parte del conductor, menos gastos y retenciones) que se compare con el costo eficiente, para saber qué rutas y qué clientes conviene aceptar o rechazar. Quadre ya muestra la utilidad por viaje y menciona el SICE-TAC en sus guías, pero en sus guías y funciones publicadas no aparece una auditoría del flete contra ese piso dentro del producto; el aporte sería la comparación, no el cálculo de utilidad en sí.
3. **Seguimiento automático de cobros atrasados, con cálculo de mora.** Según el artículo 2.2.1.7.6.6 del Decreto 1017 de 2025, el flete debe pagarse dentro de cinco días hábiles siguientes al recibo de la carga. El sistema calcularía ese plazo, avisaría cuando se venza y estimaría los intereses de mora que el propietario podría reclamar, de modo que una norma se convierta en dinero cobrable. Quadre no lo presenta como una función automatizada en sus guías ni en su lista de funciones. El interés aplicable es el de la tasa máxima legal del artículo 884 del Código de Comercio (parágrafo 1 del mismo artículo), que el sistema usaría para estimar la mora.
4. **Vigilancia del tope de 3.500 UVT.** Como se explicó en la sección 2.5, el propietario queda obligado a facturar al superar ese tope, y las consignaciones cuentan completas. Un contador que sume ingresos y consignaciones del año y avise con tiempo "vas a quedar obligado a facturar" evita que el propietario descubra la obligación tarde, cuando el incumplimiento ya existe. Es una función barata de construir porque usa los pagos que el sistema ya registra. Los sitios de los tres competidores no listan una función equivalente.

5. **Resumen anual de retenciones recuperables.** Del flete se descuentan la retención en la fuente, el ReteICA y el FOPAT (una retención específica del flete que el RNDC publica en una guía propia). Según la guía de Quadre sobre retenciones, unas se recuperan al declarar y otras son costo, y por eso el propietario "recibe menos de lo pactado" sin saber bien cuánto puede recuperar. El sistema ya tendría cada retención por viaje, de modo que podría entregar al final del año un resumen por tipo de retención listo para el contador, con los soportes. Es una función que no depende del RNDC ni de la competencia directa, y su valor es medible en pesos recuperados. La clasificación de qué retenciones se recuperan debe validarla un contador, porque aquí solo se cuenta con una fuente secundaria.
6. **Vigilancia de documentos con vencimiento.** Para registrar un manifiesto, el RNDC valida contra el RUNT (el registro nacional de tránsito) que el vehículo y el conductor tengan al día el SOAT, la revisión técnico-mecánica y la licencia de conducción, según la guía de Quadre sobre contratación directa. Si alguno está vencido, el registro falla y normalmente el propietario se entera en el sitio de cargue. Un aviso anticipado por WhatsApp, con la fecha de vencimiento de cada documento por placa y conductor, evitaría viajes perdidos. Es la hipótesis más débil como diferenciador, porque Quadre ya ofrece alertas de vencimiento; sirve para retención de usuarios más que para atraerlos.

Las hipótesis 2 a 6 son funciones que un competidor con el producto base ya construido, como Quadre, podría copiar en poco tiempo. Por eso sirven para atraer y retener al propietario, pero no sostienen por sí solas una ventaja duradera; la distribución a través de empresas (hipótesis 1) sí podría hacerlo. Si ninguna de las seis resuena en el piloto, la propuesta de valor frente a Quadre no existe y el proyecto debería cambiar de rumbo o detenerse.

---

## 4. Contexto regulatorio y técnico

Esta sección reúne tres temas externos que condicionan el producto: cómo se factura ante la DIAN, qué datos se pueden obtener del RNDC y cuánto cuesta y qué reglas tiene WhatsApp.

### 4.1 Normativa de la DIAN y proveedores tecnológicos

#### 4.1.1 Por qué hace falta un proveedor tecnológico

En Colombia, las facturas electrónicas se emiten y se validan ante la DIAN, la autoridad tributaria. Un programa que genere facturas no se conecta directamente a la DIAN con una interfaz pública para cualquier desarrollador; se hace a través de un **proveedor tecnológico**, una empresa que la DIAN habilita para generar, firmar y transmitir los documentos en nombre de sus clientes. El marco vigente es la Resolución 000165 de 2023, modificada por la 202 de 2025 ([texto en el normograma de la DIAN](https://normograma.dian.gov.co/dian/compilacion/docs/pdf/resolucion_dian_0165_2023.pdf)). Su artículo 55 enumera 16 requisitos para ser habilitado; entre ellos, un patrimonio contable de al menos 20.000 UVT (con 10.000 UVT en propiedad, planta y equipo localizados en Colombia), la certificación ISO 27001 (o el compromiso de obtenerla en 18 meses) y la aprobación de las pruebas tecnológicas del software ante la DIAN. La propia página de la DIAN sobre proveedores todavía remite a la resolución anterior (la 042 de 2020), que exigía certificación ISO 27001 o un compromiso de obtenerla en 18 meses ([DIAN, proveedores tecnológicos](https://micrositios.dian.gov.co/sistema-de-facturacion-electronica/proveedores-tecnologicos/)).

La consecuencia práctica es clara: ser proveedor tecnológico exige requisitos demasiado pesados para un proyecto de este tamaño. Lo razonable es **integrar a uno ya habilitado** mediante su API.

#### 4.1.2 Qué se verificó sobre cada candidato

El catálogo oficial de la DIAN lista a Soluciones Alegra S.A.S., Siigo S.A. y Dataico S.A.S. como proveedores tecnológicos autorizados ([listado de la DIAN](https://micrositios.dian.gov.co/sistema-de-facturacion-electronica/proveedores-tecnologicos/)). Los tres son, por lo tanto, candidatos válidos.

**Factus** presenta una API de facturación con facturas, documentos soporte, notas, eventos RADIAN, nómina electrónica y un módulo específico de "factura de transporte de carga" ([factus.com.co](https://factus.com.co)); su razón social es FACTUS SAS. El listado de la página de la DIAN (95 proveedores) no incluye ese nombre, aunque sí a Alegra, Siigo y Dataico; su sitio describe un proceso en que el usuario asocia sus prefijos de numeración con «su proveedor tecnológico (Factus)» en la plataforma de la DIAN, y no publica precios: las credenciales se piden por WhatsApp y hay un entorno de pruebas sin costo. Flete usa Factus según su propia comparativa, lo que muestra que funciona en la práctica. Antes de integrarlo, el plan de validación incluye cruzar el NIT de FACTUS SAS con la lista oficial de la DIAN y pedir una cotización con condiciones para manejar muchos NIT (sección 9.1.2).

#### 4.1.3 Qué necesita cada propietario obligado

Quadre indica que para activar la facturación hacen falta los datos fiscales y la resolución de numeración de la DIAN de cada usuario ([quadre.app](https://quadre.app)), lo que implica que cada propietario obligado a facturar necesita su propia resolución y firma digital. Factus ofrece además la venta de certificados de firma digital, algo que podría simplificar el alta de los usuarios.

#### 4.1.4 Decisión de arquitectura derivada

El producto debería hablar con una interfaz interna propia (`BillingProvider`) y no directamente con un proveedor, para poder cambiar de uno a otro. Gana el que mejor precio ofrezca por volumen y permita manejar muchos propietarios, cada uno con su NIT (número de identificación tributaria) y su resolución.

#### 4.1.5 Mis Facturas

Según la reunión de origen, Mis Facturas es el portal donde el propietario digita los datos para que le paguen, a unos $2.500 a $2.950 por documento. El sitio misfacturas.com.co se presenta como proveedor autorizado por la DIAN y publica planes por documentos al mes: $31.000 por 10 documentos, $45.000 por 15 y $58.000 desde 25, con un plan gratuito solo de facturas ([planes](https://misfacturas.com.co/Publico/Price)). Esos valores equivalen a entre $2.300 y $3.100 por documento, coherentes con lo relatado. El sitio no menciona manifiestos; que sea el mismo portal de la reunión y quién lo paga hoy (el propietario o la empresa) son datos que debe aportar el propietario del piloto, y definen qué trámite concreto se sustituiría.

### 4.2 RNDC: ¿servicio web o scraping?

La pregunta original era si el sistema podía descargar los manifiestos directamente del portal del RNDC con las credenciales del propietario, y si eso requeriría extraer datos de las páginas web (*scraping*) o existía una interfaz formal para programas.

#### 4.2.1 Lo que existe

El portal oficial del Ministerio de Transporte publica la **Guía de uso del Web Service en el RNDC, versión 6**, aprobada el 26 de octubre de 2026 ([manuales y guías](https://plc.mintransporte.gov.co/RNDC/Manuales/Manuales-Empresas-de-transporte)). De ella se desprende lo siguiente:

- El servicio web funciona con el protocolo SOAP y formato XML, y sirve para expedir remesas y manifiestos y para el resto de procesos del RNDC. La versión 6 añadió además **consultas con tecnología REST** (JSON), disponibles en `plc.mintransporte.gov.co:8081/Rest/rndc`, para consultar remesas, manifiestos, cumplidos, monitoreo, facturas electrónicas y las remesas de cada factura.
- La guía lo describe como un medio para que las aplicaciones de las empresas de transporte intercambien datos con el RNDC. Cada consulta exige, entre otros campos, el NIT de la empresa de transporte, y las credenciales de acceso son las de esa empresa.
- Existe un ambiente de pruebas para empresas de transporte y una herramienta de aprendizaje (`wstest`).
- Las tres direcciones del servicio bloquean el acceso desde direcciones IP extranjeras, salvo las de Estados Unidos. Quien necesite acceder desde otro país debe pedirlo por correo al Grupo de Logística del Ministerio. Esto condiciona dónde se puede alojar el servicio.
- El Ministerio también publica la consulta del SICE-TAC por servicio web.

Para propietarios y conductores, el Ministerio ofrece la aplicación **RNDC Transportador** (Android y versión web para iOS), que permite consultar, aceptar y llevar electrónicamente los manifiestos ([aplicaciones del RNDC](https://plc.mintransporte.gov.co/RNDC/Aplicaciones-RNDC)). El manual del RNDC remite a ese portal y no a un servicio web para el rol de propietario, y una guía de Quadre sobre contratación directa afirma lo mismo. Por último, el portal público de consultas del RNDC exige resolver una operación aritmética de verificación (captcha) antes de consultar ([rndc.mintransporte.gov.co](https://rndc.mintransporte.gov.co)), de modo que automatizar esa consulta equivaldría a eludir un control de seguridad, algo que queda fuera del plan.

#### 4.2.2 Credenciales y términos de uso

La Resolución 20263040016075 de 2026 divide a los usuarios en tres grupos. Están obligados a reportar las empresas de transporte, los generadores de carga, los titulares de manifiesto, los propietarios en contratación directa y los puertos; reportan de forma opcional los municipios, los conductores y las empresas de monitoreo de flota, entre otros; y solo consultan entidades como la Supertransporte o la UGPP. El servicio web, en SOAP y REST, está pensado para las empresas de transporte y otros reportantes, y las credenciales se asignan por solicitud al Ministerio, con verificación de requisitos por rol. El manual no prevé servicio web para propietarios y conductores, que consultan por el portal RNDC Transportador, y no contiene una cláusula sobre compartir credenciales con terceros. Los [Términos de uso del portal](https://plc.mintransporte.gov.co/Terms) son generales: protegen los derechos de autor y prohíben copiar el contenido sin autorización del Ministerio, sin mencionar la automatización. Si un propietario puede obtener credenciales de servicio web propias es una consulta al Ministerio que se hará durante el piloto (sección 9.1.2).

#### 4.2.3 Conclusión de diseño

1. No se hará *scraping* del portal ni se guardarán las claves del RNDC de los propietarios. Hacerlo sumaría riesgos de términos de uso, captcha y tratamiento de datos personales bajo la Ley 1581 de 2012 (protección de datos personales en Colombia), cuya aplicación concreta (autorización de tratamiento y política de privacidad) se definirá con asesoría jurídica antes del piloto.
2. La vía limpia para obtener datos del RNDC es **a través de la empresa de transporte**, con su acceso oficial al servicio web. Esto requeriría un acuerdo con Rodar Carga u otra empresa habilitada.
3. Para el propietario que trabaja directamente, el producto se alimentaría del PDF o la foto del manifiesto (por ejemplo, el descargado de RNDC Transportador), con validación matemática de los campos. En la primera fase no habrá integración con el RNDC.

### 4.3 WhatsApp: costos y políticas

El producto usaría WhatsApp como canal principal, para que el propietario y el conductor no tengan que aprender una aplicación nueva. Para que un sistema envíe y reciba mensajes de forma automática hay que usar la plataforma empresarial de Meta (WhatsApp Business Platform), que cobra por uso. Según la documentación oficial ([precios de WhatsApp Business Platform](https://developers.facebook.com/docs/whatsapp/pricing)):

- Desde el 1 de julio de 2025 Meta cobra **por mensaje**, y no por conversación como antes. Los mensajes de plantilla (los que la empresa inicia) se clasifican en marketing, utilidad (notificaciones transaccionales) y autenticación. Los mensajes sin plantilla solo pueden usarse para responder al usuario dentro de la ventana de atención.
- Colombia figura como mercado propio en la hoja de tarifas en pesos. Por mensaje, desde el 1 de octubre de 2026 rigen $46,02 para marketing y $2,95 para utilidad, autenticación y servicio; desde el 1 de enero de 2027 las tres últimas categorías suben a $7,36. Solo se cobran los mensajes que envía la empresa; los que escribe el usuario no tienen costo.
- Los mensajes de servicio (la respuesta a un usuario que escribió primero) eran gratuitos en la ventana de 24 horas hasta el 30 de septiembre de 2026. Desde el 1 de octubre de 2026 se cobran, con un nivel gratuito de 1.000 mensajes de servicio al mes por número de teléfono de negocio.

Las cifras provienen de las hojas de tarifas oficiales de Meta ([precios](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing)).

Con esas tarifas, un propietario con diez camiones y unos 100 mensajes salientes al mes de utilidad costaría unos $736 al mes desde 2027 ($295 hoy), y los mensajes de servicio quedarían dentro del nivel gratuito. El costo de WhatsApp no sería, por tanto, la variable crítica. Sí importa el diseño: conviene que las conversaciones las inicie el usuario, para responder dentro de la ventana, y limitar las plantillas salientes. Las políticas de Meta son compatibles con el diseño. Desde el 15 de enero de 2026 la política de proveedores de IA ([política](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/ai-providers)) restringe los asistentes de IA de uso general, categoría que no incluye un asistente específico de un negocio como este. La política comercial ([política](https://business.whatsapp.com/policy)) admite la automatización dentro de la ventana de 24 horas siempre que haya una vía clara de escalamiento a una persona, exige consentimiento explícito (opt-in) y respeto de las bajas. La verificación del negocio es un trámite de la cuenta de Meta que se hará al abrir el piloto.

---

## 5. Alcance del MVP

El MVP (producto mínimo viable) es la versión más pequeña que permita comprobar si el propietario obtiene valor. Se propone el siguiente alcance.

### 5.1 Qué incluye

1. **Registro del viaje a partir del manifiesto.** El propietario o el conductor envía la foto o el PDF por WhatsApp, o lo sube en la web. El sistema extrae los datos con una combinación de lectura directa del texto del PDF y un modelo de lenguaje para completar lo que falte, y comprueba que las cuentas cuadren: flete menos retención en la fuente, menos ReteICA, menos anticipo debe ser igual al saldo. El propietario aprueba el borrador con un botón antes de que quede registrado, de modo que siempre hay una persona en el circuito.
2. **El viaje como unidad de cobro y cartera.** Cada viaje tiene un estado (en ruta, cumplido, facturado, pagado), los días transcurridos desde el cumplido y el vencimiento del plazo de pago de cinco días hábiles.
3. **Conciliación.** Reemplaza el cuaderno donde se anota qué viajes ya se cobraron.
4. **Un panel web mínimo de consulta** para el propietario y exportación a Excel para el contador.
5. **Gastos del conductor por foto y liquidación simple** (porcentaje del flete). Solo se incluyen si el piloto los pide; si no, pasan a la fase siguiente.
6. **Emisión de factura** a través de un proveedor tecnológico, solo para propietarios obligados, con un borrador aprobado por WhatsApp.

El siguiente diagrama muestra cómo se aprueba un manifiesto por WhatsApp, que es la interacción central del producto.

```mermaid
sequenceDiagram
    participant P as Propietario
    participant S as Sistema
    participant B as Proveedor tecnológico
    participant D as DIAN
    P->>S: Envía la foto o el PDF del manifiesto
    S->>S: Extrae los datos y valida que el saldo cuadre
    S->>P: Muestra el borrador con los botones Aprobar y Corregir
    alt Los datos son correctos
        P->>S: Aprueba
        S->>S: Registra el viaje
        opt El propietario está obligado a facturar
            S->>B: Solicita la factura
            B->>D: Valida y transmite la factura
            D->>B: Confirma la validación
            B->>S: Devuelve el estado de la factura
        end
        S->>P: Confirma el registro
    else Hay errores
        P->>S: Corrige los datos
        S->>P: Muestra un nuevo borrador
    end
```

---

## 6. Arquitectura y modelo de datos

### 6.1 Arquitectura propuesta

La arquitectura busca que el flujo "mensaje de WhatsApp → viaje aprobado → factura" sea simple y auditable. El esquema es el siguiente:

```mermaid
flowchart TD
    WA["WhatsApp<br/>(API de Meta)"] --> REC["Recepción de mensajes"]
    WEB["Web<br/>(propietario / contador)"] --> API["API (backend)"]
    REC --> API
    REC --> COLA["Cola de trabajos"]
    COLA --> EXT

    subgraph EXT["Extracción del manifiesto"]
        direction LR
        T1["Texto del PDF"] --> T2["Reglas"] --> T3["Modelo de lenguaje"] --> T4["Validación aritmética"]
    end

    EXT --> APR["Aprobación del propietario<br/>(botón en WhatsApp)"]
    APR --> VIA["Estado del viaje"]
    API --> DB[("Base de datos<br/>Postgres")]
    API --> ALM[("Almacenamiento<br/>PDFs y fotos")]
    API --> BILL["BillingProvider<br/>(Factus / Dataico / ...)"]
    VIA --> DB
    BILL --> DIAN["DIAN<br/>(validación de la factura)"]
```

- **Tecnología.** Base de datos Postgres con autenticación y almacenamiento (por ejemplo Supabase), con reglas de acceso por propietario para que cada uno vea solo sus datos, y procesos en segundo plano en la nube de Google (GCP). El alojamiento debería estar en una región de Estados Unidos si se integra el servicio web del RNDC, por el bloqueo de IP extranjeras descrito antes.
- **Extracción de datos.** Primero se lee el texto del PDF con reglas fijas; el modelo de lenguaje solo completa los huecos, y todo resultado pasa por la validación aritmética y por la aprobación humana. El formato oficial del manifiesto tiene una versión 2026 (V3, de mayo de 2026, que agrega vía alterna y trayectos en vacío) publicada en el portal del RNDC ([manuales](https://plc.mintransporte.gov.co/RNDC/Manuales/Manuales-Empresas-de-transporte)). Un formato oficial único facilita construir una plantilla estable, pero obliga a versionar el lector cada vez que el Ministerio lo cambie.
- **Fuente de datos del RNDC.** Una interfaz interna (`RNDCSource`) permitirá cambiar de origen: en el MVP, la subida manual del documento (`ManualUpload`); más adelante, el servicio web con las credenciales de una empresa (`EmpresaWebService`). No habrá una variante que extraiga datos de la sesión de un propietario.
- **Privacidad y seguridad.** Consentimiento por propietario, tratamiento de los datos de terceros (conductores y clientes) conforme a la Ley 1581 de 2012, cuya aplicación concreta se definirá con asesoría jurídica antes del piloto, cifrado de documentos y registro de quién aprobó cada operación.

### 6.2 Modelo de datos: el viaje como entidad central

El viaje es el hilo que une todo lo demás: el documento que lo origina (el manifiesto), los gastos del conductor, los pagos recibidos, la liquidación y la factura. Por eso se modela como entidad central. El esquema propuesto es el siguiente:

```
cuenta_cliente (id, nit, nombre)                 -- cuenta del propietario en el sistema
propietario    (id, cuenta_cliente_id, nit, obligado_facturar bool)
vehiculo       (id, propietario_id, placa, tipo, estado)
conductor      (id, cuenta_cliente_id, doc, nombre, esquema_pago {pct|fijo|mixto}, valor)
generador      (id, nit, nombre)                 -- quien contrató la carga
empresa_transporte (id, nit, nombre, codigo_rndc)

viaje (id, propietario_id, vehiculo_id, conductor_id,
       empresa_transporte_id, generador_id,
       num_manifiesto, consecutivo_rndc, fecha_expedicion, fecha_cumplido,
       origen, destino, flete, valor_a_pagar,
       retefuente, reteica, fopat, anticipo, saldo_calculado,
       estado {borrador|aprobado|en_ruta|cumplido|facturado|pagado|disputa},
       fuente {whatsapp|web|rndc_ws}, documento_id, aprobado_por, aprobado_en)

documento (id, viaje_id, tipo {manifiesto|remesa|recibo|factura|soporte}, url, hash, extraido_json)
gasto     (id, viaje_id, conductor_id, categoria, valor, soporte_id, estado_aprobacion)
pago      (id, viaje_id, tipo {anticipo|saldo|liquidacion_conductor}, valor, fecha, medio)
factura   (id, viaje_id, proveedor, cufe, estado_dian, xml_url, pdf_url)
evento    (id, viaje_id, tipo, payload, creado_en)   -- auditoría
```

El siguiente diagrama muestra los estados por los que pasa un viaje y qué lo hace avanzar.

```mermaid
stateDiagram-v2
    [*] --> borrador
    borrador --> borrador: El saldo no cuadra
    borrador --> aprobado: El propietario aprueba
    aprobado --> en_ruta: Sale el viaje
    en_ruta --> cumplido: La empresa registra el cumplido
    cumplido --> facturado: Se emite la factura
    cumplido --> pagado: Se paga sin factura del propietario
    facturado --> pagado: Se recibe el pago
    facturado --> disputa: La factura es rechazada
    disputa --> facturado: Se corrige y se vuelve a enviar
    pagado --> [*]
```


Dos reglas de diseño merecen explicación. El `saldo_calculado` se recalcula siempre a partir de los valores extraídos y debe coincidir con el que declara el manifiesto; si no coincide, el viaje queda en estado `borrador` con una alerta y no avanza hasta que una persona lo revise. El campo `valor_a_pagar` conserva el nombre que usa el RNDC, para facilitar una futura integración. El campo `fopat` corresponde a una retención específica aplicable al flete (citada en las guías del RNDC) y el `cufe` es el código único que la DIAN asigna a cada factura electrónica validada.

---

## 7. Precios y economía unitaria

### 7.1 Referencias del mercado

Los precios por camión al mes que publican los competidores son $24.900 (Flete, sin facturación), $29.900 (MyFleete, dato indirecto) y $39.900 (Quadre, con facturación incluida). La facturación de Flete se compra por paquetes: unos $1.333 por documento en el paquete de 150, y unos $188 en el de 1.600 ($300.000, [flete.com.co](https://flete.com.co)).

### 7.2 Revisión del cálculo original

La propuesta inicial señalaba que un camión hace entre 8 y 16 manifiestos al mes (cifra relatada en la reunión de origen; se medirá con los manifiestos del piloto). Con un cobro de $4.000 a $5.000 por documento, el ingreso sería de $32.000 a $80.000 mensuales por camión, es decir, más caro que Quadre o Flete para el mismo cliente, y con el agravante de que ambos incluyen o abaratan la facturación. Un propietario de cinco camiones pagaría entre $120.000 y $200.000 al mes en Quadre. El cobro por documento, entonces, no es vendible. El planteamiento original ya advertía que el valor estaba más en el control de cartera y la liquidación que en digitar datos, y la comparación de precios lo confirma.

### 7.3 Modelo a validar

Se propone, como hipótesis y no como decisión, un plan único por camión con viajes en el mes, entre $19.900 y $29.900, sin facturación incluida cuando el propietario no está obligado a facturar, y con paquetes de documentos a costo del proveedor más un margen para quienes sí lo están. Como alternativa para el canal de empresas, una licencia que pague la empresa de transporte por cada propietario afiliado activo, en lugar de cobrarle al propietario.

### 7.4 Economía unitaria

Los números siguientes son supuestos para ordenar la discusión, no mediciones; deben reemplazarse con datos del piloto.

| Concepto | Supuesto | Por propietario de 5 camiones |
|---|---|---|
| Ingreso | $24.900 por camión | $124.500 al mes |
| Costo variable | WhatsApp, lectura con modelos de IA, almacenamiento, proveedor de facturación | Entre $5.000 y $15.000 al mes |
| Soporte | Tiempo humano | Alto en los primeros meses |
| Costo de adquisición de cada cliente | Venta directa en frío a transportadores | Desconocido; el canal vía empresas lo reduciría |

Con un costo de adquisición de $300.000 por cliente y un margen cercano a $100.000 al mes, se necesitarían unos tres meses para recuperarlo. Como las pequeñas empresas abandonan servicios con frecuencia, el valor total que deja cada cliente es muy sensible a cuánto permanezca. Por eso la métrica clave del piloto es la **retención a tres meses**, más que el precio exacto.

---

## 8. Riesgos

| Tipo | Riesgo | Mitigación |
|---|---|---|
| Competencia | Quadre ya cubre buena parte de la propuesta inicial y declara más de 7.500 usuarios registrados (cifra que publica la propia empresa) | Validar las tres hipótesis de diferenciación antes de construir; si no hay un dolor sin cubrir, detener el proyecto |
| Regulatorio | Cambios frecuentes en las normas del RNDC y de la DIAN (resolución compilada en abril de 2026, formato del manifiesto en mayo de 2026) | Lector de manifiestos con versiones, seguimiento de las publicaciones del Ministerio, y un proveedor tecnológico que absorba los cambios de la DIAN |
| Regulatorio | Los términos de uso del RNDC protegen el contenido del portal contra la copia sin autorización y el Ministerio asigna las credenciales por rol (los términos publicados son generales y no mencionan la automatización) | No hacer *scraping*; usar solo el canal de empresas con el servicio web oficial |
| Regulatorio | Protección de datos personales (Ley 1581 de 2012) por manejar documentos de conductores y clientes | Aviso de privacidad, consentimiento y recolección mínima de datos |
| Regulatorio | Políticas de Meta sobre automatización y verificación de negocio | Asistente específico del negocio, con escalamiento a una persona y consentimiento explícito; completar la verificación del negocio al abrir el piloto |
| Técnico | Errores al extraer datos de los manifiestos | Validación aritmética, aprobación humana y no emitir facturas sin aprobación |
| Técnico | Dependencia de un solo proveedor de facturación (Factus no figura por nombre en el listado de la DIAN, y su NIT se cruzará con la lista oficial antes de integrarlo) | Interfaz propia (`BillingProvider`) y al menos dos proveedores integrados |
| Técnico | Bloqueo de IP extranjeras por el RNDC | Alojar en Estados Unidos o pedir una excepción al Ministerio |
| Adquisición | Propietarios poco digitalizados, alto costo de captación y sensibilidad a diferencias de $10.000 | Canal vía empresas de transporte; piloto en un entorno conocido |
| Adquisición | Quadre ofrece 30 días gratis sin tarjeta | No competir por la prueba gratuita sino por un problema que Quadre no resuelve |
| Ejecución | El proyecto es una de varias iniciativas en paralelo | Piloto de seis semanas con criterios de salida definidos |

---

## 9. Plan de validación, hitos y preguntas abiertas

### 9.1 Plan de validación

El objetivo es averiguar, con el menor gasto posible, si hay un problema real que los productos existentes no resuelven. Se divide en dos frentes.

#### 9.1.1 Antes de escribir código (semanas 1 a 2): propietario del piloto

1. **Entrevista con el propietario de cinco camiones**, para entender quién le paga, cómo y en cuánto tiempo, si factura él o le emite documento soporte la empresa, si usa Mis Facturas y quién lo paga, y cuántos manifiestos maneja al mes.
2. **Prueba real de Quadre y Flete durante 30 días** con sus datos, documentando qué le queda sin resolver. Es el experimento más barato y el más informativo: si lo que ya existe le resuelve el problema, el proyecto pierde su razón de ser.
3. **Reunir entre 20 y 30 manifiestos reales** (PDF o foto, con los datos personales anonimizados) para medir qué tan bien se pueden leer automáticamente.
4. **Con esos mismos manifiestos, probar las hipótesis 2 a 6 sobre papel:** cuántos viajes se pagaron por debajo del SICE-TAC, cuántos pagos superaron los cinco días hábiles, a cuánto equivale el ingreso y las consignaciones del año frente al tope de 3.500 UVT, cuánto se retuvo en el año y qué parte sería recuperable según el contador, y si algún viaje se perdió o se retrasó por un documento vencido. Si los números no muestran casos, esas funciones no justifican construirse.

#### 9.1.2 Con Rodar Carga (semanas 2 a 4)

5. Preguntar si es una empresa habilitada con acceso al servicio web del RNDC, quién paga hoy a sus propietarios afiliados, cuántas consultas de "¿ya me pagaron?" recibe y si compraría un panel de autoservicio para ellos (la primera hipótesis de diferenciación).
6. Si la respuesta es afirmativa, solicitar acceso al ambiente de pruebas del servicio web y una carta de intención.
7. Consultar al Ministerio de Transporte si un propietario puede obtener credenciales propias del servicio web, o si ese acceso queda reservado a empresas y otros reportantes.
8. Pedir a Factus una cotización con condiciones para manejar muchos NIT, y cruzar el NIT de FACTUS SAS con el listado oficial de proveedores tecnológicos de la DIAN antes de integrarlo; si no figura, se usa Alegra, Siigo o Dataico.

#### 9.1.3 Criterios de éxito del piloto

El piloto dura seis semanas contadas desde el primer manifiesto procesado. Se considerará exitoso si se cumplen estas condiciones:

- Al menos el 90 % de los manifiestos se extrae con el saldo cuadrado sin intervención humana.
- El tiempo del propietario por manifiesto baja a un minuto o menos, frente a unos 3,6 minutos hoy (una hora y media entre 25 manifiestos).
- El propietario afirma, y paga o promete pagar, por algo que Quadre y Flete no hacen.
- Al menos tres de los cinco camiones se usan semanalmente de forma sostenida.

Si fallan los dos últimos criterios, lo recomendable es cerrar la misión o cambiar de enfoque.

### 9.2 Hitos

| Hito | Contenido | Semana |
|---|---|---|
| M0 | Entrevistas, prueba de Quadre y Flete y cierre de las preguntas abiertas de este documento | 1 a 2 |
| M1 | Prototipo de extracción, sin infraestructura: manifiestos convertidos en datos estructurados y validados | 3 |
| M2 | Bot de WhatsApp en ambiente de pruebas, con aprobación y base de datos de viajes | 4 a 6 |
| M3 | Piloto con el propietario de cinco camiones | 6 a 10 |
| M4 | Emisión de facturas mediante un proveedor tecnológico, para propietarios obligados | 8 a 10 |
| M5 | Decisión: seguir, pasar al canal de empresas o detener | 11 |
| M6 | Si se sigue: piloto con Rodar Carga y, si hay acceso, integración con el servicio web del RNDC | 12 en adelante |

El calendario es indicativo y depende de la dedicación disponible.

El siguiente diagrama muestra los hitos en el tiempo. Las fechas son ilustrativas: el cronograma real cuenta semanas desde el inicio del trabajo, y aquí se supone un inicio el 4 de enero de 2027 solo para poder dibujarlo.

```mermaid
gantt
    dateFormat YYYY-MM-DD
    axisFormat %d/%m
    section Validación
    M0 Entrevistas y prueba de la competencia :m0, 2027-01-04, 14d
    M1 Prototipo de extracción :m1, 2027-01-18, 7d
    section Construcción
    M2 Bot de WhatsApp y base de viajes :m2, 2027-01-25, 21d
    M4 Emisión de facturas :m4, 2027-02-22, 21d
    section Piloto y decisión
    M3 Piloto con el propietario :m3, 2027-02-08, 35d
    M5 Decisión :m5, 2027-03-15, 7d
    M6 Piloto con Rodar Carga :m6, 2027-03-22, 14d
```

### 9.3 Preguntas abiertas

1. ¿El propietario del piloto factura personalmente o la empresa le emite documento soporte? ¿Supera el tope de 3.500 UVT?
2. ¿Quién paga hoy a Mis Facturas (unos $2.500 a $2.950 por documento, según la reunión de origen) y qué trámite se sustituiría?
3. ¿Rodar Carga es una empresa habilitada con acceso al servicio web del RNDC? ¿Le serviría un panel para sus propietarios y qué sistema usa hoy?
4. ¿Puede un propietario obtener credenciales del servicio web, o el Ministerio las asigna solo a empresas y otros reportantes?
5. ¿Cuánto cobra Factus, permite manejar muchos NIT y figura su NIT (FACTUS SAS) en el listado oficial de la DIAN?
6. ¿Pactan las empresas de transporte plazos de pago distintos de los cinco días hábiles del decreto, y cómo se aplican en la práctica a los propietarios?
7. ¿Cuántos manifiestos mueve al mes un camión típico del piloto?
8. ¿Los fletes cuentan para el límite de consignaciones de 3.500 UVT del propietario? Debe definirlo el contador del piloto.
9. ¿Cómo se repartirá la ejecución y la dedicación del equipo?

---

## 10. Fuentes

**Portales oficiales**
- RNDC, manuales y guías (incluye la guía de uso del servicio web, versión 6): https://plc.mintransporte.gov.co/RNDC/Manuales/Manuales-Empresas-de-transporte
- RNDC, aplicaciones (RNDC Transportador): https://plc.mintransporte.gov.co/RNDC/Aplicaciones-RNDC
- RNDC, portal público de consultas: https://rndc.mintransporte.gov.co
- DIAN, proveedores tecnológicos: https://micrositios.dian.gov.co/sistema-de-facturacion-electronica/proveedores-tecnologicos/
- DIAN, Resolución 000165 de 2023: https://normograma.dian.gov.co/dian/compilacion/docs/pdf/resolucion_dian_0165_2023.pdf
- RNDC, términos de uso del portal: https://plc.mintransporte.gov.co/Terms
- Decreto 1017 de 2025 (Diario Oficial 53.250): https://sidn.ramajudicial.gov.co/SIDN//NORMATIVA/TEXTOS_COMPLETOS/5_DECRETOS/DECRETOS%202025/Decreto%201017%20de%202025.pdf
- DIAN, Resolución 000238 de 2025 (UVT 2026): https://normograma.dian.gov.co/dian/compilacion/docs/resolucion_dian_0238_2025.htm
- Estatuto Tributario, art. 437 y Decreto 1625 de 2016, art. 1.6.1.4.3: https://normograma.dian.gov.co/dian/compilacion/docs/estatuto_tributario.htm y https://estatuto.co/dur/1.6.1.4.3
- Meta, precios de WhatsApp Business Platform: https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing
- Meta, política de proveedores de IA: https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/ai-providers
- WhatsApp, política comercial: https://business.whatsapp.com/policy

**Sitios de las empresas (válidos para lo que cada una dice de sí misma)**
- Quadre: https://quadre.app
- Flete: https://flete.com.co
- Factus: https://factus.com.co
- MyFleete: https://myfleete.com
- Misfacturas: https://misfacturas.com.co/Publico/Price

**Fuentes secundarias (orientan, pero no sustituyen la norma)**
- Quadre, guías legales: https://quadre.app/recursos/factura-electronica-transporte-de-carga y https://quadre.app/recursos/decreto-1017-contratacion-directa
- Flete, comparativas escritas por un competidor: https://flete.com.co/flete-vs-quadre/ y https://flete.com.co/flete-vs-myfleete/

**Origen de la idea:** reunión con un contacto del sector el 2026-11-11, de la que no hay documento verificable; sus afirmaciones se citan como relato y no como hechos comprobados.
