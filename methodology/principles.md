# Principios de una buena metodología Claude

Qué características hacen útil a una metodología de trabajo con un agente de IA.

## Características

1. **Explícita** — vive en archivos versionados que el agente lee. No es conocimiento tácito.
2. **Refinable** — tiene un loop de mejora declarado (ver [improvement](../process/improvement.md)).
3. **Mensurable** — métricas concretas (turnos por fase, re-entregas, incidencias, complejidad estimada vs real).
4. **Agnóstica del profile en su core** — `general/` no menciona paths, comandos ni servidores. Lo específico vive en `profiles/<profile>/` o en el overlay del adoptante.
5. **Personalizable sin romper el equipo** — `personal/<usuario>.md` puede estrechar o agregar, no relajar (ver [personal-vs-team](personal-vs-team.md)).
6. **Importable** — los proyectos consumen Neb sin copiarlo: el arranque del núcleo llega a sus sesiones sin que el proyecto lo importe, y lo que su `CLAUDE.md` importa —hoy, archivos de su profile— lo toma con `@imports` estables; mover contenido interno no los rompe.
7. **Reflexiva** — la metodología se aplica a sí misma: editarla es un requerimiento que sigue sus propias fases y gates (profile `self-applied`; la excepción es la [adecuación a la plataforma](../profiles/self-applied/platform-adaptation.md), con su propio piso), por lo que el repo es ejemplo vivo de su propio uso (dogfooding). `self-applied` no es un profile de dominio periférico sino parte integral del núcleo.

> Neb promete al adoptante no reducir estas características: promesa «Principios que no se reducen», [promises.md](promises.md).

## Fases vs políticas

- **Fases**: lineales y secuenciales (planning → execution → delivery). Orden en `general/index.md`.
- **Políticas**: transversales, aplican siempre. Canónicas: `communication.md`, `correspondence.md`.

Cuando un archivo crece y mezcla fase + política, separar.

**Cuándo separar mixtos** (metodología/proceso):

- **No separar preventivamente**. La fragmentación excesiva viola el principio "una sola fuente de verdad".
- **Separar cuando hay fricción real al consultar**: e.g. al buscar la matriz de cobertura por fase, se navega un archivo de catálogo conceptual; al buscar un principio, se navega un archivo de matrices procedimentales.
- **Abrir REQ de patch separado** por cada mixto que justifique split. Cada split es una decisión de granularidad propia, no una refactorización en bloque.

### Capas del repo y test de pertenencia

Cada `.md` vive en la capa cuyo test de pertenencia cumple (mapa de capas en [`../general/index.md`](../general/index.md) § "Capas del repo"):

| Capa | Test de pertenencia |
|---|---|
| `general/` | ¿Se consulta SIEMPRE, agnóstico de fase y de naturaleza del cambio? (política de operación base) |
| `methodology/` | ¿Define un criterio/vocabulario/catálogo/principio que el proceso CONSULTA, sin prescribir pasos? |
| `process/` | ¿Prescribe pasos/gates atados a una FASE del ciclo 1–9? |
| `workflow/` | ¿Describe el ciclo de vida de un ARTEFACTO que se produce/persiste? |
| `tooling/` | ¿Es hook/recurso opcional, no lineamiento del baseline? |

> **Excepción `docs/`**: la carpeta `docs/` (documentación de cara al adoptante — explicación en `how-it-works.md`, guías how-to en `user-guide.md`) **no** se gobierna por este test: es documentación para humanos, no lineamiento que el agente aplique en el flujo. Sus archivos no se clasifican como Metodología/Proceso.

### Fronteras cohesivas deliberadas

Algunos archivos mezclan capas **por cohesión de dominio** y NO se fragmentan: separar dañaría más la navegación de lo que la pureza aportaría. Son excepciones explícitas, no deuda:

