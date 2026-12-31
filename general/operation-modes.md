# Modos de operación

Política transversal: qué OK del dev pide Claude durante el trabajo de un requerimiento. Un **modo de operación** decide quién autoriza las acciones para las que las reglas piden un OK: el dev en cada una, o el OK que dio al plan. No cambia la condición de paso de ningún gate ni lo que pide el arnés.

## Los tres modos

| Modo | Identificador | OK que pide Claude | Hallazgo tangente menor |
|---|---|---|---|
| Normal (por omisión) | `normal` | Los que piden las reglas, como están escritas | Mención y pendiente sin OK ([communication.md](communication.md) § "Hilo conductor y captura de tangentes"), más la oferta de tratarlo en una sesión hija (§ "Sesiones hijas") |
| Desatendido | `unattended` | Uno: la aprobación del plan. Ese OK cubre todo OK que las reglas del núcleo, del profile, del overlay o las reglas personales del dev piden después, salvo lo de § "Lo que ningún modo cubre" y lo que el overlay fija o «Reglas personales» manda pedir (§ "Configuración") | Mención y pendiente; Claude lanza la sesión hija sin preguntar |
| Customizado | `custom` | La aprobación del plan y los de cada clave que valga `ask` (§ "Claves"); un OK sin clave se pide | Según la clave `child_session` |

El identificador es la forma del modo en `config.json`, en la línea del plan y en el anuncio. En prosa, y en el prompt del dev, vale también su nombre («modo desatendido»).

- **El OK único** es la aprobación explícita de un plan presentado con su línea de modo (§ "El plan en un modo distinto de `normal`"). Una aprobación implícita, o la que va en el propio pedido de un fix trivial, no cubre nada: ese trabajo corre en `normal`.
- **Antes del plan.** Con un modo declarado que cubre `clarification`, lo que Claude habría preguntado va al plan como suposición; el dev lo ve al aprobar.
- **Sin requerimiento** (conversación libre) rige `normal`.
- **Quién lo declara.** El dev (§ "Configuración"); Claude no adopta por su cuenta un modo distinto de `normal`.
- **Prevalencia.** Donde una regla pide un OK del dev sin nombrar los modos, en un modo que lo cubre rige este archivo; no es un conflicto de reglas ([`../process/phase-transitions.md`](../process/phase-transitions.md) § "Conflictos y vacíos normativos (always-on)").

## Lo que ningún modo cubre

