# Trazabilidad

Cómo se enlazan los artefactos del workflow para rastrear un requerimiento de extremo a extremo: del plan al commit, y de vuelta. Este documento **consolida y referencia** — los mecanismos detallados de cada artefacto viven en su propio archivo; aquí está el mapa que los une.

## Grafo de artefactos

El **requerimiento (REQ)** es la unidad de trabajo: un cambio lógico coherente con un objetivo, no un documento. El **Change MD** es su **registro** — la proyección documental versionada del REQ, en relación 1↔1. La cadena nominal de artefactos que registran un REQ:

```
Plan aprobado  →  Change MD  →  Confirmación / Entrega
   (opcional)   (registro; eje doc.)   (entregable; en git: commits)
```

El **Change MD** es el **eje documental**: registra al REQ y todo enlace entre artefactos pasa por él. El REQ es la unidad; el Change MD es lo que la registra. Cada artefacto se une al siguiente por un campo concreto:

| Desde | Campo de enlace | Hacia | Doc canónico |
|---|---|---|---|
| Change MD | sección Trazabilidad → `**Plan aprobado:**` (ruta desde la raíz del repo) | Plan aprobado | [approved-plans.md](approved-plans.md) |
| Plan aprobado | mismo nombre de archivo (`changes/plans/<YYYY-MM-DD>-<nombre>.md`) | Change MD (inverso) | [approved-plans.md](approved-plans.md) |
| Change MD | `**Commits:**` (`esta confirmación`, `<hash>` o rango `<a>..<b>`) | git | [changes.md](changes.md) |
| Commit | trailer `Req: <nombre>` (o `Confirmacion-autonoma: <nombre>`) | Change MD (inverso) | [`../process/version-control.md`](../process/version-control.md) § "Trailer `Req:` — del commit al REQ" |
| REQ vinculado (bitácora local) | `LB trace <nombre>` (`/logbook traza`) | sesiones de esta máquina y commits publicados de los repos declarados, leídos de git al consultar | [logbook.md](logbook.md) § "REQ vinculado" |
| Change MD | `**Pendientes generados:**` (cita `[slug]` (`PD-<id>`)) | pendiente en `neb.db` | [pendings.md](pendings.md) |
| Memoria del proyecto (`active_*.md`) | `Draft changes MD:` | Change MD (inverso) | [memory.md](memory.md) |
| Incidente | `Originado por:` | Change MD original (inverso) | [`../general/incidents.md`](../general/incidents.md) |
| Defecto (Fase 9) | tabla Diagnóstico → `REQ derivado` | REQ que lo corrige | [`../process/improvement.md`](../process/improvement.md) |

La bitácora no guarda commits; commit → REQ lo responde el trailer en git.

La estructura de la sección Trazabilidad del Change MD es canónica en [`../templates/change.md.template`](../templates/change.md.template).

### El plan aprobado: persistencia y direccionalidad

**Persistencia.** En complejidad media/alta el plan aprobado se guarda en el repo del proyecto, en `changes/plans/<YYYY-MM-DD>-<nombre>.md`, con el mismo nombre de archivo que el Change MD (ver [approved-plans.md](approved-plans.md)). Llega ahí por **dos vías**: Claude lo escribe directo al aprobarse **conversacionalmente**, o lo mueve desde `<datos>/approved-plans/` (la carpeta de datos de Neb, convencionalmente `~/.neb`; ver [`../tooling/config.md`](../tooling/config.md)) cuando el hook `save-approved-plan`, si está activado, lo dejó ahí al aprobar en plan mode (supuesto R2 de [`platform-assumptions.md`](../methodology/platform-assumptions.md)). En consecuencia:

- **No opcional en media/alta**: todo plan de esa complejidad queda en el repo, confirmado antes de la primera confirmación del entregable.
- **Ausente** en REQs **triviales** (una línea/texto, sin plan), **baja** (solo plan de pruebas) o **no-formales** (sin trigger de formalización) — ahí el campo es `**Plan aprobado:** —`. Ver [`../process/planning.md`](../process/planning.md) § "Cuándo aplica cada aprobación".

**Direccionalidad.** El plan y el Change MD se enlazan **en los dos sentidos por el nombre**:

- `Change MD → plan`: campo `**Plan aprobado:**`, con la ruta del archivo desde la raíz del repo.
- `plan → Change MD`: el archivo del plan lleva el mismo `<YYYY-MM-DD>-<nombre>` que el Change MD y vive en `plans/`, dentro de la carpeta `changes/` del registro.

El Change MD sigue siendo el **eje documental** (todo enlace pasa por él), y la **cadena mínima trazable es `Change MD → commits`**: el Change MD es el único eslabón (casi) siempre presente. "Plan aprobado" como *momento* (cuando nace el draft del Change MD, al entrar a Fase 4) es distinto del *artefacto* plan aprobado: el momento siempre ocurre; el artefacto existe en media/alta y se navega desde el Change MD.

## Eslabón Change MD ↔ confirmación del cambio

