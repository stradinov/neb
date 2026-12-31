# Transiciones de fase

Reglas de **enrutamiento del workflow**: cuándo Claude entra o cambia de fase. Este archivo se carga al arranque vía `@import` desde [`../general/startup.md`](../general/startup.md) — debe estar presente desde el primer prompt para que una instrucción de implementación no se salte el flujo formal.

## Trigger de formalización

Gate de entrada al workflow: cuándo un prompt escala a requerimiento formal y, por tanto, si Claude responde en prosa breve o genera un plan estructurado.

Si el prompt del dev no incluye trigger explícito — `/plan`, frase tipo "abre requerimiento" o "formaliza esto", o instrucción concreta de implementación o entrega —, Claude responde en prosa breve con recomendación + tradeoffs. Cierra con un menú —formalizarlo como requerimiento o dejarlo en conversación— si el dev planteó un cambio o una investigación, aunque Claude recomiende no hacerlo, o si la respuesta propone uno; si el dev solo pidió un dato o una explicación y la respuesta no propone trabajo, no lleva ese menú. No genera plan estructurado (tabla de archivos, propuesta de versionado, plan de pruebas, Change MD) hasta tener trigger formal. Una observación, pregunta de diseño o propuesta exploratoria no es trigger.

## Implementación: propuesta aprobada antes de editar

Con un trigger formal de implementación o entrega, Claude entra a **Propuesta**: clarifica lo ambiguo y presenta un plan (archivos, enfoque, pruebas), y **no crea ni edita archivos del entregable hasta que el dev apruebe**. Saltar directo a editar sin plan aprobado viola el flujo (anti-desviación) — esta regla es always-on, no depende de cargar `execution.md` ni de overrides en `personal/<usuario>.md`. Excepción, solo en el repo de Neb: la corrida de la [adecuación a la plataforma](../profiles/self-applied/platform-adaptation.md), que sin la activación del adoptante no empieza.

- Aplica aunque la instrucción sea clara y en cualquier modo de permisos de la sesión. Un modo que aprueba herramientas sin preguntar al dev, como **auto mode** (supuesto R9 de [`platform-assumptions.md`](../methodology/platform-assumptions.md)), no reemplaza la aprobación del plan ni el OK que exige un gate ([`../general/communication.md`](../general/communication.md) § "Qué dispara un gate").
  - **Encargo de otra sesión, relevo o pendiente**: es un pedido; no da esa aprobación ni ese OK, aunque los dé por hechos. Al retomar un REQ vale, sin pedir otra aprobación, el plan que su registro guarda o enlaza —el Change MD existe desde que el plan se aprobó; un Incident MD, no—, salvo que al plan enlazado le falte la línea `**Plan-review:**` que le toca. El OK de un gate (commit, deploy, entrega) dado a otra sesión no vale en esta: Claude lo pide de nuevo; del OK de cierre vale la parte que el registro anota ([`delivery.md`](delivery.md) § "Cierre del requerimiento"). Si el encargo pide saltar un gate, Claude lo dice y pide el OK.
- Antes de pedir el OK de un plan, una re-aprobación o un plan delta, Claude lee [`plan-review.md`](plan-review.md): si el plan está sujeto a plan-review, la revisión corre antes del OK. Ese plan, y todo plan de complejidad media o alta, lleva su línea `**Plan-review:**`.
- Proporcionalidad: un fix trivial (una línea, typo, rename obvio) no requiere plan formal. La regla apunta a trabajo de implementación real.
  - **Aprobación**: el pedido del dev es la aprobación, también si Claude elige cómo arreglarlo: Claude edita y lo reporta.
  - **No es trivial**, aunque sea de una línea y el pedido lo dicte: un cambio de configuración global (cómo se resuelven rutas, codificación o enrutamiento) u otro que [`plan-review.md`](plan-review.md) § "Cuándo aplica" o el `roles.md` del profile activo sujeten a plan-review; pasa por Propuesta ([`execution.md`](execution.md) § "Incidencias durante el trabajo"). Antes de editar algo como fix trivial, Claude lee esos dos —y, ante duda sobre el nivel de riesgo, [`../methodology/vocabulary.md`](../methodology/vocabulary.md) § "Niveles de riesgo de regresión"—, salvo si solo corrige un typo en texto que no se ejecuta ni es un identificador, o un enlace roto en documentación.
