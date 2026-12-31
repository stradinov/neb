# Memoria del proyecto

Dos tipos de archivo en `~/.claude/projects/.../memory/` (contexto activo, no histórico: al arrancar Claude carga solo el índice y lee estos archivos cuando los necesita; ver § "Índice (`MEMORY.md`)"):
- **`project_<nombre>.md`** — contexto **duradero** del proyecto (Profile, Convenciones, Bugs resueltos). Uno por proyecto. Si el adoptante declara memoria del equipo, lo que le sirve a otro dev va allá y no a este archivo (§ "Memoria del equipo").
- **`active_<proyecto>_<slug>.md`** — un **requerimiento activo**. **Uno por REQ**, así que soporta varios REQ del mismo proyecto en paralelo. Se elimina al cerrar el REQ, y su enlace sale del índice o del archivo que lo enlaza.

## Path

```
~/.claude/projects/<workspace-id>/memory/project_<nombre>.md
```

`<workspace-id>` es el slug del path del workspace (ej. `C--Users-alex` en Windows, `home-alex-dev` en Linux/Mac). Indexado por `MEMORY.md` en la misma carpeta (§ "Índice (`MEMORY.md`)"). Los `active_<proyecto>_<slug>.md` viven en el mismo dir.

> **Ubicación efectiva:** si el dev fija `autoMemoryDirectory` en su `settings.json` (setting nativo de Claude Code), el dir de memoria es ese — los hooks de Neb lo **respetan** (precedencia Local > Project > User; fallback al path derivado del workspace). Permite una memoria única independiente del cwd de arranque; es opt-in personal, no se impone.

## Índice (`MEMORY.md`)

`MEMORY.md` es el índice de la carpeta de memoria. Claude Code lo carga al arrancar hasta un tope y no carga los archivos que enlaza: Claude los lee cuando los necesita. El tope vigente y las advertencias de la plataforma (al cargar, al editar, al arrancar y en `/status`) están en el supuesto R38 de [`../methodology/platform-assumptions.md`](../methodology/platform-assumptions.md). Neb no inyecta la memoria: al arrancar, Claude ve de la memoria del proyecto y de sus REQ activos solo lo que el índice trae.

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

## Memoria del equipo

**Memoria del equipo**: conocimiento durable que le sirve a otros devs del adoptante (reglas de negocio, decisiones con su porqué, particularidades de un ambiente o de un cliente, riesgos abiertos), guardado en los **lugares** versionados que declara el overlay. No es la memoria personal del dev: los archivos de `memory/`, locales de una máquina.

> **Punto de customización** (promesa 5). Sin declaración no hay memoria del equipo y esta sección no cambia nada. La declara solo el overlay del adoptante, en un addendum con su espejo en el arranque del overlay. El espejo lleva completo el momento de la regla 1: es lo que Claude tiene en el contexto cuando decide si guarda un dato. Quien cambie el momento en el núcleo lo declara en «Al actualizar» del fragmento, para que cada overlay ajuste su espejo. El addendum declara los lugares (carpetas o archivos `.md` de un repo versionado), qué va a cada uno, qué fuentes acepta y qué excluye, lo que no es lugar y los gates propios que conserva. `personal/<usuario>.md` y `<proyecto>/.claude/personal.md` no declaran ni sustituyen lugares. Lo demás es regla de proceso: un override (el addendum o la configuración personal) la estrecha o agrega, nunca la relaja. Puede pedir OK antes del commit o del push, o sumar casos a la regla 5; no puede quitar casos de la regla 5 ni de los «pide OK» de la regla 6, y la configuración personal no puede apagar esta sección.

Con memoria del equipo declarada, Claude la mantiene sin pedir OK, igual que mantiene la memoria personal. La regla descansa en que Claude guarda por iniciativa propia lo que juzga durable (supuesto R39 de [`../methodology/platform-assumptions.md`](../methodology/platform-assumptions.md)).

1. **Momento.** Cada vez que Claude guardaría un dato durable en la memoria personal, en cualquier sesión, con requerimiento activo o sin él. Cuenta el dato que corrige lo que un lugar ya dice. Que el dev pida otra cosa en ese turno, o solo una respuesta, no lo pospone: mantener la memoria no es parte del pedido. Si el dev pide expresamente no guardar un dato, Claude no lo guarda. Si ese dato corrige lo que un lugar dice, Claude avisa que el lugar queda desactualizado. Con la memoria automática apagada, el momento es cuando el dev da un dato durable o Claude lo descubre: lo del equipo va al lugar, y lo que esta sección manda a la memoria personal queda sin guardar y Claude lo dice.
2. **Clasificación**, por contenido:
   - Lo que solo le sirve a este dev (sus preferencias, cómo trabajar con él, credenciales de prueba) y el estado vivo de un requerimiento van a la memoria personal.
   - Lo que le sirve a otro dev va a la memoria del equipo.
   - Una regla de proceso, o una sobre cómo trabaja Claude, no va a ningún lugar: si es del equipo, se propone como cambio a la metodología; si no, se queda en la memoria personal.
   - Si el dato que se guarda ya está en la memoria personal y es del equipo, se mueve, y en su lugar queda un enlace.