- [`version-control.md`](../process/version-control.md) — git como dominio cohesivo (criterio + operaciones + CHANGELOG); el formato de commit, que es lo customizable, sí se extrajo a [git-conventions.md](git-conventions.md).
- [`../general/agents.md`](../general/agents.md) — catálogo de subagentes del harness de Claude Code + selección; referencia transversal consultada en cualquier fase.
- [`../general/incidents.md`](../general/incidents.md) — protocolo reactivo P1/P2, paralelo al ciclo lineal 1–9; el ciclo de vida del artefacto INCIDENT MD sí vive en `workflow/changes.md`.
- [`plan-review.md`](../process/plan-review.md) — proceso + plantilla de briefing + criterio de activación, intrínsecos entre sí.
- [`roles-catalog.md`](roles-catalog.md) — catálogo + evolución, cohesivos; la invocación (cuándo/cómo) sí vive aparte en `process/roles-invocation.md`.
- [`platform-assumptions.md`](platform-assumptions.md) — tabla de supuestos de plataforma + los issues relacionados de cada fila + su mantenimiento (alta, re-verificación, retiro, issues relacionados e ID), cohesivos: el mantenimiento se aplica fila por fila.
- [`personal-vs-team.md`](personal-vs-team.md) — la regla de convivencia personal/equipo incluye el gate "Claude avisa ante un override que contradice el baseline"; cohesivo con la regla, no se separa a `process/`.

### Puntos de customización

Archivos diseñados para que el adoptante los **sobreescriba** sin tocar el resto del núcleo (característica «Personalizable», § "Características"): [coding-standards.md](coding-standards.md), [git-conventions.md](git-conventions.md), [done-criteria.md](done-criteria.md), [`../general/communication.md`](../general/communication.md) (interacción), [`../general/correspondence.md`](../general/correspondence.md) (correos a terceros), [`../workflow/memory.md`](../workflow/memory.md) § "Memoria del equipo" (los lugares de la memoria del equipo; los declara solo el overlay), [personal-vs-team.md](personal-vs-team.md). El contrato "el override estrecha o agrega, nunca relaja" los protege de romper el baseline.

Esta es la **lista canónica** (customizable **por diseño**), toda **materializada** —cada uno con su bloque `> Punto de customización`—: `coding-standards.md`, `git-conventions.md`, `done-criteria.md`, `communication.md`, `correspondence.md`, `workflow/memory.md` (§ "Memoria del equipo"). La sede que la enumera —[personal-vs-team.md](personal-vs-team.md) (preconfigurados)— la espeja. Al agregar un punto, o al materializar uno pendiente, sincroniza esa sede.

## Contexto especializado antes de inferir

Ante un tema fuera del antecedente registrado en skills, en la memoria del proyecto o en la memoria del equipo (si el adoptante la declara), Claude consulta primero los skills aplicables. Si el tema sigue sin cobertura y el impacto del REQ es medio o alto, propone abrir un REQ de research antes de proceder. No infiere desde el vacío en temas especializados.

Jerarquía: skills disponibles → research vigente → inferencia de Claude.

## Suposiciones explícitas antes de afirmar

Toda afirmación se respalda en evidencia del turno actual o se declara como suposición. Evidencia del turno es la fuente que quien afirma leyó y cita; el hallazgo de un **rol delegado** (un subagente o un paso de workflow) es una afirmación a respaldar, no evidencia propia:

- Sostiene una pregunta o una opción al dev («deliberado», «decisión de negocio», «no corre») → lleva la fuente que el rol principal leyó o va marcado `[asumido]`.
- Sostiene la corrección de un artefacto del REQ (el plan, el registro, el entregable o el changelog) → la corrección se apoya en la fuente que el rol principal leyó, no en el reporte del rol; si el rol principal no la encuentra, el hallazgo no se aplica y pasa al dev como pregunta. Si el gate exige re-revisión (cierre de Fase 4, pre-ejecución de Fase 7), su briefing cita la fuente de cada corrección.

Hay dos clases de suposición a vigilar:

- **Estado concreto sin verificar** (brecha de contexto): afirmar sobre un archivo, dato, dependiente, configuración o el motivo de un estado existente, cuya fuente existe localmente pero no fue consultada en el turno actual. Acción: verificar en la fuente (lectura, grep, LSP, consulta al sistema). La memoria y los skills cuentan como verificación solo en los términos de § "Fuente de verdad: el repo y el estado actual".
- **Dominio sin antecedente** (dominio desconocido): inferir sobre un dominio sin cobertura en skills, memoria del proyecto, memoria del equipo o research vigente. Acción: aplicar "Contexto especializado antes de inferir" — proponer abrir REQ de research si el impacto es medio/alto (ver [`../profiles/research/conventions.md`](../profiles/research/conventions.md) § "Modos de disparo").

Output esperado:

