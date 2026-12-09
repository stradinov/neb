# Validación y entrega

Validación, entrega, cierre. (Entrega específica por profile: ver `profiles/<profile>/deployment.md`.)

## Validación

Los 4 tipos de validación (con ambiente de revisión, con ciclo de revisión cliente, sin ambiente pero con artefactos, sin artefactos) viven en [`../methodology/vocabulary.md`](../methodology/vocabulary.md) § "Tipos de validación". El profile determina cuál aplica; los profiles de proceso (`self-applied` y overlays) validan con el mecanismo verificable de su entregable (ver la nota en esa sección).

Si algo falla: usuario describe error → Claude diagnostica → fix → revalidar. El usuario puede delegar la validación a Claude cuando hay artefactos. Una corrección en la misma sesión **no vuelve a clarificación** salvo que el alcance cambie.

## Transiciones especiales de estado

Aplican sobre el ENUM de estados (ver [`../methodology/vocabulary.md`](../methodology/vocabulary.md) § "Estados del requerimiento"):

- **Validación implícita** (sin artefactos: docs, metodología): `En progreso` → `Cerrado` directo. Se omiten `En validación` y `Listo para aprobación`.
- **Cambios sin ambiente de revisión pero con artefactos** (scripts, migraciones, CLI): `En progreso` → `En validación` → `Cerrado`. Se omite `Listo para aprobación`.
- **Validación falla**: `En validación` → `En progreso` sin formalizar.
- **Aporte al núcleo e incorporación de un PR**: no abren registro ni recorren estados. El aporte es parte de la Fase 9 del REQ que lo originó ([`upstream-contribution.md`](upstream-contribution.md)); la incorporación tiene sus gates en [`../profiles/self-applied/deployment.md`](../profiles/self-applied/deployment.md) § "Incorporar un PR".

## Confirmación del cambio y entrega

La política universal de control de cambios (autorización en Fase 4, ownership de `.md`, punto de restauración, mecanismo de versionamiento por profile) vive en [change-control.md](change-control-gate.md). Su concretización git (formato de commits, push, ramas, CHANGELOG) en [`process/version-control.md`](version-control.md). Cada profile documenta su mecanismo en `profiles/<profile>/deployment.md`.

## Pre-condiciones de entrega final

Independiente del profile:

- **Punto de restauración**: debe existir un estado previo recuperable antes de la entrega final (ver [change-control-policy.md](../methodology/change-control-policy.md) § "Punto de restauración"). Sin él no hay rollback rápido — ver [incidents.md](../general/incidents.md).
- Condiciones adicionales por profile (BD, routing crítico, firma del cliente, etc.): ver `profiles/<profile>/deployment.md`.

Pasos específicos por profile: `profiles/<profile>/deployment.md`.

## Definición de done

Los criterios de completitud (obligatorios que bloquean el cierre, checkpoint, confirmación post-entrega) viven en [`../methodology/done-criteria.md`](../methodology/done-criteria.md). El cierre (abajo) los verifica.

## Pre-ejecución de Fase 7 (gate de subagente)

Antes de ejecutar la entrega final (deploy a prod, `git push` cuando es la entrega final del profile, `pscp`/`ssh`, notificación al cliente), el rol principal (persona) invoca al menos un subagente del profile como último gate adversarial. El briefing describe el **artefacto final + ambiente destino** usando la misma plantilla que Fase 3 (ver [`process/plan-review.md`](plan-review.md) § "Plantilla de briefing").

**Condición de paso**: cero hallazgos abiertos sobre el artefacto final y su ambiente destino — cada hallazgo corregido y re-revisado por un subagente del profile, corregido como menor, o descartado con OK del dev.

**Corrección menor**: la corrección que cumple las tres condiciones de [`execution.md`](execution.md) § "Cierre de Fase 4 (gate de subagente)", «Corrección menor», no pide por sí sola otra pasada de este gate ni OK del dev: el rol principal la anota en el registro como aplicada sin re-revisión y la nombra en el reporte de la entrega.

**Registro del gate**: como en [`execution.md`](execution.md) § "Cierre de Fase 4 (gate de subagente)": al cerrarlo, el rol principal anota en el registro del REQ cada hallazgo con el rol que lo levantó y su desenlace.

