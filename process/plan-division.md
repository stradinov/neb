# División del plan en partes

Cuándo un plan se divide en partes de contexto acotado, cómo se aísla cada parte y cómo se ejecuta un plan dividido. La decisión se escribe en el plan (Fase 3); la sesión que lo planeó lo ejecuta tras su aprobación (Fase 4).

## Qué lleva el plan

Todo plan de complejidad media o alta que Claude presenta para aprobación lleva, después de su línea `**Plan-review:**` ([`plan-review.md`](plan-review.md) § "Flujo", paso 4), la línea `**División:**` en una de dos formas:

- `**División:** no — <condición de § "Parte acotada" que no se cumple>: <en qué falla>`, con la condición por su nombre. Ejemplo: `**División:** no — independencia: la segunda parte necesita el resultado de la primera`
- `**División:** <n> partes`

Una re-aprobación o un plan delta lleva la suya. A un plan ya aprobado sin la línea no se le agrega.

El plan que se divide trae además la sección `## División`, con una fila por parte; `<n>` es el número de filas:

| Columna | Contenido |
|---|---|
| Parte | Nombre corto |
| Archivos que escribe | Rutas exactas; ninguna se repite en otra fila |
| Aislamiento | Subagente o sesión hija (§ "Aislamiento de cada parte") |
| REQ | Mismo o propio (§ "Sesión hija: mismo REQ o REQ propio") |
| Dónde escribe | Carpeta y rama (§ "Ejecución", «Escritura») |
| Qué devuelve | Sus cambios y su reporte |
| Flujos que valida | Los números de sus flujos en el plan de pruebas; en una parte con REQ propio, «los de su REQ» |

## Parte acotada

Una parte se separa solo si cumple las cuatro condiciones, y el plan se divide solo si al menos dos partes las cumplen. Lo demás lo hace la sesión que planeó.

| Condición | Criterio |
|---|---|
| Contexto propio | Lo que necesita leer (archivos, dominio, skill) es distinto de lo que leen las otras partes |
| Independencia | No necesita el resultado de otra parte mientras trabaja, ni otra el suyo; lo que comparten queda fijado en el plan |
| Escritura disjunta | No escribe un archivo que otra parte escribe |
| Validación propia | Al menos un flujo del plan de pruebas se valida sin las otras partes; en la parte con REQ propio se da por cumplida: sus flujos los define el plan de su REQ |

## Aislamiento de cada parte

| Aislamiento | Cuándo | Quién confirma | Quién le pregunta al dev |
|---|---|---|---|
| Subagente | La parte no necesita decisiones ni pasos del dev, no tiene gate propio y termina antes de que la sesión que planeó acabe lo que no es parte acotada | La sesión que planeó; el subagente no confirma ni abre sesiones | Nadie: lo que el subagente no puede decidir lo devuelve en su reporte |
| Sesión hija | La parte necesita decisiones o pasos del dev, tiene un gate propio que no es la entrega final, o sigue después de que la sesión que planeó acabe lo que no es parte acotada | La hija, según [`change-control-gate.md`](change-control-gate.md); el OK de un gate no pasa de una sesión a otra, salvo lo que cubre el modo de operación que la hija hereda (abajo) | La hija |

La **sesión hija** es otra sesión de Claude Code, con contexto propio, que la sesión que planeó abre para una parte. La sesión que planeó hace lo que no es parte acotada, junta las partes, valida el conjunto y cierra el REQ. Si nada queda fuera de las partes, la duración no decide: deciden las otras dos condiciones de cada fila. La sesión que retoma el REQ en su lugar ([`execution.md`](execution.md) § "Gestión de sesiones (handoff)") hereda ese papel: lee en el registro las partes anotadas y sigue con las abiertas.

La sesión hija hereda el modo de operación de la sesión que la abre; qué cubre en ella el OK del plan lo norma [`../general/operation-modes.md`](../general/operation-modes.md) § "Sesiones hijas".

Mecanismo vigente y qué recibe cada uno: supuestos R44 y R51 (sesión hija: app de escritorio y CLI) y supuestos R6, R11, R12 y R17 (subagente) de [`../methodology/platform-assumptions.md`](../methodology/platform-assumptions.md).

## Sesión hija: mismo REQ o REQ propio

| Forma | Cuándo | Consecuencia |
|---|---|---|
| Parte del mismo REQ (por omisión) | Su resultado se valida, se entrega y se cierra con el resto | La hija toma el plan aprobado del registro del REQ, no del encargo, y no pide otra aprobación de plan ([`phase-transitions.md`](phase-transitions.md) § "Implementación: propuesta aprobada antes de editar", «Encargo de otra sesión, relevo o pendiente»). No escribe el registro ni el `active_*.md` del REQ, no da por terminada la Fase 4 y no cierra el REQ |
| REQ propio | Tiene entrega final propia, o el plan decide que se valide y se cierre aparte, sin esperar a las demás | Conserva su fila en `## División`, cuenta entre las partes y sale del alcance del plan: sus flujos los define el plan de su REQ. La sesión que planeó lo da de alta como pendiente ([`../workflow/pendings.md`](../workflow/pendings.md)), lo cita en `**Pendientes generados:**` del registro y abre la hija; la hija abre su REQ con el flujo completo, incluida la aprobación de su plan |