| No lo cubre | Qué pasa en modo desatendido |
|---|---|
| La aprobación del plan inicial | Se pide siempre: la sesión presenta el plan y espera. La de un plan delta es la clave `replanning` (§ "Claves") |
| La condición de paso de un gate: los deterministas del profile, el gate de subagente de Fase 4 y de Fase 7, el plan-review y las filas del plan de pruebas | Los gates corren igual. La salida que pide OK del dev (descartar un hallazgo, el corte por convergencia, aceptar una fila que no cumple, eximir un gate, bajar el nivel de un revisor) no se toma durante el trabajo: el gate pasa por su condición o es un paro. Tampoco se toma la corrección que agrega o amplía una pieza para cubrir lo que el plan aprobado descartó, dejó fuera de alcance o aceptó cubrir solo en parte ([`../methodology/principles.md`](../methodology/principles.md) § "Suposiciones explícitas antes de afirmar", «Contenido de una corrección»): el OK de ese plan no la cubre, tampoco por un plan delta (§ "Claves", `replanning`) |
| La revisión que una regla le pide al dev como condición: leer el diff de un pull request ajeno antes de incorporarlo ([`../profiles/self-applied/deployment.md`](../profiles/self-applied/deployment.md) § "Incorporar un PR") | Paro |
| Un dato o una decisión que solo el dev tiene, como qué hacer con los ítems de «Pendiente de entrega» o la vuelta atrás de un incidente que [incidents.md](incidents.md) le deja al dev | Si no bloquea, Claude procede bajo la suposición más razonable y la nombra ([communication.md](communication.md) § "Elecciones: menú de selección"); si bloquea, paro |
| El paso que el dev, el equipo o una regla le reservan a una persona, o que Claude no puede hacer porque le negaron la vía o porque ninguna que el OK del plan cubra funcionó ([communication.md](communication.md) § "Avance del trabajo: ejecuta-y-reporta vs. gate", «Con el OK, ejecuta Claude»). Si lo reservado es el OK y no el paso, rige «Reglas personales» o lo fijo (§ "Configuración") | Paro: el paso va en el reporte final, con su motivo y con lo que esa regla manda ofrecer antes de pasarlo: el permiso para la vía negada y otras que Claude conozca, o la excepción a la reserva |
| La excepción a una prohibición: saltar hooks, forzar un push sobre la rama principal, reescribir historia compartida, editar un bloque `<!-- human -->` | Claude no la toma, salvo que el plan aprobado la nombre una por una; si el trabajo no avanza sin ella, paro |
| Un asunto tangente que bloquea el foco, o de seguridad o pérdida de datos | No va a una sesión hija: es un paro, y su menú ([communication.md](communication.md) § "Hilo conductor y captura de tangentes") va en el reporte final |
| Los OK de la memoria del equipo ([`../workflow/memory.md`](../workflow/memory.md) § "Memoria del equipo") | Claude no los pide ni los da por dados: lo que falte por guardar o por publicar queda en un pendiente, y Claude lo dice |
| Los OK de un comando o un skill que el dev invoca fuera del requerimiento, y las ofertas y los menús del arranque (los pasos guiados de una migración, encender la actualización automática, instalar Python) | No se hacen; quedan para una sesión que no esté en modo desatendido ni sea hija |
| Aplicar a la metodología un ajuste que sale de la retroalimentación ([`../process/improvement.md`](../process/improvement.md) § "Aplicar un ajuste") | Claude lo propone en su reporte final y da de alta el pendiente: aplicarlo o aportarlo espera la decisión del dev |
| Lo que pide el arnés (permisos, clasificador, instrucciones de la plataforma) | Prevalece: Neb deja de pedir sus OK, no los de la plataforma. No cuentan aquí las reglas personales del dev (su `personal/<usuario>.md`, su `~/CLAUDE.md`, el `<proyecto>/.claude/personal.md` o su memoria) ni el `CLAUDE.md` de un proyecto: los rige «Reglas personales» (§ "Configuración") |

**Según el modo.** Claude no averigua si el dev está frente a la sesión: decide por el modo. En modo desatendido aplica la columna de arriba esté o no el dev, y donde dice «paro» detiene ese tramo sin interrumpir el resto del trabajo con una pregunta. En modo customizado, lo de esta tabla, y todo lo que este archivo manda a un paro, se pide o se ofrece en su momento, como en `normal`: es el OK sin clave. La aprobación del plan, lo que pide una clave en `ask`, lo fijo y lo que «Reglas personales» manda pedir se piden en su momento en todo modo.

**Paro.** En modo desatendido, Claude detiene el tramo que no puede seguir y continúa con lo que no depende de él. Anota en el registro qué quedó a medias y si es reversible, da de alta el pendiente y lo dice en su reporte final ([communication.md](communication.md) § "Reporte de error o bloqueo"), con la decisión que le falta al dev como menú; con su respuesta, el tramo se reanuda. Si lo detenido es parte del requerimiento, Claude marca su estado con el sufijo `Bloqueado` ([`../methodology/vocabulary.md`](../methodology/vocabulary.md) § "Estados del requerimiento"). Una vía que falla no detiene la acción mientras el OK del plan cubra otra; una que le niegan a Claude sí la detiene, y Claude no busca otra para ella. No cuenta como vía negada la llamada que un hook de Neb niega con un motivo que dice cómo hacerla: Claude la corrige y sigue. El push del requerimiento que el remoto rechaza es un paro ([`../process/version-control.md`](../process/version-control.md) § "Integración a la rama principal", «Rechazo»). También es un paro la contradicción entre dos reglas sobre una acción con propiedad de gate, fuera de la prevalencia de este archivo.

