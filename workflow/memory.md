# Memoria del proyecto

Dos tipos de archivo en `~/.claude/projects/.../memory/` (contexto activo, no histórico: al arrancar Claude carga solo el índice y lee estos archivos cuando los necesita; ver § "Índice (`MEMORY.md`)"):
- **`project_<nombre>.md`** — contexto **duradero** del proyecto (Profile, Convenciones, Bugs resueltos). Uno por proyecto.
- **`active_<proyecto>_<slug>.md`** — un **requerimiento activo**. **Uno por REQ**, así que soporta varios REQ del mismo proyecto en paralelo. Se elimina al cerrar el REQ, y su enlace sale del índice o del archivo que lo enlaza.

## Path

```
~/.claude/projects/<workspace-id>/memory/project_<nombre>.md
```

`<workspace-id>` es el slug del path del workspace (ej. `C--Users-alex` en Windows, `home-alex-dev` en Linux/Mac). Indexado por `MEMORY.md` en la misma carpeta (§ "Índice (`MEMORY.md`)"). Los `active_<proyecto>_<slug>.md` viven en el mismo dir.

> **Ubicación efectiva:** si el dev fija `autoMemoryDirectory` en su `settings.json` (setting nativo de Claude Code), el dir de memoria es ese — los hooks de Neb lo **respetan** (precedencia Local > Project > User; fallback al path derivado del workspace). Permite una memoria única independiente del cwd de arranque; es opt-in personal, no se impone.

## Índice (`MEMORY.md`)

`MEMORY.md` es el índice de la carpeta de memoria. Claude Code lo carga al arrancar hasta un tope y no carga los archivos que enlaza: Claude los lee cuando los necesita. El tope vigente y las advertencias de la plataforma (al cargar y al editar) están en el supuesto R38 de [`../methodology/platform-assumptions.md`](../methodology/platform-assumptions.md). Neb no inyecta la memoria: al arrancar, Claude ve de la memoria del proyecto y de sus REQ activos solo lo que el índice trae.

- **Sin estado vivo del REQ.** La línea dice qué hay en el archivo y cuándo abrirlo. El estado vivo del REQ (su estado, avance, fechas, commits y pendientes) va en el archivo enlazado: el `active_*.md` lo registra en esta máquina y el registro canónico es el Change MD ([`../methodology/vocabulary.md`](../methodology/vocabulary.md) § "Estados del requerimiento"). Una copia en el índice se desfasa ([`../methodology/principles.md`](../methodology/principles.md) § "Fuente de verdad: el repo y el estado actual"). Un aviso vigente sí puede ir en la línea: un riesgo abierto (se escribe el riesgo, no la tarea: «credenciales expuestas», no «pend rotar»), una prohibición o un vencimiento futuro. Quien constata que un aviso dejó de estar vigente lo quita de la línea en ese turno. Lo mismo vale para la `description` del frontmatter de cada archivo: la guía de la plataforma la presenta como lo que decide cuándo recuperarlo (supuesto R38).
- **Cada REQ activo, alcanzable.** Cada `active_*.md` tiene su enlace en el índice o en un archivo del proyecto que el índice enlaza.
- **Líneas agrupadas y cortas.** La plataforma pide una línea por memoria; con muchos archivos eso agota el tope de líneas, así que una línea puede agrupar los enlaces de un mismo proyecto o tema. Ninguna línea pasa de 200 puntos de código (caracteres Unicode).

## Contenido

Estructura del contexto duradero: ver [`templates/project-memory.md.template`](../templates/project-memory.md.template). Estructura de un REQ activo: ver [`templates/active-req.md.template`](../templates/active-req.md.template) y § "Requerimientos activos" abajo.

## Requerimientos activos

Cada REQ en curso vive en su propio archivo `active_<proyecto>_<slug>.md` (estructura completa en [`templates/active-req.md.template`](../templates/active-req.md.template)). **Un archivo por REQ** — varios REQ del mismo proyecto coexisten sin pisarse. Lleva el estado vivo del REQ en esta máquina: la bitácora de relevo (`work`) lo lee, y tras compactar Claude recupera de aquí el estado ([`../general/compaction.md`](../general/compaction.md)). Campos canónicos:

```markdown
- **Nombre:** <slug del requerimiento>
- **Path del proyecto:** <path absoluto local>
- **Draft changes MD:** changes/YYYY-MM-DD-<req>.md
- **Estado:** En progreso | En validación | Listo para aprobación | Cerrado (ver [`workflow/index.md`](index.md) "Estados del requerimiento"). Puede llevar una nota después del valor (`En validación (pend. QA)`)
- **Plan resumido:** <3-5 líneas del plan aprobado>
- **Archivos modificados hasta ahora:** lista
- **Próximos pasos:** lista
```

`Nombre` lleva el `<nombre>` del Change MD del REQ, sin la fecha ([`changes.md`](changes.md) § "Path"): es el mismo identificador del trailer `Req:` de sus commits y del archivo de su plan aprobado, y de ahí lo toma la bitácora como `req_slug`.

Un REQ está **bien-formado** (y entra a la bitácora) si tiene al menos `Nombre` y `Path del proyecto`. Se elimina el archivo completo al cerrar el REQ, y su enlace sale del índice o del archivo que lo enlaza. `Path del proyecto` da además el proyecto del trabajo en la bitácora y su ruta de repo (`repo_path`).

> **Compatibilidad:** la bitácora también lee el formato legacy (sección `## Requerimiento activo` dentro de `project_<nombre>.md`); si un REQ aparece en ambos formatos, gana el `active_*.md`. Migración natural: al próximo update del REQ, escribir el `active_*.md` y quitar la sección legacy.

### "Pendiente de entrega" (dentro del `active_*.md`)

Handoff entre sesiones cuando el REQ está en validación esperando entrega final. Lista artefactos a entregar y pasos exactos según el profile (p. ej. deploy vía SSH/SCP para software, commit etiquetado + notificación para análisis). Si requiere downtime o ventana, anotarlo. Vive **en el `active_*.md` del REQ** (es por-REQ). **Se elimina al confirmar que la entrega final fue aprobada** — mantenerla viva es una falla de cierre.

## Qué NO va

- Historia detallada del requerimiento → `<proyecto>/changes/`.
- Lista de archivos modificados de un commit → git lo tiene.
- Contexto de la sesión actual → tareas o archivo de plan.
- Convenciones ya en el `CLAUDE.md` del proyecto → no duplicar.
- Rama, último commit de una rama y demás estado que git responde → se lee de git; los campos de arriba que hoy lo copian siguen por la cláusula «Copias anteriores» de [`../methodology/principles.md`](../methodology/principles.md) § "Fuente de verdad: el repo y el estado actual". Un dato de un ambiente o de un tercero entra en los términos de esa sección: sin marca de verificación, solo orienta.

## Cuándo crear / actualizar

- **Crear `project_<nombre>.md`**: al aprobar el plan, si no existe (contexto duradero), con su enlace en el índice.
- **Crear `active_<proyecto>_<slug>.md`**: al aprobar el plan del REQ (uno por REQ activo), alcanzable desde el índice (§ "Índice (`MEMORY.md`)").
- **Actualizar**: en cada transición de fase relevante (incidencias resueltas, entrega para revisión, entrega final) — sobre el `active_*.md` del REQ. Su línea del índice no cambia, salvo para poner o quitar un aviso vigente.
- **Eliminar el `active_<proyecto>_<slug>.md`** (incluye su "Pendiente de entrega"): al confirmar que la entrega final fue aprobada; su enlace sale del índice o del archivo que lo enlaza.