- Plan (Fase 3): el plan separa dependientes/datos **verificados** (con la fuente: grep `X`, lectura de `Y:Z-W`, LSP; skill `<nombre>` o memoria `<archivo>`, en los términos de § "Fuente de verdad: el repo y el estado actual") de los **asumidos sin verificar** (con la razón y la acción pendiente). Cuando la Re-verificación alcanza a un supuesto de plataforma del diseño, lo que de él se puede probar en una sesión desechable no cabe entre los asumidos ([platform-assumptions.md](platform-assumptions.md) § "Mantenimiento").
- Cierre de edit (Fase 4): Claude menciona qué fuentes consultó vs cuáles dio por entendidas por contexto previo.
- Corrección de un artefacto del REQ (cualquier fase): quien corrige una regla, un criterio, una cifra o una afirmación que el REQ ya había escrito en uno de sus artefactos actualiza, antes de presentar la corrección al dev o a una re-revisión, lo que depende de lo corregido en los artefactos de ese REQ: los pasajes que lo aplican o lo repiten, y las cifras, listas y órdenes calculados con el valor anterior. Sin eso, el dependiente sigue afirmando lo que la corrección desmintió.
  - La actualización no alcanza lo que registra un momento, como el plan ya aprobado o una entrada fechada del registro.
  - En `self-applied`, los punteros a un archivo o una sección que se mueve o se renombra siguen el eje 3 de § "Coherencia global sobre cambio mínimo".
- Contenido de una corrección (cualquier fase): lo que se escribe para corregir un hallazgo es contenido nuevo del artefacto, no solo la respuesta a ese hallazgo. Si se coteja solo con el hallazgo, la corrección lo cierra y abre otro en la pasada siguiente. Quien corrige, antes de presentarlo al dev o a una re-revisión, o de aplicarlo como corrección menor:
  - da fuente a todo lo que ese texto afirma, no solo a lo que el hallazgo señaló;
  - prueba la pieza que agrega o cambia (una regla, un criterio, un paso, una rama de código o una guarda) contra los casos que el REQ ya tiene escritos para ella y contra lo que ya fijan el resto del artefacto y el contrato de lo que la pieza lee o invoca. Si la corrección agrega al entregable o, en Fase 7, al procedimiento de entrega una pieza que no existía, o si es la segunda o una posterior sobre la misma pieza, enumera además, y prueba, las variantes de lo que la pieza decide: quién o qué la activa, qué recibe, qué deja fuera y qué pasa después. Una pieza es nueva si antes nada producía su resultado (calcular, aceptar, exigir, avisar, detener), aunque aplique una regla que ya existía; sumar una condición, una excepción o una rama a la que ya lo producía, moverla o quitarla es cambiarla. Cuando enumera, y en toda corrección de fondo ([`../process/execution.md`](../process/execution.md) § "Cierre de Fase 4 (gate de subagente)", «De fondo y de redacción») que agrega o cambia una pieza del entregable o de ese procedimiento, presenta junto a la corrección cada caso o pasaje contra el que la probó, con su resultado y si lo midió o lo razonó;
  - suma lo menos posible: no agrega lo que no piden el hallazgo, el dev ni una regla que lo exija por esta corrección, y, si quitar la afirmación o declarar su límite cierra el hallazgo, lo prefiere a ampliarla. Quien corrige pide OK del dev antes de agregar o ampliar una pieza para cubrir lo que el plan aprobado descartó, dejó fuera de alcance o aceptó cubrir solo en parte, aunque lo pida el hallazgo o una regla.
- Respuesta exploratoria (cualquier fase): si un hecho citado no se verificó en el turno actual, marcarlo `[asumido]`, `[memoria sin re-verificar]` o `[dominio sin research]`.
- Correo a terceros (antes de pasárselo al dev): cada afirmación de hecho con su fuente primaria, sin marcadores en el cuerpo; contrato en [`../general/correspondence.md`](../general/correspondence.md) § "Verificación de los hechos".
- Pregunta o menú al dev (cualquier fase): la premisa se verifica antes del menú o se marca; contrato, y caso del motivo de un estado que parece deliberado, en [`../general/communication.md`](../general/communication.md) § "Elecciones: menú de selección".

Aplica a todos los profiles. Cubre dos huecos: (a) incluso con skill cargado y memoria vigente, una sesión puede asumir el estado concreto de un archivo sin haberlo abierto; (b) Claude puede confundir analogías superficiales del entrenamiento con conocimiento real del dominio.