## Claves

Vocabulario del modo customizado y de lo que el overlay fija (§ "Configuración"). Cada clave agrupa los OK de su sede; lo que la sede exige además del OK (gates previos, evidencia, reporte) sigue rigiendo.

| Clave | OK que agrupa | Sede |
|---|---|---|
| `clarification` | La confirmación de la clarificación y de los roles, y las sugerencias de research y de plan mode | [`../process/planning.md`](../process/planning.md) § "Clarificación", § "Sugerencia de research" y § "Sugerencia de plan mode"; [`../process/roles-invocation.md`](../process/roles-invocation.md) § "Modo de anuncio" |
| `replanning` | La re-aprobación del plan por una ruta nueva, una incidencia o un plan delta. Cubierta: la incidencia que no agrega rutas al plan procede y Claude la reporta; la ruta que el plan no listaba, o el cambio que exige volver a Fase 3, entra como plan delta. El plan delta pasa por su plan-review y, si pasa sin una salida que pida OK del dev, rige sin nueva aprobación; Claude lo guarda con su línea `**Plan-review:**` y la nota «aprobación cubierta por el OK del plan del `<fecha>`» | [`../process/change-control-gate.md`](../process/change-control-gate.md) § "Autorización de la confirmación del cambio (Fase 4)"; [`../process/execution.md`](../process/execution.md) § "Incidencias durante el trabajo"; [`../process/plan-review.md`](../process/plan-review.md) § "Flujo" |
| `confirmation` | Cada confirmación del entregable. Cubierta: Claude confirma solo lo que escribió para el requerimiento, y un delta con secretos o rutas sensibles es un paro (condiciones 3 y 5 del piso de la confirmación autónoma). Tampoco confirma el cambio con el que falla una prueba del proyecto que no fallaba antes de él y que no tiene arreglo dentro del plan ni, con `replanning` cubierta, en un plan delta: lo deja sin confirmar en el árbol de trabajo, y es un paro. La que ya fallaba es un hallazgo tangente ([communication.md](communication.md) § "Hilo conductor y captura de tangentes") | [`../process/change-control-gate.md`](../process/change-control-gate.md) § "Autorización de la confirmación del cambio (Fase 4)" |
| `integration` | El push y la integración a la rama principal | [`../process/version-control.md`](../process/version-control.md) § "Push" y § "Integración a la rama principal" |
| `delivery` | La entrega para revisión y la entrega final, con sus despliegues y migraciones | [`../process/delivery.md`](../process/delivery.md); [communication.md](communication.md) § "Qué dispara un gate" |
| `destructive` | Destruir estado recuperable que el trabajo requiere. Reescribir historia compartida es una prohibición (§ "Lo que ningún modo cubre") | [`../methodology/change-control-policy.md`](../methodology/change-control-policy.md) § "Acciones destructivas" |
| `third_parties` | El envío a un cliente o a un tercero, el de datos no públicos, y publicar a nombre del dev donde no tiene permiso de escritura (fork, pull request, issue, comentario) | [communication.md](communication.md) § "Qué dispara un gate"; [`../process/upstream-contribution.md`](../process/upstream-contribution.md) § "Régimen del aporte" |
| `closure` | La pregunta de cierre, incluida la confirmación de complejidad alta. Cubierta: el requerimiento pasa a `Cerrado` cuando la evidencia del plan de pruebas está medida; con un flujo que solo el dev puede validar, conserva su estado y Claude da de alta el pendiente | [`../process/delivery.md`](../process/delivery.md) § "Cierre del requerimiento"; [`../methodology/done-criteria.md`](../methodology/done-criteria.md) |
| `child_session` | Abrir una sesión hija para un hallazgo tangente menor | § "Sesiones hijas" |