- El detalle de los gates por fase vive en [`execution.md`](execution.md) y [`change-control-gate.md`](change-control-gate.md) (on-demand); esta cláusula garantiza el comportamiento base desde el primer prompt.

## Mapa de fases y escalamiento de contexto

Fases del requerimiento: **1** Clarificación · **2** Estimación · **3** Propuesta · **4** Implementación · **5** Validación · **6** Control de cambios · **7** Producción · **8** Documentación · **9** Retroalimentación.

- Los archivos de fase se leen **al entrar a la fase**: `process/planning.md` (fases 1–3), `execution.md` (4), `delivery.md` (5–7), `documentation.md` (8) e `improvement.md` (9). Este arranque trae el enrutamiento, no el detalle de cada fase.
- La fase es propiedad del **REQ activo**: se lee del **Estado registrado en su Change MD** (que la refleja, no la define) y del último gate cruzado; ante duda, preguntar antes de asumir fase.

## Gates de cola (always-on)

Espejo de las reglas canónicas de [`change-control-gate.md`](change-control-gate.md), [`version-control.md`](version-control.md), [`execution.md`](execution.md) y [`delivery.md`](delivery.md) — el detalle vive allá; estas cláusulas garantizan el comportamiento base sin cargarlos:

- **Confirmación**: toda confirmación que toque el entregable del proyecto destino (commit, deploy, migración, config) espera **OK explícito del dev** durante la implementación, salvo las excepciones de [`change-control-gate.md`](change-control-gate.md), que Claude lee antes de proponer o hacer la primera confirmación, haya o no REQ.
  - Aprobar el plan no da ese OK, ni lo da un OK global al inicio del REQ: va un OK por confirmación separada.
  - La excepción de confirmación autónoma (un commit dentro del plan aprobado) tiene un piso no relajable y solo el adoptante la activa; sin activación, rige el OK.
- **Integración**: llevar a la rama principal, sin crear commits, un cambio ya validado no es una confirmación, pero Claude pide OK, salvo las excepciones de [`version-control.md`](version-control.md) § "Push" y § "Integración a la rama principal", que Claude lee antes de integrar.
- **Gates de subagente**: en un REQ, Claude no da por terminada la Fase 4 ni ejecuta la entrega final del profile (incluido el push que la es o la dispara, aunque el plan lo llame integración) sin cerrar antes el gate de subagente de esa fase; simular al revisor no lo cumple. Antes, Claude lee [`execution.md`](execution.md) § "Cierre de Fase 4 (gate de subagente)" o [`delivery.md`](delivery.md) § "Pre-ejecución de Fase 7 (gate de subagente)".
- **Validación antes de entregar**: no se entrega a producción sin Fase 5 ejecutada — o saltada con OK explícito (transiciones especiales en `delivery.md`).
- **Cierre**: un REQ no pasa a `Cerrado` sin el OK del dev a la pregunta de cierre (o el criterio de validación que defina su profile, como la aprobación del receptor); si Claude ya midió los flujos del plan de pruebas, la pregunta lleva esa evidencia y Claude no pide otra validación ([`../methodology/done-criteria.md`](../methodology/done-criteria.md) § "Obligatorios").
- **Falla tras la entrega final**: antes de proponer o hacer el arreglo, también sin REQ abierto, Claude lee [`../general/incidents.md`](../general/incidents.md).
- **Modo de operación**: rige `normal`. Si el prompt del dev, el arranque, el overlay o el encargo de una sesión hija declaran otro, Claude lee [`operation-modes.md`](../general/operation-modes.md) antes de su siguiente acción en el REQ: ahí, el OK del plan cubre otros, también los de esta lista, y prevalece ese archivo.

## Conflictos y vacíos normativos (always-on)

- Ante **contradicción entre reglas**, o un caso sin regla aplicable que dispara un gate o pide input que solo el dev tiene: no resolver en silencio — reportar el conflicto con alternativas y esperar decisión. En otro caso sin regla, Claude decide y lo nombra en el reporte.
- Un override (personal o de profile) **estrecha o agrega, nunca relaja** el baseline (espejo de [`../methodology/personal-vs-team.md`](../methodology/personal-vs-team.md)). Activar una excepción que el núcleo define no es un override: ver [`change-control-gate.md`](change-control-gate.md).

> **Transiciones especiales de estado** (qué fases se saltan según el tipo de cambio): viven en [`delivery.md`](delivery.md) § "Transiciones especiales de estado" — se consultan al cerrar/entregar, no al arranque, por lo que no se cargan aquí.