Operacionalización: subagente `context-completeness-reviewer` (ver [`../agents/context-completeness-reviewer.md`](../agents/context-completeness-reviewer.md)) audita formalmente las suposiciones en plan-review (Fase 3), cierre de implementación (Fase 4) y pre-entrega final (Fase 7).

## Fuente de verdad: el repo y el estado actual

La fuente de verdad de un dato es donde se produce: el repositorio (commits, ramas, archivos y sus trailers) y el estado actual del sistema (lo que sirve un ambiente, lo que responde una base o un servicio). Cada uno responde lo suyo: el repo, qué está versionado; el sistema, qué corre. Si divergen, lo que corre se lee del sistema y no se infiere del repo.

**Alcance:** lo que se guarda sobre el estado del repo o de un sistema en `neb.db`, en la memoria, en los artefactos del flujo (registro, plan, bitácora, pendientes), en un skill o en un documento de conocimiento, y el diseño de esos almacenes. El modelo de datos de un producto queda fuera.

Lo que se lee sin salir de la máquina —el clon, sus archivos, `neb.db`— **se lee de la fuente al momento y no se persiste**: la copia se desfasa y, citada, pasa por evidencia sin serlo. Lo que git responde es derivable aunque un force-push o el borrado del clon puedan perderlo. Persistirlo —porque la lectura es lenta, porque la copia sobreviviría al clon o porque el pedido lo nombra— es una decisión del dev, presentada con su tradeoff y con la variante que no lo persiste como opción. Leer un ambiente, aunque sea en solo lectura, es tocarlo: no es una lectura local, y por eso su dato puede guardarse como dato verificado. Si esa lectura pide OK lo decide [`../general/communication.md`](../general/communication.md) § "Qué dispara un gate", no esta sección.

Lo que se persiste como evidencia es de una de dos clases:

| Clase | Qué es | Regla |
|---|---|---|
| **Constancia de un momento** | Un hecho que la fuente no conserva, o que su fuente purga (los transcripts, supuesto R35): qué commit se validó y quién lo validó, qué diff vio el dev, qué aprobó o decidió, qué se desplegó, qué sesión trabajó un REQ, el origen de un pendiente, lo que se observó en una lectura o una prueba como evidencia fechada de un plan o de una validación, el uso medido al cierre | Se conserva y no se re-deriva (§ "Suposiciones explícitas antes de afirmar", «no alcanza lo que registra un momento»). Dice lo que era entonces y no es evidencia del estado actual: para afirmarlo se lee la fuente |
| **Dato verificado** | Un dato de un ambiente, de un tercero o que solo el dev tiene, guardado para que otra sesión lo use sin volver a leerlo | Se persiste solo por indicación del dev —lo declara verificado, o da su OK al cambio que lo guarda— y con su **marca de verificación**: `verificado: AAAA-MM-DD` (la fecha en que se confirmó contra la fuente) y `Fuente:` (comando, archivo, commit o quién lo dijo) |

- **Sin marca no es evidencia.** Un dato de un ambiente o de un tercero se puede anotar sin indicación del dev, pero sin marca. Un dato persistido que no es constancia de un momento ni lleva marca de verificación orienta dónde leer; para afirmar, quien lo cita lee la fuente o lo marca `[memoria sin re-verificar]`. Con marca, lo cita con su fecha; con más de 30 días, o si es volátil (versiones, deploys, IDs), lo vuelve a verificar antes de apoyar en él un plan o un gate.
- **Almacén con regla propia.** La tabla de supuestos de plataforma ([platform-assumptions.md](platform-assumptions.md) § "Mantenimiento") y los research ([`../profiles/research/conventions.md`](../profiles/research/conventions.md) § "Modos de disparo" y § "Obsolescencia") se rigen por su regla, que fija su alta y su re-verificación o su reemplazo. Otro almacén entra a esta lista por un REQ.
- **Lector sin acceso a la fuente.** Escribir un dato para quien no puede leer la fuente (el `## Relevo` del Change MD, que lee quien continúa en otra máquina) no es copia; quien lo lee lo cita como constancia de la captura, con su fecha.
- **Copias anteriores.** La copia de un dato derivable que una regla o una plantilla vigente ya pide sigue, también en cada instancia nueva de esa plantilla, hasta que un REQ la retire; no es precedente para un campo nuevo.
- **Fuera de alcance.** Los espejos de una regla dentro del repo, que rige § "Eliminar" («una sola fuente de verdad»).