Una acción que cae en dos claves se pide si alguna vale `ask` (en un profile donde el push es la entrega final: `integration` y `delivery`).

## El plan en un modo distinto de `normal`

El plan que Claude presenta lleva, antes de su primera sección `##`:

- `**Modo de operación:** <modo> — <origen>`, con el identificador del modo y el origen de § "Configuración" (prompt, `config.json`, overlay, o «heredado de `<sesión>`»).
- La sección `## Alcance del OK`: las suposiciones que reemplazan a las preguntas de clarificación y las acciones irreversibles o hacia fuera que Claude prevé (entregas por ambiente, acciones destructivas, envíos, publicaciones).

La opción del menú que aprueba el plan nombra el modo y dice que su OK cubre también lo que surja sin estar en `## Alcance del OK`; el menú ofrece además aprobar el plan en `normal`. En complejidad baja, donde el plan no se guarda aparte, la línea y la sección van en el plan presentado y Claude las copia al registro.

**La cobertura no viaja.** El plan cubre en la sesión donde el dev lo aprobó y solo en el modo que su línea nombra; reanudar o compactar esa sesión la conserva, y la hereda la sesión hija de una parte de ese plan (§ "Sesiones hijas"). Si el dev pasa a un modo que cubre más, o si otra sesión retoma el requerimiento en un modo distinto de `normal`, Claude pide re-aprobar el plan en ese modo y, mientras tanto, sigue en `normal`. El plan sigue valiendo como plan aprobado ([`../process/phase-transitions.md`](../process/phase-transitions.md) § "Implementación: propuesta aprobada antes de editar"). Volver a `normal` rige de inmediato.

## Durante la ejecución

- **Sin preguntas.** En una clave cubierta, Claude actúa y reporta. En modo desatendido, en una elección entre opciones que no autoriza una acción con propiedad de gate, toma la recomendada y la nombra; en modo customizado, fuera de una clave cubierta, la presenta como menú, como en `normal`.
- **Registro.** Claude anota la acción cubierta donde el registro ya la anota, con la marca «(modo)»: cada confirmación en `**Commits:**`, junto a «(autónomo)» y «(OK)»; cada entrega en `## Entregas`, con «OK del plan, modo `<modo>`» como autorización. La sesión hija de una parte no escribe el registro ([`../process/plan-division.md`](../process/plan-division.md) § "Sesión hija: mismo REQ o REQ propio"): lo que esta sección y «Paro» mandan anotar ahí, con su marca, y el sufijo `Bloqueado`, la hija lo dice en su reporte y lo escribe la sesión que planeó al recibirla. La acción irreversible o hacia fuera que no estaba en `## Alcance del OK`, Claude la anota además como desvío en `## Plan de elaboración`, marcada «no prevista».
- **Falla tras la entrega final.** Rige [incidents.md](incidents.md). Con `delivery` cubierta, Claude ejecuta la vuelta atrás inmediata que esa política pide si el profile la define y existe el punto de restauración; en otro caso es un paro. El arreglo es otro plan, con su OK.

## Sesiones hijas

La sesión hija, su mecanismo y su encargo los norma [`../process/plan-division.md`](../process/plan-division.md) para las partes de un plan dividido. Esta sección agrega la herencia del modo y la sesión hija de un hallazgo tangente.

**Herencia del modo.** Toda sesión hija hereda el modo de operación de la sesión que la abre. El encargo dice el modo heredado y, en modo desatendido, el OK que el dev conservó en el prompt (§ "Configuración", «Reglas personales»); en la hija ese modo gana sobre lo que su arranque declare.

