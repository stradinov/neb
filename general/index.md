# Políticas generales

Baseline del equipo. Aplican a cualquier proyecto y profile. Un override personal puede estrecharlas o agregar, no relajarlas (ver [methodology/personal-vs-team.md](../methodology/personal-vs-team.md)).

Este archivo es el **índice/mapa** de la metodología: orden de lectura y flujo. Cada política vive en su propio archivo, que se carga según el disparador indicado abajo.

## Orden de lectura

Transversales **inyectadas al arranque** (vía [`startup.md`](startup.md), completas en el contexto desde el primer prompt de cada sesión; hoy, por el hook `SessionStart` en partes, supuesto R1):

- [Communication](communication.md) — comunicación dev↔Claude: BLUF, menús, idioma, hilo conductor, handoff; espejo de los correos a terceros.
- [Profile detection](profile-detection.md) — detección del profile al iniciar, profile activo durante la sesión y oferta pasiva del recorrido `/wakeup`.
- [Phase transitions](../process/phase-transitions.md) — enrutamiento del workflow: trigger de formalización, anti-desviación, mapa de fases, gates de cola, conflictos normativos.
- [Compaction](compaction.md) — qué conserva el resumen al compactar y cómo se recupera el detalle después.
- [Workflow index](../workflow/index.md) — mapa de artefactos + ENUM de estados.

Transversales **on-demand** (su cláusula base viaja espejada en el arranque; el detalle se carga al disparador):

- [Correspondence](correspondence.md) — antes de redactar o corregir un correo a un tercero (estructura a la medida del destinatario, verificación de los hechos, formato HTML, idioma y registro); espejo en [communication.md](communication.md) § "Correos a terceros".
- [Onboarding](onboarding.md) — al cambiar qué ofrece el recorrido `/wakeup` (el flujo lo lleva el skill `wakeup`); su disparador viaja en [profile-detection.md](profile-detection.md) § "Oferta pasiva del recorrido (onboarding)".
- [Agents](agents.md) — al despachar subagentes (tipos y mapeo a fases).
- [Incidents](incidents.md) — al detectar una incidencia post-entrega a producción.
- [Operation modes](operation-modes.md) — cuando el prompt del dev, el arranque, el overlay o el encargo de una sesión hija declaran un modo de operación distinto de `normal`, y antes de ofrecer una sesión hija para un hallazgo tangente; espejo en [phase-transitions.md](../process/phase-transitions.md) § "Gates de cola (always-on)" y en [communication.md](communication.md) § "Hilo conductor y captura de tangentes".
- [Change control gate](../process/change-control-gate.md) — al confirmar cambios (Fase 4); núcleo espejado en [phase-transitions.md](../process/phase-transitions.md) § "Gates de cola"; ownership de `.md` y punto de restauración en [methodology/change-control-policy.md](../methodology/change-control-policy.md).

Fases (secuenciales por requerimiento):

1. [Planning](../process/planning.md) — clarificación, estimación, plan, plan de pruebas, propuesta. *(Fases 1–3)*
2. [Execution](../process/execution.md) — implementación, plan mode, gate de cierre de Fase 4, incidencias. *(Fase 4)*
3. [Delivery](../process/delivery.md) — validación, entrega, cierre. *(Fases 5–7)*
4. [Documentation](../process/documentation.md) — qué documentar al cerrar. *(Fase 8)*
5. [Improvement](../process/improvement.md) — retroalimentación de metodología. *(Fase 9)*

Referencia (on-demand):

- [Vocabulary](../methodology/vocabulary.md) — vocabulario abstracto de la metodología; se consulta al concretizar el glosario de un profile o al usar un término del flujo.

## Capas del repo

- [`general/`](index.md) — política operativa transversal (este archivo y sus hermanos).
- [`methodology/`](../methodology/index.md) — criterio, vocabulario y catálogo (principles, roles-catalog, change-control-policy…).
- [`process/`](../process/index.md) — fases, gates y mecanismos de control (planning → improvement, plan-review, version-control…).
- [`workflow/`](../workflow/index.md) — artefactos (changes, pendings, approved-plans, metrics, traceability).
- [`tooling/`](../tooling/index.md) — hooks y recursos opcionales personales.
- [`docs/`](../docs/how-it-works.md) — documentación de cara al adoptante (explicación + guías how-to); **fuera de las capas del flujo** (ver [`../methodology/principles.md`](../methodology/principles.md) § "Capas del repo y test de pertenencia").

## Flujo

```
Clarificación → Estimación → Propuesta → Implementación → Validación → Control de cambios → Producción → Documentación → Retroalimentación
```

**Arranque completo desde el primer prompt**: las reglas always-on se reúnen en [`startup.md`](startup.md) por `@import`, y hoy las entrega el hook `SessionStart` en partes (supuesto R1 de [platform-assumptions.md](../methodology/platform-assumptions.md)). Los archivos de fase se leen al entrar en la fase.