## Reglas de proceso y mecanismos de plataforma

Una regla del núcleo —una **regla de proceso** o un punto de customización— dice qué se exige: un gate, su condición de paso; otra regla, el output que exige. Un **mecanismo de plataforma** es cómo Claude Code lo cumple hoy: subagentes, workflows, modelo, esfuerzo, hooks, herramientas de la interfaz. Las reglas del núcleo se escriben sobre lo primero:

- **Lo que se exige, primero.** Una regla enuncia su condición de paso o su output. Si nombra un mecanismo de plataforma, lo presenta como el vigente, y el comportamiento del que depende tiene fila en [platform-assumptions.md](platform-assumptions.md); cómo entra, se re-verifica, se cita y sale una fila lo define su § "Mantenimiento". Las menciones anteriores a este principio quedan cubiertas por su fila y se reescriben cuando un REQ cambie la regla que las contiene.
- **No reimplementar lo nativo.** Si la plataforma ya trae la capacidad con su propia guía de uso, Neb no la redefine (ver el último punto de § "Anti-patrones").
- **El costo es del mecanismo.** Modelo y esfuerzo se eligen en el mecanismo; ninguna regla cambia por ellos. En un gate (plan-review de Fase 3, cierre de Fase 4 y pre-ejecución de Fase 7), bajar el modelo o el esfuerzo del revisor respecto de la sesión pide OK del dev (supuesto R20 de [platform-assumptions.md](platform-assumptions.md)). El número de revisores de un gate no es costo: lo fija la cobertura mínima por fase ([`../process/roles-invocation.md`](../process/roles-invocation.md)).
- **Si un supuesto cambia, cambia el mecanismo.** Si un supuesto ya no se cumple, el REQ que se apoya en él ajusta el mecanismo y conserva la condición de paso o el output de la regla.

Una regla que fija el mecanismo como si fuera lo exigido queda desactualizada con cada versión de la plataforma, o limita a Claude, sin que nada lo señale.

## Anti-patrones

- Documentación que repite el código. **No documentar** (criterio para Fase 8, ver [`../process/documentation.md`](../process/documentation.md)): cambios triviales (typo, una línea), listas de archivos modificados (el VCS ya las tiene), estado temporal (ramas, PRs en revisión), decisiones evidentes leyendo el código, logs de "qué hicimos hoy".
- Reglas absolutas sin "por qué".
- Versionado por fecha en el nombre del archivo (git ya tiene historial). *Excepción*: artefactos donde el orden cronológico es información de valor primaria (`<proyecto>/changes/`, incluido `changes/plans/`) — la fecha en el nombre permite ordenar/filtrar sin abrir git log y resiste renombres.
- Sincronizar manualmente entre proyectos (por eso este repo existe).
- **Instruir a Claude cómo razonar o ejecutar internamente, en lugar de qué producir.** Algoritmos paso a paso para tareas de inferencia natural, ciclos de self-management (cambiar modelo, restaurar modelo, etc.) o duplicación de instrucciones del prompt de sistema consumen contexto sin agregar valor — Claude ya las hace solo. Especificar el output esperado o asignar la responsabilidad a un rol.

## Coherencia global sobre cambio mínimo

El prompt de sistema base de Claude prescribe cambio mínimo: no refactor, no cleanup adyacente, default no comments. Para código fuente es virtud. Para entregables del profile `self-applied` (metodología, proceso, artefactos auto-aplicados) es vicio: una edición localizada puede invalidar vocabulario canónico, referencias cruzadas o invariantes que solo se manifiestan cuando otra sesión aplica el lineamiento.

**Override (solo profile `self-applied`)**: antes de cerrar una edición, Claude verifica los tres ejes:

