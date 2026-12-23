# Workflow — artefactos de la metodología

Lineamientos concretos: qué archivos genera la metodología, dónde viven, cómo se nombran.

## Documentos

1. [Approved plans](approved-plans.md) — plan aprobado de media/alta (`<proyecto>/changes/plans/`, versionado).
2. [Changes](changes.md) — un Change MD por requerimiento, su registro versionado (`<proyecto>/changes/`, versionado cuando el proyecto usa control de versiones).
3. [Memory](memory.md) — `project_<nombre>.md` (duradero) + `active_<proyecto>_<slug>.md` (uno por REQ activo) en memoria de Claude.
4. [Metrics](metrics.md) — métricas por requerimiento + handoff.
5. [Pendings](pendings.md) — pendientes del dev y sesiones pausadas, en `neb.db`.
6. [Traceability](traceability.md) — cómo se enlazan los artefactos (plan → Change MD → commits) y el modelo cross-repo.
7. [Logbook](logbook.md) — bitácora de relevo (base local de trabajos a medias, para retomarlos).

## Mapa rápido

| Artefacto (registro u otro) | Path | Versionado | Vida |
|---|---|---|---|
| Plan aprobado | `<proyecto>/changes/plans/<YYYY-MM-DD>-<nombre>.md` | Sí | Junto a su Change MD |
| Change MD (registro del requerimiento) | `<proyecto>/changes/<YYYY-MM-DD>-<nombre>.md` | Sí | Trazabilidad del proyecto |
| Memoria del proyecto (duradero) | `~/.claude/projects/.../memory/project_<nombre>.md` | No | Contexto duradero del proyecto |
| REQ activo | `~/.claude/projects/.../memory/active_<proyecto>_<slug>.md` | No | Estado vivo de un REQ (incluye "Pendiente de entrega"); uno por REQ; Claude lo crea al aprobarse el plan, desde su [plantilla](../templates/active-req.md.template): sin `Nombre` y `Path del proyecto`, la bitácora lo ignora |
| MEMORY.md (índice) | `~/.claude/projects/.../memory/MEMORY.md` | No | Índice que Claude Code carga al arrancar hasta su tope (supuesto R38): cada REQ activo alcanzable, sin estado vivo del REQ en la línea ([memory.md](memory.md) § "Índice (`MEMORY.md`)") |
| Memoria del equipo (si el overlay la declara) | Lugares `.md` versionados que declara el overlay | Sí | Conocimiento durable del equipo ([memory.md](memory.md) § "Memoria del equipo") |
| Pendientes del dev | `<datos>/neb.db` (carpeta de datos de Neb, convencionalmente `~/.neb`; ver [`tooling/config.md`](../tooling/config.md)) | No | Seguimiento cross-sesión |
| Sesiones pausadas | `<datos>/neb.db` (pendiente tipo `session`) | No | Reanudar por nombre la propia sesión |
| Incidente en prod | `<proyecto>/changes/<YYYY-MM-DD>-incident-<slug>.md` | Sí | Trazabilidad del incidente (ver [`general/incidents.md`](../general/incidents.md)) |
| Bitácora de relevo | `<datos>/neb.db` (local) | No | Retomar trabajos a medias en esta máquina (ver [logbook.md](logbook.md)) |

## Estados del requerimiento

El ENUM canónico de estados (`En progreso` · `En validación` · `Listo para aprobación` · `Cerrado`), el sufijo `Bloqueado` y las notas históricas viven en [`../methodology/vocabulary.md`](../methodology/vocabulary.md) § "Estados del requerimiento" (es vocabulario canónico). Las transiciones especiales entre estados (qué fases se saltan según el tipo de cambio) viven en [`../process/delivery.md`](../process/delivery.md) § "Transiciones especiales de estado".