El último eslabón es la confirmación del cambio (ver [`../process/change-control-gate.md`](../process/change-control-gate.md)). En **profiles versionados con git** (cualquier profile de software/datos y `self-applied`) es el commit, y es bidireccional:

- **REQ → commit**: al cierre (Fase 8) se completa el campo `**Commits:**` del Change MD. Lleva `esta confirmación` cuando el registro cierra en el mismo commit que el entregable; el/los hash(es) cuando el entregable ya se entregó antes (un hash único, un rango `<inicial>..<final>`, o una lista cuando los commits no son contiguos); y un SHA por línea con confirmación o integración autónomas (ver [`changes.md`](changes.md) § "Ciclo de vida del draft") o con confirmaciones cubiertas por un modo de operación, marcadas «(modo)». Además, sin depender de ese campo, la consulta por trailer lista desde cualquier clon los commits entregados del REQ ([`../process/version-control.md`](../process/version-control.md) § "Trailer `Req:` — del commit al REQ"). Al anotar los SHA en el registro, `LB trace <nombre>` (`/logbook traza`) da la lista por repo.
- **commit → REQ**: el trailer `Req: <nombre>` (o `Confirmacion-autonoma: <nombre>`) del commit lleva el `<nombre>` del Change MD; el mensaje (`tipo: descripción`) da el tipo y el tema. Permite ir de un hash suelto al REQ sin partir del Change MD.
- **líneas → REQ**: `git blame -L <a>,<b> <archivo>` da el último commit de cada línea, o `git log -L <a>,<b>:<archivo>` todos los commits que las tocaron. De cada SHA, `git log -1 --format='%(trailers:key=Req,key=Confirmacion-autonoma,valueonly)' <sha>` da el `<nombre>`; con él, el registro `changes/*-<nombre>.md` del repo que lleva el registro (el central en un REQ cross-repo, que puede no ser el repo del commit) y su `**Plan aprobado:**`. Un commit sin trailer (anterior a la adopción del trailer, o que lo perdió por `merge --squash` o `commit --amend -m`: límites en [`../process/version-control.md`](../process/version-control.md) § "Trailer `Req:` — del commit al REQ") se busca por su hash corto en el campo `**Commits:**` de `changes/*.md` del repo que lleva el registro (el central en un REQ cross-repo).

El draft del Change MD nace sin hashes (estado `En progreso`); el campo `**Commits:**` se llena al cierre. Mientras tanto, el cross-link inverso `Draft changes MD:` en el `active_*.md` del REQ mantiene la trazabilidad de la sesión en curso.

## Proyecto único

Un Change MD en `<proyecto>/changes/<YYYY-MM-DD>-<nombre>.md`; el campo `**Commits:**` lista los hashes de **ese** repo. Es el caso por defecto.

## Multi-proyecto (cross-repo)

Cuando un requerimiento toca un repo central y/o varios proyectos sincronizados, sigue siendo **un solo REQ con un único Change MD que lo registra, en el repo central** — el registro no se duplica en cada proyecto. Su sección Trazabilidad lista los hashes **por repo**, porque cada proyecto recibe su propio commit (la réplica es un cherry-pick rehecho → hash distinto por repo, no el mismo).

```
- **Commits:**
  - proyecto-a `79c6e417c` · proyecto-b `09ef92bd` · proyecto-c `315fa000` · …
```

Así, `commit → REQ` desde cualquier proyecto se resuelve por el trailer del commit, que lleva el `<nombre>` del registro central en todos los repos, y converge al único Change MD del repo central. No se crea un MD por proyecto: a cada requerimiento le corresponde un único Change MD que lo registra (1↔1), también cross-repo.

> La regla operativa de "dónde abrir el Change MD cross-repo" vive en el `CLAUDE.md` del repo central. Este documento es el modelo de trazabilidad que esa regla concreta.

## Trazabilidad por profile

La cadena hasta el commit aplica a profiles versionados con git. Para profiles cuyo entregable no es código (ej. `self-applied`, donde el entregable son archivos markdown de la metodología), el eslabón final no es un commit sino la **Entrega final** del profile en su vocabulario concreto (ver el glosario de [`../methodology/vocabulary.md`](../methodology/vocabulary.md) y `profiles/<profile>/index.md`). El Change MD sigue siendo el eje documental; cambia solo qué representa el último eslabón.

## Casos especiales

- **Incidentes en producción**: trazan al Change MD que originó el cambio vía `Originado por:`, y el Change MD original referencia de vuelta en "Resultado post-entrega" (ver [`../general/incidents.md`](../general/incidents.md)).
- **Defectos (Fase 9)**: la tabla "Diagnóstico de defectos" del Change MD enlaza cada defecto con el REQ derivado que lo corrige (ver [`../process/improvement.md`](../process/improvement.md)).
- **Reconstrucción retrospectiva**: para historia anterior a la adopción de la metodología, los cambios se documentan en `<proyecto>/changes_old/` (un MD por cambio lógico, derivado del historial git). Es un caso excepcional de trazabilidad hacia atrás, no parte del flujo normal.