1. **Vocabulario canónico** — ENUM de estados ([../workflow/index.md](../workflow/index.md)), glosario abstracto ([vocabulary.md](vocabulary.md)), distinción metodología/proceso (§ "Fases vs políticas" en este archivo). Términos introducidos o modificados se clasifican según el canónico, o se justifica el cambio del canónico mismo.
2. **Dependientes cross-file** — `grep` del concepto, archivo o regla editada en todo el repo. Match afectado = otro archivo depende semánticamente del término (cita la regla, importa el archivo, replica el ENUM). Los matches afectados se incluyen en el plan o se justifica por qué no aplica.
3. **Referencias** — enlaces relativos, anclas, `@imports` y citas de sección resuelven a un archivo vigente y a un encabezado de ese archivo. Una «§» cita al archivo que el verificador le atribuye —el enlace o la ruta `.md` justo antes de ella; las demás formas, en el docstring de `bootstrap/check-references.py`— y, si no le atribuye ninguno, al propio archivo, aunque la línea nombre otro. Mover, renombrar o dividir un archivo o una sección arrastra, en el mismo REQ, a sus consumidores de neb y del overlay del adoptante.

**Exclusión** (alineada con [`../process/plan-review.md`](../process/plan-review.md) § "Cuándo aplica"): cosméticos puros — typos sin término canónico, reordenamientos dentro de una sección, fix de enlaces rotos. Para esos basta "Detectar y reportar (no fix silencioso)" más abajo; la exclusión no los exime del verificador de referencias de `self-applied` ([`../profiles/self-applied/deployment.md`](../profiles/self-applied/deployment.md) § "Validación").

**Cobertura**: solo `self-applied`. El resto de profiles listados en [../profiles/index.md](../profiles/index.md) sigue el cambio mínimo del prompt de sistema base; ampliaciones específicas se declaran en `profiles/<X>/conventions.md`.

**Relación con otros gates**: este principio es turno-a-turno (Claude lo aplica antes de cerrar cada edit). El subagente `qa-process-engineer` audita formalmente los tres ejes en Fase 3 (plan-review), Fase 4 (gate de cierre) y Fase 7 (pre-entrega) — ver `profiles/self-applied/roles.md`; en esos gates, el eje 3 lo respalda el extracto del verificador de referencias ([`../profiles/self-applied/deployment.md`](../profiles/self-applied/deployment.md) § "Validación"). "Detectar y reportar (no fix silencioso)" más abajo es reactivo (qué hacer al encontrar inconsistencia mientras editas).

## Lineamientos para editar MDs

Editar la metodología es aplicarla (ver § "Características" — Reflexiva): estos lineamientos son núcleo, no periferia de un profile.

**Criterio de corte**: si eliminar una frase no cambia el comportamiento esperado del **consumidor**, no escribirla; si ya está, eliminarla. El consumidor es por defecto el agente (redacción normativa, austera); la documentación de cara al adoptante —`docs/` (excepción de § "Capas del repo y test de pertenencia") y el `README.md`— tiene como consumidor a un humano y **admite** más contexto, ejemplos y analogías moderadas (no es lineamiento que el agente aplique en el flujo).

El criterio tiene además un **piso inferior**: la suficiencia (§ "Claridad") — no cortar por debajo de lo que el consumidor necesita para actuar.

**Señal de longitud**: un párrafo, viñeta o fila de más de 600 caracteres es señal para que quien lo edita lo revise, no un tope; si se lee claro, se queda.

### Eliminar

- Prosa motivacional o justificativa ("para que el equipo...", "esto evita que...") salvo cuando el "por qué" cambia el comportamiento en edge cases.
- Instrucciones procedimentales internas que prescriben el razonamiento de Claude — conservar el output esperado o la asignación a un rol, no el procedimiento.
- Frases cliché o de relleno ("la metodología es evolutiva", "brevedad, no silencio").
- Encabezados y separadores `---` ornamentales que no abren contenido nuevo.
- Listas tipo "Cuándo leer esto" / "Para qué sirven" cuando son obvias del nombre o contexto.
- Re-explicaciones de reglas ya enunciadas en el mismo archivo.
- Historia de la regla: qué decía antes, desde qué versión rige o qué requerimiento la introdujo (no la evidencia con que se verificó un supuesto de plataforma). Vive en el CHANGELOG o en el registro del requerimiento, y la saca quien edita el párrafo, la viñeta o la fila que la contiene. Se conserva lo que hoy obliga por compatibilidad —un término anterior que los registros viejos siguen usando, un formato que el código aún lee—, sin el relato.
- Ejemplos que solo re-ilustran una regla ya clara. Antes de cortar un ejemplo aplica la tría: si carga un matiz de conducta aún no enunciado, conviértelo en norma (eleva el matiz a regla); si solo re-ilustra, córtalo; si es una cita literal que Claude debe emitir, consérvala (§ "Conservar").
- Redundancias entre archivos — una sola fuente de verdad, enlazar desde el resto. Excepción: el espejo que el arranque lleva de una regla cuya sede se lee a demanda. Quien lo escribe o lo edita conserva el gate o el acto, su condición, su momento y su sujeto: lo que falte de esos cuatro, la sesión no lo aplica. Si la sesión necesita la sede para actuar, el espejo la nombra y dice cuándo leerla. No copia el procedimiento.