**Mecanismo vigente**: el mismo de [`execution.md`](execution.md) § "Cierre de Fase 4 (gate de subagente)" — el subagente corre en su propio contexto y se lanza con la herramienta Agent o, si el dev pidió un workflow, como agente del workflow con `agentType` (supuestos R11, R16 y R18 de [`platform-assumptions.md`](../methodology/platform-assumptions.md)). El revisor corre con el modelo y el esfuerzo de la sesión (supuesto R20); bajarlos pide OK del dev. El rol principal simulando al revisor (persona) no cumple este gate.

Qué subagente por profile (default + obligatorio adicional por dimensión, p. ej. `security-reviewer` si el deploy toca auth/datos sensibles, `database-engineer` si hay DDL): ver la matriz columna **Fase 7** en [`roles-invocation.md`](roles-invocation.md) § "Cobertura mínima por fase". Si el profile no tiene subagente formalizado, el dev declara override explícito.

**Adicional transversal**: el `context-completeness-reviewer` se invoca en este gate siempre que la entrega final cruce un ambiente compartido (PRD, repo público, doc al cliente). Aplica a cualquier profile. Output: tabla de suposiciones contexto/dominio; si hay filas no resueltas, el gate de entrega queda bloqueado hasta resolver. Ver [`plan-review.md`](plan-review.md) § "Cuándo aplica el `context-completeness-reviewer`".

## Cierre del requerimiento

Antes de la entrega final:

1. Verificar pendientes — sección "Pendiente de entrega" del `active_*.md` del REQ + tareas abiertas.
2. Si hay pendientes → notificar y preguntar si resolverlos antes de cerrar.
3. Presentar el **Reporte de cierre** — llenar el bloque de "Uso de API" con `/neb-usage --write <change MD>` ([`../workflow/metrics.md`](../workflow/metrics.md) § "Tokens, costo y breakdown por modelo"), leer la sección `## Reporte de cierre` del draft del Change MD y mostrarla al dev inline. Si el bloque no se pudo llenar, indicarlo.
4. Si no hay pendientes (o el dev decide no continuar) → preguntar:
   > "¿El requerimiento se da por terminado? Evidencia: <flujo del plan de pruebas → dato medido>. Al confirmarlo, Claude pasa a Documentación (Fase 8)."
   - La línea «Evidencia» lleva lo que Claude midió de los flujos del plan de pruebas; en profiles de proceso, el resultado del mecanismo verificable de su profile; en ciclo de revisión con el cliente, la aprobación del receptor; en validación implícita, el cambio que el dev revisa en contexto ([`../methodology/vocabulary.md`](../methodology/vocabulary.md) § "Tipos de validación").
   - Si falta medir un flujo, Claude no pregunta por el cierre: dice cuál falta y lo mide, o pide al dev que lo pruebe.
   - El OK a la pregunta con evidencia cumple «Validación superada» ([`../methodology/done-criteria.md`](../methodology/done-criteria.md) § "Obligatorios"): Claude no antepone otra solicitud de validación. El dev puede responder que no y probar por su cuenta antes de cerrar.
5. Al confirmar → marcar `Cerrado` en el MD (ver [`workflow/index.md`](../workflow/index.md) § "Estados del requerimiento"). Marcar `Cerrado` y **confirmar+entregar el Change MD son un solo acto**:
   - El commit final y el push del Change MD se ejecutan en el mismo acto de marcar `Cerrado`, sin esperar una indicación separada del dev: son `.md`-only, autónomos por ownership `.md` (ver [change-control.md](change-control-gate.md) y [`process/version-control.md`](version-control.md) § "Push"). Cubre el push del **Change MD**, no del entregable.
   - `Cerrado` se marca solo cuando el REQ alcanza el cierre por el criterio de su profile (en `self-applied`, tras la revisión de roles + coherencia; ver `profiles/<profile>/deployment.md`).
   - **Entrega temprana**: si el registro se entregó antes, por un relevo o porque el dev pidió push ([`../workflow/changes.md`](../workflow/changes.md) § "Ciclo de vida del draft"), al cierre solo se confirma/entrega el delta restante del Change MD.
6. **Entrega final** — entrega el entregable + documentación juntos según `profiles/<profile>/deployment.md` (en profiles git cuyo glosario define el push como entrega final: push único; la integración previa a la rama principal sigue [`version-control.md`](version-control.md) § "Integración a la rama principal"). El entregable sigue su gate de validación/entrega por profile; el push `.md`-only del cierre no lo arrastra.
7. Proceder a Fase 8.