| Sesión hija | Qué cubre el modo heredado |
|---|---|
| Parte del mismo requerimiento | Toma el modo de la línea `**Modo de operación:**` del plan del registro, no del encargo; si difieren, rige el que cubre menos. El OK de ese plan cubre en la hija lo mismo que en la sesión que la abrió. La parte que necesita un archivo fuera de su fila se detiene y lo devuelve en su reporte, también con `replanning` cubierta ([`../process/plan-division.md`](../process/plan-division.md) § "Ejecución"): el plan delta lo hace la sesión que planeó |
| Requerimiento propio, incluida la de un hallazgo tangente | Nada hasta que el dev aprueba su plan: la hija lo presenta con el origen «heredado de `<sesión>`» y espera ese OK, que es su OK único |

**Hallazgo tangente menor.** Su sesión hija sigue la forma «REQ propio» de [`../process/plan-division.md`](../process/plan-division.md) § "Sesión hija: mismo REQ o REQ propio", sin fila en `## División`: no es parte de ningún plan.

- **Cuándo.** En `normal`, o con `child_session` en `ask`, Claude la ofrece una vez por turno, como menú, al cierre del turno en que anotó el pendiente y cuando recuerda los menores anotados ([communication.md](communication.md) § "Hilo conductor y captura de tangentes"), y la abre con el sí del dev. En modo desatendido, o con `child_session` en `covered`, la abre al anotar el pendiente o, si el plan aún no está aprobado, cuando el dev lo aprueba.
- **Temas de una fuente.** El tema que trae una fuente no lleva esta oferta: va en el menú único de [`../process/execution.md`](../process/execution.md) § "Una sesión por tema". En modo desatendido, con el plan aprobado, Claude toma la opción recomendada de ese menú (§ "Durante la ejecución", «Sin preguntas»): las sesiones que abre son sesiones hijas de requerimiento propio, su encargo dice el modo heredado, y cuentan para `max_child_sessions`; pasado ese número, el tema queda anotado. Una sesión hija, en todo modo, los deja anotados sin ofrecer el menú.
- **Pendiente siempre.** La sesión hija no reemplaza el alta en `neb.db`; al abrirla o proponerla, Claude anota en el pendiente cómo abrirla ([`../workflow/pendings.md`](../workflow/pendings.md)).
- **Encargo.** El de «Sesión hija, REQ propio» de [`../process/plan-division.md`](../process/plan-division.md) § "Encargo", con este archivo como lectura previa, más: qué se encontró y dónde (rutas), la evidencia medida, qué se pide (analizar y, si procede, proponer un plan), el modo heredado, los archivos del requerimiento de la sesión que la abre, que la hija no edita mientras el cambio de ese requerimiento sobre ellos no esté en la rama de la que parte su trabajo, y la carpeta donde corre, en la que no escribe: dónde escribe lo dice su plan. Si lo que se pide toca esos archivos, la hija lo dice en su plan; si no puede comprobar en el historial de esa rama que el cambio ya está, no los edita y lo reporta.
- **Apertura.** Como en [`../process/plan-division.md`](../process/plan-division.md) § "Ejecución", «Apertura»: por el mecanismo vigente de la interfaz; si la interfaz solo permite proponerla, Claude la propone y sigue. Sin mecanismo, o si el intento falla, Claude lo dice y anota el encargo en el pendiente.
- **Ofertas del arranque.** En todo modo, una sesión hija no hace las ofertas ni los menús del arranque que nombra § "Lo que ningún modo cubre".
- **Límites.** Una sesión hija no abre hijas por sus hallazgos tangentes: los anota como pendiente. Una sesión abre hasta `max_child_sessions` por hallazgos tangentes y, en modo desatendido, por temas de una fuente; pasado ese número, solo anota el pendiente.
- **Sin espera.** La sesión que la abre no la espera ni actúa sobre su resultado; si le llega el aviso de que terminó, lo reporta.

**Mecanismo vigente:** en la app de escritorio, el del supuesto R44 de [`../methodology/platform-assumptions.md`](../methodology/platform-assumptions.md); en la CLI, `claude --bg -n <slug> "<encargo>"` desde la carpeta del proyecto, que debe ser de confianza (supuesto R51): `claude agents` la lista y `claude attach <id>` la abre. El encargo se toma de un archivo (en Bash, `"$(cat <archivo>)"`), no se teclea entre comillas: trae acentos graves y comillas que el shell interpretaría.