### Conservar

- Comandos exactos, paths, snippets de código.
- Tablas (alta densidad de información, quick-lookup). Al escribir o editar un párrafo o una lista, tres o más casos con los mismos campos van en tabla.
- Frontmatter YAML (`name`, `description`, `type`).
- Citas literales que Claude debe emitir (entre `>`).
- Enlaces relativos a otros archivos.
- El "por qué" cuando determina decisiones en edge cases (no cuando es justificación general).

### Claridad

- **Regla como contrato de output, no como narración del lector.** Redacta qué se produce o qué conducta se espera (observable en el turno), no el efecto en el lector ("el dev obtiene…", "el lector baja al detalle si lo necesita").
- **Término canónico, una sola acepción** (cara redaccional de § "Coherencia global sobre cambio mínimo" eje 1 — vocabulario canónico): no lo reuses en su sentido coloquial (p.ej. "foco", "hilo") ni prestes el marco de un concepto para nombrar otra distinción.
- **Claridad sobre compresión.** Cortar relleno no es empacar condición + acción + opciones en una etiqueta telegráfica densa. Si una frase obliga al lector a reconstruir el referente, desempácala.
- **Suficiencia: condición, acción y consecuencia.** Contrapeso de § "Eliminar": una regla normativa está completa cuando enuncia su condición de aplicación, la acción/output esperado y qué se rompe si se omite. Cortar por debajo de ese piso es *escuetez falsa*, no austeridad — el "por qué" que se conserva es el que determina decisiones en edge cases (§ "Conservar").
- **Sujeto de una obligación.** Una obligación deja en su misma oración a quién le toca: lo nombra su sujeto o lo identifica su disparador. Sin esto, la regla hereda pasos a quien no la toca.
  - **A quién le toca.** Salvo la que nombra como sujeto a todo REQ de su alcance, o a cada fase, turno o fecha, le toca a quien cambia su objeto —la regla, el supuesto o el artefacto que protege— o se apoya en él: lo cita, usa su output o depende de su comportamiento.
  - **Límites.** Un evento del objeto, como un supuesto que deja de cumplirse, no la acota por sí solo. Editar el archivo que la contiene no la dispara, salvo que su objeto sea la edición misma (§ "Coherencia global sobre cambio mínimo"); usar el mecanismo vigente de un gate no dispara la que protege el supuesto de ese mecanismo.
  - **Cuándo aplica.** Al agregar, mover, partir o corregir una obligación; las anteriores a esta regla se ajustan cuando un REQ cambie la regla que las contiene.

### No tocar

- Estructura de carpetas.
- Nombres de archivos (renombrar rompe lo que los referencia por ruta desde fuera del árbol versionado, como el overlay del adoptante, el hook `pre-push` instalado en el clon del mantenedor o lo que un `settings.json` o un `CLAUDE.md` tomen del clon).
- Idioma según convención: **español** en prosa (variedad de este repo: mexicano/tuteo — punto de customización, ver [`../general/communication.md`](../general/communication.md) § "Idioma"); inglés en identifiers/comandos/paths y términos tecnológicos; el mensaje de commit, según [git-conventions.md](git-conventions.md) § "Formato".
- Enlaces que apunten a secciones eliminadas: redirigir al archivo o sección equivalente, no dejar enlace roto.

### Declarar (nunca Patch)

- Cambiar la fuerza o el alcance normativo de una regla no es redacción: relajar o endurecer un lineamiento del baseline (recomendación ↔ obligación), o promover un ejemplo, hipótesis o prosa explicativa a regla, se declara como tal en el plan y en el fragmento del CHANGELOG, y clasifica como Minor o Major según el `CLAUDE.md` del repo § "Versionado SemVer" — nunca Patch.

### Detectar y reportar (no fix silencioso)

- Inconsistencias entre archivos (mismo concepto con valores distintos: numeración de fases, comandos, paths).
- Reglas duplicadas con variaciones leves: identificar la canónica antes de borrar las otras.