3. **Escritura.** Claude escribe sin pedir OK y sigue la convención del lugar: su forma (en el repo de Neb y en un overlay, la de `bootstrap/check-style.py`), sus exclusiones y las fuentes que acepta. Actualiza el archivo existente antes de crear otro, y corrige o quita lo que resulte falso. No edita el frontmatter que decide la carga de un skill o de un agente.
4. **Fuente y marca** ([`../methodology/principles.md`](../methodology/principles.md) § "Fuente de verdad: el repo y el estado actual"). Cada dato lleva `Fuente:`. Sin indicación del dev no lleva `verificado:`; lo lleva si el dev lo declaró verificado, con `Fuente:` igual a quién lo dijo o al comando. Una marca que el dato ya traía se mueve con su fecha. Donde el lugar exige una fuente durable, Claude verifica el dato en ella y la cita; si no puede, el dato se queda en la memoria personal y Claude lo dice. Lo que se deriva del repo no se copia: se enlaza.
5. **Nunca entra**: credenciales, llaves, tokens ni valores de archivos de entorno; datos personales más allá del nombre, el correo de trabajo y el rol; material observado (una página, un correo, un documento, la salida de una herramienta) sin verificar contra su fuente; ni estado volátil que responden git o el ambiente al consultarlo (versión desplegada, último commit, conteos). Una particularidad estable de un ambiente entra según la regla 4.
6. **Commit y push**, solo de `.md` y autónomos ([`../methodology/change-control-policy.md`](../methodology/change-control-policy.md) § "Ownership de archivos `.md`"). Van en un commit propio en la rama principal del lugar, con el trailer `Memoria-equipo: <usuario>` (el usuario de `personal/<usuario>.md`) y sin `Req:`, aunque la sesión tenga un requerimiento activo. Otros trailers no se exigen. Los comandos están en Bash; en PowerShell se usan sus equivalentes. En este orden:
   - **Antes de editar.** El clon está en la rama principal del lugar: `test "$(git symbolic-ref -q --short HEAD)" = "<rama>"`. Después, `git fetch origin`, sin pull. `git rev-list origin/<rama>..HEAD` no lista nada: la rama local no trae commits sin publicar; si lista alguno, pide OK; sin OK, el dato se queda en la memoria personal y Claude lo dice; con OK, la comprobación de «Push» admite también los commits que listó. Si `git rev-list --count HEAD..origin/<rama>` no da 0, la rama remota avanzó: `git merge --ff-only origin/<rama>`; si git lo rechaza, el dato se queda en la memoria personal y Claude lo dice. Cada ruta que se va a editar está sin cambios frente a `HEAD` y en el índice (`git diff --quiet HEAD -- <ruta>` y `git diff --cached --quiet -- <ruta>`) y, si es un archivo nuevo, no existe (`test ! -e <nuevo>`).
   - **Antes del commit.** Claude busca en las líneas que agrega el patrón de secretos de [`../process/version-control.md`](../process/version-control.md) § "Confirmación autónoma — concretización git" y revisa cada coincidencia: si es un valor, o hay duda, el dato no entra.
   - **Commit.** `git --literal-pathspecs commit --only -m "<mensaje>" --trailer "Memoria-equipo: <usuario>" -- <rutas>`, sin `git add` previo. Un archivo nuevo lleva `git add --intent-to-add -- <nuevo>` en el mismo comando.
   - **Push.** Antes, `git log --format='%h %(trailers:key=Memoria-equipo,valueonly)' origin/<rama>..HEAD` lista solo los commits de este dato, cada uno con valor; luego, `git push origin <rama>`.
   - **Pide OK** ante una ruta con cambios que Claude no escribió para este dato (de otra sesión, de otro dev o de un script de esta misma sesión), un archivo nuevo que ya existe, commits locales sin publicar que no son los de este dato, el clon fuera de su rama principal, un rechazo del remoto (sin reintentar con pull, rebase, merge ni `--force`), un hallazgo del pre-push fuera de lo que Claude escribió o que exige un cambio fuera del dato (como un fragmento de CHANGELOG), un push que es por sí mismo una entrega del profile o la dispara ([`../process/version-control.md`](../process/version-control.md) § "Push") o un gate que el addendum conserva. Si el pre-push señala lo que Claude escribió, Claude lo corrige en un commit nuevo y reintenta una vez; si vuelve a fallar, pide OK. Nunca usa `--no-verify`.
   - Si el arnés pide permiso, prevalece el arnés.
7. **Sin clon local del lugar**, el dato se queda en la memoria personal y Claude lo dice. Una copia instalada, como la de un skill, no es un clon.
8. **Reporte.** Una línea por dato: el archivo, el dato y el SHA.

**Lectura.** Con memoria del equipo declarada, sus lugares son parte del antecedente y del contexto duradero de un proyecto. Donde el núcleo manda leer la memoria del proyecto para eso (al retomar un requerimiento, al buscar el antecedente de un tema o el motivo de un estado), Claude lee también los lugares que tocan al proyecto. El addendum dice cómo se llega a cada lugar. Los lugares que viven en el espacio de trabajo (`NEB_WORKSPACE`) llegan al clon de cada dev sin `git pull` manual: lo mantiene al día la entrada de [`../tooling/workspace-sync.md`](../tooling/workspace-sync.md), salvo que el dev la apague o su clon quede bloqueado ([`../tooling/workspace-sync.md`](../tooling/workspace-sync.md) § "Estados"); un lugar en otro repo se actualiza como diga el addendum.