## Configuración

El modo y sus llaves se declaran en cuatro niveles; cada uno sustituye lo que declara y hereda lo demás:

| Nivel | Dónde | Qué declara |
|---|---|---|
| Núcleo | Este archivo | `normal`; `max_child_sessions`: 3 |
| Overlay del adoptante | Su addendum, con espejo en su arranque | El modo por omisión del equipo, el valor de cada clave en modo customizado y lo que **fija** en `ask` |
| Individuo | Sección `operation` de `config.json` ([`../tooling/config.md`](../tooling/config.md) § "Sección operation") | `mode`, `approvals.<clave>`, `max_child_sessions` |
| Sesión | El prompt del dev, o el encargo de una sesión hija (§ "Sesiones hijas") | El modo de esa sesión y, en modo desatendido, el OK personal que el dev conserva («Reglas personales») |

- **Valores de una clave.** `ask` o `covered`. En modo normal todas valen `ask`; en desatendido, `covered`; en customizado, lo declarado, y la que nadie declara vale `ask`. Fuera del modo customizado, el valor declarado para una clave no rige; si difiere del que el modo le da, Claude se lo avisa al dev.
- **Fijo.** El overlay fija en `ask` una clave, parte de lo que una clave agrupa, o un OK de su overlay (addenda, profiles o skills) que nombra. Lo fijo se pide en todo modo, también en modo desatendido: ni el individuo ni el prompt lo sustituyen. Así el adoptante conserva el OK que no quiere delegar. Claude nombra lo fijo al anunciar el modo. En modo desatendido, Claude adelanta el trabajo del plan que no depende de un OK que se pide en su momento antes de pedirlo.
- **Reglas personales.** El OK que el dev se reservó en una regla personal (su `personal/<usuario>.md`, su `~/CLAUDE.md`, el `<proyecto>/.claude/personal.md` o su memoria) sin nombrar los modos lo cubre el OK del plan en modo desatendido; en modo customizado es un OK sin clave y se pide. El dev que quiera conservarlo en modo desatendido lo dice en la regla («también en modo desatendido») o en el prompt: una llave de `approvals` en `ask` solo rige en modo customizado. El OK que el `CLAUDE.md` de un proyecto pide con texto propio, no el de un archivo que importa (profile u overlay), es del equipo de ese proyecto: se pide.
- **No es un override.** Declarar un modo es activar una excepción que el núcleo define ([`../methodology/personal-vs-team.md`](../methodology/personal-vs-team.md) § "Regla central"): lo que cubre lo autoriza el OK del dev al plan de ese requerimiento. No activa ni sustituye la confirmación ni la integración autónomas del adoptante, que en `normal` y en una clave en `ask` siguen rigiendo con su piso. Ningún nivel agrega claves ni cubre lo de § "Lo que ningún modo cubre".
- **Anuncio.** La primera respuesta de Claude en un modo distinto de `normal`, y la que sigue a un cambio de modo, abre con la línea `[modo: <anterior> → <nuevo>] origen: <origen>`, con los identificadores (en la primera, `<anterior>` es `normal`), el origen como va en la línea del plan (§ "El plan en un modo distinto de `normal`") y lo fijo que aplique; con un overlay en el arranque que no trae espejo de modos de operación, o cuyo addendum no fija nada, el anuncio dice «el overlay no fija nada».
- **Valor no reconocido.** Un modo o un valor fuera de los de este archivo no se aplica, y Claude lo avisa: en el nivel que lo trae rige `normal` en el modo, `ask` en una clave en modo customizado y 3 en `max_child_sessions`. Igual si `config.json` tiene contenido y no es un objeto JSON legible, o si el arranque falla al armar el bloque del individuo: en el nivel del individuo rige `normal`.