## Encargo

El encargo de cada parte basta sin la conversación. Lleva:

- el REQ, la ruta de su registro y la de su plan aprobado, y la fila de la parte en `## División`;
- el paso que le toca al dev, si lo hay, con su motivo: la decisión o la regla que lo reserva, citada, o por qué Claude no puede hacerlo;
- lo que la parte no toca;
- el modo de operación de la sesión que abre la parte, también si es `normal`, y, en modo desatendido, el OK que el dev conservó en el prompt: en la hija ese modo gana sobre lo que su arranque declare;
- qué devuelve: sus cambios y un reporte con lo que hizo, lo que validó y lo que quedó abierto.

| Destino | Agrega |
|---|---|
| Subagente | Este archivo y las demás rutas del núcleo y del profile que debe leer, porque no recibe el arranque (supuesto R12), y que no confirma ni abre sesiones |
| Sesión hija, parte del mismo REQ | Este archivo y [`../general/operation-modes.md`](../general/operation-modes.md) § "Sesiones hijas" como lectura previa, y la ruta del registro en la forma `Parte-de-REQ: <ruta>` (abajo) |
| Sesión hija, REQ propio | Este archivo y [`../general/operation-modes.md`](../general/operation-modes.md) § "Sesiones hijas" como lectura previa y la cita del pendiente que da origen a su REQ |

**`Parte-de-REQ:`** Va sola en su renglón, con la ruta del Change MD, y es la única mención de esa ruta en el encargo:

```
Parte-de-REQ: <ruta del repo>/changes/AAAA-MM-DD-<nombre>.md
```

`/neb-usage` la lee en el transcript de la hija y suma su gasto al REQ ([`../hooks/README.md`](../hooks/README.md) § "Medidor de uso (`/neb-usage`) — antes hook `usage-tracker`", «Atribución»); sin ella, el gasto de la hija queda «sin REQ», porque no edita el registro. No la llevan el encargo de una hija con REQ propio, cuyo gasto va a su REQ, ni el de un subagente, que se atribuye por la hora de sus llamadas.

## Ejecución

Tras la aprobación del plan:

- **Apertura.** La sesión que planeó abre cada parte con contexto nuevo, no con una copia de la conversación, por el mecanismo vigente de la interfaz (supuestos R44 y R51), sin pedir otro OK, y lo reporta. Si la interfaz solo permite proponer la sesión, la propone y sigue con lo suyo; si no trae mecanismo, le da al dev el encargo listo para abrirla.
- **Anotación.** Al abrir cada parte, la sesión que planeó anota en «Avances realizados» del registro del REQ la parte, su aislamiento, su carpeta y rama y, cuando la interfaz lo dé, el identificador de su sesión: en la app, el de Claude Code llega en la nota de su primer fin de turno (supuesto R44); si la nota no lo trae, se toma de «Sesiones del REQ» de `/neb-usage --req <nombre>`. Al recibirla anota su resultado. Una parte sin resultado anotado está abierta. `**Rama:**` conserva la rama del REQ: la carpeta y la rama propias de una parte van solo en esa anotación, como excepción a [`version-control.md`](version-control.md) § "Worktree de un REQ cerrado", que manda anotar ahí el worktree y la rama que Claude crea para el REQ.
- **Escritura.** Cada parte edita solo los archivos de su fila. Por omisión trabaja en la carpeta y la rama del REQ y, si confirma, confirma solo esos archivos. Trabaja en carpeta y rama propias cuando corre builds o pruebas que los cambios a medias de otra parte romperían, o cuando va en otro repo.
- **Retorno.** La parte devuelve sus cambios y su reporte. El reporte de una hija llega por el aviso de la interfaz, si lo da; si no, la sesión que planeó lee la carpeta y la rama anotadas y, si no le basta, se lo pide al dev. El reporte no es evidencia: la sesión que planeó revisa el diff de la parte antes de anotar su resultado.
- **Parte que no puede cumplir su encargo** (necesita otro archivo, o el resultado de otra parte): se detiene y lo devuelve en su reporte. La sesión que planeó lo trata como incidencia ([`execution.md`](execution.md) § "Incidencias durante el trabajo") o, si cambia el plan, vuelve a Fase 3.
- **Juntar y cerrar.** La sesión que planeó junta en la rama del REQ la rama propia de cada parte del mismo REQ, corre el gate de cierre de Fase 4 sobre el diff entero ([`execution.md`](execution.md) § "Cierre de Fase 4 (gate de subagente)"), valida el conjunto y cierra. Un conflicto al juntar es una incidencia. No cierra el REQ con una parte del mismo REQ abierta. Al cerrar, la carpeta y la rama propias de una parte no entran en el retiro sin OK de [`version-control.md`](version-control.md) § "Worktree de un REQ cerrado": quitarlas pide OK.
