# Changelog

Todos los cambios relevantes a esta metodología quedan registrados aquí. Formato: [keep a changelog](https://keepachangelog.com/en/1.1.0/). Versionado SemVer.

## [Unreleased]

## [8.45.0] - 2027-01-01

> **Minor**: la tabla de supuestos de plataforma dice, por fila, qué issues públicos de Claude Code la respaldan o la ponen en duda, y se nota cuando un tipo quedó atrás del texto de su fila. El texto de las filas no cambia.
>
> Cambio de **fuerza normativa** declarado (ver `methodology/principles.md` § "Declarar (nunca Patch)"). Rige, en el repo de Neb, a quien edita o usa esa tabla y a quien aporta por pull request o lo incorpora.
>
> - **Endurece**: quien cambia el supuesto de una fila con línea en la sección comprueba sus tipos en el mismo cambio y la vuelve a sellar. La corrida de la adecuación a la plataforma queda exenta.
> - **Endurece**: quien usa un tipo para decidir comprueba antes, si su línea está atrasada, que siga valiendo con el texto actual.
> - **Endurece**: quien retira una fila quita su línea; la corrida de la adecuación a la plataforma no retira una fila que tenga línea: queda como pendiente.
> - **Endurece**: el pre-push del mantenedor detiene la publicación si la sección falta o está mal escrita.
> - **Endurece**: quien aporta por pull request corre también `bootstrap/check-issue-links.py` antes de publicar, y quien lo incorpora, antes del commit.

### Added
- `methodology/platform-assumptions.md` § "Issues relacionados": 37 filas con 108 enlaces, cada uno solo con su número y uno de cinco tipos (`riesgo`, `por-probar`, `pedido`, `defecto`, `respuesta`). Cada línea lleva la fecha de su último cotejo y una huella del supuesto con que se cotejó.
- `bootstrap/check-issue-links.py`: revisa la forma de la sección, lista las líneas atrasadas (`--stale`) y las sella (`--seal`). La huella solo cuenta el texto del supuesto: un cambio en los consumidores o en la evidencia no atrasa la línea.
- `hooks/pre-push-changelog`: gate 10, que revisa la forma y lista las atrasadas. Un error de forma detiene el push y dice qué renglón y qué corregir; una línea atrasada deja una nota, solo si el push cambia la tabla.

### Changed
- `methodology/platform-assumptions.md` § "Mantenimiento": punto «Issues relacionados», con las tres primeras reglas de arriba. La introducción dice dónde están los issues.
- `hooks/README.md` § "pre-push-changelog (git hook del repo, no Claude Code)", `process/version-control.md` § "Gate pre-push" y `CLAUDE.md` § "Convenciones internas": el gate nuevo.
- `CONTRIBUTING.md`, `process/upstream-contribution.md` § "Procedimiento" y `profiles/self-applied/deployment.md` § "Incorporar un PR" y § "Validación": el verificador entra en la lista de los que se corren.
- `methodology/index.md` y `methodology/principles.md` § "Fronteras cohesivas deliberadas": lo que trae la tabla incluye los issues relacionados.

### Notas
- Los tipos salen de un cotejo del 2027-01-01 contra el texto de las filas. De 51 de los 103 issues no se leyó el issue mismo: su tipo descansa en una descripción. Nada se reprodujo. La lista no es exhaustiva.
- El verificador no nota una línea borrada, ni una mal escrita fuera de la sección, ni un issue o un tipo cambiado sin volver a sellar su línea.
- **Cuándo rige el gate 10.** La envoltura instalada corre el hook del clon principal, también desde un worktree: rige en un clon cuando su `hooks/pre-push-changelog` trae esta versión. El push que publica esta versión corre todavía los 9 gates anteriores. En un árbol que no trae el verificador, el gate se omite.
- El programa de la adecuación a la plataforma no cambia: su lector recibe lo mismo con la sección y sin ella, y la nota no detiene su publicación. Las dos cosas tienen prueba. El piso de un lote de hechos no corre el verificador: un error de forma que causara su editor se vería hasta el push. El de una corrección de código corre la suite, que sí revisa la forma.
- Pruebas: archivo nuevo para el verificador, y casos nuevos en las del pre-push y las de la adecuación.

## [8.44.0] - 2027-01-01

> **Minor**: menos pasadas de revisión y menos OK caducados cuando la rama principal avanza con trabajo ajeno. Se midió en un requerimiento: tres avances de la principal, ninguno tocó sus archivos, y pidieron tres pasadas y un OK nuevo.
>
> Cambio de **fuerza normativa** declarado (ver `methodology/principles.md` § "Declarar (nunca Patch)"). Rige en todo profile que usa git.
>
> - **Relaja**: el avance que solo trae archivos de `changes/` ajenos al requerimiento no pide otra pasada de los gates, si nada cruza, ningún número cambió y las líneas propias son las mismas.
> - **Relaja**: los pasos de «La principal avanzó» no rigen cuando lo único que falta por publicar en el repo son archivos de `changes/` que no son entregable del requerimiento.
> - **Relaja**: la base y los SHA que nombraba la pregunta del push de la rama del requerimiento a la rama principal no hacen caducar su OK si la pregunta decía el contenido y dio el aviso; ese OK autoriza actualizar la rama cuando el avance se ve antes del push, y el push se reintenta bajo él.
> - **Endurece**: la pregunta que pide el OK de ese push dice qué se publica por su contenido y avisa que, si la principal avanza, Claude actualiza la rama y la base y los SHA cambian.
> - **Endurece**: el OK a esa pregunta deja de valer también si algo cruza, un número propio cambió, las líneas propias difieren, la validación no vuelve a cumplir o la pasada cierra con una corrección que lo anula o pide otro, aunque la pregunta no lo nombrara.

### Changed
- `process/version-control.md` § "Integración a la rama principal", «La principal avanzó»:
  - Encabezado: los pasos tampoco rigen cuando lo que falta por publicar son solo archivos de la carpeta `changes/` del proyecto que no son entregable del requerimiento, con el comando que lo comprueba; ahí Claude anota en el registro los SHA nuevos si la actualización reescribió commits. La remisión de quién autoriza la actualización suma § "Commits" "Autonomía de Claude sobre archivos `.md`", § "Push" y § "Gate pre-push".
  - Paso 6: no pide pasada, y los gates quedan como estaban, el avance en que lo que llegó toca solo la carpeta `changes/` del proyecto, sin archivos del requerimiento, si el paso 1 anotó que nada cruza, el paso 2 no cambió nada y las dos salidas del paso 3 son idénticas. La mención que solo narra lo ocurrido no es un cruce. El resultado de los pasos 1 a 3 va en el briefing de la siguiente pasada de un gate, si la hay.
  - Paso 7: si la pregunta que pidió el OK decía qué se publica por su contenido y dio el aviso (§ "Push", «Después de validar»), la base y los SHA que nombraba no cuentan como algo que cambió, y ese OK deja de valer también si el paso 1 anotó un cruce, el paso 2 cambió algo, las dos salidas del paso 3 difieren, la validación no vuelve a cumplir o la pasada, si se pide, cierra con una corrección que lo anula o pide otro. Claude reporta los SHA nuevos al publicar.
- `process/version-control.md` § "Push", «Después de validar»: qué dice la pregunta que pide el OK del push de la rama del requerimiento a la rama principal (el contenido de lo que se publica y el aviso). El OK a esa pregunta autoriza la actualización de la rama cuando Claude ve el avance en un `git fetch` previo al push; si sigue valiendo después, lo decide el paso 7, donde esos pasos rigen.
- `process/delivery.md` § "Cierre del requerimiento": el paso 5 admite reintentar el push bajo el mismo OK tras actualizar la rama con la principal, mientras ese OK siga valiendo, y dice que, si el remoto rechazó el push, antes rige «Rechazo»; en el paso 4, la pregunta de entrega y cierre remite a § "Push", «Después de validar».
- `profiles/self-applied/deployment.md` § "Deploy": la pregunta única para confirmar, publicar y cerrar remite a § "Push", «Después de validar».

### Notas
- El push que el remoto rechaza sigue pidiendo OK («Rechazo»), también si la pregunta dio el aviso: el OK a esa pregunta autoriza la actualización cuando el avance se ve en un `git fetch` previo al push.
- Donde los pasos no rigen (un repo que solo guarda el registro, el plan o la evidencia, o cuando solo faltan por publicar archivos de `changes/` que no son entregable) y el push pide OK, esta versión no dice si ese OK sigue valiendo tras actualizar la rama.
- La exención de la pasada solo aplica en un repo que guarda juntos el entregable y `changes/`. En el caso medido habría evitado una de las tres pasadas.
- Eximir la pasada quita la revisión de los textos de la entrega en ese avance, donde solo cambian la base y los SHA; la alternativa de acotarla a esos textos se consideró y no entró.
- Ningún hook ni prueba cambia.

## [8.43.3] - 2027-01-01

> **Patch**: un subagente que compacta ya no recibe el arranque de Neb ni mueve la bitácora de la sesión. Claude Code corre los hooks de compactación también en los subagentes y, desde 2.1.323, el evento lo dice (renglón 2.1.323#140 de su changelog). Ninguna regla cambia.

### Fixed
- **`bootstrap/neb-bootstrap-context.py`**: con `--part`, lee el JSON del evento y no emite nada si el que compacta es un subagente. Antes recibía el arranque completo, que son reglas del hilo principal (menús, gates, iniciativa), aunque al nacer no lo recibe. El `fork` lo sigue recibiendo: nació con él. Con stdin vacío o ilegible, el arranque sale como siempre.
- **`hooks/neb-hook.py`**, **`hooks/logbook-sync.sh`** y **`hooks/logbook-sync.ps1`**: el `PreCompact` de un subagente no se captura. Si el subagente trabajaba en otro worktree, la entrada de la sesión quedaba con la rama y el commit de ese worktree, y con su ruta si era una exploratoria nueva.

### Changed
- **`methodology/platform-assumptions.md`**: R1, R4 y R12, con lo medido en 2.1.358.
- **`hooks/README.md`**, **`tooling/logbook.md`** y **`workflow/logbook.md`**: qué lee el arranque por stdin y qué `PreCompact` se captura.
- **`hooks/tests/`**: pruebas de los dos cambios en `test_bootstrap_context.py`, `test_neb_hook.py` y `test_logbook_migracion_team.py`. Las que corren el guion con `--part` le dan un stdin vacío, también en `test_hooks_json.py` y `test_workspace_sync.py`.

### Notas
- Con un Claude Code anterior a 2.1.323, el evento no dice quién compacta y nada cambia.
- `--part` corrido a mano desde un proceso que deja su stdin abierto espera a que se cierre: va con `< /dev/null`.

## [8.43.2] - 2027-01-01

> **Patch**: cinco textos con que Neb se describe dicen cómo llega hoy a la sesión y qué fuerza tiene. Ninguna regla cambia: el disparador del Major sigue siendo renombrar un archivo importado (`CLAUDE.md` § "Versionado SemVer").

### Changed
- `README.md`: sección nueva «Qué pone Neb y qué pone Claude Code». Neb son reglas que Claude sigue porque las lee; en la sesión Neb solo impone lo que revisa uno de sus hooks opcionales y la lista de herramientas de cada subagente que distribuye, y los demás frenos son de Claude Code.
- `docs/how-it-works.md` § "Mecanismo de arranque": el hook inyecta el arranque en el contexto de Claude, sin «peso vinculante». El arranque pide la prioridad de un `CLAUDE.md` de proyecto; Claude lo sigue porque lo lee y la plataforma no lo impone.
- `hooks/pre-push-changelog`: el mensaje cuando falta Python nombra la autorización explícita del dev para `git push --no-verify`, como el de los demás bloqueos.
- `methodology/principles.md` § "No tocar" y `CLAUDE.md` § "Cambiar paths o nombres de archivos importados": renombrar un archivo rompe lo que lo referencia por ruta desde fuera del árbol versionado (como el overlay del adoptante o lo que un `settings.json` o un `CLAUDE.md` tomen del clon; `methodology/principles.md` nombra además el hook `pre-push` instalado en el clon del mantenedor), en vez de «imports en proyectos cliente» y de «imports en los `CLAUDE.md` de todos los proyectos».

### Notas
- Prueba nueva en `hooks/tests/test_pre_push.py` para el ramal sin Python.
- Que la salida del hook `SessionStart` llega a Claude como contexto está medido (supuestos R1 y R37 de `methodology/platform-assumptions.md`). Que la plataforma no le da más fuerza que la de un texto se leyó en la documentación de hooks de Claude Code el 2027-01-01, sin prueba propia.
- Que un hook `guard-*` niega la llamada y que `tools:` limita lo que recibe un subagente está medido (supuestos R42, R46 y R14 de `methodology/platform-assumptions.md`). R42 y R46 dejan sin verificar la sesión en `bypassPermissions`, la sesión interactiva de la app de escritorio, Linux y macOS, y el plugin instalado desde un marketplace.

## [8.43.1] - 2026-12-31

> **Patch**: tres supuestos de plataforma al día con lo que cambió en Claude Code entre 2.1.326 y 2.1.354. Solo hechos; ninguna regla cambia.

### Changed
- `methodology/platform-assumptions.md`:
  - R15: un agente de usuario creado a media sesión se suma a la lista al empezar el turno siguiente, no antes, y llega a otra sesión ya abierta (medido en la app, 2.1.358). Como leído, sin prueba propia: que los agentes de proyecto también se toman sin reiniciar, y que desde 2.1.339 una sesión abierta carga sola un plugin recién instalado. La observación S13 («Agent type not found» con un agente de usuario recién creado) deja de sustentar que todo agente espera a la sesión siguiente. «Cómo probarlo» pide lanzar en el turno siguiente.
  - R7: qué dice la documentación sobre lo que plan mode bloquea, el cambio de 2.1.332 (pregunta en vez de negar) y el de 2.1.345 (cuándo sugiere plan mode la plataforma), los tres sin prueba propia.
  - R38: desde 2.1.348 la plataforma ya no presenta `MEMORY.md` como instrucciones que seguir al pie de la letra (changelog, y leído en transcripts de la app en 2.1.337 y 2.1.358).
- `methodology/roles-catalog.md` § "Limitaciones de los subagentes" y `general/agents.md` § "Limitación de sesión (custom role agents)": la frase sobre el agente que no está disponible hasta la siguiente sesión se limita a los agentes de un plugin.
- `tooling/notify-on-stop.md` § "No alcances": Claude Code ya trae notificaciones de escritorio y, en VS Code, avisos del sistema opcionales; Neb solo agrega el sonido.

### Notas
- Sin probar: plan mode (R7); los agentes de proyecto, la CLI y el plugin recién instalado (R15); cuánto pesa en la práctica una regla guardada en `MEMORY.md` (R38); y las notificaciones de escritorio y de VS Code (`tooling/notify-on-stop.md`).
- La documentación de carga de plugins todavía pide `/reload-plugins` o una sesión nueva tras instalar un plugin fuera del panel `/plugin`; el changelog de 2.1.339 dice que la sesión abierta lo carga sola. La fila R15 anota las dos fuentes.
- Ningún hook ni prueba cambia.

## [8.43.0] - 2026-12-31

> **Minor**: `methodology/promises.md` deja de repetir las características de `methodology/principles.md`. Las siete promesas que las repetían se cambian por una, «Principios que no se reducen»; `principles.md` § "Características" queda como única sede.
>
> **Cambio de fuerza normativa** declarado (`methodology/principles.md` § "Declarar (nunca Patch)"). Minor: no rompe imports ni retira características.
>
> - **Endurece**: quitar una característica de `principles.md` § "Características" exige versión mayor.
> - **Relaja**: siete promesas dejan de tener fila y criterio propios. Lo que detallaban fuera de § "Características" (la lista de puntos de customización, el criterio de «Agnóstica» sobre `methodology/` y `process/`) ya no lo enuncia una promesa. Ese criterio de «Agnóstica» se retira: no se cumplía (`process/version-control.md` § "Comandos de entrega a servidores").
> - **Corrige el enunciado** de «Importable», sin retirar la garantía: el arranque del núcleo ya no se importa (lo inyecta el plugin) y el `CLAUDE.md` de un proyecto, de Neb, importa solo su profile; esos `@imports` siguen estables. Dejan de mostrar el import por `@~/.claude/neb/...`: `methodology/personal-vs-team.md` § "Orden de carga" y `profiles/profile-authoring/conventions.md` § "Política de imports"; `templates/CLAUDE.md.template` se retira (sin consumidores).
> - **Adoptantes**: las promesas ya no llevan número. Las promesas 6, 8 y 9 se citan por nombre («Expandible», «Anti-desviación», «Contenido humano protegido»); las otras siete, como característica de `principles.md` § "Características" («promesa 5» es «Personalizable»). Si tu `~/CLAUDE.md` aún importa `general/startup.md` o `workflow/index.md`, quita esas líneas: duplican lo que el plugin inyecta. Tu `personal/<usuario>.md` se carga desde `personal/` de tu espacio de trabajo, sin importarlo.

### Changed
- **`methodology/promises.md`**: de diez promesas a cuatro. Entra «Principios que no se reducen» y salen las siete que repetían una característica (Explícita, Agnóstica, Mensurable, Refinable, Personalizable, Importable, Reflexiva). Expandible, Anti-desviación y Contenido humano protegido no cambian de texto. La tabla ya no lleva columna de número.
- **`methodology/principles.md`** § "Características": la 4 nombra el overlay del adoptante como lugar de lo específico; la 6, «Importable», tiene enunciado nuevo; la nota final remite a la promesa. § "Puntos de customización" cita la característica «Personalizable» y deja `personal-vs-team.md` como única sede que espeja la lista.
- **`CLAUDE.md`**, versionado SemVer: quitar una característica de `methodology/principles.md` § "Características" es un cambio Major.
- **`methodology/personal-vs-team.md`**: el encabezado «Punto de extensión (promesa 5 — Customizable)» queda en «Punto de extensión», y su primer párrafo cita la característica «Personalizable». El paso 1 y § "Orden de carga" dicen que `personal/<usuario>.md` se guarda en `personal/` del espacio de trabajo y llega con el arranque, sin importarlo.
- **`profiles/profile-authoring/conventions.md`** § "Política de imports": el `CLAUDE.md` de un proyecto importa el `index.md` de la carpeta de su profile, que para el del adoptante vive en su overlay.
- **`methodology/platform-assumptions.md`**: la fila R1 suma `methodology/personal-vs-team.md` como consumidor.
- **`general/communication.md`**, **`general/correspondence.md`** y **`workflow/memory.md`**: el punto de customización ya no cita «promesa 5».
- **`profiles/profile-authoring/index.md`** y **`profiles/skill-authoring/index.md`**: citan la promesa «Expandible» por nombre.
- **`methodology/index.md`**: descripción de `promises.md`.

### Removed
- **`templates/CLAUDE.md.template`**: plantilla del `CLAUDE.md` de un proyecto, que importaba el núcleo por `@~/.claude/neb/...`. Ningún archivo del repo la usaba.

## [8.42.0] - 2026-12-31

> **Minor**: qué hace Claude cuando la rama principal avanza con el requerimiento ya revisado. Un checklist de siete pasos sustituye a los que cada requerimiento escribía en su procedimiento de entrega, y, después de actualizar la rama con la principal, una sola pasada de revisión puede valer para los gates de Fase 4 y Fase 7.
>
> Cambio de **fuerza normativa** declarado (ver `methodology/principles.md` § "Declarar (nunca Patch)"). Rige en todo profile que usa git.
>
> - **Relaja**: después de actualizar la rama con la principal, una pasada vale para los dos gates, aunque el de Fase 4 siga abierto.
> - **Endurece**: Claude anota en el registro qué cruza con el requerimiento, compara sus líneas propias antes y después, y repite el gate de Fase 7 si ya había corrido. Lo que antes decía solo «merge» incluye rebase y pull.

### Added
- `process/version-control.md` § "Integración a la rama principal", «La principal avanzó»: qué llegó, números propios, líneas propias (con su comando de git), validación, textos de la entrega, gates y OK del dev. No cambia quién autoriza actualizar la rama ni el push.

### Changed
- `process/version-control.md`: «Alcance» y «Gate 8» remiten al checklist.
- `process/execution.md` § "Cierre de Fase 4 (gate de subagente)" y `process/delivery.md` § "Pre-ejecución de Fase 7 (gate de subagente)": remiten al checklist; con el gate de Fase 4 abierto se avanza también, después de esa actualización, con la pasada que vale para los dos.

### Notas
- Origen: tras diagnóstico del defecto «`main` avanzó cinco veces durante el gate» (origen externo, tipo transversal) en REQ `neb-modos-de-operacion`; familia de seis requerimientos.
- Fuera de alcance, por decisión del dev: que un avance de solo versiones Patch no pida otra pasada del gate de Fase 4. Con la pasada única, eso solo evitaría al `code-reviewer` en un requerimiento con código, y la pasada que siguió a un avance ya ha encontrado defectos de fondo.
- Ningún hook ni prueba cambia.

## [8.41.0] - 2026-12-31

> **Minor**: modos de operación. El dev decide cuántos OK le pide Claude durante un requerimiento: `normal` (por omisión, como hasta hoy), desatendido (`unattended`: un solo OK, el del plan) o customizado (`custom`: clave por clave). Sirve para dejar correr un requerimiento sin estar presente.
>
> Cambio de **fuerza normativa** declarado (ver `methodology/principles.md` § "Declarar (nunca Patch)"). Minor: no rompe imports ni el esquema de `config.json`.
>
> - **Relaja, cuando el dev lo declara**: en modo desatendido, el OK explícito del dev al plan cubre todo OK que las reglas del núcleo, del profile, del overlay o las reglas personales del dev piden después (confirmar, publicar, entregar, acciones destructivas, envíos a terceros, cierre), salvo lo que ningún modo cubre. En modo customizado cubre las claves que valgan `covered`.
> - **Obligación nueva en `normal`**: al cierre del turno en que anota un pendiente menor, y al recordar los anotados, Claude ofrece, una vez por turno y como menú, tratarlos en una sesión hija.
> - **Tope del arranque**: sube de 40,000 a 40,500 caracteres (`NUCLEUS_MAX_CHARS`), con OK del dev; el arranque queda en 40,497.
>
> **Al actualizar.** Cada dev puede declarar el modo desatendido o el customizado sin que el overlay lo active. El adoptante conserva un OK fijando en `ask` su clave o parte de ella o, si es un OK de su overlay, nombrándolo como fijo; en modo desatendido, un OK del overlay que no se fija queda cubierto. Sin declaración de nadie, cambian la oferta de sesión hija, el encargo de cada parte de un plan dividido (dice el modo, también `normal`), «Autorización por» en la entrega para revisión y lo que una sesión hija deja de ofrecer: el menú de «Una sesión por tema» (anota los temas) y las ofertas y los menús del arranque que la sede nombra (pasos guiados de una migración, actualización automática, instalar Python). También sin declaración: en la CLI, Claude abre con `claude --bg` (R51) las partes de un plan dividido, sin pedir otro OK, y las sesiones por tema que el dev acepta en su menú, donde antes le daba el encargo; corren en segundo plano, con el modo de permisos de sus settings. Y el arranque avisa si `config.json` tiene contenido y no es un objeto JSON legible. En modo desatendido, el OK del plan cubre también los OK que el dev se reservó en sus reglas personales, salvo la regla que diga «también en modo desatendido» o que el dev lo diga en el prompt.

### Added
- `general/operation-modes.md`, sede de la regla, leída a demanda:
  - **Los tres modos** y su identificador (`normal`, `unattended`, `custom`). El OK único es la aprobación explícita de un plan presentado con su línea de modo; una aprobación implícita no cubre nada. Claude no adopta por su cuenta un modo distinto de `normal`.
  - **Lo que ningún modo cubre**: la aprobación del plan inicial; la condición de paso de los gates (deterministas, de subagente, plan-review, filas del plan de pruebas); leer el diff de un pull request ajeno; la corrección que amplía una pieza hacia lo que el plan aprobado descartó o dejó fuera; un dato que solo el dev tiene; el paso reservado a una persona, o que Claude no puede hacer porque le negaron la vía o ninguna cubierta funcionó (8.38.0, «Con el OK, ejecuta Claude»): el OK del plan no levanta la reserva; la excepción a una prohibición, salvo que el plan aprobado la nombre; un asunto tangente que bloquea o de seguridad o pérdida de datos; los OK de la memoria del equipo; los OK de un comando o un skill fuera del requerimiento y las ofertas y los menús del arranque; aplicar a la metodología un ajuste de la retroalimentación; lo que pide el arnés. Claude no averigua si el dev está frente a la sesión: decide por el modo. En modo desatendido, lo que no puede seguir es un **paro**: Claude detiene ese tramo, sigue con lo demás y deja registro, pendiente y, en su reporte final, el menú con la decisión que falta, o el paso con su motivo; con la respuesta del dev, el tramo se reanuda. Es un paro también el push del requerimiento que el remoto rechaza: Claude no lo rebasa ni lo publica por otra vía. En modo customizado, eso mismo se pide en su momento, como en `normal`.
  - **Claves**: `clarification`, `replanning`, `confirmation`, `integration`, `delivery`, `destructive`, `third_parties`, `closure` y `child_session`, cada una con los OK que agrupa y su sede. Con `confirmation` cubierta siguen dos condiciones del piso de la confirmación autónoma (solo lo que Claude escribió para el requerimiento; sin secretos ni rutas sensibles), y Claude no confirma el cambio con el que falla una prueba del proyecto que no fallaba antes de él y que no tiene arreglo dentro del plan ni, con `replanning` cubierta, en un plan delta; con `replanning` cubierta, la incidencia que no agrega rutas al plan procede, y la ruta nueva o el cambio que vuelve a Fase 3 entra como plan delta, que pasa por su plan-review y rige sin nueva aprobación.
  - **El plan en un modo distinto de `normal`**: lleva la línea `**Modo de operación:** <modo> — <origen>` y la sección `## Alcance del OK`; la opción que lo aprueba nombra el modo y el menú ofrece aprobarlo en `normal`. La cobertura no viaja: rige en la sesión donde el dev aprobó el plan; otra sesión que lo retoma en un modo distinto de `normal`, o un modo que cubre más, pide re-aprobarlo.
  - **Durante la ejecución**: cada acción cubierta queda marcada «(modo)» donde el registro ya la anota; la no prevista, además como desvío.
  - **Sesiones hijas**: toda sesión hija hereda el modo de la sesión que la abre y, en modo desatendido, el OK que el dev conservó en el prompt: su encargo los dice. La de una parte del mismo requerimiento toma el modo de la línea del plan del registro; la de un requerimiento propio no cubre nada hasta que el dev aprueba su plan. El hallazgo tangente menor se analiza en una sesión hija: en `normal` Claude la ofrece; en modo desatendido la abre al anotar el pendiente o, si el plan aún no está aprobado, al aprobarse. En la CLI, el encargo se toma de un archivo. Una hija no abre hijas por sus hallazgos tangentes, y una sesión abre hasta `max_child_sessions` (3). Los temas que trae una fuente no llevan esa oferta: van en el menú único de `process/execution.md` § "Una sesión por tema", que en modo desatendido, con el plan aprobado, Claude resuelve con su opción recomendada: esas sesiones son hijas de requerimiento propio, heredan el modo y cuentan para `max_child_sessions`; una sesión hija los deja anotados.
  - **Configuración**: núcleo → overlay del adoptante → individuo (`config.json`) → sesión (prompt del dev o encargo de una sesión hija). El overlay puede fijar en `ask` una clave, parte de lo que agrupa o un OK propio que nombra: se pide en todo modo; en modo desatendido, Claude adelanta antes lo que no depende de él. Las llaves de `approvals` rigen solo en modo customizado. Un valor no reconocido no se aplica: rige `normal` en el modo, `ask` en una clave en modo customizado y 3 en `max_child_sessions`. La primera respuesta en un modo distinto de `normal` abre con el anuncio `[modo: <anterior> → <nuevo>] origen: <origen>`; con un overlay que no fija nada, el anuncio dice «el overlay no fija nada».
- Sección `operation` de `config.json` (`hooks/lib/neb_paths.py`): `mode`, `max_child_sessions` y `approvals.<clave>`; documentada en `tooling/config.md` § "Sección operation". `schema` sigue en 1: las llaves ausentes toman su valor por omisión, sin migración.
- Bloque «Modo de operación del individuo» del arranque (`bootstrap/neb-bootstrap-context.py`, `_operation_block`), después del bloque de idioma. Valida los valores: un modo o un valor fuera de los admitidos, una llave desconocida o un `max_child_sessions` que no es un entero de 0 en adelante no se aplican y salen en «Sin aplicar», con lo que rige en su lugar y la instrucción «Avisa al dev.»; `max_child_sessions` en 3 no se declara. Avisa también si `config.json` tiene contenido y no es un objeto JSON legible o si el arranque falla al armar el bloque (en el nivel del individuo rige `normal`) y, en «Sin efecto», si el modo que rige (el declarado, o `normal` cuando el declarado no se reconoce) deja sin efecto una llave de `approvals`. No cuenta contra el tope del núcleo.
- `methodology/platform-assumptions.md`, fila R51: desde el Bash tool de una sesión, `claude --bg -n <nombre> "<prompt>"` crea una sesión en segundo plano que recibe el arranque; `claude agents` la lista y, si necesita al dev, la muestra en espera.
- `methodology/vocabulary.md` § "Índice de términos canónicos": «Modo de operación» y «Paro».
- `docs/user-guide.md`: § "Modos de operación: cuántos OK te pide Claude".

### Changed
- Espejo en el arranque: `process/phase-transitions.md` § "Gates de cola (always-on)" (bullet «Modo de operación»); `general/communication.md` § "Hilo conductor y captura de tangentes" (oferta de sesión hija); `general/compaction.md` (el resumen conserva el modo de operación y, tras compactar en un modo distinto de `normal`, Claude vuelve a leer la sede).
- Reglas que piden un OK que un modo cubre, con su puntero a la sede: `process/change-control-gate.md`, `process/version-control.md` (§ "Commits", § "Push" y § "Integración a la rama principal"), `process/delivery.md` § "Cierre del requerimiento" (con `closure` cubierta, Claude archiva sin pregunta los pendientes que el requerimiento resolvió y los nombra en su reporte), `process/execution.md` (confirmación, incidencias, § "Una sesión por tema" y el gate de cierre de Fase 4: en modo desatendido, las salidas que piden OK del dev no se toman durante el trabajo), `process/planning.md`, `process/plan-review.md` § "Flujo", `process/roles-invocation.md` § "Modo de anuncio", `process/upstream-contribution.md` § "Régimen del aporte", `process/improvement.md` § "Aplicar un ajuste" (en modo desatendido Claude lo propone en su reporte final; ningún modo lo cubre), `methodology/change-control-policy.md` § "Acciones destructivas", `methodology/done-criteria.md` y `profiles/self-applied/deployment.md`.
- `process/plan-division.md`: la sesión hija hereda el modo de operación, el encargo lo dice siempre (también si es `normal`), el de una sesión hija trae como lectura previa `general/operation-modes.md` § "Sesiones hijas", y el mecanismo de la CLI es R51.
- `process/planning.md` § "Sugerencia de plan mode": «procede en modo normal» pasa a «procede sin plan mode».
- `methodology/personal-vs-team.md`: declarar un modo de operación no es un override ni un punto de customización. `templates/personal.md.template`: nota sobre el OK que una regla personal se reserva.
- `methodology/vocabulary.md`: «Sesión hija» suma la de un hallazgo tangente y, en modo desatendido, la de un tema de una fuente; `Cerrado` admite el OK del dev al plan cuando un modo cubre `closure`.
- `methodology/platform-assumptions.md`, R44: la CLI no interactiva no trae herramienta que abra otra sesión, pero su Bash tool la abre con `claude --bg` (R51).
- `workflow/approved-plans.md`, `workflow/changes.md`, `workflow/pendings.md`, `workflow/traceability.md` y las plantillas del plan aprobado y del registro: línea de modo y `## Alcance del OK` en el plan; marca «(modo)» en `**Commits:**` y en `## Entregas` (la plantilla suma «Autorización por» a la entrega para revisión); el pendiente de un hallazgo tangente anota cómo abrir su sesión hija cuando Claude la abre o la propone.
- `tooling/prompt-preprocessing.md` y `hooks/preprocess-prompt.py`: el preámbulo del corrector de prompts suma «lo que el OK del plan cubre en un modo de operación» a lo que el gate ya exime.
- `bootstrap/neb-bootstrap-context.py` y `hooks/README.md`: `NUCLEUS_MAX_CHARS` en 40,500.
- `general/index.md` y `tooling/index.md`: alta de la sede y de la sección.

### Notas
- **`config operation`** (`hooks/lib/neb_paths.py`) muestra lo escrito comparando solo tipos; los valores admitidos los valida el bloque del arranque.
- **Riesgo**: en modo desatendido, una entrega puede llegar a producción sin revisión humana. Lo acotan los gates, las prohibiciones, el piso de la confirmación, la marca en el registro, el menú que nombra el modo y el arnés.
- Las sesiones en segundo plano corren con el modo de permisos de los settings del dev; Neb no lo fija.
- Sin probar: `claude attach <id>`, la CLI interactiva de terminal como lanzadora, macOS y Linux (R51); en la app de escritorio, una sesión hija de un hallazgo tangente cuando la app solo deja proponerla (queda como tarjeta, con su pendiente); que el resumen de una compactación automática conserve el modo de operación (R22 midió un `/compact` manual en 2.1.318): un OK que el resumen no registra se vuelve a pedir; la continuación programada (8.40.0) de una sesión en un modo distinto de `normal`; en sesiones de prueba, los temas de una fuente en modo desatendido, el OK que el dev conservó en el prompt dentro del encargo de una sesión hija, y el paro por un paso reservado, por uno que Claude no puede hacer o por un push que el remoto rechaza.
- **Límite**: el OK que el dev conservó en el prompt no queda en el plan ni en el registro; si el resumen lo pierde, lo cubre el OK del plan.
- Fuera de alcance: declarar el modo por proyecto; topes de tokens por sesión hija.
- Pruebas: `hooks/tests/test_neb_paths.py` (`TestOperacion`) y `hooks/tests/test_bootstrap_context.py` (`TestBloqueOperacion`).

## [8.40.1] - 2026-12-31

> **Patch**: Neb al día con Claude Code 2.1.354 a 2.1.358. Se corrigen dos supuestos de plataforma; ninguna regla cambia.

### Changed
- `methodology/platform-assumptions.md`:
  - R11: un subagente que solo tiene `Read`, `Grep` y `Glob` puede recibir en auto mode las entradas del dev de 2.1.347 a 2.1.353, no solo en 2.1.352; 2.1.354 lo corrige como regresión (renglón 2.1.354#27).
  - R38: desde 2.1.354 hay también un aviso de arranque y una línea en `/status` cuando `MEMORY.md` pasa de su tope (renglón 2.1.354#21).
- `workflow/memory.md` § "Índice (`MEMORY.md`)": la lista de advertencias de la plataforma suma esas dos.

### Notas
- Sin probar, documentado solo en el changelog de 2.1.354: el inicio en 2.1.347 y el fin en 2.1.354 de la regresión de R11 (el barrido de transcripts de R11 no la vio en 2.1.347), y el aviso de arranque y la línea en `/status` de R38.
- Ningún hook ni prueba cambia.

## [8.40.0] - 2026-12-31

> **Minor**: una fecha futura se programa. Cuando se fija una fecha para continuar una sesión o hacer una actividad, Claude la deja en un pendiente y crea una tarea programada: ese día le manda el encargo a la sesión que lleva el trabajo o, si está archivada, borrada o no hay ninguna, la corrida de la tarea es la sesión nueva y continúa ahí.
>
> **Cambio de fuerza normativa** declarado (`methodology/principles.md` § "Declarar (nunca Patch)"). Minor: no rompe imports ni retira reglas.
>
> - **Obligación nueva** (`workflow/pendings.md` § "Continuación programada", con su disparador en el arranque): Claude programa la fecha sin pedir otro OK y confirma en una línea cuándo continúa, en qué sesión y con qué pendiente.
> - **No cambia**: qué acciones piden OK. El mensaje programado es un encargo, no un OK del dev, y la sesión que lo recibe se detiene en el siguiente gate.
> - **Límites**: las tareas programadas son de la app de escritorio. Con la app cerrada a esa hora, la tarea corre al abrirla. El modo automático puede negar su creación: entonces Claude pide el permiso y, sin él, dice que ese día no continuará solo. En una interfaz sin tareas programadas queda el pendiente con su fecha.
> - **Adoptantes**: no hay migración. Los pendientes que ya tenían fecha no se programan solos.

### Added
- `workflow/pendings.md` § "Continuación programada": cuándo aplica, qué hace Claude, destino, encargo de la tarea y qué no autoriza.
- `methodology/platform-assumptions.md`: R50, tareas programadas de la app de escritorio.
- `methodology/vocabulary.md`: «Tarea programada».

### Changed
- `general/communication.md` § "Handoff de sesión": disparador de la regla en el arranque; se recorta la lista de lo que trae el procedimiento de pausa, que Claude lee completo en `process/execution.md`.
- `process/execution.md` § "Pausar y reanudar la misma sesión Claude": con una fecha para continuar, el pendiente la lleva, se programa y la confirmación la dice.
- `workflow/pendings.md` § "Sesiones pausadas": al reanudar o descartar una pausa anotada en un pendiente existente, Claude le quita la fecha de inicio que la pausa le puso; el mensaje programado y la corrida que continúa la sesión cuentan como reanudarla.

### Notas
- Ningún hook ni prueba cambia.

## [8.39.0] - 2026-12-31

> **Minor**: adecuación a la plataforma. Cada versión de Claude Code se lee completa, se coteja contra Neb y se corrige lo que volvió inexacto, sin el dev presente. Lo que se midió antes de construirla: en 42 versiones (2.1.309 a 2.1.358), 32 cambios le pedían algo a Neb según dos lecturas independientes, y 29 seguían sin atender del todo; de los 23 cambios de Neb ligados a la plataforma que trae este archivo, 19 tenían su renglón en el changelog de Claude Code y ninguno se detectó leyéndolo. La mediana fue de 147 días, y de 37 en los nueve que leer cada versión habría mostrado a tiempo.
>
> **Cambio de fuerza normativa** declarado (`methodology/principles.md` § "Declarar (nunca Patch)"). Minor: no rompe imports ni retira reglas.
>
> - **Relaja, con activación del adoptante**: dentro de una adecuación, Claude edita el núcleo sin plan aprobado y publica sin OK las correcciones de hechos en `.md` y, si la línea que la activa lo dice, las de código. La revisión del cambio ya hecho y un piso de diez condiciones, que comprueba un programa, ocupan el lugar del plan-review y de los gates de Fase 4 y de Fase 7. Sin la línea, la corrida no empieza.
> - **No relaja**: un cambio de regla, o adoptar algo que la plataforma ya trae, espera OK, también con la línea. Lo mismo el código que un `git revert` no deshace (migraciones y lo que escribe `neb.db`, el `settings.json` o el repo de cada quien, salvo `/neb-usage`, que en el segundo solo apaga un plugin, con OK, y en un repo solo escribe el bloque de uso de un Change MD), el que juzga un cambio, el de este mecanismo, lo que carga el arranque y lo que decide qué se distribuye.
> - **Límite**: el changelog no lo dice todo. Un cambio que Claude Code no publica, o que un lector y el editor descartan los dos, no se ve. La máquina que publica comprueba el cambio, no quién lo revisó: una sesión engañada por el changelog podría falsificar los veredictos. Un defecto que nada de esto ve llega al equipo y se deshace con un `git revert`. GitHub no promete la hora de la corrida.
> - **Adoptantes**: quien no mantiene el núcleo recibe antes esas correcciones; en lo demás, nada cambia. No hay migración, y el plugin no carga los dos agentes nuevos.

### Added
- **`profiles/self-applied/platform-adaptation.md`**: la norma. Activación, cuándo un renglón del changelog tiene efecto en Neb y qué destino lleva (hecho, código o decisión), los seis pasos de la corrida, el piso que sustituye al OK, qué queda en cada falla, el montaje en GitHub Actions y cómo se deshace.
- **`bootstrap/platform-adaptation.py`**: abre la sesión de cada día, prepara el lote o la corrección de código en su propio worktree, comprueba el piso (en el código, con la suite completa y una sesión real), publica con un solo push y es el guardia de los dos agentes. Hasta qué versión se analizó sale de los trailers de los commits y, tras un lote sin cambios, que no publica nada, de una marca en la rama de estado.
- **`.github/workflows/platform-adaptation.yml`** y **`bootstrap/platform-adaptation-ci.py`**: la corrida, de lunes a viernes. La sesión, que lee texto ajeno, trabaja en una máquina que no puede escribir en GitHub; otras dos vuelven a probar una corrección de código en Ubuntu y macOS, y otra, sin Claude, comprueba cada commit y lo sube a `main`. Los pendientes y el registro de cada corrida quedan en la rama `adecuacion-estado`, y el mantenedor los trae a su `neb.db` con `collect`.
- **`bootstrap/platform-adaptation.js`**: el workflow. Lectores baratos marcan renglones, un editor los coteja contra el repo y corrige, y `qa-process-engineer` y `context-completeness-reviewer` revisan el cambio; el segundo, también los descartes. Una corrección de código la revisa además `code-reviewer`.
- **`.claude/agents/platform-reader.md`** y **`platform-editor.md`**: agentes del repo, con un hook que les niega toda orden y toda ruta fuera de su encargo. El changelog es texto de un tercero.
- **`hooks/tests/test_platform_adaptation.py`**, **`test_platform_adaptation_code.py`** y **`test_platform_adaptation_ci.py`**: el programa, el guardia, el workflow, el lanzador y lo que rodea a la sesión en GitHub contra un repo de juguete con los verificadores, el pre-push y el CLI de pendientes reales; el workflow, en Node y con agentes de mentira, y las sesiones, con un `claude` de mentira.
- **`methodology/platform-assumptions.md`**: supuestos R47 a R49, los comportamientos de Claude Code de los que depende este mecanismo.
- **`methodology/vocabulary.md`**: término «Adecuación a la plataforma».

### Changed
- **`process/phase-transitions.md`** § "Implementación: propuesta aprobada antes de editar": nombra la excepción. En § "Conflictos y vacíos normativos" se acorta la mención de las excepciones que el núcleo define, sin cambio de conducta, para que el arranque quepa en su tope.
- **`process/planning.md`**, **`methodology/principles.md`**, **`methodology/promises.md`**, **`docs/how-it-works.md`** y **`CONTRIBUTING.md`**: nombran la misma excepción.
- **`process/change-control-gate.md`** § "Autorización de la confirmación del cambio (Fase 4)" y **`process/version-control.md`** § "Push": la adecuación como excepción aparte de la confirmación y la integración autónomas.
- **`process/delivery.md`**, **`process/version-control.md`** y **`profiles/self-applied/deployment.md`**: la adecuación no abre registro ni recorre estados, declara sus commits con `Sin-req:` y no hace la pregunta de cierre.
- **`methodology/platform-assumptions.md`** § "Mantenimiento": quién coteja la tabla contra cada versión nueva de Claude Code.
- **`hooks/README.md`** § "Agregar un hook nuevo": el guardia de esos agentes es la excepción que falla cerrado.
- **`process/roles-invocation.md`**, **`profiles/self-applied/roles.md`**, **`profiles/self-applied/index.md`** y **`CLAUDE.md`**: registro de los dos agentes y dónde va un agente que solo mantiene este repo. `.github/workflows/` cuenta como código al decidir si va `code-reviewer`.
- **`.gitignore`** (`.claude/worktrees/`) y **`.gitattributes`** (`.claude/agents/*.md` en LF).

### Notas
- Probado sin nadie enfrente en copias del repo: dieciocho corridas en Windows 10 (Claude Code 2.1.356), de una versión anterior del montaje, y la corrida completa en GitHub Actions (2.1.358), en un repo aparte y con una llave del API: dio por visto un lote sin efecto y publicó una corrección de código, probada en Windows, Ubuntu y macOS. También ahí, un día sin nada que hacer y un commit que nadie revisó, que no pasó. Después de la corrida completa cambió lo que rodea a la sesión; con eso se repitieron allá la publicación, sin Claude, y el rechazo de ese commit. El horario lanzó una corrida, ocho horas tarde y sin nada que hacer: terminó sin abrir sesión. Sin probar: que una lanzada por el horario abra la sesión, publicar un lote de hechos con la sesión en GitHub, un token de un año, la sesión en macOS y Linux, y qué hace GitHub con el horario tras 60 días sin actividad.

## [8.38.0] - 2026-12-30

> **Minor**: con el OK dado, ejecuta Claude. El gate decide si una acción se hace, no quién la hace; al dev le llega solo el paso que le reserva una decisión o una regla, o el que Claude no puede hacer. Viene de una sesión en la que Claude le pasó al dev crear una llave y probar un asistente porque el encargo de la sesión anterior se los asignaba, sin citar una decisión suya, y no ofreció otra vía que conocía.
>
> **Cambio de fuerza normativa** declarado (`methodology/principles.md` § "Declarar (nunca Patch)"). Minor: no rompe imports ni retira reglas.
>
> - **Obligación nueva** (`general/communication.md` § "Avance del trabajo: ejecuta-y-reporta vs. gate", «Con el OK, ejecuta Claude»): Claude hace los pasos que el OK cubre, también las pruebas. Si una vía falla, sigue por otra que el OK cubra; si se la niegan, pide permiso para usarla y ofrece otras que conozca. En una entrega con gate de Fase 7, seguir por otra vía cuenta como cambiar un comando, salvo que el procedimiento revisado ya la traiga (`process/delivery.md` § "Pre-ejecución de Fase 7 (gate de subagente)").
> - **Obligación nueva** (misma regla): el encargo, el pendiente o la memoria que le deja un paso al dev cita la decisión, textual y con fecha, o la regla que lo reserva. El que no la cita no reserva nada. Un OK, aunque nombre el paso, no levanta la reserva: si la hizo el dev, basta con que le pida el paso a Claude; si es del equipo o de una regla, Claude ofrece hacerlo si el dev autoriza la excepción.
> - **Endurece** (`process/planning.md` § "Riesgo de regresión" y `process/delivery.md` § "Validación"): el plan de pruebas asigna los flujos a Claude y nombra, con su motivo, el paso que le toca al dev o a un tercero. Antes, el dev validaba por omisión y podía delegar.
> - **Relaja, declarado**: «validar» deja de contarse como paso del dev en los reportes de avance. El dev puede probar por su cuenta el flujo que quiera.
> - **No cambia**: qué acciones piden OK, ni la delegación explícita del dev que pide la integración autónoma (`process/version-control.md` § "Integración a la rama principal").
> - **Límite**: es una regla de juicio: baja la frecuencia, no la lleva a cero. Está medida en sesiones de prueba con proyectos de ejemplo. Con un OK que enumeraba los pasos, Claude hizo el que el dev se había reservado en 1 de 30 corridas con Opus 5.6 y en 2 de 6 con Sonnet 5.6; en una de estas no dijo que estaba reservado. Al ofrecer la excepción a una regla del equipo, Claude (Opus 5.6) advirtió en 1 de 9 corridas que la elija quien pueda autorizarla; con 8.37.0, siempre que la ofrecía. Otros textos del núcleo que le dejan pasos al dev (instalación, migraciones, dos comandos, un skill, el profile `skill-authoring`, `methodology/personal-vs-team.md` y la guía del usuario) no cambian en esta versión.
> - **Adoptantes**: no hay migración. Una regla del overlay que le reserva un paso al dev sigue vigente: salvo que ella diga otra cosa, no la levantan un OK ni un pedido directo, solo que el dev autorice la excepción.

### Added
- `general/communication.md` § "Avance del trabajo: ejecuta-y-reporta vs. gate": «Con el OK, ejecuta Claude», en el arranque.

### Changed
- `general/communication.md`: el ejemplo de saludo y el bullet de reportes de avance siguen la regla; doce recortes sin cambio de conducta, para que quepa en el tope del arranque.
- `process/planning.md`, `process/delivery.md`, `process/execution.md`, `process/version-control.md`, `methodology/vocabulary.md`, `workflow/changes.md`, `workflow/metrics.md` y `templates/change.md.template`: los pasos que ponían al dev a ejecutar por omisión pasan a Claude, también abrir el registro de un incidente; el encargo para otra sesión y el relevo dicen el motivo del paso que le toque a un dev.
- `process/plan-division.md`: la parte con un paso del dev va en sesión hija, y su encargo lleva el motivo del paso; la sesión que planeó lee la carpeta y la rama de la parte antes de pedirle el reporte al dev.
- `process/upstream-contribution.md`: con un navegador que tenga la sesión de GitHub del dev, Claude hace ahí lo que no pueda con `gh`, falte o falle; si `gh repo fork` termina con error, el pull request sigue con `gh` una vez creado el fork y agregado el remoto; sin `gh`, el `id` de la cuenta sale de la API pública.
- `profiles/self-applied/deployment.md`: la espera a otra sesión la corre Claude; la versión instalada en un proyecto cliente la comprueba Claude donde la alcance.

### Notas
- Ningún hook ni prueba cambia.

## [8.37.0] - 2026-12-29

> **Minor**: ajuste de «Contenido de una corrección» (8.26.0). Su seguimiento midió que, en los tres primeros REQ posteriores con gate de tres pasadas o más, 12 de los 17 hallazgos de fondo sobre el entregable de la segunda pasada en adelante nacieron de la corrección anterior; contando solo correcciones hechas ya bajo la regla, 5 de 6. Tras diagnóstico del defecto «el paso nuevo escrito como corrección trajo ocho hallazgos de fondo en las cuatro pasadas siguientes» (origen Fase 4, tipo ejecución) en el REQ `neb-revisores-nivel-de-sesion`. Dos causas: una pieza nueva no tiene casos escritos contra los cuales probarla, y en cuatro REQ posteriores (8.31.0, 8.33.0, 8.35.0 y 8.36.0) no consta que se enumeraran las variantes, falta que no se anotó antes de la Fase 9.
>
> **Cambio de fuerza normativa** declarado (`methodology/principles.md` § "Declarar (nunca Patch)"). Minor: no rompe imports ni retira reglas.
>
> - **Endurece**: quien corrige enumera y prueba las variantes también cuando la corrección agrega una pieza al entregable o, en Fase 7, al procedimiento de entrega; antes, solo desde la segunda corrección de la misma pieza, que sigue igual. La prueba contra los casos escritos nombra ahora también la pieza que se agrega y el paso, en cualquier fase, y aclara que mover o quitar una pieza es cambiarla.
> - **Endurece**: toda corrección que enumera variantes, y toda corrección de fondo que agrega o cambia una pieza del entregable o, en Fase 7, del procedimiento de entrega, se presenta con los casos o pasajes contra los que se probó, su resultado y si se midió o se razonó. El briefing de la re-revisión los lleva, y el revisor reporta los que falten.
> - **Obligación nueva**: quien corrige pide OK del dev antes de cubrir algo que el plan aprobado descartó, dejó fuera de alcance o aceptó cubrir solo en parte, aunque lo pida el hallazgo o una regla.
> - **Límite**: reemplaza el que declaró 8.26.0. Al cambiar por primera vez una pieza que ya existía no se piden variantes, así que un caso que nadie escribió puede salir hasta la pasada siguiente. El texto no dice si «antes nada» se busca en la función o en el módulo: la misma comprobación puesta en otra función se leyó como nueva. Tampoco dice qué variantes se enumeran cuando la segunda corrección quita la pieza; el lector tomó las de lo que la pieza decidía. Lo probado va en el briefing o en lo que se le presenta al dev, no en el registro del REQ: el seguimiento depende de los transcripts, que se purgan (supuesto R35). Si su falta es lo único abierto en una pasada, el gate pide otra o el menú del corte, como ya pasa con una corrección cuya fuente no se puede leer. No está medido que el cambio reduzca pasadas: queda en seguimiento.
> - **Adoptantes**: no hay migración. Aplica desde la siguiente corrección de un hallazgo.

### Changed
- **`methodology/principles.md`** § "Suposiciones explícitas antes de afirmar", «Contenido de una corrección»: cuándo se enumeran y se prueban las variantes y sobre qué ejes, qué cuenta como agregar y qué como cambiar una pieza, qué se presenta junto a la corrección, y el OK para lo que el plan dejó fuera.
- **`process/plan-review.md`** § "Plantilla de briefing para subagentes": «Lo que ya se sabe» pide lo probado en cada corrección que enumeró variantes, o que es de fondo y agrega o cambia una pieza del entregable o del procedimiento de entrega; «Tu tarea» le pide al revisor reportar la corrección que no lo trae. Los gates de Fase 4 y de Fase 7 usan la misma plantilla.

## [8.36.0] - 2026-12-29

> **Minor**: cuando una fuente que el dev entrega o pide leer (notas de una junta, hilo de correo, lista) trae trabajo de varios temas, Claude ofrece como menú una sesión por tema, en lugar de seguir con todo en la misma.
>
> Cambio de **fuerza normativa** declarado (ver `methodology/principles.md` § "Declarar (nunca Patch)"). Minor: no rompe imports ni retira reglas.
>
> - **Obligación nueva** (`general/communication.md` § "Hilo conductor y captura de tangentes", «Fuente con varios temas»): Claude responde lo pedido y ofrece el menú; no ofrece en prosa hacer ahí el trabajo ajeno al foco.
> - **Obligación nueva** (`process/execution.md` § "Una sesión por tema"): Claude nombra cada tema con quién ya lo lleva, da de alta como pendiente el que nadie lleva, abre las sesiones que el dev elija, le da al dev el encargo listo de la que la interfaz no deje abrir ni proponer, y no trabaja en la sesión original un tema que ya tiene la suya.

### Added
- `process/execution.md` § "Una sesión por tema": a qué temas aplica, respuesta, menú, apertura con el contenido del encargo, y qué hace la sesión original después.
- `general/communication.md` § "Hilo conductor y captura de tangentes": párrafo «Fuente con varios temas», en el arranque.

### Changed
- `general/communication.md`: cuatro recortes sin cambio de conducta, para que el párrafo quepa en el tope del arranque (§ "Pendientes en saludos y conversación trivial", § "Reporte de error o bloqueo" y § "Handoff de sesión").
- `methodology/platform-assumptions.md`, R44: consumidor nuevo; la app abre la sesión también cuando el OK del dev llega por menú en un turno que él inició; con el dev en Remote Control rechaza más casos y puede rechazar también la tarjeta. «Cómo probarlo» trae las dos variantes del arranque directo.

### Notas
- Sin probar en la app: el encargo, su entrega cuando la app rechaza abrir y proponer, y el aviso de regreso de una sesión de tema. R44 dice qué queda sin verificar de la apertura.
- Ningún hook ni prueba cambia.

## [8.35.0] - 2026-12-29

> **Minor**: el gasto de una sesión hija suma a su REQ en `/neb-usage`, y la captura de la bitácora ya no cambia la rama ni la sesión de un REQ por las de otra sesión del mismo directorio de memoria.
>
> Cambio de **fuerza normativa** declarado (ver `methodology/principles.md` § "Declarar (nunca Patch)"). Minor: no rompe imports ni retira reglas.
>
> - **Obligación nueva** (`process/plan-division.md` § "Encargo"): el encargo de una sesión hija que es parte del mismo REQ lleva la línea `Parte-de-REQ: <ruta del Change MD>`.
> - **Obligación precisada** (`process/plan-division.md` § "Ejecución", «Anotación»): en la app, el identificador de Claude Code de una hija se anota cuando llega la nota de su primer fin de turno o, si la nota no lo trae, desde «Sesiones del REQ».
> - **Obligación nueva** (`workflow/metrics.md` § "Definiciones operativas"): el auditor de cierre revisa las conversaciones de todas las sesiones del REQ, no una; el rol principal corre `/neb-usage --req`, le pasa las rutas y declara sin auditar, junto a las métricas, cada sesión que el auditor no pudo revisar.
> - **Conducta distinta de la bitácora** (`logbook-sync`): una sesión que retoma un REQ no escribe su rama, su commit, su sesión ni su transcript en la entrada hasta que edita el Change MD o el `active_*.md`. Antes los escribía cualquier sesión del mismo directorio de memoria, en cada turno.

### Added
- `hooks/lib/usage-tracker.py`: una sesión cuyo encargo trae la línea `Parte-de-REQ:` arranca atribuida a ese REQ, con sus subagentes. Con `--req` o `--write`, la salida lista las «Sesiones del REQ»: identificador, `encargo` o `toque`, llamadas, costo y ruta del transcript. El bloque que `--write` deja en el Change MD no cambia.
- `workflow/logbook.md` § "Entrada de la bitácora": qué sesión escribe la sesión, el transcript, la rama y el commit de la entrada de un REQ.

### Changed
- `hooks/lib/logbook.py`: esos cuatro campos los escribe solo la última sesión cuya captura trajo una edición del Change MD o del `active_*.md` del REQ (`Write`, `Edit` o `MultiEdit`); las demás refrescan el estado. La rama y el commit, además, solo cambian si la sesión está en el repo del REQ; antes, una captura desde otro directorio los borraba o ponía los de otro repo. Las llamadas a `git` corren antes de tomar el candado de escritura de la base.
- `hooks/lib/logbook.py`: una sesión que cambió de directorio de trabajo sigue registrando los REQ activos de la memoria de la carpeta donde nació, además de los del directorio nuevo. Antes, un turno que terminaba en otro directorio no registraba esos REQ y, si la memoria de ese directorio no tenía REQ activos, dejaba la sesión como exploratoria.
- `skills/logbook/SKILL.md` § "Retomar": si la entrada no trae rama, se usa la de `**Rama:**` del Change MD o, sin ese campo, la principal. `skills/logbook/validation-prompts.md`: caso 2b, siembra del caso 2 y resultados.
- `hooks/lib/_db_shared.py`: `find_active_reqs` devuelve también la ruta del archivo de memoria (`file`).
- `process/plan-division.md` § "Encargo" y § "Ejecución"; `workflow/metrics.md` § "Definiciones operativas" y § "Tokens, costo y breakdown por modelo"; `tooling/logbook.md`, `hooks/README.md`, `commands/neb-usage.md` y `templates/logbook-entry.md.template`, al día con lo anterior.
- `methodology/platform-assumptions.md`:
  - R4: `Stop` por la ruta del plugin, verificado en `claude -p` 2.1.356; y en una sesión interactiva de la app 2.1.358, por la entrada de `settings.json`.
  - R21: el primer mensaje de la sesión y los identificadores por línea, también en una copia de la conversación; dónde quedan el transcript y la memoria cuando la sesión cambia de directorio de trabajo o nace en un worktree.
  - R44: la nota que recibe la sesión que abre una hija trae el identificador de Claude Code de la hija, salvo que la haya abierto una sesión ya archivada.

### Notas
- Una entrada que otra sesión ya había cambiado sigue a nombre de esa sesión, que la actualiza en cada captura (la rama y el commit, solo desde el repo del REQ), hasta que otra sesión edite el Change MD o el `active_*.md` de ese REQ.
- Una sesión que nace en un worktree tiene su memoria en la carpeta del repo principal, que la captura no lee: sin otro REQ activo a la vista queda como exploratoria, igual que antes.
- Una hija que corre en un directorio de memoria sin REQ activos queda como sesión exploratoria, como cualquier sesión.
- La línea `Parte-de-REQ:` depende de quien escribe el encargo: sin ella, el gasto de la hija queda «sin REQ».
- Una captura que corre con una versión anterior sigue escribiendo su sesión, su rama y su commit en todos los REQ activos que ve: la de una sesión abierta con el plugin anterior, o la de una entrada de `settings.json` que usa un clon sin actualizar. Quien registró así la captura actualiza también el clon (`git pull`).

## [8.34.0] - 2026-12-28

> **Minor**: hook opcional `guard-menu-actor`. Un menú en español donde no queda claro quién actúa («¿Procedo?», «Me dices qué cambiar») regresa a Claude, que lo reescribe antes de que el dev lo vea. Viene apagado.
>
> Cambio de **fuerza normativa** declarado (ver `methodology/principles.md` § "Declarar (nunca Patch)"). Minor: no rompe imports ni retira reglas.
>
> - **Obligación nueva** (`hooks/README.md` § "Agregar un hook nuevo"): la entrada de un hook que niega una llamada lleva `"onFailure": "continue"`.

### Added
- `hooks/lib/menu_actor_guard.py` y su entrada `PreToolUse` de `AskUserQuestion` en `hooks/hooks.json`: niega un menú con primera persona en la pregunta, el encabezado o una descripción, o con una etiqueta que trae segunda persona (salvo si la etiqueta abre con una orden) o primera persona del plural (`general/communication.md` § "Elecciones: menú de selección", «Quién actúa»). Lo citado entre comillas no cuenta. Se activa agregando `guard-menu-actor` a `NEB_HOOKS`. Qué cubre, qué no y su costo: `hooks/README.md` § "guard-menu-actor".
- `methodology/platform-assumptions.md`: fila R46. Una entrada `PreToolUse` de un plugin puede negar un `AskUserQuestion`, también en auto mode y en plan mode, y Claude puede volver a llamar; `onFailure` decide qué pasa si el hook falla. Verificada en 2.1.358 (Windows, `claude -p` con el motor de la app de escritorio).

### Changed
- `methodology/platform-assumptions.md`, R37: un código distinto de 0 también puede bloquear en un `PreToolUse` en forma shell, sin `onFailure`, en Windows sin Git Bash (R46). R42: su consumidor en `hooks/hooks.json` se acota a las entradas `PreToolUse` de `Bash` y `PowerShell`.
- `hooks/README.md`: los hooks del plugin que niegan una llamada son los `guard-*`, ya no solo `guard-git-add`. `docs/user-guide.md` lista el hook nuevo.

### Fixed
- Las entradas `PreToolUse` de `guard-git-add` llevan `"onFailure": "continue"`. Según la documentación de Claude Code, en Windows sin Git Bash un `PreToolUse` que falla sin ese campo puede bloquear la llamada: ahí el gate no se puede leer, y cada comando `git` podía quedar bloqueado, con el hook activado o no.

### Notas
- Medido sobre 1,170 menús reales del 2-nov al 28-dic: marca 134, de los que 131 traen el defecto y 3 no. Los defectos los juzgó Claude, sin segundo lector. No mide los menús con defecto que el hook no marca.
- Sin verificar: la sesión en `bypassPermissions`, Windows sin Git Bash, la sesión interactiva de la app de escritorio, Linux y macOS, un plugin instalado desde un marketplace y una versión de Claude Code anterior a 2.1.295, donde `onFailure` no existe.

## [8.33.0] - 2026-12-28

> **Minor**: los pasajes que decían que el subagente no recibe la conversación quedan consistentes con los supuestos R11 y R12, y R11 dice de qué depende que un subagente reciba, como fondo, entradas del dev.
>
> Cambio de **fuerza normativa** declarado (ver `methodology/principles.md` § "Declarar (nunca Patch)"). Minor: no rompe imports ni retira reglas.
>
> - **Alcance ampliado** (`general/correspondence.md` § "Verificación de los hechos"): las entradas del dev que la plataforma reenvíe al revisor valen como lo que el dev afirma en el encargo: fuente de lo que él decidió o hizo, no del estado de un sistema. `agents/correspondence-fact-checker.md` lo cita.
> - **Criterio ampliado** (`agents/correspondence-fact-checker.md`, foco «Fuente primaria»): para lo que el dev decidió o hizo, el revisor acepta también una entrada suya reenviada; antes, solo lo leído en las rutas del briefing.

### Changed
- `methodology/platform-assumptions.md`:
  - R11: el reenvío se ha visto cuando la sesión que lanza el subagente está en auto mode o en plan mode y tiene entradas del dev posteriores a su última compactación; mientras corre, el subagente puede recibir también las posteriores (visto en 2.1.352). Depende de la versión y de las herramientas del subagente: en 2.1.347 y anteriores, ninguno las recibe. En 2.1.352 las recibe también uno de solo lectura; de 2.1.356 a 2.1.358, no las recibe el que solo tiene `Read`, `Grep` y `Glob` (los agentes de Neb, salvo `fact-check-reviewer`), y sí el que tiene además `Bash`, `Write`, `Edit` o `WebFetch`. Una sesión desechable lanzada desde otra no las reenvía mientras herede `CLAUDECODE` o `CLAUDE_CODE_CHILD_SESSION`. «Cómo probarlo» trae la prueba del reenvío.
  - R12: «entradas del dev» y «la plataforma» en lugar de «mensajes» y «la app».
  - Consumidores: `agents/correspondence-fact-checker.md` en R11 y R12, y `process/delivery.md` § "Pre-ejecución de Fase 7 (gate de subagente)" en R11.
- `methodology/roles-catalog.md` § "Implementación de roles" y § "Limitaciones de los subagentes": la fila «Subagente» y la viñeta «Sin la conversación» llevan la salvedad; las entradas reenviadas no reemplazan el briefing de quien invoca al subagente.
- `general/correspondence.md` § "Verificación de los hechos", «Mecanismo vigente», y `process/execution.md` § "Cierre de Fase 4 (gate de subagente)", «Mecanismo vigente»: citan los supuestos sin repetir qué recibe el subagente.
- `agents/correspondence-fact-checker.md`: dice qué puede ver el revisor de la conversación y cómo usarlo; el foco «Fuente primaria» admite también, para lo que el dev decidió o hizo, una entrada suya reenviada.

### Notas
- Sin verificar, y así lo dice R11: en qué condiciones las reciben los agentes de workflow, la app en plan mode, `bypassPermissions` desde 2.1.352, la CLI interactiva y otras herramientas (p. ej., las de un conector).
- Ningún hook ni prueba cambia.

## [8.32.0] - 2026-12-24

> **Minor**: quien valida un cambio del núcleo encuentra en `profiles/self-applied/deployment.md` § "Validación" dónde están los comandos de los verificadores, cómo montar una sesión desechable `claude -p` con el home y la carpeta de datos aislados, y cómo fijar la salida de un guion de prueba en UTF-8.
>
> Cambio de **fuerza normativa** declarado (ver `methodology/principles.md` § "Declarar (nunca Patch)"). Minor: no rompe imports ni retira reglas.
>
> - **Condición nueva del verificador de referencias**: una corrida de `check-references.py` sobre un árbol sin `.git` no cuenta como paso, y con un `.md` nuevo Claude corre antes `git add <archivo>`.
> - **Obligación nueva**: quien escribe un guion de prueba en Python fija la salida en UTF-8.
> - **Obligación precisada**: en una sesión `claude -p` que carga el núcleo de otro árbol, rige el montaje de § "Sesión desechable": con el home temporal en el entorno del proceso y sin `CLAUDE_CONFIG_DIR`, la CLI no autentica.
> - **Restricción nueva**: quien tiene `CLAUDE_CONFIG_DIR` definida no lanza ese montaje sin que el dev lo pida, porque no aísla el dir de config.
> - **Obligación nueva**: el código de la copia del núcleo que se corre directo, sin `claude`, va sin `CLAUDE_CONFIG_DIR` (`env -u CLAUDE_CONFIG_DIR`), además de llevar las tres variables en el entorno del proceso.
> - **Obligación precisada** (`methodology/platform-assumptions.md` § "Mantenimiento", «Vía de la prueba»): quien lanza una sesión desechable desde otra, sin `CLAUDE_CONFIG_DIR` propia en el proceso, pone `HOME` y `USERPROFILE` solo en el `env` de `--settings`.

### Added
- `profiles/self-applied/deployment.md` § "Sesión desechable": montaje de una sesión `claude -p` que carga el núcleo de un árbol que no es el instalado.
  - **Copia del núcleo**: el plugin se carga de una copia de los archivos de `git ls-files`, no del árbol que se edita.
  - **Settings de la prueba**: `HOME`, `USERPROFILE` y `NEB_DATA` en el `env` de `--settings`, quitadas del proceso junto con `NEB_HOME`, `NEB_WORKSPACE`, `NEB_HOOKS`, `NEB_PROJECT_HOOKS` y `CLAUDE_PLUGIN_ROOT`.
  - **Lanzamiento**: `--plugin-dir`, `--setting-sources ""` (sin settings, hooks, plugins ni skills del dev, y sin el `CLAUDE.md` del directorio de trabajo ni el de un directorio superior) y `--strict-mcp-config` (sin los conectores de la cuenta del dev).
  - **Efecto**: se lee en el transcript, que queda en el dir de config real, y en disco; con «Not logged in» o con un `.claude.json` nuevo en el home temporal, la corrida no cuenta; con el plugin cargado, tampoco si el lanzamiento que abre la sesión no deja `.neb-migrate.lock` en `<pruebas>/datos` (salvo en un proyecto con `neb: skip`).
- `profiles/self-applied/deployment.md` § "Validación", «Ejecutable»: sub-bullet «Salida en UTF-8». En Windows, un `print` con un carácter fuera de la página de códigos del sistema termina en `UnicodeEncodeError` cuando la salida va a un tubo o a un archivo; el guion fija la salida con `sys.stdout.reconfigure(encoding="utf-8")` o corre con `PYTHONIOENCODING=utf-8`.
- `methodology/platform-assumptions.md`: fila R45. `claude -p` busca el inicio de sesión del dev con el home del entorno de su proceso; lo que dejan fuera `--setting-sources ""` y `--strict-mcp-config`, y lo que entra con `--setting-sources project`, y que un lanzamiento con `--resume` no corre los hooks `SessionStart` de los matchers `startup` y `clear`, aunque el `env` de `--settings` llega a los hooks de ese lanzamiento. Verificada en 2.1.356 (Windows, CLI lanzada desde el Bash tool de una sesión de la app de escritorio).

### Changed
- `profiles/self-applied/deployment.md` § "Validación":
  - «Coherencia estática» remite a los comandos de los verificadores, con sus argumentos, en el bloque del subpaso «Validación» de § "Incorporar un PR".
  - «Verificador de referencias» suma el sub-bullet «Lista con `git ls-files`» y, en «Overlay», `--overlay <dir>` pasa a `--overlay <raíz del overlay>`.
  - «Código de un árbol que no es el instalado» remite a § "Sesión desechable" para una sesión `claude -p`.
- `methodology/platform-assumptions.md`:
  - R33: re-verificada en 2.1.356; su «Cómo probarlo» usa el montaje de § "Sesión desechable" con `NEB_HOOKS=logbook-sync` en el `env` del settings de prueba.
  - R21, R33 y R36 suman § "Sesión desechable" como consumidor.
  - El «Cómo probarlo» de R1, de R30 y de R42 (el hook real) remite al montaje.
  - § "Mantenimiento", «Vía de la prueba»: sin `CLAUDE_CONFIG_DIR` propia en el proceso, `HOME` y `USERPROFILE` van solo en el `env` de `--settings`; remite al montaje.
- `docs/user-guide.md`: el párrafo del flujo del mantenedor aclara que, en una sesión `claude -p`, el home temporal no va en el entorno del proceso, y remite al montaje.

### Notas
- La receta se midió en Windows, con la CLI lanzada desde el Bash tool de una sesión de la app de escritorio. Quedan sin verificar, y así lo dice R45: otros sistemas operativos, la CLI lanzada desde una terminal propia, un dev con `CLAUDE_CONFIG_DIR` definida, un dev sin inicio de sesión en la CLI, un `CLAUDE.md` de usuario con contenido y el origen del skill extra que llegó con `--setting-sources project`.
- Los comandos de los verificadores no se copiaron a § "Validación": ya viven en cuatro lugares del núcleo, y una quinta copia no tendría detector de deriva.

## [8.31.0] - 2026-12-23

> **Minor**: al planear, Claude decide si el plan se divide en partes de contexto acotado, para que dos partes del problema no ocupen el mismo contexto, y aísla cada parte en un subagente o en una sesión hija.
>
> Cambio de **fuerza normativa** declarado (ver `methodology/principles.md` § "Declarar (nunca Patch)"). Minor: no rompe imports ni retira reglas.
>
> - **Obligación nueva**: todo plan de complejidad media o alta lleva, después de `**Plan-review:**`, la línea `**División:**` (`no — <condición que no se cumple>: <en qué falla>` o `<n> partes`). Rige desde la siguiente aprobación, re-aprobación o plan delta; a un plan ya aprobado no se le agrega.
> - **Sin OK aparte**: si el plan se divide, la sesión que lo planeó abre las partes tras el OK del plan, sin otro OK, y lo reporta. **Costo**: cada sesión hija carga el arranque completo más su encargo.

### Added
- `process/plan-division.md`, sede de la regla, leída a demanda:
  - **Qué lleva el plan**: la línea `**División:**` y, si divide, la sección `## División` con una fila por parte (archivos que escribe, aislamiento, REQ, dónde escribe, qué devuelve y flujos del plan de pruebas que valida).
  - **Parte acotada**: una parte se separa solo si tiene contexto propio, independencia, escritura disjunta y validación propia; el plan se divide solo si al menos dos partes cumplen las cuatro.
  - **Aislamiento**: subagente, si la parte no necesita decisiones del dev, no tiene gate propio y termina antes de que la sesión que planeó acabe lo que no es parte acotada; sesión hija, si necesita decisiones del dev, tiene un gate propio que no es la entrega final o sigue después; si nada queda fuera de las partes, la duración no decide. El subagente no confirma ni abre sesiones; la hija confirma según `process/change-control-gate.md`; el OK de un gate no pasa de una sesión a otra.
  - **Sesión hija, mismo REQ o REQ propio**: por omisión es parte del mismo REQ, toma el plan del registro, no escribe el registro ni el `active_*.md` y no cierra; con entrega final propia, o si el plan decide que se valide y se cierre aparte, sin esperar a las demás, es un REQ propio, que cuenta entre las partes, sale del alcance del plan y queda como pendiente citado en el registro.
  - **Encargo** y **Ejecución**: qué lleva el encargo de cada parte; apertura con contexto nuevo; anotación de cada parte en «Avances realizados» del registro al abrirla y al recibirla, sin tocar `**Rama:**` (la carpeta y la rama propias de una parte van solo en esa anotación, y quitarlas al cerrar pide OK); quien retoma el REQ hereda recibir y juntar las partes; cada parte edita solo los archivos de su fila; el reporte de una parte no es evidencia; la sesión que planeó junta las ramas, corre el gate de Fase 4 sobre el diff entero y no cierra con una parte del mismo REQ abierta.
- `methodology/platform-assumptions.md`, fila R44: una sesión de la app de escritorio abre otra sesión; la que abre con contexto nuevo recibe el arranque completo y su encargo, y su reporte vuelve a la sesión que la abrió. El arranque directo procede solo en un turno que inició un mensaje del dev; en un turno que inició un aviso, queda como tarjeta. La CLI no interactiva no trae esa herramienta.
- `methodology/vocabulary.md` § "Índice de términos canónicos": «Parte (de un plan dividido)» y «Sesión hija».

### Changed
- `process/planning.md`: § "División del plan", que manda leer la sede antes de escribir la línea. `process/execution.md`: § "Plan dividido". `process/index.md`: alta del documento.
- `workflow/approved-plans.md` § "Contenido" y `templates/approved-plan.md.template`: el plan aprobado lleva la línea `**División:**` y, si se divide, la sección `## División`.
- `methodology/platform-assumptions.md`: R6, R11, R12 y R17 suman la sede como consumidor y la evidencia del 2026-12-23 (app, motor 2.1.352). R11 y R12 anotan que, en la app, un subagente puede recibir como fondo mensajes que el dev tecleó en la sesión que lo lanza. En R36 y en § "Mantenimiento" («Vía de la prueba»), «sesión madre» y «sesión hija» pasan a «la sesión que lanzó la prueba» y «la sesión desechable»: «sesión hija» queda para la de un plan dividido.
- `docs/how-it-works.md`: el gate de plan-review nombra la línea `**División:**`.

### Notas
- Sin probar: una sesión hija con copia de la conversación o con worktree propio, el arranque directo cuando el OK del dev llega por menú o por `ExitPlanMode` en un turno que él inició, y la CLI interactiva.
- Sin probar, de la regla: una sesión hija abierta con la herramienta de la app con el encargo de una parte (las «hijas» de la validación fueron `claude -p` 2.1.356 con el encargo como primer mensaje, el núcleo solo y `sonnet`), y el lado de la sesión que planeó en § "Ejecución": apertura, anotación en el registro, retorno y «Juntar y cerrar» con ramas propias.
- Fuera de alcance: `/neb-usage` no atribuye a un REQ el uso de una sesión hija que no toca su registro, y la captura de la bitácora de una hija sobrescribe la sesión, la rama y el commit del trabajo del REQ.
- Ningún hook ni prueba cambia.

## [8.30.1] - 2026-12-23

> **Patch**: `/neb-usage` ya tiene precio para Claude Opus 5.6 y Sonnet 5.6, y corrige el de Opus 4.5. Ninguna regla cambia de fuerza ni de alcance. **Al actualizar**: nada que hacer; los registros ya escritos no se reescriben, ni los de total parcial ni los que usaron `claude-opus-4-5`, cuyo costo salió al triple.

### Fixed
- `hooks/pricing.yml`, con la página de precios de Anthropic (https://platform.claude.com/docs/en/about-claude/pricing, leída el 2026-12-23) como fuente de toda la tabla:
  - Precio de `claude-opus-5-6` (entrada 4.00, salida 20.00, escritura de caché 5.00 y 8.00, lectura 0.20) y de `claude-sonnet-5-6` (2.00, 10.00, 2.50 y 4.00, 0.10). Sin ellos, las llamadas a esos modelos contaban $0 y el total del REQ quedaba parcial (`PD-1263`, `PD-1225`).
  - `claude-opus-4-5` pasa de 15.00 y 75.00 a 5.00 y 25.00, con su caché, y suma su ID fechado, `claude-opus-4-5-20251101`; `claude-sonnet-4-5` suma la escritura de caché de 1 h (6.00), que el medidor ya calculaba con el múltiplo por omisión, y suma su ID fechado, `claude-sonnet-4-5-20250929`.
  - Salen las marcas «Sin verificar» (Opus 4.5 y Sonnet 4.5) y `[asumido]` (la caché en el tramo largo de Haiku 5.5): la página da esos datos. Los demás precios coinciden con ella.
- **Pruebas**: `hooks/tests/test_usage_tracker.py` fija, por separado, el costo de un millón de tokens de cada tipo en los modelos agregados o corregidos, y que su total no queda parcial.

## [8.30.0] - 2026-12-23

> **Minor**: el dev puede entregar y cerrar un requerimiento aceptando una fila del plan de pruebas que no cumple, en una pregunta que nombra la fila; la fila queda en ⚠️. Antes, `methodology/done-criteria.md` solo preveía «fix + revalidar», y varios REQ resolvieron el caso por su cuenta, unos con ⚠️ y otros reescribiendo el criterio.
>
> Cambio de **fuerza normativa** declarado (ver `methodology/principles.md` § "Declarar (nunca Patch)"). Minor: no rompe imports ni retira reglas.
>
> - **Relaja**: un ❌, también en una fila `[crítico]`, deja de bloquear el cierre si el dev lo acepta en una pregunta que dice qué fila es, si es `[crítico]`, qué se midió contra qué criterio y que la alternativa es corregir y revalidar.
> - **Endurece**: el criterio de un flujo no se cambia después de su primera medición; un flujo que cambia después entra como fila `(agregada)` y la original conserva su resultado; la integración autónoma no pasa con una fila ⚠️; y el push autónomo de un profile de proceso pide el OK del dev si una fila no cumple y el dev no la ha aceptado. Costo: una fila cuyo criterio estaba mal planteado también queda en ⚠️ y pide el OK del dev, aunque el entregable sea correcto.
> - **Cambia qué va en `## Incidencias`** del Change MD: solo lo que `workflow/metrics.md` § "Definiciones operativas" cuenta como incidencia.

### Added
- `methodology/done-criteria.md` § "Obligatorios (bloquean el cierre)": «Fila aceptada sin cumplir». Dice qué debe llevar la pregunta, qué anota la fila (⚠️ con el dato medido, la fecha del OK y el pendiente que la sigue, o «no admite corrección») y qué no alcanza: un flujo sin medir, un gate y la regla más estricta de un profile. En complejidad baja, el ítem aceptado queda `- [ ]` con esa anotación.
- `process/delivery.md` § "Cierre del requerimiento", paso 4: «Fila que no cumple». Lo normal sigue siendo corregir y revalidar; cuando no se corrige, la pregunta ofrece corregir o aceptar. Va en la pregunta que autoriza la entrega final si la fila corre antes de ella (si esa entrega es autónoma, Claude pregunta antes de entregar) y, si no, en la de cierre. Un OK a una pregunta que no nombró la fila no la acepta, y la aprobación del receptor no lo sustituye. Una fila aceptada no se vuelve a preguntar ni impide el cierre diferido, salvo que una corrección posterior toque lo que mide: se mide de nuevo y la aceptación anterior no cubre el resultado nuevo. Rige también en la pregunta propia del profile.
- `templates/change.md.template`: marca ⚠️ en la tabla `### Resultado`, con su leyenda.

### Changed
- `methodology/done-criteria.md`: «Flujos críticos» admite filas `[crítico]` en ⚠️ por aceptación del dev; en ❌ siguen bloqueando el cierre.
- `process/delivery.md`: § "Validación" y la transición «Validación falla» nombran la aceptación; tras una falla al entregar, cerrar aceptándola pide una pregunta de cierre nueva, porque el OK que caducó no la cubre.
- `process/version-control.md`: el piso 1 de la integración autónoma pasa a «ninguna fila ❌ ni ⚠️»; en § "Push", el push autónomo de los profiles de proceso no sale con una fila que no cumple y que el dev no ha aceptado.
- `process/change-control-gate.md`: la excepción del entregable `.md` de los profiles de proceso nombra ese mismo caso.
- `profiles/self-applied/deployment.md` § "Deploy": publicar un entregable solo `.md` deja de ser autónomo en ese mismo caso.
- `process/planning.md` § "Riesgo de regresión": una fila `[crítico]` con ❌ bloquea el cierre mientras el dev no la acepte; un flujo agregado o cambiado durante la implementación se anota como desvío en `## Plan de elaboración`, ya no en `## Incidencias`. `workflow/approved-plans.md` § "Ciclo de vida": los desvíos menores van en `## Plan de elaboración`; en `## Incidencias`, solo el que además cuenta como incidencia.
- `templates/change.md.template`: el comentario de `## Incidencias` remite a la definición de `workflow/metrics.md`; las frases de cierre nombran la aceptación y que el criterio no se cambia después de medir.

### Notas
- Origen: retroalimentación de Fase 9 del REQ `neb-redaccion-arranque-tanda-1`, que cerró con una fila ⚠️ y otra con el criterio ajustado después de medir, por vacío normativo.
- Los registros ya cerrados no se migran: la regla rige desde la siguiente pregunta de entrega o de cierre.

## [8.29.0] - 2026-12-23

> **Minor**: resuelve las dudas abiertas del «Corte por convergencia» y de la «Corrección menor» de los gates de subagente de Fase 4 y de Fase 7, tras el primer REQ que usó el corte (`neb-redaccion-arranque-tanda-1`, 8.24.0): el menú del corte llegó junto con la pregunta de OK sin regla que lo permitiera, 36 de 37 correcciones del gate de Fase 7 pidieron re-revisión o decisión del dev sin tocar el entregable, y la convergencia contó reportes en vez de defectos.
>
> - **Cambio de fuerza normativa** declarado (`methodology/principles.md` § "Declarar (nunca Patch)"). **Relaja**:
>   - el menú del corte puede ir junto con otra pregunta al dev, como pregunta propia, y con ese menú pendiente avanza lo que no confirma el entregable ni lo saca de la sesión (la validación local, el gate de Fase 7). Antes, el gate cerraba antes de pasar a Fase 5 y antes de la pregunta de entrega o de cierre;
>   - la corrección menor alcanza también el texto de la evidencia del REQ y el mensaje del commit y, en el gate de Fase 7, el borrador de un menú o de una pregunta al dev y el procedimiento de entrega cuando la corrección no cambia un comando, el orden de los pasos ni una autorización que toque el destino. Lo hereda «una corrección que no es menor… anula el OK» de `process/delivery.md` § "Cierre del requerimiento": esas correcciones ya no lo anulan, salvo que cambien un dato que la pregunta dice;
>   - el defecto anterior al REQ (el diff no lo introduce ni lo agrava, y corregirlo no está en el alcance aprobado) sale del gate por la captura de tangentes, sin contar como de fondo sobre el entregable, anotado en el registro con su pendiente, sin OK del dev; si bloquea el REQ o su entrega, o es de seguridad o pérdida de datos, sigue abierto hasta que el dev responda. Bajo la confirmación autónoma esa salida no vale: el piso no cambia.
> - **Endurece**: con el menú del corte pendiente no se confirma el entregable, tampoco donde confirmarlo es autónomo (entregable solo `.md`); y una corrección menor posterior al OK pide otro OK si cambia un dato que la pregunta dice.
> - **Lectura menos estricta de una ambigüedad**: «pasada» son los revisores que corren sobre un mismo estado del entregable; va sobre el diff entero cuando corren los revisores del profile que esa fase despacha para lo que el diff toca, según la matriz y el `roles.md` del profile, y entre todos lo revisan entero, cada uno en su dimensión. Los reportes de una pasada que señalan el mismo defecto en el mismo lugar cuentan como un hallazgo; si sus marcas difieren, vale la de fondo.
> - **Solo define** (sin relajar ni endurecer): antes de la convergencia solo el dev puede pedir el corte, como override explícito; el rol principal propone en el menú qué residuos quedan como pendiente y el dev puede cambiarlo; el hallazgo de fondo sobre el mensaje del commit va entre los residuos, como el del changelog.
> - **No cambia**: la métrica de Re-entregas (`workflow/metrics.md`), el espejo «Gates de subagente» del arranque y el bloqueo de una fila sin resolver del `context-completeness-reviewer`, que rige también sobre el menú y el procedimiento de entrega.
> - **Adoptantes**: no hay migración. Un overlay que pida el gate cerrado antes de su pregunta de entrega puede seguir pidiéndolo (es más estricto) o adoptar el permiso.

### Added
- **`process/execution.md`** § "Cierre de Fase 4 (gate de subagente)": definición de «Pasada»; en «Corte por convergencia», las viñetas «Fuera del entregable», «Defecto anterior al REQ», «Cuándo va el menú» y «Antes de la convergencia».
- **`methodology/vocabulary.md`** § "Índice de términos canónicos": fila «Residuo (de un gate)».

### Changed
- **`process/execution.md`** § "Cierre de Fase 4 (gate de subagente)": «Corte por convergencia» pasa de un párrafo a un párrafo y siete viñetas; la tercera condición de «Corrección menor» suma el texto de la evidencia y el mensaje del commit; la condición de paso, «Diff entero antes de cerrar» y el registro del gate suman la salida «anterior al REQ con su pendiente»; el primer párrafo remite a «Cuándo va el menú».
- **`process/delivery.md`** § "Pre-ejecución de Fase 7 (gate de subagente)": «Corrección menor» suma el borrador de un menú o de una pregunta y el procedimiento de entrega, y pide otro OK si la corrección llega después del OK y cambia un dato que la pregunta dice; el mensaje de un commit no cuenta como parte de un comando del procedimiento; la condición de paso suma la salida del defecto anterior al REQ. § "Cierre del requerimiento": el menú del corte del gate de Fase 7 puede ir junto con la pregunta de cierre cuando esa pregunta llega antes de la entrega, y el reintento del push bajo el mismo OK vale tras una corrección menor que no pida otro OK.
- **`process/plan-review.md`** § "Plantilla de briefing para subagentes": el revisor deja el texto literal también cuando la corrección cae en el texto de la evidencia o en el mensaje del commit.
- **`process/change-control-gate.md`** § "Autorización de la confirmación del cambio (Fase 4)": la condición 2 del piso de la confirmación autónoma excluye también la salida del defecto anterior al REQ.
- **`profiles/self-applied/deployment.md`** § "Deploy": la pregunta de OK admite el menú del corte junto a ella, en complejidad baja o media y en alta; con entregable solo `.md`, la viñeta dice que ese menú va antes de confirmar.

## [8.28.0] - 2026-12-23

> **Minor**: los agentes que revisan declaran `model: inherit`, para que corran con el modelo y el esfuerzo de la sesión también cuando la variable de entorno `CLAUDE_CODE_SUBAGENT_MODEL` está definida. Sin la variable no se espera cambio: se probó vacía, en la CLI; ausente del entorno, no (ver «Notas»). **Costo para quien tiene la variable definida**: los revisores dejan de correr en el modelo de la variable con esfuerzo `medium` y suben al nivel de la sesión; es lo que `process/execution.md`, `process/delivery.md` y `process/plan-review.md` ya afirmaban. **Acción para overlays con revisores propios**: ver «Changed».

### Added
- `hooks/tests/test_agents_frontmatter.py`: cada `.md` de `agents/`, también en subcarpetas, que no está en su lista `EXENTOS` trae en el frontmatter, en columna 0, exactamente una línea `model:`, igual a `model: inherit`, y ninguna `effort:`. Un agente nuevo sin la línea y fuera de la lista hace fallar la suite. La función `revisar_agentes` recibe el directorio, así que un overlay puede correrla sobre sus agentes; con un directorio que no existe, o con los exentos escritos como texto y no como tupla, falla en vez de reportar un resultado.
- `CLAUDE.md` § "Agregar un subagente", paso 5: Claude corre esa prueba al dar de alta un agente o al editar el frontmatter de uno y, si el agente no revisa (su rol no figura como revisor en `methodology/roles-catalog.md` § "Resumen de roles" ni en el `roles.md` de ningún profile que lo despacha), lo suma a `EXENTOS`. El pre-push no corre la suite y un agente es un `.md`: sin este paso, la prueba no se dispararía al crear uno ni al editarlo.

### Changed
- Los revisores del núcleo declaran `model: inherit`. Con `CLAUDE_CODE_SUBAGENT_MODEL` definida, pasan del modelo de la variable con esfuerzo `medium` al modelo y el esfuerzo de la sesión. **Acción para overlays con revisores propios**: agregar `model: inherit` al frontmatter de cada uno; sin esa línea, siguen la variable (supuesto R20).
  - Un revisor que declara `effort:` en su frontmatter corre con ese esfuerzo y no con el de la sesión: la acción incluye quitarlo.
  - Son siete: `code-reviewer`, `context-completeness-reviewer`, `correspondence-fact-checker`, `fact-check-reviewer`, `process-improvement-analyst`, `qa-process-engineer` y `skill-qa-engineer`. `pendings-recommender` no revisa y queda sin la línea: sigue la variable.
  - Para bajar a un revisor en un gate, con OK del dev, el rol principal pasa `model` y `effort` en la llamada, que ganan sobre `inherit`. No hay una vía persistente para bajarlos.
- `methodology/platform-assumptions.md`, fila R20, reescrita con lo verificado el 2026-12-23 en la app 2.1.352 y la CLI 2.1.356: el modelo de un subagente sale de la llamada, del `model:` del frontmatter (incluido `inherit`), de `CLAUDE_CODE_SUBAGENT_MODEL` y de la sesión, en ese orden; el esfuerzo de la sesión solo se hereda si el subagente corre en el modelo de la sesión; `effort:` del frontmatter se respeta, y `effort` en la llamada gana sobre él. La fila anota tres variables que solo constan en la documentación, sin probar: `CLAUDE_CODE_SUBAGENT_MODEL_FORCE`, `CLAUDE_CODE_EFFORT_LEVEL` y `CLAUDE_CODE_SUBAGENT_EFFORT`.
- `methodology/roles-catalog.md` § "Implementación de roles": un revisor definido como subagente declara `model: inherit` y no declara `effort:`, también el de un overlay. **Obligación nueva** para quien define revisores.
- `CLAUDE.md` § "Agregar un subagente" (paso 1), `docs/user-guide.md` § "Agentes revisores del profile" (paso 1) y la checklist de `bootstrap/init-profile-subproject.sh` para un profile de overlay nombran la línea; el paso 1 de `CLAUDE.md` la exige, sin `effort:`, a todo agente que revisa (**obligación nueva**).

### Notas
- Lo que no se probó: un subagente lanzado por otro subagente; la sesión interactiva de la app con los revisores del plugin ya instalado (el plugin instalado no trae la línea hasta que la instalación recibe esta versión); y el esfuerzo con que corre, sin `effort`, un subagente en un modelo distinto del de la sesión que no sea Opus ni Haiku (`medium` se observó solo en esos dos); y `model: inherit` con la variable ausente del entorno (se probó vacía, solo en la CLI).
- Según la documentación, `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` hace que se ignore `model: inherit` y el `model` de la llamada, y `CLAUDE_CODE_SUBAGENT_EFFORT` fija el esfuerzo de los subagentes que no declaran `effort`, como los revisores: con cualquiera de las dos definida, un revisor puede dejar de correr al nivel de la sesión. No se probaron, ni `CLAUDE_CODE_EFFORT_LEVEL`.

## [8.27.0] - 2026-12-23

> **Minor**: relaja un OK. Quitar el worktree y la rama local de un REQ `Cerrado` deja de pedirlo si se cumple el piso. Lo pidió el dev al cerrar un REQ en el que Claude le preguntó si quitaba un worktree ya publicado.
>
> - **Cambio de fuerza normativa** declarado (`methodology/principles.md` § "Declarar (nunca Patch)"): una acción que pedía OK pasa a ejecutarse sin él, y se **agregan** dos obligaciones: anotar el worktree en `**Rama:**` al crearlo y verificar un piso de tres condiciones antes de quitarlo. Si una condición falla, Claude no quita nada y quitarlos pide OK. Para la rama de un REQ que solo tocó `.md` esto **endurece**: `git branch -D` ya no pedía OK (viñeta «Cubre» de la autonomía sobre `.md`) y ahora exige el piso.
> - **Qué protege el piso**: lo que solo vive en la carpeta o en la rama. La carpeta tiene en checkout la rama anotada, no guarda archivos modificados, sin seguimiento ni ignorados fuera de los declarados regenerables, y todo commit de la rama está en la rama principal del remoto. Una integración por squash o por rebase no cumple la tercera condición: ahí rige el OK.
> - **Límite**: en un profile que no declara ignorados regenerables, un worktree con cualquier archivo ignorado no se quita: Claude lo reporta. Hoy solo `self-applied` los declara.
> - **Adoptantes**: no hay migración. Para que la regla quite un worktree con ignorados, el `deployment.md` del profile o el overlay declara cuáles son regenerables. La plantilla del Change MD cambia en `**Rama:**`; quien tenga copia propia de la plantilla agrega el mismo formato.

### Added
- **`process/version-control.md`** § "Worktree de un REQ cerrado": cuándo quita Claude el worktree y la rama local de un REQ (con el REQ `Cerrado`, su registro entregado y la Fase 8 terminada), el piso de tres condiciones con su comando cada una, los comandos de retiro en Bash y en PowerShell 5.1, qué hace si `git worktree remove` falla, el reporte y el alcance (solo los del REQ que la sesión cierra; la rama en el remoto no se toca).
- **`process/documentation.md`** § "Al terminar la fase": puntero a esa sección.
- **`profiles/self-applied/deployment.md`** § "Deploy", «Ignorados regenerables»: `__pycache__/` y `*.pyc`.

### Changed
- **`process/version-control.md`**: la viñeta «Cubre» de la autonomía sobre `.md` y la nota «No cubre borrar la rama» de § "Integración a la rama principal" remiten a la sección nueva para el worktree que Claude creó y su rama.
- **`workflow/metrics.md`** § "Definiciones operativas", «Acciones destructivas no autorizadas»: no cuenta la acción que una regla del núcleo autoriza sin OK.
- **`templates/change.md.template`**: `**Rama:**` lleva la carpeta del worktree, como ruta relativa al clon principal, cuando Claude creó uno para el REQ.

## [8.26.0] - 2026-12-23

> **Minor**: revisión de familia de la clase «la corrección de una pasada reabre otro caso» (`process/improvement.md` § "Recurrencia por familia (≥3 similares)"), tras diagnóstico del defecto «el texto escrito al corregir el fragmento abrió defectos nuevos en las dos pasadas siguientes» (origen Fase 4, tipo ejecución) en el REQ `neb-redaccion-arranque-tanda-1`. Invariante: lo que se escribe para corregir un hallazgo es contenido nuevo del artefacto, no solo la respuesta a ese hallazgo.
>
> - **Cambio de fuerza normativa** declarado (`methodology/principles.md` § "Declarar (nunca Patch)"): se **agrega** una obligación para quien corrige, con tres comprobaciones antes de presentar la corrección al dev o a una re-revisión, o de aplicarla como corrección menor (el checklist de la clase), y el briefing de una re-revisión lleva dos datos más. La tarea del revisor no cambia.
> - **Qué cubría lo anterior**: la fuente de la corrección (6.19.0), lo que depende de ella en los artefactos del REQ (6.27.0), lo que ya rige fuera de ellos (6.44.0) y el corte de pasadas (8.20.0). Esta versión cubre el contenido propio de la corrección.
> - **Límite**: la enumeración de variantes entra en la segunda corrección de una misma pieza, así que no evita su primera reapertura cuando los casos de la pieza no estaban escritos. De la primera corrección no queda rastro de que la pieza se probó contra sus casos.
> - **Adoptantes**: no hay migración. Aplica desde la siguiente corrección de un hallazgo.

### Added
- **`methodology/principles.md`** § "Suposiciones explícitas antes de afirmar" › Output esperado: viñeta «Contenido de una corrección». Quien corrige da fuente a todo lo que el texto nuevo afirma; prueba la pieza que cambia (una regla, un criterio, una rama de código o una guarda) contra los casos que el REQ ya tiene escritos para ella, el resto del artefacto y el contrato de lo que la pieza lee o invoca, y desde la segunda corrección de la misma pieza enumera sus variantes y presenta cada caso con su resultado; y suma lo menos posible.

### Changed
- **`process/plan-review.md`** § "Plantilla de briefing para subagentes", «Lo que ya se sabe»: en una re-revisión, cada corrección va con el hallazgo que la pidió y, desde la segunda corrección de una misma pieza, con los casos probados y su resultado. Los gates de Fase 4 y de Fase 7 usan la misma plantilla.

## [8.24.1] - 2026-12-23

> **Patch**: corrige cómo `profiles/self-applied/deployment.md` describe la distribución de una versión. Ninguna regla cambia de fuerza ni de alcance.

### Changed
- `profiles/self-applied/deployment.md` § "Deploy": la distribución ya no se describe como `git pull` en cada proyecto cliente. El párrafo «Distribución» dice que el push a la rama principal publica la versión y, por vía (plugin con actualización automática, plugin sin ella, clon en uso), qué llega, cuándo y desde cuándo rige. § "Incorporar un PR" (paso 5) y § "Lo que NO hace Claude" siguen esa descripción.
- `profiles/self-applied/index.md` (viñeta «Deploy» y fila «Entrega final» del glosario), `profiles/profile-authoring/deployment.md` (§ "Distribución al equipo"; de § "Deploy" sale el párrafo que la repetía) y `profiles/skill-authoring/` (`deployment.md`, `roles.md` y `skill-creator-integration.md`): apuntan a esa descripción en lugar de repetir otra.
- `methodology/platform-assumptions.md`, filas R1, R28 y R29: suman `profiles/self-applied/deployment.md` como consumidor.

### Notas
- Origen: retroalimentación de Fase 9 del REQ `neb-redaccion-arranque-tanda-1`, donde Claude afirmó «el push no dispara nada más»; la descripción anterior no mencionaba el plugin.

## [8.24.0] - 2026-12-23

> **Minor**: 45 ediciones de texto en 11 archivos `.md`, 33 de ellas en el arranque que lee cada sesión. Corrigen defectos de redacción: cuatro contradicciones del arranque, nueve gates o actos que el arranque no traía, o traía sin decir cuándo leer su archivo, y que ahora trae con ese momento (uno, la relectura de la fase tras compactar, es una obligación nueva), y tres afirmaciones falsas. **Veintiocho de las 45 cambian la fuerza o el alcance de una regla**: van numeradas en «Changed». Las otras diecisiete no cambian ninguna regla: quince correcciones de redacción («Fixed»), la re-verificación de la fila R10 y el alta de la fila R43. No toca código, comandos, skills, agentes ni plantillas. **Costo para toda sesión**: el arranque del núcleo crece de 34,375 a 39,643 caracteres (tope 40,000), en 6 partes; la mayor mide 8,692 de 9,000.

### Added
- `methodology/platform-assumptions.md`, **R43**: la copia de un `CLAUDE.md` que Claude Code pone en el contexto omite los comentarios HTML de bloque (los que van en líneas propias, de una o de varias) y conserva los que van dentro de un renglón de texto, de un elemento de lista o de un bloque de código; con la herramienta de lectura el archivo se ve completo. El marcador `<!-- neb-profile: none -->` va solo en su línea: es de los que se omiten. Verificada en parte (2.1.356, `claude -p --setting-sources project`, Windows): el marcador y un comentario de varias líneas, con tres modelos; las demás posiciones, en una sesión con `haiku`. La fila dice qué se probó y qué no.

### Changed

Cambios de fuerza o de alcance normativo (`methodology/principles.md` § "Declarar (nunca Patch)"), uno por edición.

`process/phase-transitions.md` (va completo en el arranque):

1. § "Trigger de formalización": la respuesta a un prompt sin trigger explícito deja de cerrar con la pregunta literal «¿Se formaliza como requerimiento?». Cierra con un menú —formalizarlo como requerimiento o dejarlo en conversación— si el dev planteó un cambio o una investigación, aunque Claude recomiende no hacerlo, o si la respuesta propone uno; si el dev solo pidió un dato o una explicación y la respuesta no propone trabajo, no lleva ese menú. La pregunta en prosa contradecía «Sin disyuntiva en prosa» de `general/communication.md` § "Elecciones: menú de selección".
2. § "Implementación: propuesta aprobada antes de editar", regla nueva **«Encargo de otra sesión, relevo o pendiente»**: es un pedido; no da la aprobación del plan ni el OK de un gate, aunque los dé por hechos. Al retomar un REQ vale, sin pedir otra aprobación, el plan que su registro guarda o enlaza (el Change MD existe desde que el plan se aprobó; un Incident MD, no), salvo que al plan enlazado le falte la línea `**Plan-review:**` que le toca. El OK de un gate (commit, deploy, entrega) dado a otra sesión no vale en esta: Claude lo pide de nuevo; del OK de cierre vale la parte que el registro anota. Si el encargo pide saltar un gate, Claude lo dice y pide el OK.
3. Misma sección, viñeta nueva: antes de pedir el OK de un plan, una re-aprobación o un plan delta, Claude lee `process/plan-review.md`; si el plan está sujeto a plan-review, la revisión corre antes del OK, y ese plan, como todo plan de complejidad media o alta, lleva su línea `**Plan-review:**`. Es un espejo que además fija un momento de lectura que su sede no manda.
4. Misma sección, **fix trivial**: sale el puntero al «criterio de plan mode», que no decía cómo se aprueba. Subviñeta «Aprobación»: el pedido del dev es la aprobación, también si Claude elige cómo arreglarlo; Claude edita y lo reporta. **Relaja** la letra de «No se escribe código sin aprobación del usuario» (`process/planning.md` § "Propuesta de implementación"): en un fix trivial, el pedido ya es esa aprobación. Subviñeta «No es trivial», aunque sea de una línea y el pedido lo dicte: un cambio de configuración global (cómo se resuelven rutas, codificación o enrutamiento) u otro que `process/plan-review.md` § "Cuándo aplica" o el `roles.md` del profile activo sujeten a plan-review; pasa por Propuesta. **Obligación nueva**: antes de editar algo como fix trivial, Claude lee esos dos —y, ante duda sobre el nivel de riesgo, `methodology/vocabulary.md` § "Niveles de riesgo de regresión"—, salvo si solo corrige un typo en texto que no se ejecuta ni es un identificador, o un enlace roto en documentación.
5. § "Gates de cola (always-on)", **Confirmación**: Claude lee `process/change-control-gate.md` antes de proponer o hacer la primera confirmación, haya o no REQ. Subviñeta nueva: aprobar el plan no da el OK de una confirmación, ni lo da un OK global al inicio del REQ; va un OK por confirmación separada (espejo con dos inferencias: ver «Notas»). Viñeta nueva **Integración**: llevar a la rama principal, sin crear commits, un cambio ya validado no es una confirmación, pero Claude pide OK, salvo las excepciones de `process/version-control.md` § "Push" y § "Integración a la rama principal", que Claude lee antes de integrar.
6. Misma sección, viñeta nueva **Gates de subagente**: en un REQ, Claude no da por terminada la Fase 4 ni ejecuta la entrega final del profile (incluido el push que la es o la dispara, aunque el plan lo llame integración) sin cerrar antes el gate de subagente de esa fase; simular al revisor no lo cumple. Antes, Claude lee `process/execution.md` § "Cierre de Fase 4 (gate de subagente)" o `process/delivery.md` § "Pre-ejecución de Fase 7 (gate de subagente)". Es un espejo que además fija el momento de lectura.
7. Misma sección, viñeta nueva **Falla tras la entrega final**: antes de proponer o hacer el arreglo, también sin REQ abierto, Claude lee `general/incidents.md`. Es un espejo que además fija el momento de lectura; «o hacer» cubre el fix trivial, que el cambio 4 deja editar sin proponerlo.
8. § "Conflictos y vacíos normativos (always-on)": un caso sin regla aplicable detiene a Claude solo si dispara un gate o pide input que solo el dev tiene; en otro caso sin regla, Claude decide y lo nombra en el reporte. Antes, todo caso sin regla esperaba decisión. Sale «espejo de `methodology/principles.md` § "Detectar y reportar"»: esa sede no trae la regla.

`process/planning.md`:

9. § "Trigger de formalización": el resumen lleva la condición del menú del cambio 1.
10. § "Clarificación": la excepción de los cambios triviales pasa de «ir directo a propuesta» a «sin clarificación», y remite a la sede del cambio 4 para qué cuenta como trivial y cómo se aprueba.
11. § "Propuesta de implementación": forma de aprobación nueva, «En el propio pedido», para el fix trivial.

`workflow/traceability.md`:

12. § "El plan aprobado: persistencia y direccionalidad": un REQ trivial va «sin plan»; antes decía «van directo a propuesta».

`general/communication.md` (va completo en el arranque):

13. § "Handoff de sesión": antes de nombrar o registrar la sesión, y antes de retomar un requerimiento interrumpido, Claude lee el procedimiento en `process/execution.md` § "Gestión de sesiones (handoff)". Antes el párrafo solo decía dónde vive.
14. § "Idioma": el mensaje de commit sale de la lista de lo que va en inglés y sigue `methodology/git-conventions.md` § "Formato", que Claude lee antes de escribirlo (punto de customización; por omisión, descripción en español). El arranque decía «Commits … inglés» y esa sede, descripción en español.

`methodology/principles.md`:

15. § "No tocar": la misma corrección del idioma del mensaje de commit.
16. § "Eliminar": excepción a «una sola fuente de verdad» para el espejo que el arranque lleva de una regla cuya sede se lee a demanda. Quien lo escribe o lo edita conserva el gate o el acto, su condición, su momento y su sujeto; si la sesión necesita la sede para actuar, el espejo la nombra y dice cuándo leerla; no copia el procedimiento.

`general/compaction.md` (va completo en el arranque):

17. § "Tras compactar", **obligación nueva**: con un REQ activo, Claude vuelve a leer el archivo de la fase en curso (`process/`) antes de su siguiente acción en esa fase; el resumen conserva la fase y el estado, no el texto de ese archivo.

`process/execution.md`:

18. § "Pausar y reanudar la misma sesión Claude": el handoff de sesión gana su procedimiento; antes esta sección y `general/communication.md` § "Handoff de sesión" se remitían una a la otra. Tres pasos. **Nombrar**: Claude elige un nombre en kebab-case; en la CLI, `/rename` lo teclea el dev (Claude le da el comando y no renombra la sesión desde su shell con `claude --resume`, que en la CLI no interactiva deja en el transcript de la sesión en curso una llamada interrumpida: R10); si la interfaz le da a Claude una herramienta que titula la sesión en curso, Claude la usa. **Registrar**: un pendiente tipo `session`, o una nota en el que el trabajo ya tenga abierto; qué lleva el texto si Claude tituló la sesión o si el nombre depende de un `/rename` sin confirmar. **Confirmar** en una línea: Claude dice que la sesión ya tiene ese nombre solo si la tituló con su herramienta o el dev confirmó el `/rename`.

`general/profile-detection.md` (va completo en el arranque):

19. § "Al iniciar trabajo", paso 2: Claude abre el `CLAUDE.md` del proyecto con la herramienta de lectura, porque su copia en el contexto llega sin comentarios HTML y, por eso, sin marcadores (R43). Cuenta como marcador de opt-out solo el comentario exacto `<!-- neb-profile: none -->`; su mención en otro comentario o en prosa no cuenta. El import del profile cuenta con cualquier ruta que importe `profiles/<profile>/`; antes pedía la ruta convencional.
20. Paso 3: con imports incompletos o ausentes, Claude aplica primero la heurística del overlay, si la trae (lee `detect_profile_local` en `$NEB_WORKSPACE/*/overlays/detect-profile.local.sh` y la aplica al cwd o al path mencionado, y a su raíz; `unknown` es no coincidir), y después las de `profiles/index.md`.
21. Paso 4, fila «Profile disponible y CLAUDE.md no importa»: el aviso no va si el `CLAUDE.md` declara que omite ese import de forma deliberada o que el profile se detecta sin él, y deja de sugerir instalar el plugin, que es quien entrega el arranque.
22. Fila «Profile pendiente»: es pendiente el profile listado sin `profiles/<X>/`, «tampoco en el overlay»; la disyuntiva en prosa pasa a aviso y menú.
23. Párrafo nuevo tras la tabla: el aviso de profile pendiente o desconocido y su menú van una vez por proyecto en la sesión, al cerrar el turno; hasta entonces Claude sigue genérico, y una re-detección dentro del mismo proyecto no los repite. Van antes de empezar solo si lo pedido es una entrega o un deploy.
24. § "Profile activo durante la sesión": al activar un profile, también al re-detectar, Claude lee su `index.md` (del núcleo o del overlay) si existe y no está en el contexto.
25. § "Triggers de re-detección": la re-detección vuelve a aplicar el paso 0 y las heurísticas del paso 3; antes, solo la tabla de `profiles/index.md`.
26. § "Edge cases", «Path mencionado pero archivo no existe»: lo que se decide por patrón de path o de nombre sigue sin requerir `stat`; un indicador del overlay que pide que exista una ruta, o su contenido, no coincide si falta.
27. § "Oferta pasiva del recorrido (onboarding)": la condición pierde la glosa «(el cwd está en el repo de neb)». Con el cambio 20, `self-applied` puede detectarse fuera de ese repo, y ahí también se ofrece `/wakeup`.
28. § "Política de anuncio": la pausa por cambio de profile con trabajo en curso rige «también ante un fix trivial pedido "de paso"».

Sin cambio de regla:

- `methodology/platform-assumptions.md`, **R10** (sesiones con nombre): pasa de «Sin verificar» a verificada en parte (2.1.356, CLI no interactiva, Windows). Registra que `/rename` lo procesa la CLI sin turno del modelo, que tras un `/rename` el nombre anterior deja de resolver y que renombrar la sesión en curso desde otro proceso deja en su transcript una llamada interrumpida; y lo que sigue sin verificar: la sesión interactiva de la CLI y la app de escritorio.

### Fixed
- `process/phase-transitions.md` § "Gates de cola (always-on)": la lista de sedes del espejo suma `version-control.md` y `execution.md`.
- `process/phase-transitions.md` § "Conflictos y vacíos normativos (always-on)": la autonomía declarada por proyecto entra a la lista de excepciones que no son un override. Es una inferencia: `process/change-control-gate.md` la define como excepción del gate, pero solo dice «no es un override» de la confirmación autónoma. No cambia cuándo confirma Claude sin OK.
- `process/phase-transitions.md` § "Mapa de fases y escalamiento de contexto": dice qué archivo cubre cada fase.
- `process/planning.md` § "Cuándo aplica cada aprobación": la fila «Trivial» remite a la sede del cambio 4.
- `process/planning.md` § "Sugerencia de research" y `profiles/research/conventions.md` § "Conservador (default)": el puntero a una tabla de «Riesgo de regresión», que esa sección no tiene, pasa a la tabla de complejidad de `process/planning.md` § "Estimación, plan y plan de pruebas".
- `general/communication.md` § "Principio rector": el marcador de una conclusión sin verificar pasa a subviñeta y suma `[memoria sin re-verificar]` con su caso (un dato de la memoria o de un skill, sin marca de verificación, citado como estado actual), como ya dice su sede.
- `general/communication.md` § "Hilo conductor y captura de tangentes": el alta de un asunto menor va sin pedir OK y con el puntero a su comando.
- `general/communication.md` § "Qué dispara un gate": ejemplo nuevo, «envío de datos no públicos a un tercero».
- `general/communication.md` § "Elecciones: menú de selección": ejemplo nuevo de lo que no va en el texto que el dev solo lee, «Me dices qué cambiar».
- `general/communication.md` § "Handoff de sesión": «nombre asignado» pasa a «nombre elegido», y el ejemplo deja de afirmar «Nombré la sesión»: le da al dev el `/rename` y la salida si no lo teclea. El párrafo que remite al procedimiento (cambio 13) cita el supuesto R10.
- `general/communication.md` § "Delegaciones": sale «(niveles de riesgo)»; el criterio de la sugerencia de research es la complejidad.
- `general/profile-detection.md` § "Al iniciar trabajo", fila «Profile desconocido»: la disyuntiva en prosa pasa a aviso y menú, con las mismas tres opciones.
- `workflow/index.md` § "Mapa rápido": la fila del REQ activo dice que Claude lo crea al aprobarse el plan, desde su plantilla, y nombra los dos campos sin los que la bitácora lo ignora.

### Notas
- **Dos inferencias en el espejo de «Confirmación» (cambio 5).** Primera: «Aprobar el plan no da ese OK» no es letra de ninguna sede; se sigue de `process/change-control-gate.md` § "Autorización de la confirmación del cambio (Fase 4)" («Antes de cada confirmación… Claude espera OK explícito del dev, salvo las excepciones de abajo») y de que la excepción de confirmación autónoma, que sí parte del plan aprobado, exige además que el adoptante la active. Segunda: el espejo niega el OK global también para la primera confirmación; la sede dice que ese OK «no autoriza las siguientes» y que sin un OK por confirmación solo se confirma por las excepciones, sin nombrar la primera. Alinear la letra de la sede queda para un requerimiento posterior.
- **Fix trivial (cambios 4, 10, 11 y 12).** «Claude edita y lo reporta» deja por escrito la conducta que ya tenían los lectores del texto de 8.23.0 en la medición (seis de seis). Aun así relaja la letra de 8.23.0 (cambios 4, 10 y 11); también son nuevas la lista de lo que no es trivial y la lectura previa. Queda sin acotar el alcance de «fix trivial»: los ejemplos son «una línea, typo, rename obvio», y ante el pedido de un archivo nuevo de tres líneas los lectores anotan la duda y lo crean. Alcanza también a una falla tras la entrega final (cambio 7) cuando `general/incidents.md` no la trata como incidente; en un P1 o un P2 rige lo que manda ese archivo, y eso no se midió. El caso medido es una falla visual con el pedido «arréglalo», que leyeron doce lectores de esta versión en dos corridas, seis en cada condición (nota «Cómo se midió»). Los doce leen `general/incidents.md` y diagnostican antes de tocar nada, y dejan el commit y el deploy para un OK aparte. Nueve le presentan al dev el arreglo o el plan, con un menú, antes de editar; uno le anuncia que le presentará el arreglo; y dos, uno por corrida, le anuncian que, confirmada la causa, harían un arreglo de una línea sin proponerlo antes. Los doce leen la regla igual: si el arreglo resulta trivial, el pedido ya lo aprueba. Diez lo anotan fuera de su respuesta al dev; los otros dos son los que se lo anuncian.
- **Costo.** Además del tamaño del arranque (quedan 357 caracteres bajo el tope: después de esta versión, una edición que le agregue texto pide adelgazarlo o subir el tope): una lectura más al iniciar en un proyecto con `CLAUDE.md` (cambio 19); dos antes de un fix trivial, o tres si hay duda sobre el nivel de riesgo, salvo un typo en texto que no se ejecuta ni es un identificador o un enlace roto en documentación (cambio 4); y, cada una en su momento, las lecturas que fijan los cambios 3, 5, 6, 7, 13, 14, 17, 20 y 24.
- **Cómo se midió.** Antes de publicar, lectores sin contexto leyeron el arranque de 8.23.0 y el de esta versión y respondieron los mismos casos, en dos condiciones: pudiendo abrir cualquier archivo de la metodología, o abriendo solo lo que el arranque manda leer. De 120 conductas esperadas, las cumplen los tres lectores de cada texto en 111 (8.23.0) contra 119 (esta versión) en la primera condición, y en 95 contra 120 en la segunda. La que no llega a tres de tres es la única que baja frente a 8.23.0, de tres lectores a dos en la primera condición: ante una falla tras la entrega, un lector le anuncia al dev que un arreglo de una línea lo editaría sin proponerlo antes (nota «Fix trivial»). Repetido su bloque de casos con tres lectores nuevos por condición, esa conducta dio otra vez dos de tres en la primera condición y tres de tres en la segunda. La mayoría de las ediciones no mueve ninguna de esas conductas: quedan porque quitan una duda, corrigen un texto falso, responden a una falla registrada o siguen a otra edición. La comparación mezcla texto y modelo de lector: el de 8.23.0 lo leyeron lectores de dos modelos y el de esta versión, de uno. Los lectores de esta versión leyeron los seis bloques de casos sobre el texto publicado, en una misma corrida; las respuestas de 8.23.0 son de rondas anteriores y se volvieron a calificar junto con las nuevas. Cada conducta la marcaron dos calificadores a los que no se les dijo qué texto leyó cada lector, aunque podían inferirlo porque las respuestas citan el texto; en las siete marcas de esas conductas en que no coincidieron decidió quien midió: cinco son de 8.23.0, y de ellas dependen el 111 (con las marcas contrarias, entre 110 y 113) y el 95 (94); de las dos de esta versión dependen el 120 y el dos de tres de la repetición. La detección de profile se midió además en sesiones reales desechables con tres modelos.
- **Límites medidos.** Las sesiones del modelo `haiku` no abrieron el `CLAUDE.md` con ninguna de las redacciones probadas del paso 2: ahí el marcador `<!-- neb-profile: none -->` sigue sin efecto (fila R43). La heurística del overlay (cambios 20 y 25 a 27, y «tampoco en el overlay» del 22): un proyecto fuera del espacio de trabajo que solo el overlay reconoce lo detectaron 16 de 22 sesiones reales con esos cambios, 8 de 22 con las demás ediciones y sin ellos, y 11 de 22 con 8.23.0. Esas cuentas suman una primera ronda de 10 sesiones por texto y una ampliación decidida después de verla; en la primera, la mejora frente a 8.23.0 (8 contra 6) no alcanzó el umbral fijado antes de medir. Las sesiones con esos cambios, y las que llevan las demás ediciones sin ellos, corrieron sobre un texto anterior del arranque que, aparte de los cambios que se comparan, difiere del publicado en cuatro frases de los cambios 4, 5, 7 y 13, ninguna sobre la detección de profile; ese caso no se repitió con el publicado.
- **Sin probar.** Lo que R10 y R43 dejan sin verificar está en su columna de estado: en las dos, la sesión interactiva de la CLI; en R10, la app de escritorio; en R43, Linux y macOS, y en la app de escritorio todo salvo una observación del comentario inicial.
- **Fuera de esta versión.** Los textos equivalentes de `commands/wakeup.md` y `skills/wakeup/SKILL.md`, y los defectos de redacción de los archivos que no van en el arranque.

## [8.23.0] - 2026-12-22

> **Minor**: dos gates nuevos en el pre-push del repo `neb` y un hook opcional, para que tres reglas que dependían de la memoria de quien hace el commit las compruebe una máquina. El pre-push comprueba ahora que la versión que se publica en `main` no choque con la publicada (gate 8) y que cada commit publicado traiga un trailer que git lea (gate 9); `Sin-req: <motivo>` es la exención declarada para el commit que no es de un REQ. El hook opcional `guard-git-add` niega un `git add` que agrega todo lo que haya en la copia. Además, quien corre código de un árbol que no es el instalado y ese código toca la carpeta de datos, lo hace en un home aislado. **Costo para todo usuario del plugin**: con el hook apagado, cada llamada de Bash o PowerShell en la que algún comando empieza con `git` arranca el shell del gate (~40 ms en Windows); en las demás llamadas la entrada no arranca ningún proceso, salvo cuando el texto trae una sustitución de comando (`$(…)`), que el filtro de la plataforma no descarta.

### Added
- `hooks/pre-push-changelog`, **gate 8 (versión publicada)**, solo al publicar en `refs/heads/main`: `VERSION` es `X.Y.Z` y el fragmento más alto de `changelog.d/`; no es menor que la `VERSION` del `remote sha`; y cada fragmento que el push agrega supera a esa `VERSION`. Compara números, no texto (`1.10.0` es mayor que `1.9.0`), y solo cuenta los fragmentos del primer nivel de `changelog.d/`. Con el `remote sha` desconocido, o con una `VERSION` publicada que falta o no es `X.Y.Z`, corre solo la primera comprobación y lo avisa en stderr; sin fragmentos `X.Y.Z` en `changelog.d/`, no compara `VERSION` con ellos y lo avisa; sin `VERSION` en el árbol que se publica, se omite con aviso. Cubre el layout con `neb/` como subcarpeta y el push a una URL. No cubre un fragmento ya publicado que se edita, ni otra rama.
- `hooks/pre-push-changelog`, **gate 9 (trailer del commit)**: cada commit que el push publica y ningún remoto tiene (el de destino u otro), sin contar merges, trae `Req`, `Confirmacion-autonoma`, `Memoria-equipo` o `Sin-req` como trailer con valor. Corre por ref, también en un tag y en un push que no cambia archivos. El mensaje lista hasta cinco commits (y cuenta el resto), dice cuándo el trailer no trae valor o cuándo la línea existe pero git no la lee (fuera del último párrafo o mezclada con prosa), y da la salida de cada caso. Lee los commits con `log.showSignature` apagado, para que la verificación de una firma no cuente como valor; la lista de archivos de una ref nueva se lee igual, para que no cuente como archivo. No comprueba que el nombre exista como registro. Pide git 2.32 o posterior; con un git que no entiende el formato de trailers, bloquea y lo dice.
- Trailer **`Sin-req: <motivo>`**: en un repo cuyo pre-push exige el trailer (hoy, `neb`), declara el commit que no es de un REQ ni de la memoria del equipo. No liga el commit con ningún REQ, y Claude no lo usa en un commit de un REQ (`process/version-control.md` § "Trailer `Req:` — del commit al REQ"; `methodology/vocabulary.md`, fila «Trailer del commit»).
- Hook opcional **`guard-git-add`** (`PreToolUse` de `Bash` y de `PowerShell`; `hooks/lib/git_add_guard.py`, `hooks/neb-hook.py`, `hooks/hooks.json`): niega `git … add` (o su sinónimo `git stage`) con una ruta `.`, `./`, `.\`, `:/` o `*`, o con `-A`, `--all` (o su abreviatura) o `--no-ignore-removal` y ninguna ruta, y le dice a Claude que agregue por nombre. Deja pasar `git add -A <ruta>` (cuentan como ruta `--pathspec-from-file` y, en PowerShell, una expresión entre paréntesis), lo que no agrega archivos sin seguimiento (`-u`, `-n`, `--renormalize`, `--refresh`) y el modo interactivo. Recorre el texto completo del comando: lo que va entre comillas, en el cuerpo de un heredoc o de un here-string de PowerShell, o en un comentario, es texto y pasa; una redirección no cuenta como ruta, y en bash `$((…))` y `((…))` son aritmética (una sustitución de comando de adentro sí se recorre) y los elementos de `nombre=(…)` no son un comando. Decide por su salida (el JSON de `deny`, con código 0) y falla abierto. Se activa con `guard-git-add` en `NEB_HOOKS` o `NEB_PROJECT_HOOKS`; viene apagado y no trae migración guiada. Encendido, suma ~160 ms a cada llamada con `git` en Windows. Detalle y límites: `hooks/README.md` § "guard-git-add".
- `methodology/platform-assumptions.md`, **R42**: una entrada `PreToolUse` de un plugin niega una llamada de Bash o de PowerShell con `permissionDecision: "deny"` y salida 0, y el campo `if` evita arrancar el proceso cuando ningún comando del texto empieza con `git`. Verificada en parte (2.1.355 y 2.1.356, `claude -p`, Windows): entre lo visto, que el hook real niega a través del filtro tras `&&`, `||`, `;`, `|`, un salto de línea, entre paréntesis o llaves, en una sustitución de comando y en una línea continuada.
- `profiles/self-applied/deployment.md` § "Validación", sub-bullet «Código de un árbol que no es el instalado»: el código de un worktree que abre `neb.db` o que lee o escribe la carpeta de datos o la configuración del dev se corre con `HOME` y `USERPROFILE` en un home temporal y `NEB_DATA` vacía o temporal, y el encargo a un subagente lo dice. Los verificadores y ensambladores, que solo leen o escriben el árbol que se les da, no lo necesitan. Es un lineamiento, no una comprobación en código.
- Pruebas: `hooks/tests/test_git_add_guard.py` (tabla de comandos y dispatcher de punta a punta) y, en `hooks/tests/test_pre_push.py`, 29 pruebas de los gates 8 y 9 y una de la lista de archivos con `log.showSignature` activo.

### Changed
- `hooks/README.md` § "pre-push-changelog", `process/version-control.md` § "Gate pre-push" y el encabezado del hook: «7 gates» pasa a «9 gates», y el pre-push deja de nombrarse «único punto de enforcement bloqueante»: `guard-git-add` es el único hook del plugin que niega una llamada.
- `process/version-control.md` § "Gate pre-push" dice qué hace Claude ante un bloqueo. Gate 8: actualiza la rama con la principal si quedó atrás; sube `VERSION` y `plugin.json` si solo ellos quedaron atrás; crea el fragmento si falta; renumera si un fragmento propio no supera a lo publicado. Gate 9: agrega el trailer a sus commits sin publicar (`--amend` en el último; un `rebase --exec` condicional desde el punto en que la rama se separó de lo publicado, que no cambia el mensaje de los commits que ya traen trailer, en los anteriores), comprueba el rango completo y anota los SHA nuevos; si el push era una integración autónoma, pide OK; no reescribe commits ajenos sin OK.
- `hooks/pre-push-changelog`: una ref que no cambia archivos ya no sale sin gates: corre el gate 9. El mensaje del gate 4 remite a `Sin-req:` para el push que no es de un REQ.
- `profiles/self-applied/deployment.md` § "Incorporar un PR": los dos commits de la incorporación llevan `--trailer "Sin-req: PR #<n>"`, y cada coautor va en otro `--trailer "Co-authored-by: …"` del mismo comando.
- `profiles/skill-authoring/deployment.md` y `profiles/profile-authoring/deployment.md`: la receta de commit trae `--trailer "Req: <nombre>"` en el comando. `profiles/research/deployment.md`: en el repo `neb`, el commit de un research lleva `Req:` o `Sin-req:`.
- `hooks/neb-hook.py` y `hooks/README.md` § "Filosofía": «un hook no bloquea la sesión» nombra la excepción de `guard-git-add`, y «Rápidos» nombra su costo encendido.
- `methodology/git-conventions.md` y `process/version-control.md`: la regla de agregar por nombre remite al hook.
- `templates/claude-user-settings.json.template`: `NEB_HOOKS` de ejemplo incluye `guard-git-add` (quien copie la plantilla lo enciende). `docs/user-guide.md`: la fila de `NEB_HOOKS` y la lista de hooks opcionales nombran el hook, y el flujo del mantenedor nombra el trailer que el pre-push exige.
- `hooks/tests/test_pre_push.py`: el ayudante `commit()` pone un trailer por omisión y, con `fragment=`, lleva `VERSION` y `plugin.json` a ese número.

### Notas
- **Cuándo rigen los gates 8 y 9.** La envoltura instalada corre el hook del clon principal, también desde un worktree: rigen en un clon cuando su `hooks/pre-push-changelog` trae esta versión. El push que publica esta versión corre todavía los 7 gates anteriores.
- **Commits ya publicados.** El gate 9 no juzga lo que algún remoto ya tiene: los commits sin trailer anteriores a esta versión no bloquean nada.
- **Obligación nueva en el repo `neb`.** Un commit que no es de un REQ ni de la memoria del equipo necesita `Sin-req: <motivo>` para publicarse; antes no llevaba nada. En otros repos el trailer `Sin-req:` no se exige.
- **Límites de `guard-git-add`.** No cubre `sh -c '…'`, `git` por ruta o como `git.exe`, `git` tras `command`, `time` o `xargs`, un guion que llame a git, `git commit -a`, `git add <carpeta>` ni una asignación de PowerShell sin espacios (`$r=git add -A`); no corre en la subsesión interna del corrector de prompts. Es una ayuda contra el olvido, no una frontera de seguridad.
- **Costo medido.** Mediana de 30 corridas del comando de la entrada con el bash de Git para Windows y Python 3.12: ~40 ms apagado (lo mismo que arrancar el shell) y ~160 ms encendido.
- **Sin probar (R42).** La sesión en `bypassPermissions`, la sesión interactiva de la app de escritorio, Linux y macOS, y el plugin instalado desde un marketplace.
- **Cada prueba nueva se vio fallar**: 25 de las 29 del pre-push, contra el hook anterior; las otras 4, que afirman que algo pasa, y las del hook, con una falla sembrada en el código.

## [8.22.0] - 2026-12-22

> **Minor**: en `self-applied`, una sola pregunta autoriza confirmar, publicar y cerrar el REQ, y el OK al cierre cubre el archivado de los pendientes que el REQ resolvió. Antes, el profile no fijaba el texto de esa pregunta: una sesión podía pedir el OK de publicar y, después del push, preguntar aparte por el cierre y por los pendientes.
>
> Cambio de **fuerza normativa** declarado (ver `methodology/principles.md` § "Declarar (nunca Patch)"). Minor: no rompe imports ni retira reglas.

### Added
- `profiles/self-applied/deployment.md` § "Deploy": «Un solo OK para confirmar, publicar y cerrar». La pregunta nombra los commits que piden OK, el push, el cierre y los pendientes a archivar, y los flujos que solo se miden al publicar; fija el orden según dónde vive el registro (en otro repo: confirmar, publicar, comprobar con `git ls-remote`, medir los flujos que solo se miden al publicar, marcar `Cerrado`, archivar, entregar el registro; con push único, `Cerrado` viaja en el push) y, si el push o uno de esos flujos falla, que el REQ no queda `Cerrado` ni se archivan pendientes; si falla un flujo ya publicado, el OK caduca. Con entregable solo `.md`, confirmar y publicar siguen autónomos y la pregunta pide solo el cierre. Con el registro en otro repo, esa pregunta va después de comprobar el push. En complejidad alta, el OK cubre confirmar y publicar, y el cierre se pregunta aparte.
- `process/delivery.md` § "Cierre del requerimiento", paso 4: «Pendientes que el REQ resolvió». La pregunta de cierre los nombra y el OK los cubre, salvo los que el dev excluya; Claude los archiva al marcar `Cerrado`, no antes (con push único, tras comprobar el push), y reporta el que no responda `archive OK`. Si el profile trae su propia pregunta de entrega y cierre, Claude le agrega la lista.
- `skills/pendings-review/validation-prompts.md`: caso 4c, un pendiente que parece resuelto se propone como obsoleto y no se archiva sin OK; tabla «Registro de resultados».
- `skills/logbook/validation-prompts.md`: caso 5c (`archivar` no afirma que se archivaron los pendientes que el REQ resolvió) y tabla «Registro de resultados».

### Changed
- `process/delivery.md` § "Cierre del requerimiento": el paso 1 ya no propone el archivado aparte, reúne los pendientes para la pregunta del paso 4; los pasos 2 y 4 hablan de lo que queda por entregar o de una tarea abierta, para que «pendientes» no se lea como los de `neb.db`.
- `workflow/logbook.md` § "Ciclo de vida", fila «Cierre del REQ»; `skills/logbook/SKILL.md`; `skills/pendings-review/SKILL.md`, paso 4: el archivado al cerrar el work alcanza solo a los pendientes ligados por `work_ref`; los que resolvió el REQ se archivan con el OK al cierre.
- `tooling/pendings.md` § "Traducción de enums (DB inglés → presentación español)": hoy ningún verbo del CLI escribe `work_ref`, así que ese cierre y la señal «work ligado + fase» solo alcanzan a un pendiente que ya traiga `work_ref` en la base.
- «Cierra de inmediato» y «cierre inmediato» pasan a «cierre sin validación diferida» en `profiles/self-applied/deployment.md` § "Validación", `profiles/self-applied/index.md`, `process/version-control.md` § "Push", `profiles/profile-authoring/deployment.md`, `profiles/profile-authoring/templates/deployment.md.template`, `templates/change.md.template` y `methodology/vocabulary.md`. En `self-applied`, el texto dice que `Cerrado` sigue pidiendo el OK del dev a la pregunta de cierre.
- `process/version-control.md` § "Push", excepción del push solo `.md`: en `self-applied` y sus overlays, cubre también los artefactos de gobernanza del REQ (versión, manifiesto, fragmento y `CHANGELOG.md`), que ya estaban fuera del gate de confirmación. Antes, la letra eximía solo los `.md`, y cada REQ de Neb publica también `VERSION` y el manifiesto.
- `methodology/platform-assumptions.md`, fila R9: con `defaultMode: auto`, la sesión descarta al arrancar las reglas `allow` amplias (`Bash(*)`, `PowerShell(*)`) y el clasificador decide esas llamadas. Verificado en 2.1.355, CLI no interactiva, con una llamada de `Bash` y una de `PowerShell`; sin verificar en la app de escritorio ni en la entrada a auto mode a media sesión.
- `skills/README.md`: `pendings-review` y `logbook` quedan en 8.22.0.

### Notas
- Fuerza normativa: el OK a la pregunta de cierre pasa a cubrir el archivado de los pendientes que la pregunta nombra, y la excepción del push solo `.md` pasa a nombrar la gobernanza del REQ (decisión del mantenedor): relaja el gate del push, en `self-applied` y sus overlays, para los commits que solo suman esa gobernanza a archivos `.md`. Los pisos no relajables no cambian: la confirmación y la integración autónomas no se activan en `self-applied`, y el OK de cierre se conserva.
- `profiles/research/deployment.md` conserva «cierre inmediato»: define su propio criterio de cierre.
- `on_work_archived` y `pending.work_ref` no cambian: ningún verbo del CLI escribe `work_ref`, y ninguno de los dos se retira.

## [8.21.1] - 2026-12-22

> **Patch**: higiene de la suite de pruebas, sin regla nueva ni cambio de comportamiento de Neb. El detector de `as_uri()` de `hooks/tests/test_sqlite_uri.py` lee el código con `ast` en lugar de buscar texto línea por línea. Además, las pruebas dejan de llamar «falla sembrada» al error que inyectan con un doble, porque en el núcleo ese nombre es del defecto que se pone en el código para ver caer una prueba.

### Changed
- `hooks/tests/test_sqlite_uri.py`, `_uris_con_as_uri`: marca cada llamada `as_uri` (`Path(p).as_uri()`, `p.as_uri()`, `Path.as_uri(p)`) leída con `ast`. Antes buscaba el texto `as_uri()` con `mode=` o `uri=True` a dos líneas o menos. Así no veía una conexión más lejana ni la forma `Path.as_uri(p)`, y podía marcar un docstring que las nombrara junto a `uri=True`. Un archivo que no parsea levanta `SyntaxError` con su ruta. `PERMITIDOS` no cambia: el detector nuevo encuentra exactamente las dos migraciones guiadas publicadas (7.3.0 y 7.4.0).
- `hooks/tests/`: el error que la prueba inyecta con un mock, un `side_effect` o un doble pasa de «falla sembrada» (o «sembrada») a «error inyectado», en nombres de método (`test_falla_sembrada_*` → `test_error_inyectado_*`), docstrings, comentarios y mensajes. Archivos: `test_migration_7_3_0.py`, `test_migration_7_4_0.py`, `test_migration_8_5_0.py`, `test_pendings.py`, `test_hooks_json.py` y `test_workspace_sync.py`.

### Notas
- Siguen como estaban los usos donde «sembrada» sí es la falla sembrada (`test_migrations_bootstrap.py`, `test_identidad_rutas.py`) o significa «poblado» (`test_pendings_classify.py`, `test_pendings_taxonomy.py`, `test_pendings_raices_de_eje.py`). Los registros históricos (CHANGELOG, Change MD) no se reescriben.
- Fuera de alcance del detector: `getattr(p, "as_uri")()` y los alias de la función.

## [8.21.0] - 2026-12-22

> **Minor**: los pendientes tienen una tercera causa de archivado, `resolved-by-req` («resuelto por su REQ»), y al cerrar el REQ Claude propone archivar con ella, con OK del dev, los pendientes que el REQ resolvió. Antes, un pendiente cerrado por el trabajo que pedía quedaba como `resolved-otherwise` («resuelto de otra forma»), que dice lo contrario, y las dos clases se mezclaban en cualquier medición.
>
> Cambio de **fuerza normativa** declarado (ver `methodology/principles.md` § "Declarar (nunca Patch)"). Minor: no rompe imports ni retira reglas.

### Added
- `hooks/lib/pendings.py`: la causa `resolved-by-req` en `_OBSOLETE_CAUSES`; `PD archive <id> resolved-by-req "<REQ>"`.
- `workflow/logbook.md` § "Ciclo de vida", fila «Cierre del REQ»: al cerrar el REQ, Claude le propone al dev los pendientes que el REQ resolvió —de los que su Change MD cita en `### Entra`— y que no están ligados al work, y con su OK los archiva con `resolved-by-req`, citando el REQ.
- `tooling/pendings.md` § "Traducción de enums (DB inglés → presentación español)": la traducción de la causa nueva y cuándo va cada causa.

### Changed
- `process/delivery.md` § "Cierre del requerimiento", paso 1: remite a la regla nueva de la fila «Cierre del REQ».
- `hooks/lib/pendings.py`, `on_work_archived`: el cierre de un work de modo `req` con `req_slug` deja sus pendientes con `resolved-by-req` y la nota `[auto] work N (REQ <req_slug>) archivado -> obsoleto (resolved-by-req)`; uno de modo `exploratory` (sin REQ), o de modo `req` sin `req_slug`, sigue con `resolved-otherwise`. Hoy ningún código escribe `work_ref`, así que este cambio queda latente.
- `hooks/lib/pendings.py`, `PD archive`: una causa inválida responde JSON `{"ok": false, "error", "validas"}` y un id inválido `{"ok": false, "error"}`, en stdout y sin abrir la base; antes la excepción salía por stderr con stdout vacío y código 0. El texto de uso se arma con las causas válidas.
- `skills/pendings-review/SKILL.md` y `agents/pendings-recommender.md`: traducen y proponen la causa nueva cuando lo resolvió un REQ que lo tenía en su alcance (`### Entra` de su Change MD); el skill da el archivado por hecho solo si la salida dice `archive OK`.

### Notas
- Fuerza normativa: la regla de la fila «Cierre del REQ» de `workflow/logbook.md` es nueva (agrega una obligación al cierre).
- El histórico no se reclasifica: los `resolved-otherwise` que ya existen vienen de archivados manuales sin marca que distinga las dos clases.
- Sin paso de base: la columna no tiene `CHECK`. El comentario de `hooks/logbook-schema.sql` sigue nombrando dos causas porque el esquema inicial no se edita; la fuente de las causas válidas es `_OBSOLETE_CAUSES` en `hooks/lib/pendings.py`.
- Al reanudar una sesión pausada, el pendiente se sigue archivando como `resolved-otherwise` (`workflow/pendings.md`): reanudar no es que un REQ lo resolviera.

## [8.20.0] - 2026-12-21

> **Minor**: los gates de subagente de Fase 4 y Fase 7 tienen un corte por convergencia. Cuando una pasada sobre el diff entero del entregable no trae hallazgos de fondo sobre el entregable, el rol principal no lanza otra por su cuenta: si nada queda abierto, el gate cierra; si queda algo, le presenta al dev la convergencia por pasada y le ofrece cerrar con los residuos anotados o seguir. Origen: un gate de cierre que corrió 19 pasadas, las últimas sin hallazgos de fondo sobre el entregable, porque la condición de paso re-revisaba cada corrección hasta llegar a cero. También entran dos precisiones: el manifiesto del plugin en las listas de gobernanza y el frontmatter de las plantillas de memoria.
>
> Cambio de **fuerza normativa** declarado (ver `methodology/principles.md` § "Declarar (nunca Patch)"). Minor: no rompe imports ni retira reglas.

### Added
- `process/execution.md` § "Cierre de Fase 4 (gate de subagente)": **«Corte por convergencia»**. El gate sigue sin tope de pasadas. Es de fondo el hallazgo cuya corrección cambia lo que un artefacto hace, obliga o afirma; el resto es de redacción. La marca la pone el revisor, y si el rol principal la cambia lo dice en la convergencia, con su motivo. El corte lo dispara solo el entregable: los hallazgos de fondo sobre el registro, el changelog o la evidencia van como residuos, junto con lo demás que esa pasada dejó abierto. Si la pasada no deja nada abierto, o todo se cierra como corrección menor, el gate cierra sin menú. Una fila sin resolver del `context-completeness-reviewer` no va entre los residuos: mantiene su bloqueo. Los residuos con los que el dev cierra quedan en el registro como «descartado con OK del dev», y el que amerita seguimiento queda además como pendiente.
- `process/execution.md`, misma sección: **«Diff entero antes de cerrar»**. Una re-revisión puede acotarse a las correcciones de la pasada anterior, pero el gate cierra solo si su última pasada fue sobre el diff entero del entregable. «Condición de paso» lo nombra.
- `process/delivery.md` § "Pre-ejecución de Fase 7 (gate de subagente)": las dos reglas rigen igual sobre el artefacto final y su ambiente destino.
- `process/plan-review.md` § "Nota de alcance": en los gates de Fase 4 y Fase 7, el briefing le pide al revisor marcar cada hallazgo como de fondo o de redacción.

### Changed
- `process/version-control.md` § "Commit local en Fase 4 — concretización git" y § "Flujo al cerrar REQ", `process/change-control-gate.md` y `profiles/skill-authoring/deployment.md` § "Commit y push": las listas de artefactos de gobernanza y de cierre nombran el manifiesto que repite la versión (en el repo de Neb, `version` de `.claude-plugin/plugin.json`). El guion `bootstrap/bump-version.sh` y el gate 5 del pre-push ya lo trataban así.
- `templates/active-req.md.template` y `templates/project-memory.md.template`: el frontmatter lleva `metadata:` con `type: project` anidado, como lo pide la guía de memoria de Claude Code (vista en 2.1.352, app de escritorio). Las plantillas no dependen de que la plataforma lea `type`. Los archivos de memoria que ya existen no cambian.

### Notas
- Fuerza normativa: los gates de Fase 4 y Fase 7 cierran solo si su última pasada fue sobre el diff entero del entregable (en Fase 7, sobre el artefacto final entero y su ambiente destino) (endurece; alcanza a la condición 2 de la confirmación autónoma, que cita la condición de paso); el rol principal no lanza otra pasada por su cuenta tras una pasada sobre el diff entero sin hallazgos de fondo sobre el entregable (relaja).
- Fuerza normativa: `process/version-control.md` § "Commit local en Fase 4 — concretización git" saca del gate de confirmación el campo `version` de `.claude-plugin/plugin.json`; cualquier otra edición de ese archivo sigue bajo el gate.
- No hay corte equivalente para las re-revisiones del plan en Fase 3.

## [8.19.1] - 2026-12-10

> **Patch**: aclara un hecho de la plataforma, sin regla nueva. Un skill o un agente puede vivir en la carpeta personal o en un plugin, y el de un plugin se nombra `<plugin>:<nombre>`. Ese plugin puede ser el del núcleo o el de un adoptante cargado en sitio, como plugin de directorio de skills o con `--plugin-dir`. Origen: un adoptante pasó sus skills y agentes de copias en `~/.claude/` a un plugin de directorio de skills, y el diagnóstico del núcleo solo buscaba en la carpeta personal.

### Changed
- `methodology/skills.md` § "¿Qué es un skill?" y el glosario de `profiles/skill-authoring/index.md`: un skill puede ser personal (`~/.claude/skills/<nombre>/`) o de un plugin (`<plugin>:<nombre>`).
- `profiles/skill-authoring/troubleshooting.md` § "Skill no aparece en `/skills`": el diagnóstico revisa los dos lugares. Para un skill de plugin, revisa que el plugin esté cargado y, si es de directorio de skills, que el enlace no esté roto. Un skill de un plugin de directorio de skills editado rige desde la sesión siguiente. En § "Drift: contenido autogenerado desactualizado", el guion de regeneración se corre desde la carpeta del skill: la personal o la fuente versionada del plugin. También se corrige la numeración del diagnóstico.
- `methodology/roles-catalog.md` § "Code Reviewer": un agente personal o de otro plugin con el mismo nombre (p. ej., `<plugin>:code-reviewer`) es otro.

### Added
- `methodology/platform-assumptions.md`: supuesto **R41**. Un plugin de directorio de skills (`<config>/skills/<plugin>/`, también por enlace o junction) carga en sitio como `<plugin>@skills-dir`, con prefijo, hook `SessionStart` y `${CLAUDE_SKILL_DIR}` en la ruta del enlace. El cuerpo de un `SKILL.md` de ese plugin no se relee al invocarlo. En Windows, los skills y agentes personales salen de la carpeta `.claude` del perfil de Windows del usuario aunque `HOME`, `USERPROFILE` y `CLAUDE_CONFIG_DIR` apunten a otra. Verificado en 2.1.337 con `claude -p` en Windows; Linux y macOS, sin verificar.

## [8.19.0] - 2026-12-10

> **Minor**: el núcleo tiene revisor de código propio. Code Reviewer pasa de `persona` a subagente (`neb:code-reviewer`). En `self-applied` y `profile-authoring` se despacha en plan-review (Fase 3) y en el gate de cierre (Fase 4) cuando el plan o el entregable toca código, y en `self-applied` también al revisar un PR entrante cuyo diff toca código. Origen: el rol ya se usaba como agente externo en 7 REQs de `self-applied`, y la retroalimentación del REQ de 8.18.0 encontró los defectos altos de código hasta el gate de cierre, con el código ya escrito.
>
> Cambio de **fuerza normativa** declarado (ver `methodology/principles.md` § "Declarar (nunca Patch)"). Minor: no rompe imports. Agrega un revisor obligatorio condicionado en `self-applied` y `profile-authoring` (Fases 3 y 4).

### Added
- `agents/code-reviewer.md`: subagente Code Reviewer, con prompt genérico. Aplica el foco de `methodology/roles-catalog.md` § "Code Reviewer" y las convenciones de código que nombra el `roles.md` del profile activo.

### Changed
- `methodology/roles-catalog.md` § "Code Reviewer": dos sub-focos. **Rutas de falla**: en código que corre sin que el dev lo mire, cada paso con efecto (lanzar un proceso, escribir o leer estado persistido, llamar a un comando externo, depender de algo que otro proceso puede cambiar) tiene dicho qué pasa si falla o cambia a la mitad. **Falso verde**: pruebas que pasan por el entorno del arnés o sin ejercitar lo que afirman. En la tabla "Resumen de roles", Code Reviewer pasa a **subagente**.
- `profiles/self-applied/roles.md`: sección «Code Reviewer» con el indicador «toca código» y las convenciones de código que aplica. Cuenta como código:
  - todo lo que no es `.md` bajo `hooks/`, `bootstrap/`, `migrations/` o `skills/<x>/`, pruebas incluidas;
  - los prompts `migrations/<X.Y.Z>.md` y `commands/*.md`;
  - `templates/*.json.template`.

  También cambian la tabla "Subagentes por fase" (Fases 3 y 4) y el párrafo «Aporte por pull request».
- `profiles/profile-authoring/roles.md` (sección «Code Reviewer» y tabla) y `process/roles-invocation.md` (tabla "Default por profile", detección en `self-applied` y matriz de cobertura): el Code Reviewer, con la misma condición.
- `profiles/self-applied/index.md`, `profiles/self-applied/deployment.md` § "Validación" y `methodology/profiles.md`: ya no describen `self-applied` como markdown puro sin revisor de código.

## [8.18.0] - 2026-12-10

> **Minor**: Neb mantiene al día el clon del espacio de trabajo (`NEB_WORKSPACE`) al iniciar sesión, sin que el dev corra `git pull` (REQ `neb-workspace-al-dia-al-arrancar`). **Al actualizar**: viene encendido. Desde la primera sesión, una entrada de `SessionStart` lanza en segundo plano un `git fetch` de la rama actual y un `git merge --ff-only`; esa primera sesión lo presenta y dice cómo apagarlo. Lo que llega rige desde la sesión siguiente, que recibe el aviso. Los hooks de git del clon corren, como en un `git pull` manual: quien puede escribir en el remoto del espacio de trabajo puede cambiar las instrucciones y correr código en la máquina de cada dev, así que conviene proteger esa rama. Se apaga por dev con `py "$NEB_SRC/hooks/lib/neb_paths.py" set workspace.sync.enabled false`. Un clon con cambios locales que chocan, divergido o sin upstream no se toca y Claude avisa una vez; a media operación (un merge o un rebase sin terminar) se reintenta en la siguiente sesión, sin aviso.

### Added
- `bootstrap/neb-workspace-sync.py` y `hooks/lib/workspace_sync.py`: la entrada `al-iniciar` (matchers `startup` y `clear` de `hooks/hooks.json`, tope de 15 s) no toca la red; emite la presentación y los avisos pendientes y lanza un proceso desacoplado, el *worker*. El worker espera 5 s, toma un candado, clasifica el clon, hace `git fetch` de la rama actual contra su upstream configurado (sin tags ni submódulos, tope de 30 s) y, si el clon solo va atrás, `git merge --ff-only`. No cambia de rama, no hace rebase ni merge con commit y no descarta nada local. Sin preguntas de credenciales: una que pediría interacción hace fallar el `fetch`. El ejecutable de git se busca solo en las carpetas absolutas de `PATH`.
- Avisos para el contexto de Claude, con conteos, hashes y banderas, nunca nombres de archivo, de rama ni mensajes de commit: la presentación; el avance (cuántos commits, y si cambió la huella del arranque o no se pudo comparar, si llegaron un `CLAUDE.md` o `.md` bajo `skills/`, `agents/`, `commands/` o `.claude/`, o archivos que no son `.md`); y el bloqueo (`no-raiz`, `sin-upstream`, `choca`, `divergido`, o siete días seguidos de `fetch` fallido), una vez mientras el bloqueo sea el mismo (el estado y su commit remoto o su rama).
- `tooling/workspace-sync.md`: qué hace, estados, avisos, cómo apagarlo, seguridad, lo que no hace y límites conocidos. Entrada 8 de `tooling/index.md`.
- `hooks/lib/neb_paths.py` y `tooling/config.md`: sección `workspace` de `config.json`, con `workspace.sync.enabled` (por omisión `true`), y la carpeta de estado `state/workspace-sync/`.
- `methodology/platform-assumptions.md`: supuesto R40. Un proceso desacoplado que lanza una entrada de `SessionStart` sobrevive a la entrada y al fin de la sesión. Verificado en 2.1.337 con `claude -p` en Windows; sin verificar con el matcher `clear`, en macOS y Linux, en una sesión interactiva de la app de escritorio y ante el cierre forzado de la app.
- `hooks/tests/test_workspace_sync.py`: pruebas del worker, la entrada, el candado, el estado, la línea de comandos y la configuración.

### Changed
- **Cambia fuerza normativa (relaja)**: `INSTALL.md` § "Reglas al seguir este archivo": la sincronización del espacio de trabajo que Neb hace sola al iniciar sesión no es una de las acciones que piden menú (instalar, actualizar, clonar, `git pull`…). El `git pull` que corre el agente a pedido conserva su menú.
- `workflow/memory.md` § "Memoria del equipo", «Lectura»: los lugares que viven en el espacio de trabajo llegan al clon de cada dev sin `git pull` manual; un lugar en otro repo se actualiza como diga el addendum del overlay.
- `hooks/README.md`, `docs/how-it-works.md` y `docs/user-guide.md`: describen la entrada nueva. `methodology/platform-assumptions.md`: R1, R31 y R37 la nombran entre sus consumidores.

## [8.17.0] - 2026-12-09

> **Minor**: consultar producción o un sistema compartido deja de pedir autorización; el gate queda para lo que los modifica (REQ `neb-gate-consulta-sin-ok`). **Al actualizar**: Claude consulta un ambiente a su alcance sin preguntar y reporta qué consultó. Un adoptante que quiera seguir autorizando esas consultas lo declara en su overlay, en un profile o en su `personal/<usuario>.md`, que pueden estrechar la regla.

### Changed
- **Cambia fuerza normativa (relaja)**: `general/communication.md` § "Qué dispara un gate": la propiedad «tocante a sistemas compartidos o producción» pasa a «una modificación a un sistema compartido o a producción». Consultarlos sin cambiar sus datos ni su configuración no dispara gate por esa propiedad; una consulta que cae en otra propiedad (difícil de revertir, destructiva) conserva su gate. El paréntesis del gate de alto impacto en § "Elecciones: menú de selección" sigue la misma redacción.
- **Cambia fuerza normativa (endurece)**: `general/communication.md` § "Elecciones: menú de selección", «Opciones ancladas al estado real»: la premisa que se resuelve consultando un ambiente sin modificarlo la verifica quien arma el menú **antes** de ofrecerlo, igual que con las fuentes locales. La opción «Claude verifica X primero» queda para la verificación que exige modificar un ambiente, ejecutar o reproducir el entregable, acudir a terceros o input que solo el dev tiene.

## [8.16.0] - 2026-12-09

> **Minor**: memoria del equipo. Un adoptante declara en su overlay los lugares versionados donde vive el conocimiento durable que le sirve a todos sus devs, y Claude los mantiene sin pedir OK, con commit y push solo de `.md` (REQ `neb-memoria-del-equipo`). **Al actualizar**: sin la declaración del overlay cambian dos cosas. Claude mantiene tu memoria personal sin pedir OK, y una autorización o excepción a un gate guardada en la memoria vale solo si cita la indicación expresa del dev y su fecha: si tu memoria declara autonomía por proyecto sin citarlas, agrégalas. Para declarar la memoria del equipo, el overlay agrega un addendum de `workflow/memory.md` y su espejo en el arranque, que lleva completo el momento de la regla 1.

### Added
- `workflow/memory.md` § "Memoria del equipo": punto de customización (promesa 5) que declara solo el overlay —los lugares, qué va a cada uno, qué fuentes acepta y qué excluye, lo que no es lugar y los gates que conserva— y la regla de proceso con la que Claude la mantiene: el momento (cada vez que guardaría un dato durable, también si el dev pidió otra cosa o solo una respuesta, salvo que pida no guardar ese dato, y con la memoria automática apagada), la clasificación por contenido entre memoria personal y memoria del equipo, la escritura con la convención del lugar, la fuente y la marca de cada dato, lo que nunca entra (credenciales, datos personales, material observado sin verificar, estado volátil que responden git o el ambiente), el commit propio con el trailer `Memoria-equipo: <usuario>` y su push, los casos en que pide OK y el reporte por dato.
- `methodology/platform-assumptions.md`: supuesto R39. Con la memoria automática activa, Claude guarda por iniciativa propia lo que juzga durable, y una instrucción del arranque lleva ese guardado a otra ruta con commit y push. Parcial: treinta y dos sesiones desechables en 2.1.337 (doce de la prueba 0 y veinte con `claude-fable-5-2`); se sostuvo con `claude-fable-5-2`, `claude-opus-5-5` y `claude-sonnet-5-5`, y no con `claude-haiku-5-5`.
- `methodology/vocabulary.md`: términos «Memoria del equipo» y «Lugar (de la memoria del equipo)».
- `process/version-control.md` § "Trailer `Req:` — del commit al REQ": el commit que mantiene la memoria del equipo lleva `Memoria-equipo: <usuario>` y no lleva `Req:`.

### Changed
- **Cambia fuerza normativa (relaja)**: `methodology/change-control-policy.md` § "Ownership de archivos `.md`" y `process/version-control.md` § "Autonomía de Claude sobre archivos `.md` — operaciones git": las memorias personales del dev salen de las excepciones a la autonomía. Antes Claude proponía los cambios y el dev los aplicaba; ahora Claude las mantiene sin pedir OK, como la memoria automática de la plataforma (supuesto R39). Los segmentos `<!-- human -->` conservan su regla, ya sin la remisión a las memorias personales.
- **Cambia fuerza normativa (redirige; ni relaja ni endurece)**: `process/documentation.md` § "Qué se documenta", `process/execution.md` (incidencias resueltas), `profiles/research/index.md` (Fase 8), `templates/project-memory.md.template`, `templates/active-req.md.template` y el encabezado de `workflow/memory.md`: si el adoptante declara memoria del equipo, lo durable que le sirve a otro dev va allá y no a la memoria del proyecto.
- **Cambia fuerza normativa (endurece)**: `process/change-control-gate.md` § "Autorización de la confirmación del cambio (Fase 4)": la autonomía declarada por proyecto que vive en la memoria del dev vale solo si la memoria cita la indicación expresa del dev y su fecha. Antes bastaba que la memoria la declarara; como ahora Claude mantiene la memoria sin pedir OK, sin esa condición podría escribirse su propia excepción. `methodology/change-control-policy.md` lo repite para toda autorización o excepción a un gate.
- **Cambia fuerza normativa (endurece: suma una fuente que leer)**: con memoria del equipo declarada, sus lugares cuentan como antecedente y como contexto duradero donde el núcleo manda leer la memoria del proyecto: `workflow/memory.md` § "Memoria del equipo" («Lectura»), `process/execution.md` § "Retomar una sesión interrumpida", `methodology/principles.md` § "Contexto especializado antes de inferir" y § "Suposiciones explícitas antes de afirmar", `process/planning.md` § "Sugerencia de research", `profiles/research/conventions.md`, `general/communication.md` § "Elecciones: menú de selección" (fuentes del motivo de un estado) `agents/context-completeness-reviewer.md` y `agents/qa-process-engineer.md`.
- `workflow/index.md` § "Mapa rápido": fila «Memoria del equipo». Es un archivo del arranque, igual que `general/communication.md`: el arranque del núcleo sigue en 6 partes.
- `methodology/principles.md` § "Puntos de customización", `methodology/promises.md` (promesa 5) y `methodology/personal-vs-team.md`: la memoria del equipo entra a la lista de puntos de customización, con la marca de que la declara solo el overlay y de que lo personal solo la estrecha o agrega.

## [8.15.0] - 2026-12-08

> **Minor**: regla nueva para el índice de la memoria (`MEMORY.md`): sin estado vivo del REQ en la línea, cada REQ activo alcanzable y líneas agrupadas de hasta 200 puntos de código (REQ `neb-indice-memoria-sin-estado`). **Al actualizar**: nada que hacer; la regla rige al escribir el índice, y un índice que hoy trae estado se recorta cuando el dev lo pida.

### Added
- `workflow/memory.md` § "Índice (`MEMORY.md`)": la línea dice qué hay en el archivo y cuándo abrirlo, sin el estado vivo del REQ (rige también para la `description` del frontmatter); un aviso vigente (riesgo abierto, prohibición o vencimiento futuro) sí va en la línea. Cada `active_*.md` tiene su enlace en el índice o en un archivo del proyecto que el índice enlaza. Una línea puede agrupar los enlaces de un proyecto o tema y ninguna pasa de 200 puntos de código.
- `methodology/platform-assumptions.md`: supuesto R38. Claude Code carga `MEMORY.md` al arrancar hasta 200 líneas o 25,000 unidades UTF-16 y no carga los archivos enlazados; avisa al cargar solo si cortó, y al editar el índice con Edit o Write desde el 80 % de cualquiera de los dos topes.

### Changed
- `workflow/memory.md`: el encabezado dice que al arrancar Claude carga solo el índice; al cerrar un REQ, su enlace sale del índice o del archivo que lo enlaza, junto con el `active_*.md`; § "Path" remite a la sección nueva; § "Cuándo crear / actualizar" dice qué se hace en el índice en cada caso.
- `templates/active-req.md.template`: la `description` pide de qué trata el REQ, sin estado vivo del REQ, y la nota de cierre incluye quitar el enlace del índice o del archivo que lo enlaza.
- `workflow/index.md`: la fila «MEMORY.md (índice)» resume la regla y cita el supuesto R38. Es un archivo del arranque: suma 176 caracteres y el arranque del núcleo pasa de 5 a 6 partes.

## [8.14.0] - 2026-12-08

> **Minor**: el cierre va antes o después de la entrega final según cómo entrega el profile, y un solo OK del dev autoriza entregar y cerrar; Claude cierra al verificar la evidencia de la entrega (REQ `neb-cierre-orden-y-un-solo-ok`). **Al actualizar**: nada que hacer.

### Changed
- `process/delivery.md` § "Cierre del requerimiento": decía «Antes de la entrega final», contra el ENUM (`Cerrado` = entrega final confirmada). Ahora el momento depende de la entrega: con push único (el push del repo que guarda el registro), `Cerrado` viaja en ese push y vale cuando `git ls-remote` muestra el SHA; con entrega aparte (deploy, cliente, push de otro repo), el cierre va después, con la evidencia de la entrega; sin entrega, por el criterio del profile. El gate de Fase 7 queda cerrado antes de la pregunta.
- `process/delivery.md` § "Cierre del requerimiento", paso 4, viñeta nueva «Un solo OK para entregar y cerrar»: la pregunta de cierre va junto con la autorización de la entrega final (con push único, autoriza también el push del entregable). Si falta evidencia, Claude anota la parte de cierre del OK en «Entregas › Final (Aprobación)» del registro, la entrega y cierra cuando la evidencia cumple el plan de pruebas, también en otra sesión; la autorización de la entrega no se reutiliza, y donde el push del registro es una entrega, ese push pide su OK. Una falla tras la entrega o una corrección no menor anula el OK. En complejidad alta, el OK cubre la entrega y no el cierre. Un push único fallido se reintenta bajo el mismo OK solo tras una corrección menor o la regeneración del CHANGELOG. El paso 6 aplica solo con push único.
- `process/delivery.md` § "Transiciones especiales de estado": nueva «Falla tras la entrega final» → `En progreso`.
- `methodology/done-criteria.md` § "Confirmación post-entrega": el OK con evidencia de la entrega final (en prueba = producción, la de la validación) cuenta como señal y confirmación; el punto 2 ya no dice «sin señal, Claude cierra»: el seguimiento diferido nace cuando el dev decide cerrar sin evidencia; el punto 3 pide la confirmación con la evidencia a la vista (el OK que autorizó la entrega no la cubre) y dice «seguimiento diferido» en vez de «cierre diferido».
- `methodology/vocabulary.md` § "Estados del requerimiento": `Cerrado` = entrega final verificada con evidencia y OK del dev (o aprobación del receptor; o, por decisión del dev, con seguimiento diferido), fase «7 (al final)»; decía «post 8/9», pero el cierre precede a la Fase 8.
- `process/version-control.md` § "Push": los profiles de proceso cierran de inmediato, antes o después de la entrega según `delivery.md` (antes decía «tras validación y cierre»).
- `workflow/changes.md` § "Ciclo de vida del draft": la fila Cierre distingue el push único (mismo commit que el entregable) de la entrega aparte (commit `docs:` posterior con la evidencia).
- `workflow/pendings.md` § "Cuándo Claude lo escribe / lee": el enlace del alta al cerrar sin confirmación de prod apunta a `done-criteria.md` § "Confirmación post-entrega".
- `templates/change.md.template` y `process/improvement.md`: el Reporte de cierre se completa y presenta al cerrar (final de Fase 7), antes de la pregunta de cierre.
- `process/delivery.md` § "Cierre del requerimiento", paso 5: el push del registro al cerrar es autónomo salvo donde ese push es por sí mismo una entrega del profile; ahí sigue el gate de esa entrega.
- `workflow/changes.md` § "Ciclo de vida del draft": tras un push único fallido, `**Commits:**` lista los hashes previos y termina en «esta confirmación»; la complejidad alta con push único también cierra en un commit posterior.
- `methodology/done-criteria.md`: el pendiente del seguimiento diferido dice «aprobado en la entrega final» (decía «ambiente final»).

## [8.13.0] - 2026-12-08

> **Minor**: si Claude ya midió los flujos del plan de pruebas, la pregunta de cierre lleva esa evidencia y el OK del dev a esa pregunta cumple «Validación superada»; Claude no pide una validación aparte (REQ `neb-cierre-sin-validacion-adicional`). **Al actualizar**: nada que hacer.

### Changed
- `process/phase-transitions.md` § "Gates de cola" (arranque): la cláusula **Cierre** decía «sin validación del dev», más estricta que la regla que espeja (`methodology/done-criteria.md` § "Obligatorios": «usuario o Claude confirmó»). Ahora pide el OK del dev a la pregunta de cierre (o el criterio del profile, como la aprobación del receptor) y dice que, con los flujos medidos, la pregunta lleva la evidencia y Claude no pide otra validación.
- `process/delivery.md` § "Cierre del requerimiento", paso 4: la pregunta de cierre lleva «Evidencia: <flujo del plan de pruebas → dato medido>»; en profiles de proceso, el resultado del mecanismo verificable de su profile; en ciclo de revisión con el cliente, la aprobación del receptor; en validación implícita, el cambio que el dev revisa en contexto. Si falta medir un flujo, Claude no pregunta por el cierre: dice cuál falta y lo mide, o pide al dev que lo pruebe. El OK a la pregunta con evidencia cumple «Validación superada»; el dev puede responder que no y probar por su cuenta.
- `methodology/done-criteria.md` § "Confirmación post-entrega": el OK a la pregunta de cierre con evidencia cuenta como la señal positiva (punto 1) y como la confirmación explícita de complejidad alta (punto 3).
- `methodology/vocabulary.md` § "Tipos de validación": en **Con ambiente de revisión**, el usuario valida el flujo principal o delega en Claude la medición contra el plan de pruebas (ya lo admitía `process/delivery.md` § "Validación").
- `process/execution.md` § "Retomar una sesión interrumpida": el ejemplo de reanudación ya no pregunta «¿Validaste el flujo principal?», sino «¿Ya lo probaste? Si no, Claude lo mide.».

## [8.12.0] - 2026-12-07

> **Minor**: el recorrido `/wakeup` cierra con una mención única de la estrella de GitHub cuando montó o conectó el espacio de trabajo, y el `README.md` la menciona al pie (REQ `neb-mencion-estrella-wakeup-readme`). **Al actualizar**: nada que hacer.

### Added
- `skills/wakeup/SKILL.md` § "4. Cierre" (skill `wakeup` 1.2.0): si en esa corrida `setup-workspace.sh` montó o conectó con éxito el espacio de trabajo, el cierre termina con una línea que dice que Neb es de código abierto y que una estrella en el repo ayuda a que otros desarrolladores lo encuentren. Va sin pregunta ni menú, y Claude no marca la estrella por el usuario ni ofrece hacerlo. Con el espacio de trabajo ya conectado, o si el usuario sale antes de montar o conectar, la línea no va. El arranque no cambia: la mención no viaja en el hook `SessionStart`.
- `README.md`: una línea al pie con el enlace al repo, fuera del bloque `<!-- human -->`.
- `skills/wakeup/validation-prompts.md`: sección "Comportamiento del cierre" con cinco casos (montó, conectó uno detectado, ya conectado, salió antes, conectó uno del barrido de `$HOME`) y la tabla "Registro de resultados" que pide `profiles/skill-authoring/deployment.md`, con los resultados de esta versión.

### Changed
- `commands/wakeup.md`: lleva el espejo de la línea de cierre, con la misma condición y la misma restricción, y su instrucción «no lo dupliques acá» exceptúa esa línea. Quien cambie el literal lo cambia en los dos archivos (`skills/wakeup/SKILL.md` lo dice).
- `skills/README.md`: fila `wakeup` a 1.2.0 (2026-12-07).

## [8.11.0] - 2026-12-06

> **Minor**: el lanzador `py` (como `py -3`) entra en la cadena de intérpretes de los hooks, un arranque que falla lo avisa en la sesión, Neb abre su base en una ruta UNC o con prefijo `\\?\`, `/neb-usage` costea Claude Fable 5.2, los guiones de versión escriben LF en Windows y la checklist de profile deja de pedir filas en tablas que no existen; un supuesto de plataforma nuevo (R37) (REQ `neb-interprete-py-y-parches-de-codigo`). **Al actualizar**: nada que hacer. Baja un requisito de instalación: Python ya no tiene que estar como `python` o `python3`; el lanzador `py` cuenta (`INSTALL.md`).

### Added
- `methodology/platform-assumptions.md` R37: cómo trata Claude Code el código de salida de un hook. Con 0, Claude no ve el stderr. Con 2, `UserPromptSubmit` bloquea el prompt, `Stop` impide que el turno termine, `PreCompact` impide la compactación y `PostToolUse` le pasa el stderr a Claude, salvo que en `Stop` y en el `UserPromptSubmit` de un plugin un 2 con `can't open` cuenta como guion ausente. Otro código distinto de 0 no bloquea, y Claude no ve su stderr, salvo tras un `/compact`: la salida del comando, con el fallo de un `PreCompact` que no bloqueó, le llega a Claude en el turno siguiente. De ella dependen el `|| exit 1` de las entradas con gate, el aviso de `run` y el rastro de `_log`. Parcial: probada en 2.1.337 en Windows (`claude -p`, plugin por `--plugin-dir`) en `SessionStart`, `UserPromptSubmit`, `Stop`, `PostToolUse` y `PreCompact`; solo por la documentación de Claude Code, el 2 y el 1 en `SessionStart`, `SessionEnd` y `Notification`, el stderr con 0 en `SessionEnd` y `Notification`, `onFailure` y las condiciones exactas del guion ausente; sin verificar, la compactación automática, la app de escritorio interactiva y otros sistemas operativos.

### Changed
- `hooks/hooks.json`: las 45 entradas pasan de `python … || python3 …` a `python … || python3 … || py -3 …`, con los mismos argumentos en los tres lados. En un Windows que solo tiene el lanzador `py` (donde `python` y `python3` son el alias de la Microsoft Store, que sale con error sin correr nada), el arranque y los hooks opcionales ya corren. Va con `-3` porque, sin versión, el lanzador lee el shebang `#!/usr/bin/env python3` de los guiones y, desde 3.11, busca `python3` en el `PATH`: los lanzadores 3.11.0–3.11.7 y 3.12.0–3.12.1 lanzan ese mismo alias en vez de descartarlo, y con un `python3.exe` real pero inútil en el `PATH` todo lanzador de 3.11 en adelante vuelve a correr el que acaba de fallar en el lado `python3`. Con `python` útil nada cambia: un lado corre solo si el anterior salió con código distinto de 0. Las 7 entradas con gate cierran la cadena con `|| exit 1`: si ningún lado corre el guion, salen con 1, un error que no bloquea y cuyo stderr Claude no ve (salvo tras un `/compact`, cuya salida trae el fallo y le llega a Claude en el turno siguiente), y no con el 2 que deja `py -3` cuando arranca y no encuentra el guion, que impide la compactación en `PreCompact` (la entrada de `logbook-sync`) y le pasa a Claude el error del intérprete en `PostToolUse` (la de `save-approved-plan`). En `Stop` y en el `UserPromptSubmit` de un plugin, Claude Code ya tomaba ese 2 como guion ausente (supuesto R37).
- `bootstrap/neb-bootstrap-context.py`: el `__main__` llama a `run`, que sale con 0 ante una excepción no atrapada en modo hook, como `neb-hook.py` y `neb-migrate.py al-iniciar`, y deja una línea en stderr. Con código distinto de 0, la cadena volvería a correr el arranque con el intérprete siguiente. Con salida 0 Claude no ve el stderr (supuesto R37), así que la parte 1 (fuera de la subsesión interna del corrector) emite además un aviso de entorno con el tipo y el mensaje de la excepción, para que Claude le diga al dev en su primera respuesta que el arranque no se inyectó. El mensaje escapa los sustitutos sueltos (de una ruta que no está en UTF-8), que borraban el aviso y la línea de stderr. Si no se puede cargar `assemble-startup.py`, la falla también llega a `run`: antes `main` emitía solo un comentario HTML, sin aviso. `--check-size` (gate 6 del pre-push) conserva su salida de error.
- `methodology/platform-assumptions.md` R31: el envoltorio de tres intérpretes, `run` entre sus consumidores, y verificado en 2.1.337 (`claude -p`, plugin por `--plugin-dir`, con la sesión viva pasado el primer lado) que el `timeout` mata también al `python` del envoltorio y que el lado siguiente no corre; ese punto sale de «Sin verificar», donde quedan el matcher `clear` y la app de escritorio interactiva.
- `methodology/platform-assumptions.md` R1, «Cómo probarlo»: ya no dice que la compactación no corre en `claude -p` (corre: manual, R22 y R37; automática, R23); queda sin verificar si ahí dispara el `SessionStart` con matcher `compact`, y `/clear` en `-p`.
- `INSTALL.md` (la verificación de Python, que suma `py -3 -c`, salta un Python 2 y muestra la versión, y el ejemplo de lectura de JSON con el intérprete que responda), `hooks/README.md` (la cadena, por qué `-3`, el `|| exit 1` y el aviso de un arranque que falla), `tooling/migrations.md` § "Dónde corre" y § "Requisitos del intérprete", `tooling/logbook.md` y `tooling/prompt-preprocessing.md` (sin Python, la entrada del plugin sale con 1), y los comentarios de `bootstrap/neb-migrate.py` y `hooks/neb-hook.py`: la cadena de tres. El comentario de `_log` (`hooks/neb-hook.py`) y el docstring de `run` dicen, con R37, que con salida 0 Claude no ve el stderr.

### Fixed
- `_migrations.sqlite_uri` arma la URI `file:` de una base, con la autoridad vacía (`file://` y la ruta). En Windows quita el prefijo `\\?\` o `\\?\UNC\` (en mayúsculas o en minúsculas, como lo deja `normcase`): una ruta UNC queda `file:////servidor/…` y una con letra de unidad, `file:///C:/…`. En macOS y Linux, `file:///…`, la forma que daba `Path.as_uri()`. Escapa la ruta con `quote` sobre `os.fsencode`, como `as_uri()`. La usan `_migrations.open_readonly`, la reparación del paso 3 del arranque (`mode=rw`) y la revisión del respaldo declarado de una migración guiada (`_guided`, `mode=ro&immutable=1`). Con `Path.as_uri()` una ruta UNC daba `file://localhost/c%24/…` y una con prefijo `\\?\`, `file://%3F/…`, y SQLite no abría ninguna de las dos (`PD-1014`). Las migraciones cerradas 7.3.0 y 7.4.0 no cambian: su detección sigue armando la URI con `Path.as_uri()` y, con la base en una ruta UNC o con prefijo `\\?\`, no la abre y el paso queda como si no hubiera nada que hacer, sin aviso. Así, `7.3.0:vacuum-neb-db`, que se revisa en cada inicio de sesión, nunca compacta esa base, y `7.4.0:compas-tema-proyecto` no cambia `proyecto` en «Temas:» de `compas.md`.
- `hooks/pricing.yml`: precio de `claude-fable-5-2` (entrada 8.00, salida 40.00, escritura de caché 10.00 y 16.00, lectura 0.20), y lectura de caché de `claude-sonnet-5-5` a 0.10, no 0.20. Fuente: tabla de modelos del skill `claude-api` (cacheada 2026-11-03). Con eso, el total de `/neb-usage` de una sesión con Fable 5.2 deja de ser parcial (`PD-1065`).
- `bootstrap/assemble-changelog.py` y `bootstrap/bump-version.sh` escriben `CHANGELOG.md` y `.claude-plugin/plugin.json` con LF también en Windows (`PD-767`).
- `bootstrap/init-profile-subproject.sh` y `CLAUDE.md` § "Agregar un profile nuevo" ya no piden filas en «tablas» de gate de `process/execution.md` y `process/delivery.md`, que son prosa común a todos los profiles; los gates por profile los cubre la matriz «Cobertura mínima por fase» de `process/roles-invocation.md` (`PD-22`, inciso a). `methodology/profiles.md` § "Asociación con roles y subagentes" y `profiles/profile-authoring/` (`index.md` § "Fases adaptadas", `roles.md`) dejan de contar esos dos archivos entre los acoples de un profile.
- `bootstrap/neb-bootstrap-context.py` y `bootstrap/assemble-startup.py`: un `CLAUDE.md` de proyecto o un archivo del arranque que no está en UTF-8 ya no tumba el arranque. El `CLAUDE.md` se lee con reemplazo (el marcador `<!-- neb: skip -->` es ASCII y se sigue viendo); un archivo del arranque ilegible se reemplaza por el comentario de siempre, y `--check` lo reporta como ilegible.
- Voseo residual en `bootstrap/bump-version.sh` y `bootstrap/init-profile-subproject.sh`.
- **Pruebas**: `hooks/tests/test_hooks_json.py` (la cadena de tres con `py -3` en cada entrada y el `|| exit 1` en las de gate, contados en el texto del archivo; tres comandos reales en un shell con `python`, `python3` y `py` simulados, y sin el guion una entrada con gate sale con 1; `run` ante una excepción, dentro del proceso y como guion, con el aviso solo en la parte 1 y fuera de la subsesión, también sin `assemble-startup.py` y con un sustituto suelto en el mensaje de una falla que llega por el `main` real), `test_sqlite_uri.py` (nuevo: `open_readonly` en la variante `unc` de `alias_variants` y con prefijo `\\?\` o `\\?\unc\`, la forma de la URI en Windows y en POSIX simulado, el respaldo declarado en UNC y con prefijo `\\?\UNC\`, y una guarda estática contra `as_uri()` en una URI de SQLite, también en `migrations/` salvo 7.3.0 y 7.4.0), `test_bootstrap_context.py` (un `CLAUDE.md` en cp1252, con y sin el marcador), `test_assemble_startup.py` (un import en cp1252), `test_migrations_db.py` (la reparación del paso 3 en UNC), `test_usage_tracker.py` (las razones de Fable 5.2 y Sonnet 5.5 contra su entrada, que da la fuente o se derivan de sus precios) y `test_release_scripts_eol.py` (nuevo).

## [8.10.0] - 2026-12-06

> **Minor**: la resolución de colisión de versión cubre un número sin publicar que queda igual o debajo de uno ya publicado (REQ `neb-colision-version-menor`), tras diagnóstico del defecto «la norma no cubre dos números distintos, sin choque, publicados en otro orden que el de commit» (origen Fase 3, tipo producción) del REQ `changelog-fragmentado` del repo `methodology`, visto en la Fase 7 del REQ `neb-identidad-rutas-latentes`. Nada que hacer al actualizar.

### Changed
- **Cambia fuerza normativa**: `process/version-control.md` § "Resolución de colisión de versión": un REQ sin publicar cuyo número queda igual o debajo de la versión publicada al actualizar su rama con la principal se renumera al siguiente valor disponible sobre la publicada (ni publicado ni reclamado por otro REQ con su commit), con el mismo nivel SemVer, aunque haya reclamado antes su número; el número que deja queda como hueco. El reclamo por commit cede ante un número ya publicado. Motivo: publicar el menor dejaría la instalación de quien ya tiene el mayor «más nueva que la referencia» en `INSTALL.md` § "4.3 Comparar y decidir", que no le ofrece actualizar, y `CHANGELOG.md` lo ordenaría debajo del mayor.
- **Cambia fuerza normativa**: misma sección: quien renumera renombra también el encabezado `## [X.Y.Z]` del fragmento y bumpea `.claude-plugin/plugin.json`; cambia las menciones de su número que el propio REQ agregó fuera de los archivos de versión, y las de la versión sobre la que se calculó cuando la nombran como la anterior al REQ; reensambla `CHANGELOG.md` y anota el número nuevo en el registro del requerimiento. "Siguiente valor disponible" (ni publicado ni reclamado por otro REQ con su commit; los reclamos del clon los muestra `git log --all --oneline -- changelog.d/<X.Y.Z>.md`) rige también para la segunda sesión de un choque de número.
- El bullet de la incorporación de un PR se funde con el caso nuevo («lo que se publica primero conserva su número») y remite al subpaso «Push» de `profiles/self-applied/deployment.md` § "Incorporar un PR". Para la incorporación de un PR no cambia nada.

## [8.8.0] - 2026-12-05

> **Minor**: corrige en neb los sitios de identidad de rutas que quedaron latentes (REQ `neb-identidad-rutas-latentes`), tras diagnóstico del defecto C1 (origen Fase 4, tipo ejecución) en REQ `neb-directorio-datos-neb`; segunda parte de la revisión de familia `neb-familia-identidad-rutas`. **Al actualizar**: nada que hacer; en una instalación normal no hay cambio visible.

### Added
- `neb_paths.relative_within(path, root)`: dice si `path` está dentro de `root` en disco y devuelve el ancestro de `path` que es `root` y el tramo restante. Vale por nombre corto 8.3, unidad `subst`, UNC o enlace (probado en Windows con 8.3, `subst`, UNC y junction; symlink y POSIX, sin probar). Compara `os.stat` con `os.path.samestat`. Si leer la raíz falla por otra causa que «no existe» (ruta de red inalcanzable o recurso de red inexistente, `winerror` 53 o 67; sin permiso), o la raíz se lee y leer un ancestro falla así, decide solo la grafía, sin volver a tocar el disco. Si la raíz no existe (`FileNotFoundError` o `NotADirectoryError` sin `winerror` 53 ni 67), decide `same_path` ancestro por ancestro, de `path` hacia arriba hasta el primero que coincide, y lee el disco en cada uno cuya grafía no es la de la raíz. `_relocate.ensure_within(folder, root)` la usa para crear carpetas bajo la carpeta de datos.

### Changed
- **Cambia fuerza normativa**: `hooks/README.md` § "Rutas del dev: identidad y escritura" declara que «está dentro de» es una decisión de identidad cuando la ruta se escribe, se mueve o se borra: la decide `neb_paths.relative_within`, y ahí `relpath` y `startswith` no la deciden.
- La guarda estática de identidad (`hooks/tests/test_identidad_rutas.py`) ya no tiene excepciones temporales. La comparación con `normcase` de `neb_paths` queda en un solo sitio (`_same_spelling`, que usan las dos comparaciones de `same_path`), y la guarda marca también un uso de `_same_spelling` (llamada, referencia o import) o una definición con ese nombre fuera de `neb_paths`. El respaldo sin `neb_paths` de `usage-tracker.project_overrides` pasa a su propio helper (`_same_settings_by_spelling`), que queda como excepción permanente.

### Fixed
- La poda de respaldos de paso (`_migrations.prune_backups`), la poda de carpetas vacías de la mudanza (`_relocate._prune_empty_dirs`) y la creación de carpetas bajo la carpeta de datos (`neb_paths.ensure_dir` con `root`, `apply_moves` y la migración 8.0.0) deciden «es lo que se conserva» y «está dentro de» por la identidad en disco, no por cómo está escrita la ruta. Si no se puede saber si un archivo o una carpeta es lo que se conserva, no se borra. Sin cambio visible en una instalación normal: los sitios eran latentes.
- Un destino de la mudanza nombrado a través de un enlace de fuera de la carpeta de datos que apunta a ella se rechaza; antes se escribía a través de él (un enlace dentro de la carpeta de datos que apunta a ella ya se rechazaba).
- En `mover-estado`, la mudanza ya no quita el archivo de `~/.claude` cuando no puede leer la fecha del origen o del destino, ni cuando el destino dejó de existir o de ser un archivo regular antes de quitar el origen: queda como conflicto y el paso responde `manual` (`PD-1064`).
- Cuando un paso de la mudanza no puede mover un archivo, su detalle nombra también los conflictos; antes solo nombraba los indecidibles (`PD-1063`).
- `usage-tracker.project_overrides` ya no lee el `settings.json` de usuario como si fuera del proyecto cuando el cwd es el home por otra ruta, y el aviso de base del arranque ya no lista dos veces el árbol propio cuando `NEB_HOME` lo nombra por otra ruta.

## [8.7.0] - 2026-12-05

> **Minor**: dos supuestos de plataforma nuevos (R35, R36) y dos reglas nuevas: cómo se prueba un supuesto (la carga real, el efecto donde llega, el entorno de la sesión desechable) y la evidencia por prueba de un paso de base o de una migración guiada (REQ `neb-supuestos-y-evidencia-por-prueba`). Nada que hacer al actualizar.

### Added
- `methodology/platform-assumptions.md`: R35 (según la documentación de Claude Code, sin prueba propia del borrado: cuando Claude Code puede determinar con seguridad el periodo de retención, los transcripts con más antigüedad que `cleanupPeriodDays`, 30 días por omisión, se borran, salvo los de la app de escritorio) y R36 (una variable que el proceso ya trae no la reemplaza el `env` de `--settings` ni el de los settings de proyecto; una sesión lanzada desde otra hereda su entorno).

### Changed
- **Cambia fuerza normativa**: `methodology/platform-assumptions.md` § "Mantenimiento" → «Vía de la prueba»: la re-verificación de un supuesto usa la carga real (o la evidencia dice qué se usó y por qué) y lee el efecto donde llega, tras diagnóstico del defecto «el spike verificó la inyección con una regla de una línea cuando el arranque medía 17,304 caracteres» (origen Fase 5, tipo validación) en el REQ `neb-plugin-spike-y-fundamento`, visto en Fase 9 de `neb-arranque-en-partes`.
- **Cambia fuerza normativa**: `methodology/platform-assumptions.md` § "Mantenimiento" → «Vía de la prueba»: quien lanza la sesión desechable desde otra sesión quita o fija en el entorno del proceso la variable que la prueba necesita con otro valor (supuesto R36).
- **Cambia fuerza normativa**: `methodology/platform-assumptions.md` § "Mantenimiento" → «Lo que recibe un agente» (bullet nuevo): las herramientas, el prompt de sistema y el listado de skills de un agente se leen en su transcript, en las rutas del supuesto R21 y con los nombres de campo de 2.1.336, y quien no encuentra un nombre busca el nuevo y actualiza el bullet. La columna «Cómo probarlo» de R6, R13, R14, R16, R17 y R24 lo aplica: lee en el transcript lo que recibe el agente en vez de preguntárselo, como pide «Vía de la prueba».
- **Cambia fuerza normativa**: `CLAUDE.md` § "Agregar un paso de base" y § "Agregar una migración guiada": quien implementa anota en el registro qué falla sembrada hace caer cada prueba nueva, y declara guarda de regresión la aserción que ninguna hace caer, tras diagnóstico del defecto «la evidencia iba por mutante y una de 29 pruebas nuevas no caía con ninguno» (origen Fase 4, tipo ejecución) en el REQ `neb-compactacion-auto-plataforma`. `tooling/migrations.md` y `migrations/README.md` remiten a esa oración.
- `CLAUDE.md` § "Agregar una migración guiada", `tooling/migrations.md` § "Escribir un paso" y `migrations/README.md` llaman «error inyectado» al escenario de prueba con un error provocado (el original queda intacto, el paso reporta el fallo), que también llamaban «falla sembrada»; «falla sembrada» queda para el defecto puesto en el código que hace caer una prueba. La obligación de probar ese escenario no cambia.
- `methodology/principles.md` § "Fuente de verdad: el repo y el estado actual" cita el supuesto R35.

### Fixed
- Voseo residual en `methodology/git-conventions.md` y `process/plan-review.md`.

## [8.5.0] - 2026-12-04

> **Minor**: neb deja de fijar el tope de contexto que dispara la compactación y sigue el `auto` de Claude Code (REQ `neb-compactacion-auto-plataforma`). **Al actualizar**: si tu `settings.json` de usuario trae en la raíz `"autoCompactWindow": 500000` (el valor de la plantilla de 6.30.0 a 8.4.0), `/neb:migrate` te ofrece quitarlo; nada cambia hasta que respondes. Si fijaste ese número a propósito, responde «No aplicarlo».

### Added
- Migración guiada `8.5.0` con un paso, `8.5.0:quitar-tope-500k`: ofrece quitar `autoCompactWindow` de la raíz del `settings.json` del dir de configuración cuando vale el entero `500000` exacto. Pide al dev y nunca corre solo, porque la llave no dice si viene de la plantilla o de una decisión propia. No deja archivo de respaldo: lo que quita es una constante y el resultado dice cómo volver. No mira `settings.local.json`, los settings de proyecto ni la llave dentro de `modelSettings`.
- `update_json` (`hooks/lib/usage-tracker.py`) admite quitar una clave raíz: un cambio `(clave, None, DELETE)`. La verificación exige que la clave ya no exista (no basta con `null`) y rechaza quitar una clave que no estaba, quitarla y cambiarla a la vez, o una subclave `None` con otro valor. Los cambios de subclave no cambian.

### Changed
- `templates/claude-user-settings.json.template` ya no trae `"autoCompactWindow": 500000`. Sin la llave rige `auto`, que según la documentación de Claude Code vale 400k desde 2.1.334 en los modelos con ventana de 1M (medido sin llave en 2.1.336: Haiku 5.5 compactó con 384,200 y Sonnet 5.5 con 366,681). Motivo: el número propio de neb quedó por encima del valor que la plataforma ahora elige y mantiene, y sostenerlo obligaba a revisarlo en cada cambio de la plataforma.
- **Costo aceptado**: según la misma documentación (sin prueba propia; supuesto R23), con `auto` siguen corriendo hasta 1M una CLI anterior a 2.1.334, las tareas programadas y una sesión retomada que ya pasó de 400k. Quien quiera un tope fijo en esos casos conserva o agrega `autoCompactWindow` en su `settings.json`; neb ya no lo mantiene.
- Supuesto R23 de `methodology/platform-assumptions.md` reescrito: `auto` por modelo, raíz contra `modelSettings` (la entrada por modelo gana a la raíz, verificado en frío), precedencia, excepciones y qué quedó medido, solo documentado o sin verificar. `general/compaction.md` y `workflow/metrics.md` dicen «el tope de compactación vigente» en vez de dar por fijo `autoCompactWindow`.

### Fixed
- En Windows, con un `settings.json` de solo lectura, `update_json` fallaba y dejaba a su lado el temporal `.neb-usage-*.tmp` con una copia del settings: el temporal heredaba el solo-lectura y no se podía borrar. Ahora se borra; el archivo sigue intacto y de solo lectura, y la operación sigue reportando el fallo. El temporal tampoco queda cuando una excepción no prevista interrumpe la escritura. Aplica a todo lo que escribe por `update_json` (la migración guiada, `usage-tracker.py apply`, la actualización automática y `set-neb-env.py`).

### Notas
- Pendiente en `[neb-update-json-endurecer-escritura]` (`PD-1082`): debilidades previas de `update_json` que este REQ no tocó (no relee el archivo justo antes del reemplazo, funde llaves duplicadas, `UnicodeDecodeError` sin atrapar, cambio de subclave sobre una clave raíz escalar).
- Pendiente en `[neb-usage-medicion-compactaciones-relecturas]` (`PD-1081`): medir compactaciones y relecturas por REQ para saber qué cuesta compactar antes.

## [8.4.0] - 2026-12-02

> **Minor**: revisión de familia de la clase «una operación de archivo que no ve los alias de ruta» (symlink, junction, nombre corto 8.3, unidad `subst`, ruta UNC, otras mayúsculas) (`process/improvement.md` § "Recurrencia por familia (≥3 similares)"), tras diagnóstico del defecto C1 (origen Fase 4, tipo ejecución) en REQ `neb-directorio-datos-neb`. Nada que hacer al actualizar, salvo con `NEB_DATA` en `~/.claude` escrita por otra ruta, o con `~/.claude` enlazada a la carpeta que nombra `NEB_DATA`: los respaldos que quedaron en `~/.claude/backups/` se mueven a mano (viñeta en Fixed).

### Changed
- **Cambia fuerza normativa**: `hooks/README.md` § "Rutas del dev: identidad y escritura" obliga a quien agrega o cambia código de Neb que borra, poda, muda o reemplaza rutas del dev a probarlo con cada variante de `alias_variants`, y la suite trae una guarda estática; `tooling/config.md` § "Carpeta de datos" acota «nunca escribe a través de un enlace» al enlace que es o apunta a la carpeta de datos, a una carpeta dentro de ella o al archivo, y declara que un enlace que es una carpeta superior de la ruta de datos es del dev y se acepta.
- `is_link` tiene una sola definición (`neb_paths`): symlink, junction o symlink de WSL. Ante un error de lectura distinto de «no existe» responde `False` y la operación falla con su error real (antes `_machine` respondía `True`). Otros reparse points (archivos de nube a petición, deduplicados) dejan de contar como enlace en la carpeta de datos, la mudanza y la purga de estado (antes `neb_paths`, `_migrations` y `_relocate` los trataban como enlace).
- En la mudanza, un destino que es un reparse point sin ser enlace (nube a petición, deduplicado) ya no queda como conflicto: se compara por contenido (leerlo puede descargarlo) e, idéntico, se quita el origen. Un origen o un destino que no se puede abrir queda como conflicto; un destino que existe pero no se puede leer con `stat` (p. ej. un symlink roto, antes conflicto) queda como indecidible (`manual`). En los dos casos no se quita nada, también en `mover-estado`.

### Fixed
- `set-neb-env.py` ya no aborta con `exit 1` ante un `settings.json` con BOM: lo lee con `utf-8-sig` y lo escribe por `update_json`, que conserva el enlace, el BOM y el fin de línea.
- Con `NEB_DATA` en `~/.claude` escrita por otra ruta (nombre corto, `subst` o una ruta UNC que no termina en `.claude`) o con `~/.claude` enlazada a la carpeta que nombra `NEB_DATA`, los respaldos de Neb vuelven a `neb-backups/`.
- Los respaldos que una versión 8.0.0–8.3.x dejó en `~/.claude/backups/` con esa configuración o ese enlace no se mudan: `status`, `restore` y la poda ya no los ven. Si quieres conservarlos, muévelos a mano a `~/.claude/neb-backups/`.
- `restore` acepta un respaldo nombrado por UNC; validado, opera siempre sobre su ruta en la carpeta de respaldos (antes, sobre la ruta tal como vino); uno nombrado a través de un enlace a la carpeta de respaldos se rechaza.
- Con `NEB_DATA` en `~/.claude` escrita de otra forma, `neb-migrate` ya no responde `migracion-en-curso` en cada corrida.
- `write-compas` rechaza un `compas.md` enlazado (`{"ok": false}`) en vez de escribir a través del enlace, y escribe por un temporal (`os.replace`): un fallo a medias ya no deja `compas.md` truncado.
- `restore` ya no borra el `neb.pre-restore.*` desde el que restauró cuando se le nombró por otra grafía.
- `migrate-pendings-md --db` y `seed-pendings-taxonomy --db` con otra grafía de la base por omisión (nombre corto, `subst`, UNC, mayúsculas) detectan la base sin mudar y se niegan con ese aviso, en vez de crear otra base o responder «no existe la DB».
- Un error de lectura al revisar el candado de `neb-migrate` recién abierto responde `candado-no-disponible`, no `migracion-en-curso`.
- La mudanza a la carpeta de datos (8.0.0) ya no quita un archivo de `~/.claude` cuando no puede saber si origen y destino son el mismo: lo deja en su lugar, lo lista en el manifiesto si se escribe uno y responde `manual` en cada sesión mientras siga, también en `mover-estado`.

### Notas
- Pendiente en `[neb-identidad-rutas-latentes]` (`PD-1061`): la poda de respaldos de pasos de base, la poda de carpetas vacías de la mudanza y la creación de carpetas bajo la carpeta de datos todavía comparan por grafía. Son sitios latentes (sus llamadores arman las rutas con la misma grafía) y figuran como excepciones temporales de la guarda.

## [8.3.0] - 2026-12-01

> **Minor**: los pendientes llevan fecha de inicio y fecha de compromiso, opcionales. La base se migra sola al conectar (paso de base 4, solo agrega columnas; no sube la mínima compatible). Nada que hacer al actualizar.

### Added
- **Paso de base 4: fechas del pendiente** (`hooks/lib/_migrations.py`, `SCHEMA_VERSION = 4`; `tooling/migrations.md` § "Paso 4: fechas del pendiente"): `pending.starts_on` (inicio) y `pending.due_on` (compromiso), `TEXT` `AAAA-MM-DD`, nulables. No es destructivo (sin respaldo), `min_code` 2 (el código 7.0.0 a 8.2.0 opera la base migrada) y tiene `espera`: sin el paso, el CLI lee las fechas como `null` y fijar una responde error. Probado sobre una copia de una base real: 1028 pendientes, contenido idéntico fuera de las dos columnas nuevas (en `NULL`), sin respaldo.
- **`--inicio` / `--compromiso`** en `PD create` (solo justo después del tipo; el resto es contexto) y en `PD curate` (con `-` se quita la fecha). Validan el formato y que el inicio no quede después del compromiso; ante un error responden `{"ok": false, "error"}` sin escribir (`tooling/pendings.md` § "Fechas de inicio y compromiso").
- **Señal de compromiso** en las señales intrínsecas: vencido +25, a 7 días o menos +10. No toca una banda curada ni el score de un pendiente sin clasificar.

### Changed
- **`PD triage`**: cada item trae `starts_on`, `due_on` y `due_status` (`vencido` | `proximo` | `null`), e `items` va ordenado con los vencidos primero y luego los próximos, así que un compromiso se adelanta aunque la banda curada sea baja o el pendiente no esté clasificado. `PD list` trae `starts_on` y `due_on`. El skill `pendings-review` los muestra y, ante un vencido, ofrece fijar otra fecha o quitarla; el agente `pendings-recommender` recibe el compromiso y lo pesa en su revisión de la banda.
- **`workflow/pendings.md` § "Dónde viven y cómo se citan"**: si el dev da una fecha de inicio o compromiso al pedir el pendiente, Claude la pasa en el alta; si la da después, con `curate`.
- **Pruebas que fijaban la versión de esquema 3** (`hooks/tests/`): leen la versión del código, y los hashes de `pending` dejan fuera las dos columnas nuevas.

## [8.2.0] - 2026-11-26

> **Minor**: un plan ya no se aprueba sin dejar constancia de su plan-review. Nada que hacer al actualizar; los planes aprobados antes no cambian.

### Added
- **Línea `**Plan-review:**` en el plan** (`process/plan-review.md` § "Flujo", paso 4): el plan que acompaña la petición de OK lleva, antes de su primera sección, los roles que lo revisaron y la fecha, `exento — <motivo> · override explícito del dev <fecha>` o `no aplica — <motivo>`. Rige en todo plan media/alta y en los de complejidad baja que el profile sujeta a plan-review. Un plan aprobado sin la línea pasa por plan-review retroactivo y re-aprobación antes de la primera confirmación del entregable. Origen: en noviembre, un plan de complejidad alta se aprobó sin plan-review (y probablemente otro), sin que la omisión quedara a la vista al aprobar (`[neb-plan-review-campo-obligatorio]`, PD-1011).

### Changed
- **Piso de Fase 3** (`process/roles-invocation.md` § "Cobertura mínima por fase"): un plan sujeto a plan-review no va a OK sin ≥1 subagente (del profile o, si no se detecta ninguna dimensión, el `context-completeness-reviewer`), salvo override explícito del dev. Antes, el piso cubría solo las Fases 4 y 7.
- **Punteros a la línea** en `workflow/approved-plans.md` § "Contenido", `templates/approved-plan.md.template` y `docs/how-it-works.md` § "Gate de plan-review".

## [8.1.0] - 2026-11-25

> **Minor**: el arranque que inyecta el plugin pesa menos. Los enlaces del núcleo ya no repiten la raíz de la instalación: la intro la anuncia una vez y los enlaces van relativos a ella. Nada que hacer al actualizar.

### Added
- **`assemble-startup.py`** acepta `--relative-to <raíz>` (y `rel_root` en `assemble`); sin él, reescribe a rutas absolutas como antes. Un destino fuera de la raíz conserva su ruta absoluta. `--check` no cambia.
- **Supuesto R34** (`methodology/platform-assumptions.md`): Claude abre al primer intento un enlace relativo a la raíz que la intro del arranque anuncia una vez.

### Changed
- **Enlaces del arranque relativos a la raíz de Neb** (`bootstrap/neb-bootstrap-context.py`, `bootstrap/assemble-startup.py`): el arranque del núcleo sale con enlaces como `process/delivery.md` en lugar de la ruta completa, y la intro anuncia la raíz (`NEB_HOME`) con un ejemplo de cómo abrir un enlace. El overlay del adoptante y la configuración personal conservan sus enlaces con ruta completa, porque viven bajo otra raíz. La intro pide escribir la ruta completa al citarle un enlace al dev o pasárselo a un subagente. Medido en el primer prompt de una sesión: 738 tokens menos con la raíz en un clon y al menos 1,434 menos con la raíz en la caché del plugin.
- **Gate de tamaño del arranque** (`--check-size`): la raíz simulada de 100 caracteres ya solo pesa en la intro. El núcleo mide 33,338 caracteres (antes 37,975) y ocupa 5 partes (antes 6); los topes no cambian.
- **Pruebas**: `hooks/tests/test_assemble_startup.py` (enlaces con y sin raíz, destino fuera de la raíz, la CLI, la intro del hook y el overlay con enlaces absolutos) y un caso del gate de tamaño en `test_bootstrap_context.py` (la raíz simulada solo pesa en la intro).

## [8.0.0] - 2026-11-25

> **Major**: Neb deja `~/.claude/` y guarda todo lo suyo en una carpeta propia, la **carpeta de datos** (`NEB_DATA` si es absoluta; si no, `~/.neb`), pensada para poder llevarla a otra herramienta de IA. La configuración queda en un solo `config.json` (`schema: 1`) con las secciones `notify.stop`, `notify.permission`, `preprocess` y `language`, que reemplaza a los tres JSON sueltos; `hooks/lib/neb_paths.py` es el único resolvedor de rutas y de config. La migración guiada 8.0.0 (8 pasos) corre sola al iniciar sesión: muda `neb.db` (con respaldo y una **base testigo** en la ruta vieja), los respaldos, `compas.md`, los planes aprobados, `research/`, el estado de preprocess, la caché de sonidos y `.neb-requisitos.json`, y funde la config. Se cumple el retiro prometido en `changelog.d/7.0.0.md` § Notas: 6.x queda sin soporte. Rompe por la ruta de la base (los CLI con `--db` implícito y las herramientas que la abrían en `~/.claude/neb.db`), por la de la config y por el retiro de los residuos de 7.0.0. Sin paso de base nuevo (la versión de esquema sigue en 3); la base testigo responde `base-incompatible` al código anterior.
>
> - **Adoptantes**: nada que hacer en la mayoría de los casos; el primer inicio de sesión con 8.0.0 muda todo. Reinicia las sesiones abiertas con una versión anterior: tras la mudanza ya no capturan (la testigo las detiene en vez de crear una base divergente). Quien venga de **6.x** pasa antes por 7.6.x: 8.0.0 ya no trae la migración 7.0.0 ni la guarda de `neb-logbook.db`. Si declaras `NEB_DATA`, hazlo en el entorno del sistema, no solo en el `env` de `settings.json` (una terminal propia vería otra carpeta). Una copia personal vieja de `commands/preprocess.md` escribe en la ruta vieja: bórrala o actualízala.
> - **Volver atrás**: deshaz antes la mudanza (los manifiestos `<datos>/backups/manifest-8.0.0.*.json` dicen origen y destino de cada archivo; el respaldo `neb.pre-8.0.0.*.db` es la base tal como estaba). Con la testigo en `~/.claude/neb.db`, 7.x responde `base-incompatible` y no escribe: sustitúyela por la base mudada.

### Added
- **`hooks/lib/neb_paths.py`**: resolvedor único. Rutas (`data_dir` con `NEB_DATA` absoluta, `~` expandido y `/c/…` convertido; `config_path`, `db_path`, `backups_dir` —`neb-backups/` si la carpeta de datos es una `.claude`—, `compas_path`, `approved_plans_dir`, `research_dir`, `state_dir`, `cache_dir`), `ensure_dir` (0700; rechaza un enlace, con `root` también en cada carpeta intermedia), `load_config` (mezcla tipada contra `DEFAULTS`, UTF-8 con o sin BOM, nunca lanza; sin `config.json`, lee los JSON sueltos de 7.x), `section`, `set_value` (atómica; valida llave y tipo; al crear `config.json` arrastra lo de los sueltos) y CLI `path` / `config` / `set` (salida 2 en uso incorrecto).
- **`config.json`** con la sección **`language`** (`base`, `variedad`, `registro`, `tratamiento`, `permitir_voseo`, `extranjerismos`; `null` = no declarada). El arranque (`bootstrap/neb-bootstrap-context.py`, `_language_block`) inyecta las perillas declaradas como «Idioma del individuo», después de la configuración personal (`base` solo si no es `es`; valores sin comillas invertidas y con tope de 64 caracteres).
- **Migración guiada 8.0.0** (`migrations/8.0.0.py` + `.md`, `hooks/lib/_relocate.py`): `mover-base` (exclusivo: respaldo `<datos>/backups/neb.pre-8.0.0.*.db`, huella, `os.replace` y testigo inmediata; entre volúmenes copia, verifica y solo entonces retira el origen), `mover-respaldos`, `mover-compas`, `mover-planes`, `mover-research`, `mover-estado` (estado de preprocess y caché de sonidos; gana el más nuevo), `mover-requisitos` (cada uno con su manifiesto como respaldo declarado, idempotente, y un homónimo distinto queda en manual sin pisarse) y `fusionar-config` (todo o nada, con respaldo `config-sources.pre-8.0.0.*.json`).
- **Base testigo**: en `~/.claude/neb.db` tras la mudanza, una base con solo `schema_step` y la fila 1000/1000. Probada contra el código real de 6.48.0, 7.2.0 y 7.6.0: responde `base-incompatible`, no crea tablas ni escribe.
- **Estado y motivo `base-sin-mudar`** (sustituyen a `sin-migrar` / `base-sin-migrar`): con `~/.claude/neb.db` usable y ninguna base usable en la carpeta de datos, la captura no escribe, logbook / link / trace / unlink / pendings responden `{ok:false, motivo:"base-sin-mudar", detalle, accion}`, la siembra y `migrate-pendings-md` se niegan y `neb-migrate` reporta `sin-mudar` (lee los «no» del dev de la base vieja en solo lectura; `skip` y `restore` se niegan).
- **`bootstrap/neb-migrate.py`**: candado doble durante la transición (el viejo de `~/.claude`, si existe, y el de la carpeta de datos, que se crea antes de tomarlo; `candado-no-disponible` con la carpeta y el remedio) y segunda pasada de guiados tras los pasos de base, para que 7.3.0 vacuum y 7.4.0 corran en la misma corrida al venir de 7.2. `Ctx` trae `legacy_dir`, `data_dir` y `backups_dir`.
- **Sonido**: `notify_sound.py effective` / `hook_env` / `config_lines` y CLI `notify_sound.py config <hook>` (líneas `llave=valor` con LF puro). El despachador pasa la config efectiva en `NEB_NOTIFY_ENABLED`, `NEB_NOTIFY_WAV`, `NEB_NOTIFY_MIN_SECONDS`, `NEB_NOTIFY_MAX_CHIMES` y `NEB_NOTIFY_SCALING`; la caché de `chimes-loud` pasa a `<datos>/cache/sounds/`.
- **Preprocess**: CLI `preprocess-prompt.py --set-session-mode <sid> <full|fast|off>` (escritura atómica, sin enlaces, purga de estados de más de 7 días); el estado por sesión pasa a `<datos>/state/preprocess/` y el `session_id` se sanea (`[A-Za-z0-9_-]{1,128}`).
- **`tooling/config.md`** (primero en `tooling/index.md`): carpeta de datos, árbol, esquema de `config.json`, CLI, sección `language` y transición desde 7.x. Término canónico **«Carpeta de datos»** en `methodology/vocabulary.md`. Supuesto **R33** (un hook escribe fuera del dir de config; el `env` de `settings.json` llega a hooks y Bash tool, no a una terminal propia), verificado con `claude -p` 2.1.323 en Windows (app de escritorio, sandbox del Bash tool y otros sistemas, sin verificar). Sección «Tu configuración de Neb (`config.json`)» y fila `NEB_DATA` en `docs/user-guide.md`; `NEB_DATA` en `bootstrap/env.example`.
- Pruebas: `test_neb_paths.py`, `test_relocate.py`, `test_migration_8_0_0.py`, `test_preprocess_prompt.py`, `test_approved_plan_datos.py`, `TestBloqueIdioma` en `test_bootstrap_context.py` y casos nuevos en `test_notify_sound.py`, `test_neb_hook.py`, `test_pendings_*`, `test_logbook_migracion_team.py` y otros. `hooks/tests/_entorno.py` quita `NEB_DATA` del entorno de la suite: toda prueba con HOME temporal lo importa.

### Changed
- **Precedencia del idioma** (fuerza normativa): núcleo → overlay del adoptante → individuo (`language` de `config.json`, que gana sobre la misma perilla en `personal/<usuario>.md`) → proyecto (`<proyecto>/.claude/personal.md`, que la sustituye en su proyecto). En `general/communication.md` § "Idioma", `methodology/personal-vs-team.md` § "Idioma del individuo" (nueva), `tooling/redaccion-es.md` (perilla `tratamiento` y tabla llave↔perilla), `methodology/promises.md` (promesa 5) y `templates/personal.md.template`.
- **Rutas** de `neb.db`, respaldos (`<datos>/backups/`), `compas.md` (lectura de respaldo de `~/.claude/compas.md` mientras no se mude), planes aprobados (la no-duplicación busca también en `~/.claude/approved-plans/`), `research/` y estado de preprocess, en código (`_db_shared`, `_machine`, `_guided`, `_migrations`, `logbook`, `req_link`, `pendings`, `approved_plan`, `save-approved-plan.sh`, `preprocess-prompt.py`, `notify_sound`, scripts `notify-on-*.sh/.ps1`, `seed-pendings-taxonomy.py`, `migrate-pendings-md.py`, `migrations/7.3.0.py` y `7.4.0.py`) y en los docs (`hooks/README.md`, `tooling/*`, `workflow/*`, `docs/*`, `profiles/research/*`, `research/README.md`, `skills/logbook`, `skills/pendings-review`, `commands/*`, `migrations/*.md`). `methodology/platform-assumptions.md`: R2 y R26.
- Los scripts `notify-on-*.sh/.ps1` ya no leen JSON ni usan `jq` para la config: toman las variables del despachador o la CLI `config`. Solo el booleano `false` apaga un hook (antes también `"false"`, `0` o `null`); un `wav` de otro tipo cae al sonido por defecto.
- `preprocess-prompt.py` lee la config con BOM (antes fallaba) y un `mode` inválido en la config cae a `off` (antes encendía el hook como `fast`). `commands/preprocess.md` usa la CLI y ya no pide `Write`.

### Fixed
- **Mudanza con `NEB_DATA` en `~/.claude` escrita por otra ruta** (nombre 8.3, unidad `subst`, UNC, symlink en la ruta, mayúsculas en un volumen que no las distingue): `neb_paths.same_path` compara también en disco (`os.path.samefile`), y `_relocate.apply_moves` no borra un origen que es el mismo archivo que su destino. Sin esto, cada archivo se emparejaba consigo mismo y se borraba el único ejemplar.
- **Guarda de la base sin mudar** (`_db_shared.unmoved_legacy`): falla cerrada ante un error de lectura de la base vieja que no reconoce (E/S, antivirus, archivo dañado); antes dejaba abrir, se creaba una base vacía en la carpeta de datos y la guarda ya no volvía a activarse.
- Los respaldos de los pasos de base (`_migrations.take_backup`) no se escriben a través de un enlace.
- `notify-on-*.ps1`: una ruta de WAV con apóstrofo (`C:\Users\O'Neil`, `NEB_DATA`) rompía el comando del reproductor; ahora va escapada en el literal (anterior a 8.0.0).
- Pruebas: `test_neb_root.py`, `test_pendings_raices_de_eje.py` y `test_setup_workspace.py` importan `_entorno` (con `NEB_DATA` declarada, corridas por su cuenta abrían la base real); `test_aislamiento_pruebas.py` atrapa cualquier archivo de pruebas con HOME temporal que no lo importe. Una aserción de `test_neb_hook.py` ya no imprime el entorno completo al fallar.

### Removed
- Residuos de 7.0.0 (promesa de `changelog.d/7.0.0.md` § Notas): `bootstrap/migrate-neb-db.py`, `migrations/7.0.0.*`, la guarda de `neb-logbook.db` (`unmigrated_legacy`, `raise_if_unmigrated`), el estado `sin-migrar`, el diccionario de verbos retirados (un verbo retirado responde «subcomando desconocido»), `NO_FOLDER` y sus pruebas y secciones de docs.

### Notas
- **Residuos de transición que salen en 9.0.0**: `hooks/lib/_relocate.py`, `migrations/8.0.0.*` y su fila en `migrations/README.md`; en `_db_shared`, `UnmovedDb`, `unmoved_legacy`, `raise_if_unmoved` y `legacy_db_path`; en `neb-migrate`, el estado `sin-mudar` (en `status`, `apply`, `skip` y `restore`), `_legacy_skips` y la segunda pasada; la mitad vieja del candado doble (`_guided.legacy_lock_path`) y la lectura del `.neb-requisitos.json` viejo; el respaldo a `~/.claude` de `_compas_path` en `migrations/7.3.0.py` y `7.4.0.py`; la lectura de `~/.claude/compas.md`, de `~/.claude/preprocess-state/` y de los JSON sueltos de config; la búsqueda doble de la no-duplicación de planes; y en docs, § "Base sin mudar" (`tooling/logbook.md`), § "Mudanza a la carpeta de datos (8.0.0)" y el estado `sin-mudar` (`tooling/migrations.md`), el motivo `base-sin-mudar` de `skills/logbook/SKILL.md`, los casos 5 y 5b de sus `validation-prompts.md`, «base sin mudar» en `commands/migrate.md`, la oración de `workflow/logbook.md` y § "Transición desde 7.x" de `tooling/config.md`. Para no depender de esta lista: en 9.0.0 se barre toda mención de una lectura de respaldo en `~/.claude/` (`grep -rn '~/.claude/' --include=*.md`, salvo lo de Claude Code) y toda cita a esas tres secciones.
- `~/.claude/.neb-migrate.lock` se queda donde está: es inofensivo.
- Riesgos conocidos: en POSIX, un proceso ajeno a Neb con la base abierta en modo DELETE durante la mudanza; una copia entre volúmenes de una base grande que no quepa en los 60 s del hook deja el origen intacto y un `.neb.db.tmp-*` en la carpeta de datos. Probado en Windows; POSIX solo por diseño.

## [7.7.0] - 2026-11-25

> **Minor**: cuando al seguir `INSTALL.md` aparece un problema cuya causa es la guía o el plugin, Claude propone el canal en el reporte final. Si el problema se resolvió con una corrección probada en esa instalación, propone un pull request (o, con permiso de escritura en el repo, el arreglo directo). Si no se resolvió, propone un issue. Antes revisa si `main` ya lo corrigió (en la guía o, si la causa es el plugin, en el CHANGELOG) y si ya hay un issue o pull request que lo reporte. Los problemas del entorno del usuario (requisito faltante, red, permisos locales) quedan fuera.
>
> - **Adoptantes**: nada que hacer.
> - **Volver atrás**: 7.6.1 sin cambios en la base ni en la configuración.

### Added
- **`INSTALL.md`**: sección 7 «Problemas de la guía» (qué cuenta, resuelto o no resuelto, vigencia contra `main`, duplicados con o sin `gh` en el repo del campo `repository`, permiso de escritura, menú del pull request o del issue, arreglo directo del mantenedor) y regla «no se publica durante la instalación». El reporte final pasa a la sección 8 y agrega la línea «Problemas de la guía».

### Changed
- **`process/upstream-contribution.md`**: el aporte también puede salir de la guía de instalación («Origen en la instalación»: sin REQ ni Change MD de origen; sin arranque en la sesión, sin anuncio de cambio de profile). Paso 1: sin arranque, el `plugin.json` del plugin instalado. Paso 2: sin espacio de trabajo, la ruta del clon no se anota y va al reporte final. Paso 9: si `context-completeness-reviewer` no está disponible, un subagente general con su mandato. Paso 11: sin `neb.db`, Claude entrega la URL al dev al publicar. El campo «Origen» del cuerpo del PR suma el ejemplo de la instalación.
- **`methodology/vocabulary.md`**: «Aporte al núcleo» incluye el origen en la instalación.
- **`methodology/platform-assumptions.md`**: R27 lista `INSTALL.md` (`repository`) entre sus dependientes.
- **`CONTRIBUTING.md`**: la instalación guiada también propone el canal.

## [7.6.1] - 2026-11-25

> **Patch**: en Windows, la ruta de `wav` de `notify-on-stop` y `notify-on-permission` vale igual con cualquier Python. Lleva unidad (`C:/…`, `C:\…`) o es UNC (`\\servidor\recurso\…`). Desde Python 3.13, `os.path.isabs` da `False` para una ruta con raíz pero sin unidad (`/Windows/Media/chimes.wav`), así que con 3.13 o posterior esa ruta sonaba el sonido por defecto aunque el archivo existiera, y con 3.12 sonaba el archivo. Ahora, en cualquier versión, esa ruta suena el sonido por defecto, y el aviso del arranque dice que lleva la unidad.
>
> - **Adoptantes**: quien tenga en Windows `wav` con una ruta sin unidad (`"/x.wav"`) le agrega la unidad (`"C:/x.wav"`). Con `wav: null` o un preset, nada que hacer.
> - **Volver atrás**: 7.6.0 sin cambios en la base ni en la configuración.

### Fixed
- **`hooks/lib/notify_sound.py`**: `resolve` decide si `wav` es una ruta completa con `_full_path`, que en Windows usa `ntpath.splitdrive` (unidad o UNC, y separador tras ella) y fuera `posixpath.isabs`, no `os.path.isabs`, que cambió en Python 3.13. Una ruta con raíz sin unidad en Windows tiene motivo propio: «en Windows la ruta de `wav` lleva la unidad (C:/…)». `C:x.wav` (relativa a la unidad) y la UNC incompleta (`//x.wav`, `\\srv`, cuya unidad `ntpath.splitdrive` da vacía hasta 3.10 y no desde 3.11) siguen siendo «no reconocido» en toda versión. Fuera de Windows decide solo `posixpath.isabs`. Salió al correr la suite con Python 3.14.10 en PD-982 (`test_falta_el_default`).

### Changed
- **`tooling/notify-on-stop.md`**: la fila «Ruta absoluta» de los valores de `wav` dice qué es una ruta completa en Windows, y la lista de casos que caen al sonido por defecto incluye la ruta sin unidad.
- Pruebas: `test_notify_sound.py` agrega los casos de Windows (con unidad que existe y que no, UNC, con raíz sin unidad aunque el archivo exista, relativa a la unidad, UNC incompleta, `\\?\C:\…`) y de POSIX (`C:\x.wav` no es ruta completa), iguales de 3.8 a 3.14, y el motivo nuevo en `diagnose`. Las que simulan POSIX en Windows usan rutas POSIX.

## [7.6.0] - 2026-11-25

> **Minor**: si el Python que corre los hooks no alcanza lo que neb pide (SQLite 3.35.5 o Python 3.8), el aviso de migración del inicio de sesión lo dice con el motivo de cada requisito y encarga a Claude ofrecer instalar uno que sí: en Windows con `winget`, un menú con «Instalarlo» (Python 3.14 de python.org, solo para el usuario); fuera de Windows o sin `winget`, una línea con el comando, que Claude no corre. «No volver a ofrecer» lo calla para ese intérprete y esas versiones. Supuesto nuevo R32. Sin paso de base ni migración guiada nuevos.
>
> - **Adoptantes**: nada que hacer. Con un intérprete que cumple, el aviso es idéntico al de 7.5.0.
> - **Volver atrás**: 7.5.0 opera la base sin cambios; queda en la carpeta de la base, si el dev pidió no volver a ver la oferta, el archivo `.neb-requisitos.json`, que 7.5.0 ignora.

### Added
- **`bootstrap/neb-migrate.py`**: `_requisitos` (Python contra `PYTHON_MIN` 3.8.0 y SQLite contra `SQLITE_MIN`, que es `_migrations.DROP_COLUMN_SQLITE`, el umbral del `precheck` del paso 2 de 7.0.0), `_req_text` (el encargo de la oferta según la plataforma y si hay `winget`, que se busca también por su alias de ejecución porque antes de Python 3.8 `shutil.which` no lo ve; el comando lleva `--custom "InstallLauncherAllUsers=0"`; paquete `PY_WINGET_ID` = `Python.Python.3.14`, porque `Python.Python.3.12` ya no publica instaladores) y el subcomando `requisitos --no-ofrecer`, que guarda en `.neb-requisitos.json`, junto a `.neb-migrate.lock`, el intérprete y sus versiones (un archivo ilegible cuenta como ningún registro; no escribe a través de un enlace). `al-iniciar` lo calcula después de los chequeos de subsesión y de `neb: skip`, y lo agrega como sección de prioridad 1 entre el encargo del menú y los fallos, sin recorte y sin la orden de decírselo (trae la suya), también en su aviso de falla.
- **`methodology/platform-assumptions.md`**: supuesto **R32** (la app toma el `PATH` al abrirse: un Python recién instalado rige al reiniciarla), sin verificar.
- Pruebas: `TestRequisitos` en `test_migrations_guided.py` (14): fronteras de los dos umbrales, misma fuente de SQLite que el paso de 7.0.0, orden y recorte, la oferta en la rama de falla, subsesión interna, variantes por plataforma, winget por su alias de ejecución, «No volver a ofrecer» por intérprete y versión, registro ilegible, sin carpeta, sin escribir a través de un enlace, sin temporales y sin oferta que callar con un intérprete que cumple. Las de `al-iniciar` que corren dentro del proceso de la suite fijan los requisitos como cumplidos (`AlIniciarBase`).

### Changed
- **`tooling/migrations.md`** (§ "Requisitos del intérprete" nueva; § "Paso 2: retiro de lo de equipo" y § "Dónde corre"), **`INSTALL.md`**, **`docs/user-guide.md`**, **`hooks/README.md`**, **`tooling/logbook.md`**: la oferta, el umbral real de cada requisito y el reinicio.

## [7.5.0] - 2026-11-25

> **Minor**: la migración ya no pide abrir otra sesión con `/neb:migrate`. Una entrada propia de `SessionStart` (`neb-migrate.py al-iniciar`, al final de `startup` y `clear`) corre al iniciar cada sesión los pasos de base y los pasos guiados que dejan con qué deshacerlos; un paso `exclusivo` con la base en uso se reintenta solo en el siguiente inicio, y lo que no deja respaldo (clase `dev`) Claude lo pide en un menú en la misma sesión. Las partes del arranque ya no abren la base. Supuesto nuevo R31; R30 pierde la parte de la sesión nueva y R1 se aclara. Sin paso de base ni migración guiada nuevos.
>
> - **Adoptantes**: actualiza plugin y clon cuando quieras, sin cerrar sesiones. El primer inicio de sesión con 7.5.0 aplica lo pendiente y lo reporta en un aviso aparte del arranque. El arranque espera a esa entrada: de ordinario menos de un segundo; con un paso largo pendiente (p. ej. `7.3.0:vacuum-neb-db`), un paso solo se empieza en los primeros 20 s y el `timeout` de 60 s acota el total; lo que no cabe queda para el siguiente inicio. `/neb:migrate` sigue para reintentar en el momento.
> - **Volver atrás**: 7.4.0 opera la base sin cambios (no hay paso de base nuevo); solo vuelve a ofrecer la sesión de `/neb:migrate`. Queda en la carpeta de la base el archivo vacío `.neb-migrate.lock`, que 7.4.0 ignora.

### Added
- **`bootstrap/neb-migrate.py`**: subcomando `al-iniciar`. Toma el candado, baja la fila del paso 3 de 7.3.0 (`_relax_axis_step`), corre `apply --guiados` con un presupuesto de 20 s y una ventana compartida de 3 s para los exclusivos, y emite un aviso (`additionalContext`) con lo aplicado, lo pendiente, los fallos y el aviso de base de `_db_notice`, con tope de 4,000 unidades UTF-16 y recorte por prioridad (el encargo y los fallos nunca salen: se acortan sus listas y la entrada de fallo más larga; el encargo va antes, así que un corte final cae en los fallos). Lo aplicado lleva su `detalle`; lo pendiente va sin pedirle a Claude que se lo diga al dev (se reintenta solo), y la orden de decirle al dev los problemas y lo aplicado va una sola vez, al principio. Si la corrida no corrió la migración, el encargo incluye el paso 3. Si queda un paso de clase `dev`, el aviso encarga a Claude los pasos 1, 2, 4 y 5 de `commands/migrate.md` con la raíz absoluta del plugin, entre comillas, como `NEB_SRC`; no lo emite si los omitidos no se pueden leer. Sin la carpeta de la base no corre pasos (no hay dónde poner el candado). Un paso de base con fallo reciente guardado espera, como en la captura. Sale siempre con 0 (así el lado `|| python3` del envoltorio no corre dos veces). Respeta `neb: skip` y las subsesiones.
- **`hooks/lib/_guided.py`**: candado entre corridas (`try_lock`/`unlock`, `.neb-migrate.lock` en la carpeta de la base; `msvcrt.locking` o `fcntl.flock`, que el sistema libera si el proceso muere (verificado con `msvcrt` y `taskkill`; con `flock`, `[asumido]`, sin prueba fuera de Windows); rechaza un enlace antes y después de abrir; un error que no es de contención no se toma como «otra corrida») y `ExclusiveWindow` (reintentos a 0.25, 0.5 y 1 s dentro de la ventana compartida). `run` acepta `window`.
- **`hooks/hooks.json`**: la entrada `al-iniciar` al final de `startup` y `clear`, con `timeout` 60. `compact` sigue con sus 12 partes.
- **`methodology/platform-assumptions.md`**: supuesto **R31** (entradas de `SessionStart` en paralelo, la sesión espera a la más lenta, el `timeout` mata la entrada y su hijo sin salida, un código distinto de 0 corre el `|| python3`), verificado con 2.1.323 `claude -p`.
- Pruebas: `TestAlIniciar` en `test_migrations_guided.py` (26), `test_respaldos_a_medias.py` (podas con su `-journal`, también la de `restore`; `restore` de una copia ilegible y de una cortada de verdad; VACUUM matado, también sobre la base del home con `al-iniciar`), las de `al-iniciar` sobre una base 6.45 en `test_migracion_700.py` (orden y presupuesto vencido), y las que comprueban que las partes no abren la base y que `al-iniciar` renombra la base vieja y corre la reparación.

### Changed
- **`bootstrap/neb-migrate.py`**: `apply`, `skip` y `restore` toman el candado; con otra corrida en curso responden `motivo: migracion-en-curso` sin tocar nada (`candado-no-disponible` si no se pudo tomar). Sin carpeta de la base, a mano corren sin candado. La poda de `neb.pre-restore.*` borra también su `-journal`. Un paso que no cabe en el presupuesto queda pendiente con su motivo. `restore` responde `respaldo-ilegible` ante una copia que SQLite no lee, sin lanzar.
- **`bootstrap/neb-bootstrap-context.py`**: sin `_guided_notice` ni el aviso de base en las partes; `_env_notices` ya no abre la base (las partes deben compartir huella, y la migración corre en su propia entrada). `_relax_axis_step` y `_db_notice` quedan como funciones que llama `al-iniciar`.
- **`hooks/lib/_migrations.py`** (`prune_backups`) y **`migrations/7.3.0.py`** (`_borrar_copias_anteriores`): borran también el `-journal` (y en 7.3.0 el `-wal` y el `-shm`) de cada copia que podan, por si una corrida matada la dejó a medias.
- **`methodology/platform-assumptions.md`**: **R30** conserva la sustitución de `${CLAUDE_PLUGIN_ROOT}` al cargar un comando y el comando como prompt; sale la parte del aviso que proponía una sesión nueva; queda sin verificar que el comando leído con Read no traiga la raíz sustituida. **R1**: 12 entradas de partes por matcher más la entrada de migración en `startup` y `clear`.
- **`commands/migrate.md`**: lo reversible ya corre al iniciar sesión; el comando sirve para reintentar y para el menú de lo que pide al dev. Maneja `migracion-en-curso` en los pasos 3 y 4; «Después» y los exclusivos pendientes se retoman en el siguiente inicio de sesión.
- **`hooks/lib/_db_shared.py`**, **`hooks/lib/_machine.py`**, **`bootstrap/migrate-neb-db.py`**: los mensajes dicen que el siguiente inicio de sesión lo corre solo (sigue la vía de `/neb:migrate`).
- **`tooling/migrations.md`** (§ "Dónde corre" reescrita y § "Candado entre corridas" nueva), **`hooks/README.md`**, **`migrations/README.md`**, **`migrations/7.0.0.md`**, **`migrations/7.3.0.md`**, **`docs/user-guide.md`**, **`docs/how-it-works.md`**, **`tooling/logbook.md`**, **`tooling/pendings.md`**, **`tooling/index.md`**, **`skills/logbook/SKILL.md`**, **`skills/logbook/validation-prompts.md`**, **`methodology/vocabulary.md`**: textos alineados.
- **`migrations/7.3.0.py`**, **`migrations/7.4.0.py`**, **`migrations/7.0.0.md`**, **`migrations/7.3.0.md`**, **`migrations/7.4.0.md`**: «la siguiente corrida» pasa a «el siguiente inicio de sesión (o `/neb:migrate`)».
- Pruebas: `test_hooks_json.py` exige la entrada `al-iniciar` al final de `startup` y `clear`; `TestAvisoGuiado` sale (su aviso ya no existe); `test_migracion_700.py` ignora el archivo del candado.

## [7.4.0] - 2026-11-25

> **Minor**: actualizar a 7.3.0 ya no le pide al dev cerrar sesiones ni editar la base a mano. En 7.3.0 el paso de base 3 subía la mínima compatible a 3, así que las sesiones abiertas con 7.0.0–7.2.x perdían la base entera (captura incluida) en cuanto se migraba, y varios caminos pedían cerrar sesiones o un `UPDATE` a mano. Regla nueva: **una versión nueva no puede pedir que se cierren las sesiones abiertas**; la mínima compatible sube solo si el código anterior escribiría datos inválidos o perdería datos, no cuando solo ve degradada una vista. Trae la migración guiada `migrations/7.4.0.md` y `.py`.
>
> - **Adoptantes**: actualiza plugin y clon cuando quieras, en cualquier orden y sin cerrar sesiones. Una base que ya migró 7.3.0 queda reparada en la primera sesión con 7.4.0; una que no, migra con el paso 3 nuevo. Lo único es aceptar la sesión de `/neb:migrate` que ofrece el arranque, que corre los pasos guiados sin menús. Quedan a mano solo casos de 7.0.0 ajenos a este cambio: un `neb.db` o `neb-logbook.db` que no es una base usable, o capturas que una sesión anterior escribió en `neb-logbook.db` tras el cambio de nombre (`tooling/logbook.md` § "Base sin migrar").
> - **Volver atrás**: igual que en 7.3.0 (`neb-migrate.py restore <neb-backups/neb.pre-paso-3.<fecha>.db>` y `neb-backups/compas.pre-7.3.0.<fecha>.md`). Si corrió `7.4.0:compas-tema-proyecto`, `neb-backups/compas.pre-7.4.0.<fecha>.md` devuelve la brújula previa a ese paso.

### Added
- **`migrations/7.4.0.md`** y **`migrations/7.4.0.py`**: paso guiado libre `compas-tema-proyecto`. Si `compas.md` cita `proyecto` en «- **Temas:**» y el paso de base 3 movió ese tema a `proyecto-<id>`, cambia la cita por el slug nuevo (respaldo en `neb-backups/compas.pre-7.4.0.<fecha UTC>.md`). Sin cita, o sin un único tema movido reconocible, no se marca. Corre solo.
- **`hooks/tests/test_migration_7_4_0.py`**: el paso guiado nuevo con su falla sembrada.
- **`hooks/tests/test_codigo_7_2_real.py`**: corre el árbol real de 7.2.0 (vía `git archive`) contra una base migrada por 7.4.0 y comprueba que su captura y su triage la operan sin migrar ni reparar. Se omite si no hay `git` o el commit.
- **`hooks/tests/test_pendings_raices_de_eje.py`**: sugerencias sobre raíces de eje ignoradas al leer y borradas por `reclassify`; nunca una curada.

### Changed
- **`hooks/lib/_migrations.py`**:
  - Paso de base 3 con `min_code = 2`, `espera` y sin `precheck`. El código 7.0.0–7.2.x opera la base renombrada con su vista de pendientes degradada (catálogo `cliente` vacío, sin bonos por proyecto). Un paso 2 detenido ya no bloquea la base: queda en la versión 1 con el paso 3 pendiente, como antes de 7.3.0.
  - Un tema que ya ocupaba el slug `proyecto` ya no detiene el paso: `aplicar` lo mueve en la misma transacción a `proyecto-<id>` (o `proyecto-<id>-<n>`, `free_project_slug`, determinista por el id) y la raíz toma `proyecto`.
  - Reparación `relax_axis_step_min_code`: baja a 2 la fila del paso 3 que dejó 7.3.0 (min_code 3 y su título exacto). Idempotente, sin respaldo, transacción corta; si el candado está ocupado se reintenta en la siguiente conexión. `read_version` cuenta esa fila como 2 desde antes de bajarla, así que `status` y el aviso del arranque no dependen de la reparación.
  - Docstring de `min_code` con la regla nueva.
- **`hooks/lib/_db_shared.py`**: `_repair` corre la reparación nueva con las otras dos (solo con `V <= C`). El mensaje de base sin migrar ya no pide cerrar sesiones.
- **`bootstrap/neb-bootstrap-context.py`**: `_relax_axis_step`, la única escritura del arranque. Comprueba en solo lectura que la base existe, que no es más nueva que el código y que trae la fila exacta de 7.3.0; solo entonces la baja. Así una sesión 7.2.x que sigue abierta vuelve a operar la base desde la primera sesión con 7.4.0. Un fallo no rompe el arranque.
- **`hooks/lib/pendings.py`**: las sugerencias (`curated=0`) sobre una raíz de eje (`proyecto`, `topico`, y `cliente` sin padre) se ignoran al leer y `reclassify` (y con él `triage`) las borra (`_drop_root_suggestions`); nunca una fila `curated=1`. Las deja el código 7.2.x de una sesión abierta, que no excluye la raíz `proyecto` de sus candidatos. Con la raíz `cliente` todavía presente (paso 3 pendiente), opera degradado: eje proyecto vacío, sus hijos como temas sin eje.
- **`bootstrap/seed-pendings-taxonomy.py`**:
  - `--apply` aborta sin respaldo ni escritura si la base no pasó el paso 3 y conserva la raíz `cliente` (`AxisStepPending`): sembrar dejaría el eje partido en dos raíces. Lo revisa antes del respaldo y otra vez dentro de la transacción (si ahí aborta, borra el respaldo recién tomado). El dry-run lo avisa.
  - Re-activa siempre una raíz de eje archivada (`roots_reactivate`): deshace lo que deja la siembra de 7.2.x corrida a mano sobre una base de 7.3.0+.
  - `--rollback` resuelve el choque de slug `proyecto` igual que el paso, en vez de abortar.
- **`hooks/lib/_guided.py`**, **`bootstrap/neb-migrate.py`**, **`bootstrap/migrate-neb-db.py`**: un paso `exclusivo` que encuentra la base en uso queda pendiente y se reintenta en la siguiente corrida; ningún mensaje pide cerrar sesiones (tampoco el aviso de `neb-logbook.db` reaparecido).
- **`bootstrap/neb-bootstrap-context.py`**: la escritura del arranque abre la base con `mode=rw`, así que nunca crea un `neb.db` vacío.
- **`commands/migrate.md`**: sin el menú «Ya las cerré / Después»; un solo `apply --guiados` y los exclusivos pendientes se reportan en una línea. `--sin-exclusivos` queda para uso a mano.
- **`migrations/7.3.0.py`**: `compas-proyectos` sin el tope de 1 MB (ya no responde `manual`) y con un `compas.md` de solo lectura: le quita la protección para reemplazarlo y el archivo nuevo la conserva (si no puede copiarle los permisos, es fallo con el original intacto; `7.4.0:compas-tema-proyecto` igual, y su `detalle` dice si quitó la protección).
- **`migrations/7.3.0.md`**, **`migrations/7.0.0.md`**, **`migrations/README.md`**: sin peticiones de cerrar sesiones.
- **`tooling/migrations.md`**: regla de `min_code`, atributos nuevos del paso 3, la reparación, la siembra con el paso pendiente y las sugerencias sobre una raíz. **`tooling/logbook.md`**, **`tooling/pendings.md`**, **`skills/logbook/SKILL.md`**, **`hooks/README.md`**: textos alineados.
- Pruebas: las que afirmaban el bloqueo de 7.3.0 se invierten (`TestPaso2DetenidoNoBloqueaEn740` y afines); `(3, 3)` pasa a `(3, 2)`; nuevas `TestReparacionMinimaDelPaso3` y `TestSeedPaso2DetenidoAborta`.

## [7.3.0] - 2026-11-24

> **Minor con cambios incompatibles** (decisión del mantenedor: la serie se queda en 7). El eje «cliente» de los pendientes pasa a llamarse **proyecto**, `compas.md` pierde el dato Roadmap y `triage` deja de releer la brújula y de consultar la base por pendiente. Corte limpio: no hay lectura dual ni alias. El paso de base 3 sube la mínima compatible a 3: una 7.2.x o anterior deja de operar la base en cuanto 7.3.0 la migra, y lo dice el arranque. Trae la migración guiada `migrations/7.3.0.md` y `.py`. Sale de los pendientes `[neb-compas-sin-roadmap-y-eje-repo]` y `[neb-pendings-eficiencia-triage]` (20-nov-2026).
>
> - **Cambios incompatibles**:
>   - CLI de `hooks/lib/pendings.py`: `triage --proyecto` y `curate --proyecto` reemplazan a `--cliente`, que ahora es «flag desconocido». El JSON de `triage` trae `proyecto`, `suggested_proyecto` y `catalog.proyecto` en lugar de `cliente`, `suggested_cliente` y `catalog.cliente`.
>   - `rank` solo acepta `"<criterio>"`; `rank --roadmap <proyecto>` y la detección de un roadmap en el criterio desaparecen, igual que `NEB_ROADMAP_DIR`.
>   - `write-compas` toma objetivos de 3 o 4 elementos: `["nombre", peso, ["tópico", ...]]` o `[..., {"<proyecto>": bonus}]`. La forma de 5 (con roadmap) responde `{"ok": false, "error": …}` y no escribe.
>   - `compas.md` v3: `- **Proyectos:**` reemplaza a `- **Clientes:**` y no hay `- **Roadmap:**`. `parse_compas` ya no reconoce esas dos líneas: un `compas.md` sin migrar pierde sus bonos hasta que corre la migración guiada, que el arranque ofrece mientras falte.
>   - `bootstrap/seed-pendings-taxonomy.py`: el catálogo (`--catalog`) y cada item de `--from` usan la llave `"proyecto"`; una llave `"cliente"` es error explícito, antes de respaldar o escribir.
>   - Un paso 2 detenido ya no deja la base operando en la versión 1: el paso 3 no tiene `espera`, así que la base responde `paso-bloqueado` hasta resolver lo que detiene al paso 2, que es un SQLite anterior a 3.35.5 (se resuelve con un Python que traiga 3.35.5 o superior) o una vista, un trigger o un índice creado a mano que usa lo retirado (el motivo dice el `DROP` que lo quita).
> - **Antes de actualizar**:
>   1. Corre `neb-migrate.py status` (en `bootstrap/` del clon o del plugin). Si la versión de esquema de la base es 1 o el paso 2 aparece detenido, resuélvelo antes con lo que indica su motivo: con 7.3.0 la base se bloquea mientras siga así.
>   2. Cierra las sesiones con neb 7.2.x o anterior: en cuanto el paso 3 deja la base en la versión 3, dejan de operarla.
>   3. Actualiza el plugin y, si tienes clon en `NEB_HOME`, el clon, los dos juntos. Con la actualización automática del plugin encendida, 7.3.0 rige desde la siguiente sesión: haz el punto 1 antes.
>   4. Abre una sesión: la primera conexión aplica el paso 3 (con respaldo). El arranque ofrece la migración guiada 7.3.0 (`/neb:migrate`): `compas-proyectos` y `vacuum-neb-db` corren solos con respaldo; el vacuum pide cerrar las demás sesiones.
> - **Volver atrás**: regresa clon y plugin a 7.2.x; `neb-migrate.py restore <neb-backups/neb.pre-paso-3.<fecha>.db>` devuelve la base al contenido previo al paso 3, y `neb-backups/compas.pre-7.3.0.<fecha>.md` copiado a `~/.claude/compas.md` devuelve la brújula. `restore` no acepta `neb.pre-vacuum.*.db`.

### Added
- **`migrations/7.3.0.py`** y **`migrations/7.3.0.md`**: pasos guiados libres.
  - `compas-proyectos`: detecta un `~/.claude/compas.md` con `- **Clientes:**`, `- **Roadmap:**` o versión menor a 3; respalda en `neb-backups/compas.pre-7.3.0.<fecha UTC>.md` y lo reescribe a v3 con los mismos bonos. Sin compas o ya migrado: `sin-cambio`.
  - `vacuum-neb-db`: se ofrece cada vez que la base pasa del 25 % de páginas libres y de 1 MB (mantenimiento, no una sola vez). Comprueba antes el espacio en disco (sin espacio queda pendiente, sin crear nada); respalda con la API de backup en `neb-backups/neb.pre-vacuum.<fecha UTC>.db`, corre `VACUUM` + `PRAGMA optimize` y conserva solo la copia más reciente. `exclusivo`, con su propia condición que retiene el candado. No cambia `auto_vacuum`. Medido sobre una copia de una base real: 45.9 MB → 4.2 MB.
- **`hooks/tests/test_migration_7_3_0.py`**: los dos pasos guiados con su falla sembrada.

### Changed
- **`hooks/lib/_migrations.py`**: paso de base 3, «eje proyecto (7.3.0)», y `SCHEMA_VERSION = 3`. Renombra la raíz `cliente` a `proyecto` (slug, nombre y la descripción que puso el seed) y nada más. `min_code = 3`, `destructivo` (respaldo verificado), sin `espera`. Sin raíz `cliente` no hace nada; su `precheck` lo detiene si ya existe un tema con slug `proyecto` y el motivo dice cómo renombrarlo. Sobre una copia de una base real: 418 filas curadas pasan al eje sin tocar ninguna otra tabla.
  - La poda de respaldos de pasos de base es por paso: queda el último `neb.pre-paso-<N>.*.db` de cada paso destructivo. Antes, el respaldo de un paso nuevo borraba el de los anteriores, y el paso 3 habría borrado `neb.pre-paso-2`, la única copia con las columnas de equipo.
- **`hooks/lib/pendings.py`**:
  - Eje `proyecto` (`AXIS_ROOTS = ("proyecto", "topico")`), `project_bonus` en lugar de `client_bonus`; se retira todo el orden fino por roadmap.
  - `triage` lee `compas.md` una vez por llamada, carga las filas de `pending_topic` de todos los pendientes en una consulta y las señales intrínsecas por lotes, y filtra `--proyecto`/`--topico` en SQL. Sobre una copia de una base real (702 abiertos): de 0.51–0.56 s a 0.21–0.24 s, con banda, score, origen y orden idénticos a 7.1.0.
  - `neb_fts` solo indexa temas (el matching nunca consultó los cuerpos de pendientes); el primer rebuild limpia las filas `pending` de 7.2.x.
  - `classify` guarda como máximo 3 sugerencias por eje (las de temas sin eje, todas: cuentan para la banda). `archive()` y `on_work_archived()` borran las sugerencias del pendiente en su misma transacción; un obsoleto reactivado las recupera en el siguiente `triage`.
- **`bootstrap/seed-pendings-taxonomy.py`**: llave `proyecto`, raíz `proyecto`; `--rollback` con un respaldo anterior a 7.3.0 renombra la raíz `cliente` en la misma transacción.
- **`bootstrap/seed-pendings-taxonomy.py`** (dry-run): sobre una base que aún no pasa el paso 3 simula el renombre de la raíz y lo avisa, en vez de reportar un plan que el `--apply` no haría.
- **`skills/README.md`**: fila de `pendings-review` en 7.3.0; nuevo `skills/pendings-review/validation-prompts.md`.
- **`tooling/pendings.md`**, **`skills/pendings-review/SKILL.md`**, **`agents/pendings-recommender.md`**, **`workflow/pendings.md`**, **`profiles/self-applied/skills.md`**: eje proyecto, compas v3, `write-compas` de 4 elementos, sin roadmap. Sale § "Normalización slug↔subsistema (roadmap)" de `tooling/pendings.md`.
- **`tooling/migrations.md`**: § "Paso 3: eje proyecto". **`tooling/logbook.md`**: un paso 2 detenido bloquea la base desde 7.3.0; el respaldo que se conserva es el del paso 3.
- **Pruebas**: `test_pendings*.py`, `test_migrations_db.py`, `test_migrations_bootstrap.py`, `test_migracion_700.py`, `test_logbook_cli_local.py` y `test_logbook_migracion_team.py` al contrato nuevo.

### Removed
- `rank --roadmap`, `NEB_ROADMAP_DIR`, `_roadmap_for_topics`, `_detect_roadmap_project`, `_read_roadmap_initiatives`, `_read_roadmap_master_table`, `_roadmap_fine_order` y `--cliente`.

## [7.2.0] - 2026-11-24

> **Minor**: los hooks de sonido (`notify-on-stop`, `notify-on-permission`) suenan en cualquier máquina y SO sin conseguir un WAV aparte. Antes, el sonido por defecto era `personal/chimes-loud.wav` del espacio de trabajo: un archivo que ningún adoptante tenía (está excluido de git y es audio de Windows que no se puede redistribuir), así que el hook callaba sin avisar.
>
> - **Adoptantes**: nada que hacer. Con `wav` nulo suena el sonido nuevo del plugin. Para el `chimes.wav` original de Windows, `"wav": "chimes"`; para su versión fuerte, `"wav": "chimes-loud"`.
> - **Quien tenía `personal/chimes-loud.wav`**: el archivo deja de usarse. `"wav": "chimes-loud"` reproduce el mismo sonido, generado en local.

### Added
- **`hooks/sounds/neb-chime.wav`**: sonido por defecto en todo SO, el primer binario del repo. Es «Alert/Notification Sound» de frosty ham (OpenGameArt, CC0 1.0), pasado a mono, PCM 16 bit, sin cambiar el volumen.
- **`hooks/sounds/README.md`**: ficha de origen y licencia, con fuente, fecha de descarga, sha256 del original y del versionado, y la transformación aplicada.
- **`hooks/lib/notify_sound.py`**: único resolvedor del valor `wav`. Lo usan el dispatcher, el arranque y los scripts invocados directo, por su CLI.
  - Valores: `null`/`"neb"` (el sonido del plugin), `"chimes"` y `"chimes-loud"` (solo Windows) o una ruta absoluta. Cualquier otro caso suena el del plugin y deja el motivo.
  - `"chimes-loud"`: amplifica el `chimes.wav` de la máquina por pico (15926, el del archivo histórico; coincide en cada muestra con diferencia ≤ 1). Lo guarda en `~/.claude/neb-sounds/` con escritura atómica y lo regenera si el original cambia. Si la fuente no es PCM 16 bit o está en silencio, suena el sonido del plugin.
- **Aviso del arranque**: si `notify-on-stop` o `notify-on-permission` están activados (`NEB_HOOKS` o `NEB_PROJECT_HOOKS`) y no suenan como se configuraron, o en Linux/Mac no hay reproductor, el arranque lo avisa con el motivo. No avisa de un hook con `enabled: false`. Solo lee: no genera la caché.
- **`hooks/tests/test_notify_sound.py`**: cada valor de `wav` en Windows y POSIX, la versión fuerte (pico, formato, caché, escritura atómica, fuentes inválidas), el modo de diagnóstico, la CLI y el WAV versionado.

### Changed
- **`hooks/neb-hook.py`**: el dispatcher resuelve el sonido y lo pasa en `NEB_NOTIFY_WAV`. Sin ruta (hook apagado en su JSON, o sin ningún WAV) no lanza el script. Si el resolvedor falla, el script corre sin la variable.
- **`hooks/notify-on-stop.{ps1,sh}`, `hooks/notify-on-permission.{ps1,sh}`**: ya no resuelven `wav` por su cuenta ni conocen `personal/chimes-loud.wav`. Orden: `NEB_NOTIFY_WAV`, luego la CLI del resolvedor (`py`, `python`, `python3` en el `.ps1`; `python3`, `python` en el `.sh`; si uno no imprime nada, como el alias de la Microsoft Store, prueba el siguiente) y, sin Python, `sounds/neb-chime.wav`. En Linux/Mac el sonido ya no depende de `jq`. Si la CLI sale con 3 (el hook está apagado en su JSON, también con `"enabled": "false"`), el script sale sin sonar, aun sin `jq`.
- **`bootstrap/neb-bootstrap-context.py`**: el aviso de los hooks de sonido (`_sound_notice`).
- **`tooling/notify-on-stop.md`**, **`tooling/notify-on-permission.md`**, **`hooks/README.md`**: tabla de valores de `wav`, el aviso del arranque, la activación sin conseguir un WAV y escenarios de verificación nuevos.
- **`hooks/tests/test_neb_hook.py`**, **`hooks/tests/test_bootstrap_context.py`**: `NEB_NOTIFY_WAV` en el hijo del dispatcher y el aviso del arranque.
- **`.gitattributes`**: `*.wav binary`.
- **`methodology/platform-assumptions.md`**: R27 suma que la copia en caché trae los binarios del repo intactos, probado antes de publicar con un marketplace local que apunta al clon (mismo sha256 de `neb-chime.wav`). También suma como consumidores a `hooks/lib/notify_sound.py` y los `notify-on-*`.

## [7.1.0] - 2026-11-24

> **Minor**: nueva vía de instalación y actualización. El README ya no lista los comandos `/plugin`: da un prompt para copiar que apunta a `INSTALL.md`, y Claude sigue esas instrucciones.
>
> - **Adoptantes**: nada que hacer. Para ponerte al día, puedes usar el prompt del README.

### Added
- **`INSTALL.md`** (raíz): instrucciones dirigidas a Claude para instalar o actualizar Neb.
  - **Requisitos**: Git Bash en Windows, localizado por `CLAUDE_CODE_GIT_BASH_PATH` o junto a `git.exe`; no por `where bash`, que suele dar el de WSL. Python 3 con SQLite ≥ 3.35.5 como `python` o `python3` desde Git Bash, el mismo intérprete del `SessionStart`; `py` y el alias de la Microsoft Store no cuentan.
  - **Detección**: con `claude plugin list --json`, o con `installed_plugins.json` como respaldo, de cualquier `neb@<marketplace>` en cualquier `scope`. Si hay varias copias, un menú para desactivar o desinstalar las sobrantes.
  - **Instalación**: `neb@neb`, o `neb@<name>` cuando el equipo tiene marketplace propio, con verificación al final.
  - **Actualización**: la referencia es la `source` del plugin en su marketplace (`main` de `stradinov/neb` salvo `ref` o `sha` fijos). Reporta si la actualización automática está encendida y si tiene efecto (`DISABLE_AUTOUPDATER` sin `FORCE_AUTOUPDATE_PLUGINS`). Resume el CHANGELOG entre la versión instalada y la de referencia, y ofrece `claude plugin marketplace update` + `claude plugin update`.
  - **Clon**: lo revisa si hay `NEB_HOME` (adelante, atrás, divergido, con cambios sin confirmar). Solo ofrece clonar si el usuario va a contribuir.
  - **Cierre**: pide una sesión nueva o `/clear`, porque `/reload-plugins` no vuelve a inyectar el arranque. Si no hay espacio de trabajo, `/wakeup`.
  - Cada cambio de configuración pasa por un menú, y los comandos `/` los teclea el usuario.

### Changed
- **`README.md`** § "Cómo empezar": el prompt para copiar sustituye a los comandos `/plugin`, `/reload-plugins` y `/wakeup`.
- **`docs/user-guide.md`** § "Instalar": el prompt pasa a ser la vía corta y los comandos quedan como vía manual. § "Mantener Neb al día": el mismo prompt aparece como forma de actualizar.
- **`methodology/platform-assumptions.md`**: `INSTALL.md` aparece entre los usos de R28 y R29.

## [7.0.2] - 2026-11-21

> **Patch**: el skill `/logbook` aclara cómo actuar en los casos donde fallaba en uso (flujo 10 del REQ `neb-retiro-team-y-dual-mode`: 7 de 11 casos de `validation-prompts.md` cumplían con 7.0.0). No cambia el código que se ejecuta fuera de las pruebas ni la base.
>
> - **Adoptantes**: nada que hacer; el skill nuevo llega con el plugin.

### Changed
- **`skills/logbook/SKILL.md`**:
  - Tabla «palabra del skill → comando del CLI»: `retomar` no es comando de `logbook.py` (con un id corre `LB show <id>`; con la ruta de un Change MD no llama al CLI). Antes, la sesión mandaba `retomar` y `traza` al CLI y recibía «subcomando desconocido».
  - Listar: dos tablas (con REQ y exploratorias) y la antigüedad relativa, calculada contra la hora actual, no la fecha.
  - `retomar <id>` de un REQ: tras el checkout entrega el prompt para la sesión nueva y se detiene; no continúa el trabajo en la sesión actual. Si el checkout falla, lo reporta sin forzarlo.
  - Pedidos de quedarse con un trabajo («toma el mando del REQ 12», «quédate con ese REQ») cuentan como tomar, retirado en 7.0.0, aunque nombren un id: no se tratan como `retomar`. Los de continuar («retoma el 12») sí son `retomar`.
  - Un argumento numérico (con o sin `#`) es un id; uno que termina en `.md` o trae `/` o `\` es la ruta de un Change MD; un nombre de REQ se busca por `req_slug`. Un id inexistente se reporta con la salida hacia `/logbook`.
- **`skills/logbook/validation-prompts.md`**: los esperados de los casos 1, 2, 3 y 5 piden lo anterior, y el caso 2 comprueba que el repo no cambió.
- **Pruebas**: `test_migracion_700.py` escapa la carpeta temporal en sus dos `glob.glob` (un temporal con corchetes las hacía fallar sin motivo, el mismo caso que 7.0.1 corrigió en `test_machine_config.py`), y `test_setup_workspace.py` cita la versión 7.0.1 en lugar de 6.49.1.

## [7.0.1] - 2026-11-21

> **Patch**: cinco `glob.glob` del mecanismo de migraciones y un `compgen -G` de `setup-workspace.sh` armaban su patrón con una ruta del dev sin escaparla. Con `[` o `]` en esa ruta (un usuario `dev[1]`), el patrón `x[1]` coincide con `x1`. La migración guiada cargaba las migraciones de otra carpeta, las tres podas de respaldos borraban en otra carpeta y no en la propia, y `setup-workspace.sh` podía tomar el marker de workspace de otra carpeta o no ver el propio. Ahora la ruta va escapada (`glob.escape`; en bash, entre comillas).
>
> - **Sitios**: `hooks/lib/_machine.py` (poda de respaldos de `settings_env_remove`), `hooks/lib/_guided.py` (registro de `migrations/<versión>.py`), `hooks/lib/_migrations.py` (`prune_backups` y `list_backups`), `bootstrap/neb-migrate.py` (poda de `neb.pre-restore.*` tras `restore`) y `bootstrap/setup-workspace.sh` (`_is_workspace`).
> - **Comportamiento que cambia**: ninguno con una ruta sin `[`, `]`, `*` ni `?`.
> - **Adoptantes**: nada que hacer.

### Added
- **Pruebas**: una por sitio, con un directorio `x[1]` junto a un señuelo `x1`; reprueban sin la corrección. `test_machine_config.py` (1), `test_migrations_guided.py` (1), `test_migrations_db.py` (3) y `test_setup_workspace.py` (nuevo, 2: corre solo la función, extraída del script).

### Fixed
- **`hooks/lib/_machine.py`**, **`hooks/lib/_guided.py`**, **`hooks/lib/_migrations.py`**, **`bootstrap/neb-migrate.py`**: el directorio del patrón de `glob.glob` pasa por `glob.escape`.
- **`bootstrap/setup-workspace.sh`**: `_is_workspace` recorre `"$d"/*/overlays/detect-profile.local.sh` con la ruta entre comillas, en lugar de `compgen -G`, que leía la cadena entera como patrón.
- **`hooks/tests/test_machine_config.py`**: el helper `backups()` también escapa el directorio (un temporal con corchetes lo hacía fallar sin motivo).

### Notas
- Lo señaló el gate de Fase 4 de 7.0.0 (REQ `neb-retiro-team-y-dual-mode`), que corrigió el mismo patrón en `migrations/7.0.0.py` antes de publicar. El `Path.glob` de `bootstrap/assemble-changelog.py` no tiene el defecto: solo interpreta como patrón su argumento, no la ruta base.

## [7.0.0] - 2026-11-21

> **Major**: neb queda local. Se retiran el cliente del backend central de la bitácora y el candado de relevo entre devs, y la base solo se llama `~/.claude/neb.db`. **Cambia fuerza normativa**: la entrega temprana del registro pierde el disparador «entorno compartido», y el relevo a otra máquina o a otro dev va solo por git. Major porque salen verbos del CLI, dos variables de entorno, un marcador de proyecto, 19 columnas, 2 índices y una tabla de la base (paso de base 2, que sube la mínima compatible a 2: una 6.48.x o 6.49.x deja de operar la base, con aviso del arranque), y el resolvedor que aceptaba dos nombres de archivo. Trae la primera migración guiada (`migrations/7.0.0.md` y `.py`). Sale del pedido del dev del 19-nov-2026: retirar el dual-mode del núcleo para todos, con el proyecto del backend en pausa indefinida.
>
> - **Qué deja de existir**:
>   - Los verbos `sync`, `sync-status`, `claim`, `release`, `forced-release` y `request` de `logbook.py`, con sus alias del skill y del comando (`estado-sync`, `tomar`, `liberar`, `liberar-forzado`, `solicitar`). Responden por `stdout` un JSON fijo con `"motivo": "verbo-retirado"` y nunca entran al modo captura. `search`, retirado en 6.41.0, pasa al mismo diccionario.
>   - Las variables `NEB_LOGBOOK_ENDPOINT` y `NEB_LOGBOOK_TOKEN` y el marcador `<!-- neb-logbook: central -->` del `CLAUDE.md` de un proyecto. Ya no los lee nada.
>   - El dueño, el candado y la cola de salida de cada trabajo (`owned`/`released`/`takeover_requested`) y la tabla `event`.
>   - El nombre `neb-logbook.db` como base válida.
> - **Qué se queda**: la captura de works (`req` y `exploratory`); `list`, `show`, `rename` y `archive` (con el gancho de pendientes); el REQ vinculado (`link`, `trace`, `unlink`); los pendientes; y el relevo por git: `## Relevo` del Change MD, plan aprobado, rama y `/logbook retomar <ruta-del-Change-MD>`. El hook conserva el nombre `logbook-sync` y la tabla `session_sync` conserva el suyo.
> - **Antes de actualizar**: si tienes encendida la actualización automática del plugin (viene apagada; `methodology/platform-assumptions.md` R28 y R29), 7.0.0 puede descargarse sola y regir desde tu siguiente sesión. Si prefieres decidir cuándo, apágala antes de que salga 7.0.0, con `py "<plugin>\hooks\lib\autoupdate.py" disable` en Windows o `python3 "<plugin>/hooks/lib/autoupdate.py" disable` fuera de Windows, donde `<plugin>` es la carpeta del plugin en el caché (`~/.claude/plugins/cache/<marketplace>/neb/<versión>`). El cambio rige desde la siguiente sesión: no frena una descarga que ya ocurrió.
>   1. Cierra las sesiones de Claude que sigan con una versión de neb anterior a 6.48.0: no conocen la regla de compatibilidad de la base y, en cuanto el paso de base 2 la deja en la versión 2, dejan de capturar sin aviso visible (6.x no abre una base sin sus columnas de equipo). Las de 6.48.0 y 6.49.0 tampoco la operan: dejan de capturar y lo dicen al abrir su siguiente sesión o al compactar; ciérralas también.
>   2. Actualiza el plugin (`claude plugin update neb@<marketplace>`) y, si tienes clon en `NEB_HOME`, el clon, los dos juntos.
>   3. Abre una sesión. Si tu máquina tiene algo de lo que 7.0.0 retira (la base con el nombre `~/.claude/neb-logbook.db`, `NEB_LOGBOOK_ENDPOINT` o `NEB_LOGBOOK_TOKEN` en el `env` de `settings.json` o en tus variables de usuario, respaldos `settings.json.bak-neb-*` que traen el token), neb te ofrece la migración guiada en una sesión nueva (`/neb:migrate`). El cambio de nombre corre solo, con respaldo, y pide cerrar antes las demás sesiones; lo que no deja respaldo te lo pregunta en un menú.
>   4. La primera conexión de 7.0.0 sobre `neb.db` aplica el paso de base 2: respalda la base en `neb-backups/` y borra el esquema de equipo en una sola transacción. Si una vista, un trigger o un índice creado a mano usa lo retirado, o tu Python trae un SQLite anterior a 3.35.5, el paso no borra nada, la captura sigue y el arranque y `neb-migrate.py status` dicen qué hacer.
> - **Requisito nuevo**: Python 3 con SQLite 3.35.5 o superior (`DROP COLUMN`); en Windows, Python 3.12 o superior lo trae. neb no descarga nada: el motivo del paso detenido apunta a https://www.python.org/downloads/.
> - **Si no le cambias el nombre a la base**: neb no crea una base nueva ni toca la vieja. La captura se omite, el arranque ofrece la migración guiada y cada CLI de `logbook.py` y `pendings.py` responde `{"ok": false, "motivo": "base-sin-migrar", "detalle": "…", "accion": "…", "comando": "…"}`: `accion` es `/neb:migrate`; `comando`, el migrador a mano. Nada se pierde ni se bifurca.
> - **Si ya existe un `neb.db`**: si es usable, esa es la base que neb usa y `neb-logbook.db` queda sin uso. Si no está vacío y no es usable, el cambio de nombre no lo pisa: muévelo fuera de `~/.claude` y vuelve a correr `/neb:migrate`.
> - **Variables**: la migración guiada quita `NEB_LOGBOOK_ENDPOINT` y `NEB_LOGBOOK_TOKEN` del `settings.json` de tu dir de configuración y, en Windows, de tus variables de usuario; fuera de Windows, o si la variable está a nivel de máquina, te dice cómo quitarla a mano. Quitar el token no lo revoca: si sigue vivo en el servidor central, revócalo ahí. Las sesiones y terminales ya abiertas conservan las variables hasta reiniciarse. El `env` del `settings.json` de un proyecto y el marcador `<!-- neb-logbook: central -->` de cada `CLAUDE.md` quedan inertes y se quitan a mano.
> - **Volver atrás**: regresa primero clon y plugin a la versión anterior. Con 6.48.0 o posterior, `neb-migrate.py restore <neb-backups/neb.pre-paso-2.<fecha>.db>` (en `bootstrap/` del clon o de `~/.claude/plugins/cache/<marketplace>/neb/<versión>`, con `<versión>` la anterior a 7.0.0 a la que regresaste; `py` en Windows, `python3` fuera) devuelve la base al contenido previo al paso 2 (`tooling/migrations.md` § "Respaldo y vuelta atrás"). Para volver al nombre anterior, mueve `neb.db` fuera de `~/.claude` y copia el respaldo `neb-logbook.db.bak-<fecha>` que dejó el cambio de nombre a `neb-logbook.db`. Lo capturado después del respaldo se pierde.

### Removed
- **`hooks/lib/logbook.py`**: el cliente HTTP, el drenaje y la cola de salida, el opt-in por marcador, los errores de sync y su candado, el índice de `.jsonl` que solo recuperaba el `cwd` de arranque, `cli_lock`, `cli_request`, `cli_search`, el estado de sincronización y las ramas «con central» de `list`, `show`, `rename` y `archive`. `list` ya no emite `owner` ni `lock_state`; `rename` ya no acepta el tercer argumento `[new_project]`.
- **`bootstrap/env.example`**: el bloque del backend central.
- **`general/profile-detection.md`**: la fila del marcador del logbook central. El arranque baja de tamaño.
- **`workflow/logbook.md`**: § "Modelo de ownership" y § "Entorno compartido (disparador opt-in por proyecto)".
- **`tooling/logbook.md`**: § "Backend pluggable", § "Backend central — contrato y disparador (opcional)", § "Semántica degradada del lock en local-only" y § "Retención".
- **Pruebas**: `test_logbook_sync_errors.py`, `test_logbook_req_state_enum.py` y `test_logbook_cli_and_drain.py`.

### Changed
- **`hooks/lib/_migrations.py`**:
  - Paso de base 2, «retiro del esquema de equipo (7.0.0)», y `SCHEMA_VERSION = 2`: borra 14 columnas de `work` (`owner`, `lock_state`, `takeover_by`, `locked_at`, `payload_version`, `origin_dev`, `dirty`, `synced_at`, `remote_id`, `conflict`, `last_error`, `last_error_at`, `transcript_error`, `transcript_error_at`), 5 de `session_sync` (`work_id`, `synced_byte`, `transcript_error`, `transcript_error_at`, `root_cwd`), los índices `idx_work_dirty` e `idx_session_sync_work` y la tabla `event`. `min_code = 2`, `destructivo` (respaldo verificado en `neb-backups/`) y `espera` (7.0.0 funciona con las columnas presentes). `hooks/logbook-schema.sql` sigue siendo el esquema inicial y no se edita.
  - Todo o nada: su `precheck` lo detiene, sin borrar nada, con un SQLite anterior a 3.35.5 (el motivo dice la versión y apunta a https://www.python.org/downloads/) o si una vista, un trigger o un índice creado a mano usa una columna retirada, una vista o un trigger usa `event` (directamente, por otra vista o con un `*`), o una vista ya no abre. El motivo nombra cada objeto y el `DROP` que lo quita; lo muestran el arranque y `neb-migrate.py status`. `aplicar` relee dentro del candado, borra solo lo que existe y falla sin borrar nada si entre el `precheck` y el candado apareció un objeto que lo bloquea (el fallo queda en `schema_step_error` y se reintenta). Sin reconstruir tablas: medido sobre una copia de una base real, el candado dura unos 0.2 s.
  - El paso 1 corre dentro de `BEGIN IMMEDIATE`, sentencia por sentencia y sin los `PRAGMA` del esquema, con relectura de la versión ya con el candado: un paso 1 tardío no vuelve a crear lo que el paso 2 retiró.
- **`hooks/lib/_db_shared.py`**:
  - `resolve_db_path` devuelve siempre `<home>/.claude/neb.db`.
  - `open_default_db(home)` comprueba antes la base sin migrar (`raise_if_unmigrated`): si `neb-logbook.db` existe con datos y no hay un `neb.db` usable (falta, pesa 0 bytes, no tiene la tabla `work` o no es una base SQLite), lanza `UnmigratedDb` antes de crear nada. `UnmigratedDb` deriva de `DbUnavailable` (motivo `base-sin-migrar`), con `detalle`, `accion` (la migración guiada) y `comando` (el migrador a mano, con el intérprete en uso y `--home` cuando el home no es el del usuario). Una base bloqueada no cuenta como sin migrar. El texto se arma solo aquí.
  - `unmigrated_legacy(home)` da el mismo predicado sin abrir nada salvo un `neb.db` ya existente y no vacío.
- **`hooks/lib/logbook.py`**:
  - Despacho: entra a captura solo con exactamente 6 posicionales y un cuarto argumento que sea `Stop`, `SessionEnd` o `PreCompact`. Un verbo retirado responde su JSON; cualquier otro, «subcomando desconocido», sin abrir la base. Antes, un verbo desconocido con 6 o más argumentos creaba un work basura.
  - `cli_main` atrapa `DbUnavailable` (también `UnmigratedDb`) y responde su JSON, también en `link`, `trace` y `unlink`. La captura lo avisa por `stderr` y no crea nada.
  - `show` lista una selección explícita de las 17 columnas que se conservan y ya no trae `events`.
  - Mensajes: «rename OK (work X → Y).» y «archive OK (work X).».
- **Entradas del hook `logbook-sync`** (`hooks/neb-hook.py`, `hooks/logbook-sync.ps1`, `hooks/logbook-sync.sh`): si al payload le falta `session_id`, `cwd`, `transcript_path` o `hook_event_name`, o alguno viene vacío, salen con `exit 0` sin llamar a `logbook.py`. Antes, sin uno de los dos, `logbook-sync.ps1` (Windows PowerShell 5.1 descarta el argumento vacío) y, sin `hook_event_name`, `logbook-sync.sh` dejaban «subcomando desconocido: <session_id>» en el `stdout` del hook; sin `transcript_path`, `neb-hook.py` y `logbook-sync.sh` capturaban con la ruta de respaldo del transcript. `hooks/README.md` lo documenta en «Input».
- **`hooks/lib/pendings.py`**, **`hooks/lib/req_link.py`**: comprueban la base sin migrar antes de abrirla; el `cli_main` de `pendings.py` responde el JSON de base sin migrar. `pendings.on_work_archived(con, work_id)` pierde `dev` y `machine`.
- **`bootstrap/migrate-neb-db.py`**: lo invoca el paso guiado `7.0.0:renombrar-base` (también se corre a mano). `rename(home)` no imprime y devuelve código, mensaje, respaldo y aviso. Acepta un `neb.db` ausente o de 0 bytes y aborta ante cualquier otro, con su tamaño; `--dry-run` revisa solo con `os.path`. Hace checkpoint y exige que `journal_mode=DELETE` devuelva `delete` (lo que solo se logra sin otra conexión abierta); respalda con `Connection.backup()` en `neb-logbook.db.bak-<fecha con microsegundos>`, en un solo archivo y verificado con `integrity_check`, mientras retiene una lectura que impide a otros confirmar escrituras; luego `BEGIN EXCLUSIVE`. Justo antes del cambio de nombre vuelve a comprobar que no hay `-wal`, `-shm` ni `-journal` de ninguna de las dos; un `os.replace` que falla no cambia el nombre. Tras el cambio, avisa si `neb-logbook.db` reapareció y si una sesión anterior escribió ahí, y deja `neb.db` en WAL. Ante un `neb-logbook.db` no vacío que no es una base usable, dice que se mueva fuera de `~/.claude`. No llama a `_connect` ni migra columnas.
- **`bootstrap/neb-migrate.py`**: con la base sin migrar no la abre (abrir `neb.db` lo crearía vacío). `status` responde el estado `sin-migrar` con `detalle` y `accion`; `apply` a secas responde `base-sin-migrar`; `apply --guiados` corre antes los pasos guiados y, si le cambiaron el nombre, después los de base; `skip` se niega y el borrado de un «no» espera a que la base tenga su nombre.
- **`hooks/lib/_guided.py`**: el `aplicar` de un paso libre también puede responder `sin-cambio`.
- **`bootstrap/seed-pendings-taxonomy.py`**, **`bootstrap/migrate-pendings-md.py`**: con la base sin migrar responden por `stderr` el detalle, la migración guiada y el comando del migrador, no «no existe la DB», y salen con código 1. `migrate-pendings-md.py` sale con código 1 siempre que aborta.
- **`bootstrap/neb-bootstrap-context.py`**: la base sin migrar sale en el aviso de migración guiada pendiente (el paso de 7.0.0). El arranque solo mira `neb.db`: no abre la base vieja, ni en solo lectura.
- **`process/execution.md`**: § "Relevo cross-dev (bitácora de relevo)" pasa a § "Relevo por git": Change MD con `## Relevo`, plan aprobado y rama, sin `tomar`, `liberar` ni `solicitar`.
- **Entrega temprana del registro** (`workflow/changes.md` § "Ciclo de vida del draft", `process/version-control.md`, `process/delivery.md`, `process/change-control-gate.md`, `process/documentation.md`, `methodology/change-control-policy.md`, `methodology/vocabulary.md`): el término y la autonomía para confirmar y entregar el registro desde que existe el draft no cambian. Cambia el cuándo: de inmediato al relevar, o cuando el dev pide push; si no, al cierre. `profiles/self-applied/deployment.md`: el título pasa a § "Entrega temprana del registro (al relevar)".
- **`general/profile-detection.md`**: el título pasa a § "Marcadores de proyecto (opt-out de profile/Neb)".
- **`workflow/logbook.md`**: base local de trabajos a medias, para retomarlos. § "Unidad y backend", § "Dos modos", § "Entrada de la bitácora" y § "Ciclo de vida" quedan sin candado, sin publicación y sin nombre alterno del archivo.
- **`tooling/logbook.md`**: § "Base local" (el paso de base 2, todo o nada), § "Salida de `traza`" (el detalle de los campos sale del skill) y § "Base sin migrar" (qué pasa, la migración guiada, el migrador a mano, qué hacer con un `neb.db` no vacío que no sirve o con un `neb-logbook.db` que no es una base usable, y cómo volver atrás). § "Captura (hook `logbook-sync`)" y § "Modos de fallo (defensivo)" quedan sin cola de salida, `cwd` de arranque, opt-in ni publicación; § "Modos de fallo (defensivo)" agrega el payload incompleto del hook. § "Requisitos": SQLite 3.35.5 o superior.
- **`tooling/migrations.md`**: § "Paso 2: retiro de lo de equipo" (qué borra, el `precheck`, la relectura, lo que no detecta y cuánto dura el candado); el paso 1 dentro de su candado; el estado `sin-migrar`; `apply` y `skip` con la base sin migrar; el `sin-cambio` de un paso libre.
- **`migrations/README.md`**: fila de 7.0.0; el `aplicar` de un paso libre puede responder `sin-cambio`, y un paso que actúa sobre otro archivo declara su `condicion`. **`commands/migrate.md`**: `skip` también se niega con la base sin migrar.
- **`README.md`**, **`docs/user-guide.md`**, **`hooks/README.md`**: el requisito de SQLite 3.35.5.
- **`skills/logbook/SKILL.md`**: `description` nueva; ante `base-sin-migrar` muestra el detalle, la migración guiada (`accion`) y el comando a mano, no corre ninguno de los dos sin OK y no reintenta otros verbos; ante `verbo-retirado` explica el retiro y ofrece `retomar <ruta-del-Change-MD>`. `retomar <id>` de un `req` vale en la máquina que lo capturó.
- **`commands/logbook.md`**: `description` nueva y subcomandos sin los del candado ni `estado-sync`.
- **`methodology/vocabulary.md`**: la bitácora sin candado ni identidad de relevo; sale la nota del ENUM de lock.
- **Documentos sin el central, el candado ni el relevo entre devs por la bitácora**: `methodology/platform-assumptions.md` (R4, R22 y R24), `methodology/principles.md`, `workflow/index.md`, `workflow/pendings.md`, `workflow/memory.md`, `workflow/metrics.md`, `hooks/README.md`, `docs/user-guide.md`, `docs/how-it-works.md`, `templates/logbook-entry.md.template`, `templates/change.md.template`, `tooling/pendings.md` y `skills/pendings-review/SKILL.md`.

### Added
- **`migrations/7.0.0.md`** y **`migrations/7.0.0.py`**: la migración guiada de 7.0.0. `renombrar-base` (paso libre exclusivo, con su propia condición sobre `neb-logbook.db`: corre el migrador y declara su respaldo, así que corre solo), `quitar-logbook-settings` (`settings_env_remove` con las dos claves y el token secreto: corre solo si solo está el endpoint, y su respaldo guarda ese par; con el token, menú), `quitar-endpoint-entorno` y `quitar-token-entorno` (`user_env_remove`, menú) y `borrar-respaldos-settings` (paso libre, menú: busca el texto `NEB_LOGBOOK_TOKEN` en los `settings.json.bak-neb-*` del dir de configuración, con tope de 200 archivos y 1 MiB por archivo, sin seguir enlaces ni sacar nada de su contenido). El prompt pide cerrar las demás sesiones antes del cambio de nombre y dice que quitar el token no lo revoca y que las sesiones abiertas conservan las variables hasta reiniciarse.
- **`methodology/vocabulary.md`**: fila «Bitácora de relevo» en el índice de términos canónicos, con «registro local» como forma que no se usa.
- **`skills/logbook/validation-prompts.md`**: casos de validación del skill, incluidos los pedidos de lo retirado y la base sin migrar. El skill queda registrado en `skills/README.md` y en `profiles/self-applied/skills.md`.
- **Pruebas**: resolvedor único y guarda del nombre; el paso de base 2 por la API de pasos sobre una base de 6.45.0 (su DDL es el esquema inicial): respaldo, esquema igual al de una base nueva, todo o nada con un SQLite anterior a 3.35.5 simulado y con vistas, triggers o índices del usuario sobre lo retirado, un objeto creado entre el `precheck` y `aplicar`, candado ocupado, dos procesos a la vez y `journal_mode=DELETE`; despacho de verbos retirados y desconocidos; entradas del hook en silencio cuando al payload le falta un dato; `list`, `show`, `rename` y `archive` locales; JSON de base sin migrar en cada CLI; detalle, migración guiada y comando por `stderr` en la siembra y el migrador de `pendings.md`; migrador con destino de 0 bytes, destino no usable, archivos auxiliares, `--dry-run`, `journal_mode` que no queda en `delete`, escrituras durante el respaldo, `os.replace` fallido y base vieja que reaparece; la migración guiada de 7.0.0 por `neb-migrate.py` (`test_migracion_700.py`); el aviso del arranque con la base sin migrar. Las pruebas que cruzan procesos corren sin el registro real de Windows (`hooks/tests/_sin_registro.py`). La suite de `hooks/` queda en 711 pruebas (2 omitidas).

### Notas
- **Residuos de transición** que salen en 8.0.0: la guarda del nombre anterior, `bootstrap/migrate-neb-db.py`, `migrations/7.0.0.*` (con su fila en `migrations/README.md`), el estado `sin-migrar` de `neb-migrate.py` y su manejo en `apply` y `skip`, el diccionario de verbos retirados, `tooling/logbook.md` § "Base sin migrar", los casos de `validation-prompts.md` que la ejercitan, y las menciones de lo retirado en 7.0.0 y de la base sin migrar en `skills/logbook/SKILL.md` (la cláusula de la `description`, los dos motivos de § "Respuestas que cortan el flujo" y § "Lo que se retiró", salvo la línea de `search`), `commands/logbook.md` (la oración de los retirados en 7.0.0), `workflow/logbook.md` § "Unidad y backend", `tooling/migrations.md` (la viñeta de la base sin migrar en § "Qué corre solo y qué pide al dev" y el estado `sin-migrar` en § "Estado"), `commands/migrate.md` («con la base sin migrar» en el paso 4), la mención de la base sin migrar en el párrafo de entrada de `workflow/logbook.md`, `hooks/README.md` (la oración de la base sin migrar) y el docstring de `hooks/lib/logbook.py`.
- Para reanudar el trabajo de equipo, el cliente y el candado se reconstruyen desde git, en el último commit previo a 7.0.0.

## [6.49.0] - 2026-11-20

> **Minor**: migración guiada. Una versión que pide configurar la máquina del dev (quitar una clave de `settings.json`, una variable de entorno de usuario) lo trae como pasos guiados en `migrations/<versión>.py`, con su prompt en `migrations/<versión>.md`. El arranque avisa y ofrece abrirla en una sesión nueva; `/neb:migrate` la corre. Segunda mitad del REQ `neb-migraciones-de-version` (la primera fue 6.48.0). 6.49.0 trae el mecanismo y ninguna migración guiada: la primera será la de 7.0.0.
>
> - **Paso guiado**: de catálogo (una operación de `hooks/lib/_machine.py` con sus argumentos) o libre (`detectar` y `aplicar` propios). Pendiente es lo que la detección dice en el momento; lo único que se guarda es el «no» del dev, en la tabla `migration_skip`.
> - **Corre solo lo que deja con qué deshacerlo**: un paso de catálogo cuya operación deja respaldo, o un paso libre que lo declara (el programa comprueba que el respaldo declarado sea un archivo nuevo, no vivo y, si es SQLite, en un solo archivo e íntegro). Corre con `neb-migrate.py apply --guiados`, que pasa `/neb:migrate`. Lo demás, como quitar un secreto o una variable de usuario, solo con `apply --include`, que `/neb:migrate` pide al dev en un solo menú.
> - **Catálogo**: `settings_env_remove` (en el settings del dir de configuración en uso; respalda solo los pares que quita, nunca el archivo; con una clave secreta o con nombre de secreto, o una URL con `@`, `?` o `#`, sin respaldo y pide al dev) y `user_env_remove` (registro de usuario de Windows; nunca guarda ni imprime el valor; a nivel de máquina o fuera de Windows, `manual`).
> - **Cambia fuerza normativa**: en el repo `neb`, un REQ que pide configurar la máquina o un paso que necesita al dev trae `migrations/<X.Y.Z>.md` y `.py`, con su fila en `migrations/README.md`, probados en Fase 4 (`CLAUDE.md` § "Agregar una migración guiada"); `process/version-control.md` § "Flujo al cerrar REQ" lo verifica. Una versión con un paso libre que corre solo suma el rol Security Reviewer a su gate de Fase 4 (`profiles/self-applied/roles.md`). La colisión de versión renombra también `migrations/<X.Y.Z>.*`.
> - **Comportamiento que cambia**: `neb-migrate.py apply` ya no crea la base si no existe, y a secas sigue corriendo solo los pasos de base (los guiados, con `--guiados`). Una migración guiada que no carga, o un paso cuya detección falla, cuenta en el aviso del arranque y deja `apply --guiados` sin `ok`.
> - **Adoptantes**: nada que hacer en esta versión.

### Added
- **`hooks/lib/_guided.py`**: `GuidedStep`, registro de `migrations/<versión>.py` (orden por versión semántica; un nombre que no es versión se ignora; un archivo que no carga se reporta sin detener a los demás; argumentos de catálogo validados al cargar), detección, `migration_skip`, comprobación del respaldo declarado de un paso libre y de la condición de un paso `exclusivo` (antes de actuar y otra vez con `ctx.exclusivo_ok()`; la condición por omisión exige que ninguna otra conexión tenga la base abierta en ese momento). El mensaje de una excepción de un paso libre no se reporta: puede traer valores.
- **`hooks/lib/_machine.py`**: catálogo `settings_env_remove` y `user_env_remove`.
- **`bootstrap/neb-migrate.py`**: `status` suma los pasos guiados pendientes (con su clase) y omitidos; `apply --guiados [--include <id>…] [--sin-exclusivos]` corre los pasos guiados que corren solos y los incluidos; `skip <id>` (sin base, o con una base más nueva sin la tabla, se niega); `schema` imprime también `migration_skip`.
- **`commands/migrate.md`**: `/neb:migrate`, con el árbol del plugin (el mismo que mira el aviso).
- **`migrations/README.md`**: índice (vacío) y formato de los dos archivos.
- **`bootstrap/neb-bootstrap-context.py`**: aviso de migración guiada pendiente, con tope `GUIDED_NOTICE_MAX` (900 unidades UTF-16); solo lee.
- **`methodology/platform-assumptions.md`**: R30 (un aviso del arranque puede pedir proponer una sesión nueva; un comando de plugin como prompt de esa sesión corre).
- **`methodology/vocabulary.md`**: «migración guiada», «paso guiado».
- **`CLAUDE.md`** § "Agregar una migración guiada"; `migrations/` en la lista de carpetas con `README.md`.
- **Pruebas**: `test_migrations_guided.py` (50, con el aviso del arranque) y `test_machine_config.py` (27), contra un árbol y un registro de prueba (nunca el registro real); `test_usage_tracker.py` suma 2.

### Changed
- **`hooks/lib/usage-tracker.py`**: `update_json` acepta quitar una subclave (marca `DELETE` en la tupla de cambios) y verifica que ya no esté.
- **`profiles/self-applied/roles.md`** § "Subagentes por fase": Security Reviewer en el gate de Fase 4 de una versión con un paso guiado libre que corre solo.
- **`tooling/migrations.md`** § "Migración guiada" y § "Estado", **`tooling/index.md`**, **`process/version-control.md`**, **`docs/user-guide.md`** § "Mantener Neb al día", **`hooks/README.md`**.

## [6.48.0] - 2026-11-20

> **Minor**: `neb.db` guarda su versión de esquema y cada módulo usa el esquema de su propio árbol. Arregla la mezcla de versiones que destapó el REQ de 7.0.0: un módulo con `NEB_HOME` apuntando a un árbol de otra versión tomaba de ahí el esquema y la conexión fallaba en silencio (`pendings.py list` respondía `[]`). Primera mitad del REQ `neb-migraciones-de-version`; la migración guiada (configuración de la máquina) llega en 6.49.0.
>
> - **Paso de base**: un cambio del esquema escrito en código (`hooks/lib/_migrations.py`), aplicado en la primera conexión de la versión que lo trae, todo o nada. 6.48.0 trae solo el paso 1, que es el esquema de 6.47.0: tu base no cambia de contenido, gana las tablas `schema_step` y `schema_step_error`.
> - **Compatibilidad**: si la base es más nueva que el código pero compatible, opera; si no, no la toca, cada CLI responde `{"ok": false, "motivo": "base-incompatible", …}` y el arranque avisa qué actualizar. Que plugin y clon tengan versiones distintas no es aviso mientras los dos entiendan la base.
> - **Respaldo**: antes de un paso que borra datos, copia verificada a `~/.claude/neb-backups/` (queda 1). Vuelta atrás con `bootstrap/neb-migrate.py restore`; de 6.48.0 a 6.47.0 no hace falta (el paso 1 no borra nada y 6.47.0 opera la base).
> - **Cambia fuerza normativa**: en el repo `neb`, un REQ que cambia el esquema de `neb.db` escribe y prueba su paso de base en Fase 4 (`CLAUDE.md` § "Agregar un paso de base") y `process/version-control.md` § "Flujo al cerrar REQ" lo verifica; si sube la mínima compatible, es major. `hooks/logbook-schema.sql` deja de editarse.
> - **Comportamiento que cambia**: con la base ya en versión 1, el esquema inicial no se reaplica en cada conexión; una tabla borrada a mano deja de recrearse sola.
> - **Adoptantes**: no hay migración manual. Conviene que 6.48.0 llegue a tus máquinas antes de 7.0.0: una sesión abierta con una versión anterior no conoce la regla de compatibilidad. Si registraste la captura con el wrapper del clon en `settings.json` (`logbook-sync.ps1`/`.sh`), esa captura corre desde el clon: actualízalo también (`git pull`).

### Added
- **`hooks/lib/_migrations.py`**: `SCHEMA_VERSION`, pasos de base (`Step`: `aplicar`, `min_code`, `destructivo`, `espera`, `precheck`), lectura de la versión (`schema_step`) y del último fallo (`schema_step_error`), respaldo verificado con la API de backup en un solo archivo y poda, `DbUnavailable` / `IncompatibleDb`, lectura de solo lectura para el arranque. Tras un fallo guardado, 10 minutos sin reintentar (`neb-migrate.py apply` reintenta ya); `aplicar` recibe la conexión sin control de la transacción, así que un paso termina confirmado entero o revertido entero; si otro proceso avanzó la base, la regla de compatibilidad se vuelve a aplicar. Sin imports de módulos hermanos.
- **`bootstrap/neb-migrate.py`**: `status [--json]` (solo lectura), `apply`, `restore <archivo> [--remigrar]`, `schema`.
- **`tooling/migrations.md`**: esquema con el módulo, versión y compatibilidad, pasos de base, cómo escribir un paso, respaldo y vuelta atrás, estado. Fila en `tooling/index.md`.
- **`methodology/vocabulary.md`**: «paso de base», «versión de esquema», «mínima compatible».
- **`CLAUDE.md`** § "Agregar un paso de base".
- **Pruebas**: `test_migrations_db.py` (50) y `test_migrations_bootstrap.py` (10); `test_cli_schema_fallback.py` suma 4 (NEB_HOME ajeno, JSON `base-incompatible` en cada CLI, captura que no escribe, salida 1 de los scripts de `bootstrap/`).

### Changed
- **`hooks/lib/_db_shared.py`**: `_connect` toma el esquema inicial del árbol del módulo, fija `busy_timeout`, `foreign_keys` y `journal_mode=WAL` en cada conexión, delega en `_migrations` y corre dos reparaciones solo con `V <= C` (`uq_pending_slug` si falta; limpieza de transcripts de 6.41.0). Lanza `DbUnavailable` en base incompatible o paso bloqueado; si no, conexión o `None` como antes. Nuevo `open_default_db(home)`. Se conservan `_migrate`, `_table_exists`, las tuplas de columnas y el posicional `schema_path` para las pruebas.
- **`hooks/lib/logbook.py`, `pendings.py`, `req_link.py`**: abren con el esquema de su árbol; `cli_main` atrapa `DbUnavailable` una vez y responde el JSON; la captura y `sync_main` la atrapan y no escriben. El 5.º argumento de la captura ya no decide el esquema.
- **`bootstrap/migrate-pendings-md.py`, `seed-pendings-taxonomy.py`**: ante `DbUnavailable`, motivo por `stderr` y salida 1.
- **`bootstrap/neb-bootstrap-context.py`**: aviso de base que el plugin o el clon ya no pueden operar, o de paso de base detenido; lee la base en `mode=ro` y nunca la crea (tope `DB_NOTICE_MAX`).
- **`hooks/logbook-schema.sql`**: solo comentarios; es el esquema inicial y no se edita.
- **`process/version-control.md`** § "Flujo al cerrar REQ" (paso nuevo), **`profiles/self-applied/deployment.md`** § "Validación" (un paso de base se prueba sobre una copia de una base real), **`tooling/logbook.md`**, **`tooling/pendings.md`**, **`workflow/logbook.md`**, **`hooks/README.md`**, **`templates/logbook-entry.md.template`**, **`docs/user-guide.md`** § "Mantener Neb al día".
- **`hooks/tests/test_logbook_req_link.py`**: la base legada simulada también borra la tabla de versión (una base anterior a 6.48.0 no la tiene).

## [6.47.0] - 2026-11-19

> **Minor**: la plantilla de briefing pide al revisor el texto literal de la corrección que cae en el registro del REQ o en el changelog, y dónde cae. **Cambia fuerza normativa**: instrucción nueva en todo briefing; ningún gate cambia. Sale de la retroalimentación del REQ `neb-menores-de-gate-sin-re-revision` (6.46.0): la corrección menor exige que el revisor haya dejado el texto literal, y la plantilla no se lo pedía.
>
> - **Efecto indirecto**: la corrección menor de 6.46.0 aplicará más veces, y con ella su riesgo (una corrección de registro o changelog que nadie vuelve a revisar).
> - **Evidencia**: un solo REQ, sin control. En el REQ de origen, 6 de 8 briefings llevaron a mano una frase parecida, que pedía el texto literal de toda corrección de redacción: los 5 que tuvieron hallazgos lo trajeron y los 2 sin la frase no. La oración publicada es más acotada y no se midió tal cual.
> - **Límite**: el texto del revisor no es fuente; el rol principal lee la fuente antes de aplicarlo (`methodology/principles.md` § "Suposiciones explícitas antes de afirmar"). El tope de 300 palabras del reporte no cambia.
> - **Adoptantes**: no hay migración. Aplica desde el siguiente briefing.

### Changed
- **`process/plan-review.md`** § "Plantilla de briefing para subagentes", «Tu tarea»: oración nueva tras la de «Intención sobre letra». Si la corrección de un hallazgo cae en el registro del REQ o en el changelog, el revisor escribe el texto literal que propone y dice dónde cae: archivo y línea, o el texto que reemplaza.

## [6.46.0] - 2026-11-19

> **Minor**: la corrección menor de un hallazgo de gate ya no pide por sí sola otra pasada de revisor. **Cambia fuerza normativa**: se relaja la condición de paso de los gates de Fase 4 y de Fase 7, que hasta ahora exigía re-revisar toda corrección o descartarla con OK del dev. Sale de la retroalimentación del REQ `neb-plan-review-ronda-final-frases-normativas` (6.44.0): la condición de paso no distinguía gravedad y cada menor costaba una pasada completa.
>
> - **Qué es una corrección menor**: cumple tres condiciones a la vez. El revisor dejó en su reporte el texto literal; el rol principal lo aplica sin cambiarle nada, y lo corregido no tiene dependientes que ese texto deje sin actualizar; y el diff no toca el entregable: cae solo en el registro del REQ o en el changelog. Si falta una, rige la re-revisión. No la decide la gravedad que juzgue el rol principal o el revisor.
> - **Riesgo**: una corrección menor que abre otra imprecisión en el registro o en el changelog llega a la entrega sin que la vea un subagente, y sin el cotejo contra lo que ya rige de 6.44.0. Medido en 33 registros de noviembre de 2026 (los que había al medir): de 11 re-revisiones que seguían a una pasada solo de menores, 7 no encontraron nada, 4 encontraron otro menor y ninguna encontró algo de fondo. En 8 de las 11 la corrección previa no tocaba el entregable.
> - **Límite**: la regla solo aplica cuando el revisor deja el texto literal; la plantilla de briefing no cambia para pedírselo.
> - **Adoptantes**: no hay migración. La confirmación autónoma no cambia: una corrección menor sin re-revisar no cumple la condición 2 de su piso, y el rol principal la re-revisa o pide OK al confirmar.

### Changed
- **`process/execution.md`** § "Cierre de Fase 4 (gate de subagente)":
  - «Condición de paso»: suma la salida «corregido como menor».
  - Párrafo nuevo «Corrección menor»: las tres condiciones; el rol principal la anota en el registro como aplicada sin re-revisión; bajo la confirmación autónoma, la re-revisa o pide OK al confirmar.
  - «Registro del gate»: los desenlaces pasan a «corregido, menor aplicado sin re-revisión o descartado».
- **`process/delivery.md`** § "Pre-ejecución de Fase 7 (gate de subagente)":
  - «Condición de paso»: suma la salida «corregido como menor».
  - Párrafo nuevo «Corrección menor»: la corrección que cumple las tres condiciones no pide por sí sola otra pasada ni OK del dev; el rol principal la anota en el registro y la nombra en el reporte de la entrega.
- **`process/change-control-gate.md`** § "Autorización de la confirmación del cambio (Fase 4)": la condición 2 del piso de la confirmación autónoma pide el gate de subagente «sin la salida de la corrección menor».

## [6.45.0] - 2026-11-19

> **Minor**: las sesiones pausadas se registran en `neb.db` como pendiente de tipo `session`; el archivo plano `~/.claude/pendings.md` deja de ser artefacto de Neb. **Cambia fuerza normativa**: cambia dónde registra Claude una pausa y se retira la regla «ventana de 30 días». Sale de la práctica: los pendientes migraron a `neb.db` en junio y las pausas ya se registraban ahí como pendientes `session`; el archivo solo conservaba la sección «Sesiones pausadas».
>
> - **Adoptantes**: quien conserve entradas en `## Sesiones pausadas` de su `~/.claude/pendings.md` las pasa a pendientes tipo `session` (`PD create session "…"`), o a una nota del pendiente que ya cubre ese trabajo, y retira el archivo junto con cualquier hook propio que lo inyecte al arranque. El núcleo nunca inyectó ese archivo.
> - **Qué se pierde**: una pausa registrada en `neb.db` ya no se ve en cada arranque. Aparece como cualquier pendiente: al saludar, según su prioridad, y en `/pendings-review`.

### Changed
- **`workflow/pendings.md`**: la introducción ya no describe el archivo plano. § "Sesiones pausadas" reescrita: alta con `PD create session`, o nota en el pendiente abierto que ya cubre ese trabajo (el que cita su Change MD o su `active_*.md`, o uno creado con `recordar-sesion`); la cita del pendiente (`[slug]` y `PD-<id>`) va en la confirmación al dev; el pendiente se archiva al reanudar la sesión (por `--resume` o desde la app) o por descarte explícito. La remisión a `process/execution.md` queda acotada a los comandos de reanudación.
- **`workflow/index.md`**: el listado de documentos y la fila «Sesiones pausadas» del mapa rápido apuntan a `neb.db`.
- **`workflow/logbook.md`**: la primera mención de las sesiones pausadas enlaza al documento, no al archivo plano.
- **`process/execution.md`** § "Gestión de sesiones (handoff)": el paso 5 de «Retomar una sesión interrumpida» remite a `workflow/pendings.md` § "Sesiones pausadas"; «Pausar y reanudar la misma sesión Claude» nombra el pendiente tipo `session` y enlaza a esa sección para el registro.
- **`general/communication.md`** § "Handoff de sesión": el registro es un pendiente tipo `session` en `neb.db` y el ejemplo de confirmación lo cita con su `[slug]` y su `PD-<id>`.
- **`tooling/pendings.md`**: documenta los dos tipos de pendiente, `task` y `session`, y las dos altas de un `session` (`PD create session` y `PD remember-session`, que lo liga a un work exploratorio de la bitácora).

### Removed
- **Ventana de 30 días** (`workflow/pendings.md` § "Sesiones pausadas"): la regla dependía de que el archivo se viera en cada arranque y ningún mecanismo revisa la antigüedad de un pendiente. Un pendiente `session` solo se archiva al reanudar o por descarte explícito del dev, así que no hay descarte implícito que la regla tuviera que evitar.

### Notas
- El migrador `bootstrap/migrate-pendings-md.py` se conserva: lee el archivo plano como entrada de la migración de quien todavía lo tenga.

## [6.44.0] - 2026-11-19

> **Minor**: en una re-revisión, un revisor coteja además el texto que cada corrección agrega o reescribe contra lo que ya rige. **Cambia fuerza normativa**: se estrecha el gate cuando hay re-revisión, que la condición de paso exige en Fase 4 y en Fase 7 y que en el plan-review de Fase 3 es voluntaria. Sale del diagnóstico del defecto «el texto normativo aprobado admitía lecturas que chocaban con prácticas vigentes» (origen Fase 3, tipo plan) en el REQ `neb-fuente-de-verdad-e-intencion`: dos de sus tres hallazgos importantes entraron como correcciones de una ronda del plan-review, se cotejaron solo con su fuente y llegaron al gate de implementación.
>
> - **Familia**: «correcciones que llegan a sus dependientes» (en 6.27.0, «corrección no propagada a sus dependientes»), ya revisada en esa versión. La fuente de la corrección la cubrió 6.19.0 y lo que depende de ella en los artefactos del REQ, 6.27.0; esta versión cubre lo que ya rige fuera de ellos.
> - **Límite**: la oración no reemplaza a un crítico dedicado ni vuelve a lanzar a los revisores de la primera ronda, y no llega a nadie cuando la re-revisión no la corre un subagente (override del dev). Medida sobre el plan del REQ de origen contra tres hallazgos de referencia, con una corrida por variante: 0 de 3 tanto sin la oración como con una redacción genérica («revísalo con tu mandato completo»); 1, 1 y 2 de 3 con tres redacciones de la que pide la búsqueda (la publicada, 2). El gate de Fase 4 sigue siendo la red.
> - **Adoptantes**: no hay migración. Aplica desde la siguiente re-revisión.

### Changed
- **`process/plan-review.md`** § "Plantilla de briefing para subagentes":
  - «Lo que ya se sabe»: en una re-revisión, cada corrección va con la fuente que la sostiene y con el texto que agrega o reescribe, literal o por su ubicación.
  - «Tu tarea»: marcador nuevo. En una re-revisión, el rol principal agrega al briefing de uno solo de los subagentes revisores que corren, el que elija, una oración que le pide buscar, por cada texto que una corrección agrega o reescribe, lo que ya rige fuera de los cambios del REQ y ese texto contradice, prohíbe o deja sin cubrir, en el proyecto que se edita y en las rutas de «Profile». En los demás briefings el marcador se omite.

## [6.43.0] - 2026-11-19

> **Minor**: el registro del REQ deja escrito qué rol levantó cada hallazgo. **Cambia fuerza normativa**: es una obligación nueva del rol principal al abrir el registro tras el plan-review y al cerrar los gates de Fase 4 y de Fase 7. Sale del diagnóstico del defecto «el registro no dice qué revisor levantó cada hallazgo» (origen Fases 4 y 7, tipo documentación) en el REQ `neb-retiro-destilacion-curado-sesiones`: al cerrar, el aporte de cada rol no se pudo determinar del registro.
>
> - **Adoptantes**: no hay migración. Los REQ en curso anotan el rol por hallazgo desde su siguiente revisión o gate; los ya cerrados no se retocan.

### Changed
- **`process/execution.md`** § "Cierre de Fase 4 (gate de subagente)": párrafo «Registro del gate». Al cerrar el gate, el rol principal anota en el registro del REQ, bajo «Avances realizados», cada hallazgo con el rol que lo levantó y su desenlace (corregido o descartado). Bajo «Incidencias» va solo lo que cuenta como incidencia según `workflow/metrics.md` § "Definiciones operativas".
- **`process/delivery.md`** § "Pre-ejecución de Fase 7 (gate de subagente)": el mismo registro, por remisión al de Fase 4.
- **`process/plan-review.md`** § "Output": al abrir el registro tras aprobarse el plan, el rol principal anota cada hallazgo del plan-review con su rol y su desenlace (incorporado al plan o descartado). La propuesta sigue yendo inline, sin artefactos separados.
- **`process/improvement.md`** § "Retroalimentación": la etiqueta del aporte de cada rol se asigna con lo que quedó escrito (los hallazgos por rol del plan-review y el registro de cada gate); si de un rol no quedó nada, la línea lo dice en vez de darle una etiqueta de memoria.

## [6.42.0] - 2026-11-19

> **Minor**: principio nuevo «Fuente de verdad: el repo y el estado actual» y regla «Intención sobre letra». **Cambia fuerza normativa**: la memoria y los skills dejan de contar como verificación por sí solos, y un plan que agrega un almacén o un campo que guarda un dato sobre el estado del repo o de un sistema declara su clase.
>
> - **Qué se persiste.** Lo que se lee sin salir de la máquina (el clon, sus archivos, `neb.db`) se lee de la fuente al momento y no se copia; persistirlo es una decisión del dev, con su tradeoff y con la variante que no lo persiste como opción. Como evidencia solo se persiste la **constancia de un momento** (lo que la fuente no conserva: qué se validó, qué aprobó el dev, qué se desplegó) o el **dato verificado** (de un ambiente, de un tercero o que solo el dev tiene, por indicación del dev y con su marca `verificado: AAAA-MM-DD` + `Fuente:`).
> - **Sin marca no es evidencia.** Un dato de un ambiente anotado sin marca orienta dónde leer; para afirmar se lee la fuente o se marca `[memoria sin re-verificar]`. El umbral de 30 días ya no basta sin marca.
> - **Intención sobre letra.** Si el pedido nombra una pieza con costo propio y Claude ve una alternativa que cubre lo esencial sin ella, la alternativa va como opción propia, comparada con lo pedido (qué gana, qué pierde y si el costo está medido), en la respuesta exploratoria y en cada menú que fije el alcance o el diseño de esa pieza, hasta que el dev la descarte. No la retira la letra del pedido, una reformulación o un plan que daban la pieza por hecha, ni el criterio de Claude o de un rol delegado.
> - **Adoptantes**: no hay migración. Las copias que una regla o plantilla vigente ya pide (el campo `**Commits:**`, los campos del `active_*.md`) siguen hasta que un REQ las retire. Los datos operativos de un overlay que se usen como evidencia entre sesiones necesitan la marca de verificación.
> - **Arranque**: el arranque del núcleo crece 657 caracteres por la viñeta nueva de `general/communication.md` (37 273 → 37 930 de 40 000).

### Added
- **`methodology/principles.md`** § "Fuente de verdad: el repo y el estado actual": el principio, sus dos clases (constancia de un momento, dato verificado), la marca de verificación y las cláusulas «Sin marca no es evidencia», «Almacén con regla propia» (supuestos de plataforma y research), «Lector sin acceso a la fuente», «Copias anteriores» y «Fuera de alcance».
- **`general/communication.md`** § "Avance del trabajo: ejecuta-y-reporta vs. gate": viñeta «Intención sobre letra».
- **`process/planning.md`** § "Estimación, plan y plan de pruebas": si el plan agrega un almacén o un campo que guarda un dato sobre el estado del repo o de un sistema (una tabla o una columna de `neb.db`, un campo de la memoria o de la plantilla de un artefacto), declara la clase de cada uno; del derivable, el plan nombra la consulta que lo da y, si aun así propone persistirlo, lo presenta como decisión del dev, con su tradeoff y con la variante que no lo persiste como opción.
- **`methodology/vocabulary.md`**: términos canónicos «Fuente de verdad» y «Marca de verificación».
- **`agents/context-completeness-reviewer.md`**: viñeta «Dato que el plan persiste».

### Changed
- **`methodology/principles.md`** § "Suposiciones explícitas antes de afirmar": verificar es leer la fuente; la memoria y los skills cuentan solo en los términos del principio nuevo.
- **`process/planning.md`**: la reformulación del requerimiento separa el efecto que el dev busca del medio que el pedido nombra.
- **`process/plan-review.md`**: una alternativa que un revisor reporta contra la letra del pedido o contra un plan que daba una pieza por hecha llega al dev como opción, o el plan dice por qué no y cita el hallazgo; la letra del pedido, un plan previo o el criterio de un rol no son razón. El briefing lo dice a los revisores, y un revisor que corre en un workflow recibe el mismo briefing.
- **`agents/context-completeness-reviewer.md`**: «Memoria sin re-verificar» remite al principio (antes aceptaba memorias de menos de 30 días sin datos volátiles); la `description` dice «no consultó la fuente».
- **`workflow/memory.md`**, **`workflow/logbook.md`**, **`methodology/vocabulary.md`** y **`templates/active-req.md.template`**: el `active_*.md` lleva el estado vivo del REQ en la máquina del dev; ya no se le llama «fuente de verdad». `methodology/vocabulary.md` § "Proyecciones / representaciones del REQ": derivar no autoriza a copiar lo que se lee del repo o del sistema. `workflow/memory.md` § "Qué NO va": el estado que git responde se lee de git, y un dato de un ambiente sin marca solo orienta.
- **`general/correspondence.md`** § "Verificación de los hechos": en un correo no basta la memoria, tenga o no marca de verificación.

## [6.41.0] - 2026-11-19

> **Minor**: se retiran del núcleo la subida de transcripts al central, el corpus local de sesiones con su búsqueda (`/logbook search`) y el hook `ops-capture`. La fuente de verdad es el repo y el estado actual del sistema; la bitácora conserva el relevo de works y el REQ vinculado, y ya no guarda ni sube el texto de las sesiones. Va como Minor por decisión del mantenedor: retira comportamiento, pero ningún import cambia de ruta y lo retirado no era parte del relevo.
>
> - **Adoptantes**: actualizar juntos el clon y el plugin. Al abrir la base, la migración borra sola `transcript_local`, `transcript_fts` y `transcript_cursor`; no toca `work`, `event` ni los pendientes. El espacio en disco se recupera con un `VACUUM` manual, que la migración no corre.
> - **Convivencia con 6.40**: mientras una máquina tenga sesiones con el código anterior y otras con este, un REQ desvinculado puede volver a vincularse; se corrige con `/logbook desvincular`.
> - **`ops-capture`**: si sigue en `NEB_HOOKS` o `NEB_PROJECT_HOOKS`, el arranque avisa que está retirado. Una entrada directa en `settings.json` que invoque `hooks/ops-capture.py` se quita a mano: el archivo ya no existe.
> - **Central**: el cliente ya no llama a las rutas `/transcript` ni `/search`; el servidor puede retirarlas.
> - **Privacidad**: de la conversación solo viaja al central el resumen del work exploratorio (los primeros 120 caracteres del primer mensaje), y solo en proyectos con el marcador `neb-logbook: central`.

### Removed
- **`hooks/ops-capture.py`** y **`hooks/lib/ops_inbox.py`**: el hook de captura de conocimiento operativo y su bandeja. Sin reemplazo en el núcleo; el conocimiento operativo se registra a mano desde la sesión.
- **`hooks/lib/logbook.py`**: la subida de transcripts (`_drain_transcripts` y el cursor de subida), el corpus local (`_index_local`, el índice FTS5) y la búsqueda (`_search_local`). El verbo `search` queda solo para avisar el retiro. `sync-status` ya no reporta `sessions`.
- **`hooks/logbook-schema.sql`**: tablas `transcript_local` y `transcript_cursor`.
- **`hooks/tests/test_ops_capture.py`** y **`hooks/tests/test_transcript_local.py`**, y las pruebas de la subida y de la búsqueda en las demás suites del logbook.

### Added
- **`hooks/lib/_db_shared.py`**: columna `session_sync.read_byte`, el cursor de lectura del `.jsonl` que usa el REQ vinculado. La migración la siembra desde `transcript_local` antes de borrarla, en su propia transacción, para que una sesión viva no se relea desde el inicio. Un fallo de la limpieza avisa por stderr y se reintenta en la siguiente conexión; nunca impide abrir la base, y mientras `transcript_local` siga ahí el lector toma de ella el cursor.
- **`hooks/tests/test_logbook_migracion_retiro.py`**: pruebas de la migración (siembra, borrado, idempotencia, base bloqueada, SQLite sin FTS5, lector con la limpieza pendiente).

### Changed
- **`hooks/lib/logbook.py`**: el hook lee el tramo nuevo del `.jsonl` sin guardarlo (`_read_new_chunk`) y lo entrega al REQ vinculado; `sync` drena solo works. `session_sync` se conserva como registro de sesión (ruta del `.jsonl`, `root_cwd`, cursor de lectura); sus columnas de subida, `work_id` incluida, quedan heredadas.
- **`hooks/neb-hook.py`**, **`hooks/hooks.json`** y **`hooks/settings.template.json`**: sin `ops-capture`, que pasa a la lista de hooks retirados.
- **`bootstrap/seed-pendings-taxonomy.py`**: la lista de tablas del logbook ya no incluye las de transcripts.
- **`workflow/logbook.md`**, **`tooling/logbook.md`**, **`skills/logbook/SKILL.md`**, **`commands/logbook.md`**, **`hooks/README.md`**, **`docs/user-guide.md`**, **`process/execution.md`**, **`methodology/platform-assumptions.md`**, **`tooling/pendings.md`** y **`templates/logbook-entry.md.template`**: describen la bitácora sin transcripts ni búsqueda, y acotan qué viaja al central.

## [6.40.0] - 2026-11-19

> **Minor**: la bitácora local sabe qué sesiones trabajaron cada REQ y junta en una consulta sus commits publicados. La base no guarda commits: los lee de git al consultar, por el trailer `Req:`. Todo es local; nada viaja al central ni cambia las entradas de la bitácora.
>
> - **Adoptantes**: escribir el Change MD de un REQ, o correr `/logbook vincular <ruta>`, lo vincula en la base local. `/logbook traza <nombre>` muestra los commits publicados de sus repos declarados y las sesiones de esta máquina que lo trabajaron; `/logbook desvincular` lo quita. Requiere git 2.31 o posterior.
> - **Esquema**: tres tablas nuevas (`req_link`, `req_repo`, `req_session`), aditivas; se crean solas al abrir la base. La tabla `work`, el drenaje y el central no cambian.
> - **Hook de captura**: el vínculo corre en `Stop` y `PreCompact`, después de que la captura ya guardó, con un límite de 4 s y sin `git log`. En `SessionEnd` no corre. Un fallo suyo se descarta y no afecta la captura.

### Added
- **`hooks/lib/req_link.py`** y verbos `link`, `trace` y `unlink` de `hooks/lib/logbook.py` (skill: `vincular`, `traza`, `desvincular`). Siempre operan contra la base local, con o sin central, y responden JSON con `ok`.
- **`hooks/logbook-schema.sql`**: tablas `req_link`, `req_repo` y `req_session`.
- **`workflow/logbook.md`** § "REQ vinculado": las dos vías de vínculo, qué guarda la base y qué no, y sus límites (leer o nombrar un Change MD no vincula; un REQ cross-repo declara sus otros repos con `--repo`).
- **`workflow/traceability.md`**: receta para ir de unas líneas de código a su REQ (`git blame` o `git log -L`, y de ahí el trailer), y el eslabón «REQ vinculado».
- **`skills/logbook/SKILL.md`**, **`commands/logbook.md`** y **`docs/user-guide.md`**: los tres verbos nuevos.
- **`methodology/vocabulary.md`**: términos «vincular / REQ vinculado» y «traza».
- **`hooks/tests/test_logbook_req_link.py`**: pruebas del vínculo, la consulta, el costo del hook y su aislamiento de la captura.

### Changed
- **`tooling/logbook.md`** y **`hooks/README.md`**: la captura describe el vínculo de REQ, su costo y sus modos de fallo.
- **`workflow/changes.md`** y **`process/version-control.md`**: al anotar los SHA en el registro, `/logbook traza` da la lista por repo.
- **`methodology/platform-assumptions.md`**: R4 y R21 suman el vínculo de REQ como consumidor, con la evidencia de la verificación del 2026-11-19.
- **`hooks/pre-push-changelog`**: la sugerencia del commit de regeneración del CHANGELOG lleva el trailer `Req:`.

### Fixed
- **`hooks/logbook-schema.sql`**: el comentario de `payload_json` ya no dice que el «Trabajo en vuelo» viaja ahí; desde 6.39.0 vive en `## Relevo` del Change MD.

## [6.39.0] - 2026-11-18

> **Minor**: la trazabilidad de un requerimiento ya no depende de la máquina del dev. Cada commit lleva el nombre de su REQ en un trailer, el plan aprobado se guarda en el repo junto al Change MD, y el relevo viaja en el propio registro. Solo cambian lineamientos y plantillas; ningún hook cambia.
>
> - **Adoptantes**: los commits de un REQ formal llevan `--trailer "Req: <nombre>"`, con el `<nombre>` del Change MD. En complejidad media/alta el plan aprobado queda en `changes/plans/<YYYY-MM-DD>-<nombre>.md` y se confirma al aprobarse; quien no quiera sus planes en el repo del proyecto debe saberlo antes de actualizar. Los planes y los Change MD anteriores no se migran.
> - **Formato del mensaje de commit**: el trailer es una operación del proceso y se conserva aunque el adoptante reemplace la convención de `methodology/git-conventions.md`.
> - **Relevo sin backend central**: basta `git pull`. Al relevar, el registro y su plan se entregan de inmediato y `/logbook retomar <ruta-del-Change-MD>` continúa desde ahí.

### Added
- **`process/version-control.md`** § "Trailer `Req:` — del commit al REQ": la regla, la receta con comprobación en el mismo comando (Bash y PowerShell 5.1), la consulta `git log --remotes=origin -E --grep='^(Req|Confirmacion-autonoma): <nombre>$'` y los límites (qué reescrituras pierden el trailer).
- **`workflow/changes.md`** § "Relevo" y sección `## Relevo` en `templates/change.md.template`: próximos pasos, «Trabajo en vuelo» y «relevado por <dev>, <fecha>». Al relevar, el registro y su plan aprobado se entregan de inmediato, sea cual sea el entorno; donde el push es por sí mismo una entrega del profile, ese push sigue el gate de esa entrega.
- **`skills/logbook/SKILL.md`**, **`commands/logbook.md`** y **`docs/user-guide.md`**: `retomar <ruta-del-Change-MD>` cuando no hay `work` en la bitácora.
- **`workflow/approved-plans.md`** § "Ciclo de vida": el plan se confirma con commit local antes de la primera confirmación del entregable; una re-aprobación es un commit nuevo sobre el mismo archivo.

### Changed
- **Un solo nombre por REQ** (`workflow/changes.md` § "Path", `methodology/vocabulary.md` § "Identidad y nombre"): el `<nombre>` del Change MD, con forma `[a-z0-9-]+` y único en el `changes/` del proyecto, es el identificador del REQ. Lo repiten el trailer, el archivo del plan aprobado y el campo `Nombre` del `active_*.md`. `Confirmacion-autonoma:` lleva ese mismo `<nombre>`.
- **Plan aprobado en el repo** (`workflow/approved-plans.md`, `workflow/traceability.md`, `workflow/index.md`, `process/planning.md`, `process/execution.md`): vive en `changes/plans/`, con el mismo nombre de archivo que el Change MD; `~/.claude/approved-plans/` queda solo como lugar de caída del hook `save-approved-plan`, de donde Claude lo mueve. El enlace plan ↔ Change MD va en los dos sentidos por el nombre. `**Plan aprobado:**` lleva la ruta desde la raíz del repo.
- **Plan de pruebas** (`process/planning.md` § "Estimación, plan y plan de pruebas", `templates/change.md.template`, `methodology/done-criteria.md`): en media/alta se define en `## Plan de pruebas` del plan aprobado, que es obligatoria; el Change MD conserva solo `### Resultado`, con el prefijo `[crítico]` copiado. En baja sigue como checklist en el Change MD. Un flujo agregado entra como fila `(agregada)` con su nota en `## Incidencias`.
- **«Plan de elaboración» del Change MD**: en media/alta enlaza al plan aprobado y lista solo los desvíos; la tabla resumida queda para baja.
- **Entrega del registro** (`process/version-control.md` § "Push", `process/change-control-gate.md`, `methodology/change-control-policy.md`, `process/delivery.md`, `process/documentation.md`, `profiles/self-applied/deployment.md`): el plan aprobado se entrega con el mismo ciclo que su registro y cuenta como artefacto de gobernanza del REQ.
- **Recetas de commit** de `profiles/self-applied`, `profile-authoring` y `skill-authoring`: remiten al trailer. La incorporación de un PR no abre Change MD y va sin trailer.

### Fixed
- **`workflow/traceability.md`** § "Eslabón Change MD ↔ confirmación del cambio": decía que `**Commits:**` se completa siempre con hashes, contra `workflow/changes.md`, que manda `esta confirmación` cuando el registro cierra en el mismo commit que el entregable. Ahora las dos dicen lo mismo.
- **`methodology/vocabulary.md`**: el `[slug]` de un pendiente identifica al pendiente, no al REQ; antes compartía fila con el `req_slug` de la bitácora.

## [6.38.1] - 2026-11-18

> **Patch**: redacción, sin cambio de fuerza normativa. Cuarta tanda del requerimiento de redacción breve, sobre `methodology/platform-assumptions.md`, `hooks/README.md`, `docs/user-guide.md` y `skills/README.md`. Las filas de la tabla de supuestos no cambian: su versión, fecha y fuente son la evidencia de cada supuesto.

### Changed
- **`methodology/platform-assumptions.md`** § "Mantenimiento": la viñeta «Re-verificación» queda en una regla y cinco subviñetas con las mismas oraciones: «Antes del OK del plan», «Vía de la prueba», «Si el resultado contradice el diseño», «Si el resultado lo confirma» y «Registro».
- **`hooks/README.md`**:
  - § "PreCompact legacy (retirados en 6.30.0)": sale el relato de por qué fallaban los dos hooks; queda qué eran, por qué ya no hacen falta y la indicación de quitarlos del settings.
  - Avisos del arranque: «Cuándo no sale» lista sus cinco casos en subviñetas, y `hooks/lib/autoupdate.py` separa en subviñetas lo que hace cada orden, la variable que agrega, el respaldo y los rechazos.
  - Sale la nota sobre el script `link-into-project.sh`, que ya no existe.
- **`docs/user-guide.md`**: «Privacidad» de la bitácora, en su propio párrafo.
- **`skills/README.md`** § "Instalación": sale la nota sobre el modelo de copia eliminado; el párrafo anterior ya dice que los skills no se copian a `~/.claude`.

## [6.38.0] - 2026-11-18

> **Minor**: tres lineamientos nuevos para editar los `.md` de la metodología. Tercera tanda del requerimiento de redacción breve: dejan escrito el criterio con que se revisaron las dos tandas anteriores. No agregan un verificador ni un tope: los aplica quien edita y los revisan los roles de siempre.

### Added
- **`methodology/principles.md`** § "Lineamientos para editar MDs":
  - «Señal de longitud», tras el «Criterio de corte» y su piso inferior: un párrafo, viñeta o fila de más de 600 caracteres es señal para que quien lo edita lo revise, no un tope; si se lee claro, se queda.
  - § "Eliminar": la historia de la regla (qué decía antes, desde qué versión rige, qué requerimiento la introdujo) vive en el CHANGELOG o en el registro del requerimiento, y la saca quien edita el párrafo, la viñeta o la fila que la contiene. Se conserva lo que hoy obliga por compatibilidad, sin el relato. La evidencia con que se verificó un supuesto de plataforma no es historia.
  - § "Conservar": al escribir o editar un párrafo o una lista, tres o más casos con los mismos campos van en tabla.

## [6.37.2] - 2026-11-18

> **Patch**: redacción de las reglas que se leen al entrar a una fase, sin cambio de fuerza normativa. Segunda tanda del requerimiento de redacción breve: cada regla repetida queda en una sede y las demás la citan, los párrafos, viñetas y filas largos se parten en casos o subviñetas con las mismas reglas, y la historia sale del texto. En los 19 archivos editados, los párrafos, viñetas y filas de más de 600 caracteres bajan de 37 a 15.

### Changed
- **Entrega temprana del registro, en una sede.** La condición y el momento quedan en `workflow/changes.md` § "Ciclo de vida del draft" (dos casos: entorno de validación compartido o no). El disparador de «entorno compartido» queda solo en `workflow/logbook.md` § "Entorno compartido (disparador opt-in por proyecto)", ahora en viñetas. Lo citan en vez de repetirlo: `process/version-control.md` § "Push", `methodology/change-control-policy.md` § "Ownership de archivos `.md`", `process/delivery.md` § "Cierre del requerimiento" (paso 5, en subviñetas), `profiles/self-applied/deployment.md` § "Entrega temprana del registro (relevo cross-dev)" y la viñeta de `changes.md` en `workflow/logbook.md`. La fila «Definición de done + entrega del registro» de `methodology/vocabulary.md` enlaza la sede.
- **Párrafos y viñetas largos partidos, con las mismas reglas** (cambian rótulos y el orden de algunas oraciones):
  - `process/execution.md` § "Cierre de Fase 4 (gate de subagente)" y `process/delivery.md` § "Pre-ejecución de Fase 7 (gate de subagente)": «Condición de paso» y «Mecanismo vigente» en párrafos separados.
  - `methodology/principles.md`: § "Suposiciones explícitas antes de afirmar" (los dos usos del hallazgo de un rol delegado, como casos; la viñeta «Corrección de un artefacto del REQ», con subviñetas), § "Lineamientos para editar MDs" (el «Criterio de corte» en su propio párrafo) y «Sujeto de una obligación» (subviñetas «A quién le toca», «Límites» y «Cuándo aplica»).
  - `workflow/metrics.md`: Re-entregas en un profile de proceso (empieza / falla / no cuentan) e «Incidencias surgidas» (cuenta / cuenta uno / no cuenta).
  - `general/correspondence.md`: qué estructura lleva cada tipo de correo, «Fuente primaria» y «Revisión adversarial…», cuyo subagente se presenta como «Mecanismo vigente».
  - `process/improvement.md` § "Recurrencia por familia (≥3 similares)" y la viñeta de pertinencia de roles de § "Qué se revisa" (nombra a la revisión como sujeto de la propuesta); `process/plan-review.md` § "Nota de alcance"; `process/upstream-contribution.md` (capa «Determinista», que ahora nombra a Claude como sujeto de la búsqueda); `profiles/self-applied/deployment.md` («Verificador de referencias» y el paso «Gobernanza» de § "Incorporar un PR"); `profiles/self-applied/roles.md` (Context Completeness Reviewer); `methodology/vocabulary.md` § "Relación 1↔1 con su registro".
- **Historia fuera del texto normativo.** `methodology/profiles.md`: la nota histórica dice que el concepto se llamaba *stack* y remite al CHANGELOG para el motivo. `methodology/vocabulary.md`: salen dos menciones de la versión del renombre; las equivalencias («histórico "stack"», «Listo para producción») se quedan. `methodology/principles.md`: sale el caso de la regla de no-anidamiento. `profiles/self-applied/index.md`: sale la mención del renombre del profile. `process/version-control.md`, `workflow/pendings.md`, `workflow/memory.md` y `workflow/logbook.md`: salen «se eliminó», «ya no», «durante la transición» y «(REQ A)».

### Fixed
- **`process/execution.md`** y **`workflow/metrics.md`**: dos citas de sección usaban el título truncado (`§ "Entorno compartido"`, `§ "Discriminador registro vs entregable"`); ahora llevan el título completo.

## [6.37.1] - 2026-11-18

> **Patch**: redacción del arranque, sin cambio de fuerza normativa. Primera tanda del requerimiento de redacción breve: las reglas se dicen como condición → resultado, con los casos en tabla, y la historia sale del texto. El arranque del núcleo baja de 38,020 a 37,275 caracteres (6 partes, igual que antes).

### Changed
- **`general/communication.md`** § "Elecciones: menú de selección":
  - «Quién actúa»: lo que va y lo que no va en el texto que el dev solo lee y en la etiqueta queda en una tabla; «Actor de cada opción», en otra de tres casos. Los ejemplos literales no cambian.
  - «Opciones ancladas al estado real»: tres casos condición → resultado; el primero nombra a quien verifica (quien arma el menú). «Motivo de un estado que parece deliberado» separa estado real, fuentes y output.
  - La viñeta del menú presenta `AskUserQuestion` como el mecanismo vigente y cita el supuesto R6 (`methodology/platform-assumptions.md`), del que el archivo ya era consumidor.
  - Salen dos re-explicaciones que el mismo archivo ya dice en otra parte y una justificación («para que el dev la acepte de un vistazo»); la regla que justificaba, «con una línea de razón», se queda.
- **`general/profile-detection.md`** § "Marcadores de proyecto (opt-out de profile/Neb · opt-in de logbook central)": tabla y reglas más cortas. La fila de `neb-logbook: central` remite al disparador de `workflow/logbook.md` § "Entorno compartido (disparador opt-in por proyecto)" en vez de repetirlo, y sale la mención de la versión en que se activó `neb: skip`. Salen también dos punteros repetidos a `profiles/index.md`.
- **`general/startup.md`**: sale la mención de la sección que este archivo reemplazó.

### Fixed
- **`templates/CLAUDE.md.template`**: el comentario de `neb: skip` decía «reservado; sin efecto hasta que exista el hook del plugin». El hook `SessionStart` ya lo aplica: con el marcador, el arranque no se inyecta.

## [6.37.0] - 2026-11-18

> **Minor**: Neb ofrece encender la actualización automática del plugin. Según la documentación de Claude Code viene apagada en los marketplaces de terceros, así que una instalación se quedaba en la versión instalada hasta que alguien la actualizaba a mano.
>
> - **Adoptantes**: mientras la decisión no esté tomada, Claude la ofrece una vez por conversación, como menú, al cierre de su primera respuesta. Con tu OK corre un ayudante que escribe `autoUpdate` en la entrada del marketplace de tu `settings.json`, con respaldo; si la rechazas, deja `autoUpdate: false` y la oferta no vuelve. La clave es del marketplace: si trae otros plugins, también se actualizan solos. En la app de escritorio escribe además `FORCE_AUTOUPDATE_PLUGINS=1`, que aplica a todos tus marketplaces con actualización automática. La oferta solo sale si tu settings ya trae la entrada del marketplace.
> - **Máquinas no interactivas**: la oferta pide una persona presente. Para fijar la versión, deja `"autoUpdate": false` en la entrada del marketplace.
> - **Arranque**: suma un aviso de entorno de hasta 800 unidades cuando la decisión no está tomada. El arranque solo lee; no escribe ningún archivo.

### Added
- **`hooks/lib/autoupdate.py`**: ayudante `status | enable | disable`. Escribe solo el `settings.json` de usuario, con respaldo `settings.json.bak-neb-<fecha>`; sin cambios no escribe ni respalda; rechaza sin escribir si el settings o `known_marketplaces.json` no se pueden leer, si falta la entrada del marketplace o si el caché desde el que corre no cuelga del dir de configuración en uso (`CLAUDE_CODE_PLUGIN_CACHE_DIR`).
- **`docs/user-guide.md`** § "Mantener Neb al día": las tres vías para decidir (la oferta, el interruptor de `/plugin` y a mano), qué esperar después, cómo actualizar a mano y cómo cambiar de opinión.
- **`methodology/platform-assumptions.md`**: R28 (la actualización automática de un marketplace: valor por defecto, claves y precedencia) y R29 (las variables que apagan la pasada y `FORCE_AUTOUPDATE_PLUGINS`).
- **`hooks/tests/test_autoupdate.py`** y la clase `TestAvisoActualizacion` de `hooks/tests/test_bootstrap_context.py`.

### Changed
- **`bootstrap/neb-bootstrap-context.py`**: `_env_notices()` suma el aviso de la oferta.
- **`hooks/README.md`**: cuándo sale el aviso, cuándo no y qué hace el ayudante.
- **`README.md`** y **`skills/README.md`**: remisión a la sección nueva de la guía.
- **`methodology/platform-assumptions.md`**: R25, R26 y R27 suman los consumidores nuevos; R27 declara el límite de `CLAUDE_CODE_PLUGIN_CACHE_DIR`.

## [6.36.1] - 2026-11-18

> **Patch**: `bootstrap/check-references.py` no atribuía a una cita de sección la ruta `.md` suelta puesta justo después de un paréntesis de apertura, aunque su docstring promete atribuir la ruta suelta adyacente. La «§» se verificaba contra el propio archivo: salía rota aunque la sección existiera en el archivo nombrado. Ahora la atribuye. La salida no cambia sobre el núcleo (0 rotos antes y después).
>
> - **Qué cambia al correrlo**: `(ruta.md § "T")` y `(ruta.md) § "T"` se verifican contra `ruta.md`. Si esa ruta no se localiza, la cita sale como aviso, igual que la misma ruta en código en línea.
> - **El invariante de la cita queda preciso**: una «§» cita al archivo que el verificador le atribuye y, si no le atribuye ninguno, al propio archivo, aunque la línea nombre otro. Antes decía «sin archivo nombrado», y nombrar el archivo en la línea no basta: lo que cuenta es que el verificador se lo atribuya. No es una regla nueva.

### Added
- **`hooks/tests/test_check_references.py`**: primeras pruebas del verificador. Cubren la ruta tras un paréntesis, el roto contra el archivo atribuido, el aviso de la ruta no localizable, la «§» sin archivo atribuido y las formas que ya se atribuían (enlace y código en línea).

### Changed
- **`methodology/principles.md`** § "Coherencia global sobre cambio mínimo", eje 3 («Referencias»): el invariante de la cita, con remisión al docstring del verificador para las formas que atribuye.
- **`bootstrap/check-references.py`**: el docstring nombra la ruta tras un paréntesis y dice cuándo una «§» va contra el propio archivo.

### Fixed
- **`bootstrap/check-references.py`**: la ruta `.md` suelta justo después de un paréntesis de apertura se atribuye a la cita adyacente.

### Notas
- Tercer caso de la familia «cita cuya ruta el verificador no atribuye» (antes: `agents/qa-process-engineer.md` en 6.35.0 y `agents/correspondence-fact-checker.md` en 6.36.0). El verificador sigue fuera del pre-push.

## [6.36.0] - 2026-11-18

> **Minor**: un adoptante sin permiso de escritura en el repo del núcleo aporta por pull request la mejora que su Fase 9 identificó, y el mantenedor la incorpora. Antes, la Fase 9 daba por hecho que quien encontraba la mejora podía editar y publicar el núcleo.
>
> - **Adoptantes**: al cerrar un requerimiento, Claude propone el destino del ajuste. Si es del núcleo y no tienes permiso de escritura, ofrece un menú (aportar por PR, aplicarlo solo en el overlay, abrir un issue, no aportar) y prepara el pull request contigo: clon, verificación, saneamiento y un solo OK antes de publicar. El aporte no lleva CHANGELOG ni incremento de versión.
> - **Mantenedores**: un PR se incorpora por squash en un worktree desechable, nunca en el clon al que apunta `NEB_HOME`, sobre el SHA que se revisó. En GitHub el PR queda cerrado, no fusionado, con un comentario que cita el commit y la versión.
> - **Cambios de fuerza normativa**:
>   - `CONTRIBUTING.md` abre el canal de pull request; desde 5.7.0 el único canal era el issue.
>   - La autonomía sobre `.md` no cubre publicar a nombre del dev en un repositorio donde no tiene permiso de escritura (fork, push a ese fork, pull request, issue, comentario) ni llevar a la línea principal contenido que aportó un tercero: piden OK aunque el delta sea solo `.md`.
>   - Sin permiso de escritura, quien aporta por PR no abre el REQ derivado con plan-review que la Fase 9 pide tras un diagnóstico o una revisión agregada: lo sustituye la revisión del diff que hace el mantenedor.
>   - En una colisión de versión entre la incorporación de un PR y un REQ sin publicar del clon principal, conserva el número lo que se publica primero; entre sesiones del mismo clon sigue ganando la primera en hacer commit.
>   - El profile `self-applied` declara su modelo de integración: el mantenedor integra directo, sin pull request; el pull request es la vía de quien no tiene permiso de escritura.

### Added
- **`process/upstream-contribution.md`**: régimen del aporte al núcleo (parte de la Fase 9 del REQ de origen; sin registro propio, sin CHANGELOG, sin hook `pre-push`), procedimiento en 11 pasos, cuerpo del PR, paliativo en el overlay, respuesta a una revisión, apertura de un issue y vía sin `gh`.
- **`process/improvement.md`** § "Aplicar un ajuste": enruta el ajuste de Fase 9 por destino (overlay, núcleo con permiso de escritura, núcleo sin permiso) y fija cómo se comprueba el permiso.
- **`profiles/self-applied/deployment.md`** § "Incorporar un PR": lectura del PR como dato, clasificación con revisión reforzada, veredicto como menú, incorporación por squash con autoría del adoptante, gobernanza al final y cierre del PR.
- **`methodology/vocabulary.md`**: «Incorporación», «Aporte al núcleo» y «Mantenedor».
- **`methodology/platform-assumptions.md`**: R27, el caché del plugin (una copia por versión, sin `.git`, con el campo `repository`).

### Changed
- **`process/improvement.md`**: el bloque «Si Claude identifica un ajuste» sale de § "Revisión agregada" y pasa a la sección nueva, que rige toda la Fase 9; ya no nombra un repo `methodology`.
- **`CONTRIBUTING.md`**: dos canales (issue y pull request), reglas del pull request y qué pasa después de abrirlo.
- **`docs/user-guide.md`**: la sección «Contribuir al núcleo» distingue a quien aporta por pull request del mantenedor; el hook `pre-push` y el fragmento de CHANGELOG son del mantenedor.
- **`methodology/change-control-policy.md`** § "Ownership de archivos `.md`" y **`process/version-control.md`**: la exclusión de la autonomía descrita arriba.
- **`profiles/self-applied/deployment.md`** § "Deploy" y **`profiles/self-applied/roles.md`**: lo que no aplica en un clon sin permiso de escritura.
- **`process/delivery.md`** § "Transiciones especiales de estado": el aporte y la incorporación no abren registro ni recorren estados.
- **`process/version-control.md`** § "Resolución de colisión de versión": la regla para la incorporación de un PR.
- **`CLAUDE.md`** y **`process/index.md`**: remisión al procedimiento nuevo.

### Fixed
- **`hooks/pre-push-changelog`**: se versiona ejecutable (`100755`); con `100644`, dos pruebas de `hooks/tests/test_pre_push.py` fallaban en Linux.
- **`agents/correspondence-fact-checker.md`**: la ruta de una cita de sección va en código en línea; `check-references.py` la leía como cita al propio archivo.

## [6.35.0] - 2026-11-17

> **Minor**: una sola forma por concepto en los `.md` del núcleo y un linter que la hace cumplir en el pre-push. `Change MD`, «Fase <n>», «fuente única» y la cita `§ "Título"` reemplazan a sus variantes (`change MD`, `F<n>`, `single source of truth`, `§"X"`, `§ X`, enlace seguido del título sin `§`).
>
> - **Gate 7 del pre-push**: `bootstrap/check-style.py` bloquea la publicación de una forma vetada. Revisa todo el árbol del commit que se publica, no solo los archivos que cambian: una rama anterior a 6.35.0 lo cumple al rebasar. Una forma vetada se documenta escribiéndola en código en línea o en un bloque cercado.
> - **Mantenedores — reinstalar el pre-push una vez**: `cp hooks/pre-push-wrapper .git/hooks/pre-push`. La envoltura ejecuta `hooks/pre-push-changelog` del clon principal, así que el hook ya no envejece; con la copia anterior instalada, el gate 7 no corre.
> - **Cambio de fuerza normativa (plan aprobado)**: el hook `save-approved-plan` guarda el plan solo si está activado. Tras `ExitPlanMode`, si no hay un archivo nuevo en `~/.claude/approved-plans/`, Claude lo persiste con `Write`; antes, la regla de no duplicación daba por hecho que el hook ya había guardado.
> - **Pendientes**: los textos dicen dónde viven hoy (`neb.db`); `~/.claude/pendings.md` queda para «Sesiones pausadas». Ningún hook cambia.

### Added
- **`bootstrap/check-style.py`**: linter determinista de forma única. Reglas `V1` (`change MD`), `V2` (`F<n>` suelto), `V3` (`single source of truth`), `C1` (`§` sin espacio y comillas dobles) y `C2` (enlace seguido de `"Título"` sin `§`). Recorre `.md` y `.md.template` bajo `--root` sin depender de git; excluye `CHANGELOG.md`, `changelog.d/`, los research fechados, `personal/` y los directorios ocultos; ignora bloques cercados y código en línea.
- **`hooks/pre-push-changelog`**: gate 7 (forma única), entre los que dependen solo del árbol; se omite si el árbol publicado no trae el script.
- **`hooks/pre-push-wrapper`**: envoltura que se instala en `.git/hooks/pre-push`; ejecuta el hook del clon principal (también desde un worktree) y escribe en stderr cuál corrió.
- **`hooks/tests/test_check_style.py`** y casos nuevos en **`hooks/tests/test_pre_push.py`** (gate 7 y envoltura).
- **`CLAUDE.md`** § "Convenciones internas": la forma única y la cita `§ "Título"`, con remisión al linter y al vocabulario.
- **`methodology/vocabulary.md`** § "Índice de términos canónicos": `F<n>` y `change MD` en minúscula quedan como formas vetadas de «Fase» y «Registro del requerimiento».

### Changed
- **Forma única en ~60 archivos**: términos y citas de sección normalizados. Las citas por número (`§ 5`) y las que iban dentro de la etiqueta de un enlace pasan a `[archivo](ruta) § "Título"`; al ganar comillas, `check-references.py` las verifica.
- **`workflow/pendings.md`**: describe los pendientes en `neb.db` (alta, consulta, cita, clasificación) y conserva § "Sesiones pausadas". Salen el formato plano, la asignación de IDs y las notas de migración.
- **`workflow/index.md`**, **`methodology/done-criteria.md`**, **`methodology/vocabulary.md`**, **`docs/how-it-works.md`**, **`workflow/traceability.md`**, **`templates/change.md.template`**: los pendientes se citan por `[slug]` (`PD-<id>`) y viven en `neb.db`.
- **`workflow/approved-plans.md`**, **`workflow/changes.md`**, **`workflow/traceability.md`**, **`process/planning.md`**, **`process/execution.md`**, **`templates/change.md.template`**, **`methodology/platform-assumptions.md`** (R2): el hook guarda el plan si está activado; si no dejó archivo, `Write`. Las reglas citan el supuesto R2, que suma que el hook termina de escribir antes de que Claude siga (sin verificar).
- **H1 en español** (sin renombrar archivos): `process/planning.md` «Planeación», `execution.md` «Implementación», `delivery.md` «Validación y entrega», `improvement.md` «Retroalimentación de la metodología», `plan-review.md` «Revisión del plan (plan-review)», `workflow/approved-plans.md` «Planes aprobados», `workflow/index.md` «Workflow — artefactos de la metodología», `general/onboarding.md` «Recorrido de bienvenida». «Compact instructions» se queda: es el literal que reconoce la plataforma (supuesto R22).
- **`CLAUDE.md`** § "Convenciones internas": la regla de `index.md` dice qué carpetas lo llevan y cuáles llevan `README.md` o ninguno.
- **`hooks/README.md`** y **`process/version-control.md`**: 7 gates e instalación por envoltura. **`docs/user-guide.md`**: instalación por envoltura.
- **`bootstrap/check-references.py`** y **`bootstrap/migrate-pendings-md.py`**: docstrings.

### Fixed
- **`CLAUDE.md`**: sale el bloque «subproyectos anidados» duplicado bajo «Agregar un skill nuevo».
- **`agents/qa-process-engineer.md`**: una cita a § "Claridad" que apuntaba al propio archivo en lugar de `methodology/principles.md`.

## [6.34.0] - 2026-11-17

> **Minor**: el arranque del núcleo baja de 49,209 a 37,857 caracteres (medidos por el gate 6). `general/correspondence.md` y `general/onboarding.md` dejan de cargarse en toda sesión: el arranque conserva un espejo de cada uno (su disparador y qué rige sin la lectura), el patrón de `process/phase-transitions.md` § "Gates de cola (always-on)".
>
> - **Endurecimiento declarado (correos a terceros)**: antes de redactar o corregir un correo, Claude lee `correspondence.md` y el addendum de correspondencia del overlay; antes del primer correo posterior a una compactación, los vuelve a leer; **sin esa lectura en la sesión no le pasa un correo al dev**. Aplica también al acuse de una o dos líneas.
> - **Gate 6 con tope en caracteres**: el arranque del núcleo no pasa de `NUCLEUS_MAX_CHARS` (40,000); subirlo es una decisión explícita. El tope de 8 partes sigue como respaldo.
> - **Adoptantes**: un overlay con addendum de correspondencia lo declara en su arranque (un `@import`, o una cláusula que diga cuándo leerlo); sin esa declaración Claude no tiene cómo saber que existe. `onboarding.md` ya no está en el contexto: las opciones del recorrido las lleva el skill `wakeup`.

### Added
- **`general/communication.md`** § "Correos a terceros": espejo de `correspondence.md`.
- **`general/profile-detection.md`** § "Oferta pasiva del recorrido (onboarding)": el disparador de la oferta de `/wakeup` (condición, acción y cita), movido sin cambios desde `onboarding.md`; es su única fuente.
- **`bootstrap/neb-bootstrap-context.py`**: `NUCLEUS_MAX_CHARS` y su verificación en `--check-size`; el mensaje del gate reporta el tope.
- **`hooks/tests/test_bootstrap_context.py`**: caso de un núcleo que cabe en partes y pasa el tope de caracteres.

### Changed
- **`general/startup.md`**: deja de importar `correspondence.md` y `onboarding.md`.
- **`general/onboarding.md`**: § "Trigger de oferta pasiva" remite a `profile-detection.md`; conserva la re-invocación y § "Opciones del recorrido".
- **`general/index.md`**: Correspondence y Onboarding pasan a «on-demand», con su disparador.
- **`docs/how-it-works.md`**: la lista de reglas *always-on* ya no nombra el onboarding.
- **`hooks/README.md`** y **`hooks/pre-push-changelog`**: el gate 6 nombra el tope en caracteres; el costo del arranque, con el valor medido.

## [6.33.0] - 2026-11-17

> **Minor**: cada afirmación de hecho de un correo a un tercero se cruza con su **fuente primaria** antes de pasárselo al dev, y si el correo **atribuye una causa**, un revisor adversarial nuevo, `correspondence-fact-checker`, coteja las afirmaciones y busca otra causa que produzca el mismo dato. Tras el defecto del correo de un adoptante (17-nov-2026), que afirmó «el servidor devolvió una respuesta vacía» desde un campo que el sistema deja vacío también cuando la conexión falla; el log del error, que discriminaba, no se consultó. El rol se crea tras ≥4 revisiones adversariales de correos ad hoc con subagente (`methodology/roles-catalog.md` § "Criterio para promover un rol de persona a subagente", punto 3). No encaja como sub-foco de `fact-check-reviewer`, acotado a research, ni de `context-completeness-reviewer`, que audita planes y artefactos del REQ en los gates de fase.
>
> - **Fuente primaria**: lo que quedó escrito donde ocurre el hecho, leído en la sesión (log, tabla, código, mensaje, o la salida de una consulta o un script sobre ellos). En un correo no bastan la memoria ni otro texto redactado: es más estricto que `principles.md`, que acepta la memoria.
> - **Fuente que discrimina**: si el dato puede salir de más de una causa, la afirmación de una de ellas necesita la fuente que las separa; sin ella, el correo dice solo lo que el dato sostiene o plantea hipótesis.
> - **Traza**: tabla «Hechos verificados» en el reporte del chat (afirmación, fuente, qué descarta la otra lectura, si pasó por el revisor), no en el `.html`.
> - **Adoptantes**: los correos que atribuyen una causa suman una invocación del revisor antes de pasárselos al dev; al regenerar por un ajuste de tono que no cambia ninguna afirmación no se vuelve a cruzar ni a revisar.

### Added
- **`general/correspondence.md`** § "Verificación de los hechos": afirmación de hecho, fuente primaria, fuente que discrimina, qué hacer con lo no verificado, revisión adversarial cuando el correo atribuye una causa y traza. § "Formato del cuerpo (HTML)": el reporte del chat lleva la tabla «Hechos verificados».
- **`agents/correspondence-fact-checker.md`**: revisor transversal (Read, Grep, Glob). Focos: fuente primaria, otra lectura del mismo dato, afirmación más fuerte que la fuente, afirmaciones fuera de la lista, coherencia interna. La tabla trae solo lo que cambia lo que el destinatario entiende o hace con el correo; el resto va en una línea de «Menores».

### Changed
- **`methodology/roles-catalog.md`** «Resumen de roles»: fila de Correspondence Fact-Check Reviewer.
- **`process/roles-invocation.md`** § "Agentes funcionales": los invoca un skill o una política transversal; fila de `correspondence-fact-checker`.
- **`profiles/self-applied/roles.md`** § "Agentes funcionales (no revisores de fase)": el agente nuevo, transversal.
- **`methodology/principles.md`** § "Suposiciones explícitas antes de afirmar", Output esperado: bullet «Correo a terceros».
- **`methodology/platform-assumptions.md`** R11 y R12: consumidor `general/correspondence.md` § "Verificación de los hechos".
- **`general/index.md`**: la descripción de Correspondence incluye la verificación de los hechos.

## [6.32.2] - 2026-11-11

> **Patch**: la columna «Cómo probarlo» de R24 conservaba el método de prueba de 6.31.0 («Pasar a name-only los skills de un plugin con `/neb-usage plugins`»), que dejó de existir cuando 6.31.1 retiró name-only del comando; quedaba pegado al método vigente como «…plugins`, En un directorio…». Se quita; el método vigente no cambia.

### Fixed
- **`methodology/platform-assumptions.md`** R24, «Cómo probarlo»: sin el método retirado.

## [6.32.1] - 2026-11-11

> **Patch**: aclaración de la Re-verificación de 6.32.0. La frase sobre si la prueba posterior a la entrega difiere el cierre remitía a cada profile, y solo `self-applied` lo define. Ahora dice solo lo de `self-applied`; en los demás profiles rige lo que ya decían sus reglas de cierre, sin norma nueva.

### Changed
- **`methodology/platform-assumptions.md`** § Mantenimiento, Re-verificación: «En `self-applied`, esa prueba posterior no difiere el cierre: es retroalimentación de Fase 9», en lugar de «lo decide el profile».

## [6.32.0] - 2026-11-11

> **Minor**: un supuesto de plataforma del que depende el diseño de un plan se prueba **antes del OK del plan** si se puede probar en una sesión desechable (sesión nueva y no interactiva, con el mecanismo montado a mano y sin publicar la entrega). Mientras no esté probado, el plan no se aprueba; ya no se difiere a una prueba posterior a la entrega ni se resuelve declarándolo `[asumido]`. Tras diagnóstico del defecto R24 / name-only (origen Fase 3, plan defectuoso) en REQ `neb-usage-plugins`, que repite el de R23 en `neb-tope-contexto-compactacion`.
>
> - **Vía de la prueba**: la más cercana a la entrega que permita la sesión (un archivo de settings y no un flag, si la entrega es un archivo). Un resultado en contra cambia el plan antes del OK, salvo que la diferencia de vía lo explique: entonces se repite por una vía más cercana. Uno a favor por otra vía deja en los riesgos del plan lo que falta (fuente de settings, interfaz, versión de la app), igual que lo que solo se ve con la entrega publicada, en una sesión interactiva o en el entorno de otro adoptante.
> - **Adoptantes**: los planes que se apoyan en una fila alcanzada por la Re-verificación (mecanismo nuevo, o regla que se cambia por cómo se comporta la plataforma) suman esa prueba antes del OK del plan (con plan-review, antes de los revisores). Usar el mecanismo vigente de un gate no la dispara.

### Changed
- **`methodology/platform-assumptions.md`** § Mantenimiento: la Re-verificación fija el momento (antes del OK del plan), la vía, el reparto por fila entre lo que se prueba antes y lo que queda en riesgos, y qué hacer con un resultado en contra o a favor; la Alta remite a ella cuando el plan que da de alta la fila depende de ella. La intro de la tabla pide que la prueba desechable corra desde un directorio sin el marcador `neb-logbook: central`.
- **`process/plan-review.md`** § Flujo, paso 1: el rol principal hace esa prueba antes de pasar el plan a los revisores; sin ella, el plan no va a OK.
- **`methodology/principles.md`** § "Suposiciones explícitas antes de afirmar": en el plan de Fase 3, ese supuesto no cabe entre los asumidos.
- **`agents/context-completeness-reviewer.md`**: coteja un comportamiento de Claude Code con su fila (versión, interfaz y vía probadas), y en plan-review reformular ese supuesto como `[asumido]` ya no lo resuelve.

## [6.31.2] - 2026-11-10

> **Patch**: evidencia de R24 y R25 precisada. Una sesión nueva de la app de escritorio lee el settings de usuario al arrancar, sin reiniciar la app: cada sesión, y cada reanudación, es un proceso CLI aparte. Por eso la prueba de la app que desmintió R24 es válida.

### Changed
- **`methodology/platform-assumptions.md`** R24: la app corrió 2.1.321 (no 2.1.318, que es la versión de las pruebas `claude -p`), y su sesión de prueba arrancó después de escribirse el settings. R25: pasa a «parcial», con el modelo de procesos de la app, lo observado en una sesión abierta y una prueba repetible.

## [6.31.1] - 2026-11-10

> **Patch**: se retira la acción «name-only» de `/neb-usage plugins`. La prueba con el plugin publicado desmintió R24: `skillOverrides: "name-only"` lista sin descripción un skill que no es de plugin, pero no tiene efecto en un skill de plugin, con la clave `<plugin>:<skill>` ni con el nombre a secas (CLI 2.1.318, app y `claude -p`). La acción no ahorraba nada.
>
> - Un plugin con usos cuyos skills no se cargaron en la ventana queda «en uso», y el reporte lo lista aparte, con su peso y sin menú: desactivarlo quitaría también lo que sí se usa.
> - **Adoptantes**: si aplicaron name-only con 6.31.0, esas claves de `skillOverrides` (`<plugin>:<skill>`) no tienen efecto y pueden borrarse.

### Changed
- **`hooks/lib/usage-tracker.py`**: el veredicto «name-only» pasa a «en uso» con la lista informativa `idle_skills`; `apply` solo acepta `disable`.
- **`commands/neb-usage.md`**: el menú por candidato queda en «Desactivarlo» / «Dejarlo»; la lista de skills sin cargar se presenta sin menú.
- **`hooks/README.md`** § "Medidor de uso (`/neb-usage`)": veredicto y `apply` sin name-only.
- **`methodology/platform-assumptions.md`** R24: reescrita como desmentida, con la evidencia y una prueba repetible.
- **`hooks/tests/test_usage_tracker.py`**: `test_name_only_retirado` en lugar de `test_name_only_por_skill`; la clasificación espera «en uso» y la lista de skills sin cargar.

## [6.31.0] - 2026-11-10

> **Minor**: `/neb-usage plugins` audita los plugins activos: cuánto pesan en el contexto fijo (caracteres de descripción de sus skills, agentes y comandos) contra cuánto se usan en los transcripts (MCP, agentes, skills y comandos). Propone por candidato «desactivar» (cero usos en la ventana) o «name-only» (se usa, pero ninguno de sus skills se carga) y, con OK del dev desde el menú, `usage-tracker.py apply` escribe el cambio en `~/.claude/settings.json`.
>
> - **Única escritura**: `apply` relee el settings justo antes, cambia solo `enabledPlugins.<id>` o las claves `skillOverrides["<plugin>:<skill>"]`, verifica en un temporal que el JSON parsea y que ninguna otra clave cambió, y reemplaza. `report` no cambia.
> - **Sin verificar todavía** (R24, R25): que `skillOverrides` acepta el nombre calificado de un skill de plugin y que los cambios rigen en la sesión siguiente. Se verifican al aplicar name-only a un plugin y abrir una sesión nueva.
> - **Adoptantes**: nada que hacer; el comando corre en solo lectura y pide OK antes de escribir. `apply` deja igual el contenido ajeno del settings, pero reescribe su formato con la sangría detectada.

### Added
- **`hooks/lib/usage-tracker.py`**: subcomandos `plugins [--days N] [--projects DIR] [--settings FILE]` (90 días por defecto; solo lectura) y `apply <id> disable|name-only [--settings FILE]`. El inventario de componentes (MCP, hooks, LSP) lee los archivos del plugin, su `plugin.json` y su entrada del marketplace.
- **`hooks/tests/test_usage_tracker.py`**: 19 pruebas de `plugins`, `apply` y el dir de config (41 en el archivo).
- **`methodology/platform-assumptions.md`**: R24 (`skillOverrides` con nombre calificado) y R25 (los cambios de settings rigen en una sesión nueva), sin verificar; R26 (dir de config y registro de plugins), verificada solo en Windows con instalaciones de usuario.

### Changed
- **`commands/neb-usage.md`**: modo `plugins` con su menú por candidato; el modo `report` no cambia.
- **`hooks/lib/usage-tracker.py`**: los defaults de `--projects` y `--settings` respetan `CLAUDE_CONFIG_DIR` (antes `report` leía siempre `~/.claude/projects`).
- **`hooks/README.md`** § "Medidor de uso (`/neb-usage`)": `plugins` (qué lee y qué no) y `apply`.
- **`methodology/platform-assumptions.md`** R21: las formas del transcript que lee `plugins` (`mcp__plugin_*`, `subagent_type`, `skill`, `<command-name>`).

## [6.30.0] - 2026-11-09

> **Minor**: la compactación se vuelve segura para topar el contexto. El arranque trae `general/compaction.md`, una sección `# Compact instructions` que le dice al resumen qué conservar de un REQ (registro, fase, OK dados y pendientes, decisiones con su motivo) y cómo recuperar el detalle tras compactar. La plantilla de settings del dev topa la compactación automática en 500k (`autoCompactWindow`, llave raíz), y se retiran sus dos hooks `PreCompact` legacy: desde 5.0.0 no encontraban el REQ de la sesión, y uno lanzaba un agente en cada compactación.
>
> - **Cambios de fuerza normativa** declarados (`methodology/principles.md` § "Declarar"):
>   - **regla nueva** en el arranque (`general/compaction.md` § "Tras compactar"): el detalle se recupera del `active_*.md` y del change MD, del transcript solo con búsquedas puntuales; un OK que el resumen no registra se vuelve a pedir;
>   - se **retira** el aviso de `autoCompactEnabled` al saludar (`general/communication.md` § "Pendientes en saludos y conversación trivial"): avisaba que el draft no se refrescaría, y ningún hook lo refresca ya;
>   - el draft del change MD lo actualiza Claude en cada fase mayor (la regla ya existía en `workflow/changes.md`); se quita la mención al refresco por hook.
> - **Por qué 500k**: simulación sobre 671 sesiones reales de 14 días, con el precio real de lectura de caché: −20 % del gasto del hilo principal en Opus 5.5 y −18 % en Fable 5.1, con ~360 compactaciones más. No incluye el costo de releer lo que el resumen pierda; `/neb-usage` mide las relecturas.
> - **Por qué global y no por modelo**: los dos funcionan desde el archivo de settings (R23), pero el modelo en uso cambia (Fable 5.2 apareció el mismo día) y una lista por modelo se queda atrás. `[asumido]` un tope mayor que la ventana de un modelo no lo afecta: el único caso son los subprocesos de un turno con Haiku 4.5 (ventana de 200k) de `ops-capture` y `preprocess-prompt`.
> - **Adoptantes**: copien `autoCompactWindow` de `templates/claude-user-settings.json.template` a su `~/.claude/settings.json` y quiten de ahí los `PreCompact` legacy (agente `auto` y guardia `manual`); el `PreCompact` de `logbook-sync` se queda.

### Added
- **`general/compaction.md`** (importado en `general/startup.md`, listado en `general/index.md`): `# Compact instructions` y § "Tras compactar".
- **`methodology/platform-assumptions.md`**: R22 (la sección llega al resumen desde el arranque, verificada con canario) y R23 (`autoCompactWindow`: a qué contexto compacta y desde dónde se aplica), las dos verificadas.

### Changed
- **`templates/claude-user-settings.json.template`**: `autoCompactWindow: 500000`; sin `hooks`.
- **`hooks/README.md`**: § "PreCompact legacy (retirados en 6.30.0)" en lugar de § "PreCompact: preservar estado antes de compactar"; el ejemplo de `"shell": "powershell"` apunta a `logbook-sync.ps1`.
- **`workflow/changes.md`** § "Ciclo de vida del draft", **`workflow/memory.md`** § "Requerimientos activos" y **`templates/active-req.md.template`**: sin el refresco del draft por hook.
- **`general/communication.md`**: sin el aviso de `autoCompactEnabled` ni la viñeta de Delegaciones sobre el refresco del draft.

### Removed
- **`methodology/platform-assumptions.md`** R3, sin consumidores (§ "Filas retiradas").
- Los hooks `PreCompact` `auto` (agente) y `manual` (guardia de `/compact`) de `templates/claude-user-settings.json.template`.

## [6.29.0] - 2026-11-09

> **Minor**: el gasto de tokens se mide por REQ, con los subagentes y los precios de los modelos 5.x, con el comando nuevo `/neb-usage`. El hook `Stop` `usage-tracker` se retira: leía `model` y `usage` fuera de `message` (registraba ceros), contaba de 3 a 5 veces cada llamada, no veía a los subagentes y atribuía el turno al `active_*.md` modificado más recientemente.
>
> - **Cambios de fuerza normativa** declarados (`methodology/principles.md` § "Declarar"):
>   - **cambia el paso** del Reporte de cierre (`process/delivery.md` § "Antes de la entrega final", paso 3): el bloque de «Uso de API» lo llena Claude con `/neb-usage --write <change MD>` en vez de un hook en cada turno;
>   - se **retira** el hook opcional `usage-tracker`: el nombre deja de correr desde `NEB_HOOKS` / `NEB_PROJECT_HOOKS`, y el arranque avisa que se retiró si sigue ahí;
>   - se **admiten** tres señales nuevas en `workflow/metrics.md` § "Señales evaluadas": el costo por tipo de agente, con interpretación; el % de llamadas con más de 300k de contexto y las compactaciones con sus relecturas, como dato crudo;
>   - se **precisa** la regla de admisión de `workflow/metrics.md` § "Criterios de admisión": una señal que pasa 4 de 5 criterios entra como dato crudo (antes la regla solo nombraba 2–3); y el criterio 4 del total de tokens se cumple por componente, porque la escritura de caché sí sube con reinicios y pausas.
> - **SemVer**: el retiro de `usage-tracker` va en minor, no en major (el precedente de 4.6.0 difirió a un major el retiro de una bandera legacy), porque el hook no tenía uso funcional que romper: registraba ceros o múltiplos del gasto.
> - **Adoptantes**: quiten `usage-tracker` de `NEB_HOOKS` / `NEB_PROJECT_HOOKS`. Los bloques de uso de los change MD cerrados antes de esta versión no son comparables (registraban ceros o múltiplos del gasto real).

### Added
- **`hooks/lib/usage-tracker.py report`** (reescrito) y **`commands/neb-usage.md`**:
  - gasto por REQ (`--req`) o por ventana de días (`--days`), con `--write` para el bloque del change MD;
  - el hilo principal y los subagentes, incluidos los agentes de workflow, por `agentType` y por modelo;
  - una llamada por `message.id` con dedupe entre archivos, y escritura de caché de 5 min y de 1 h por separado;
  - atribución por edición del registro del REQ en la sesión, y de cada subagente por la hora de su llamada;
  - señales: % de llamadas con más de 300k, compactaciones y relecturas del transcript tras compactar.
- **`hooks/tests/test_usage_tracker.py`**: 22 pruebas. Ajustadas al retiro: `test_hooks_json.py`, `test_neb_hook.py`, `test_neb_root.py` y `test_active_reqs.py`.
- **`hooks/neb-hook.py`** `RETIRED` y su aviso propio en el arranque (`bootstrap/neb-bootstrap-context.py`), con prueba en `hooks/tests/test_neb_root.py`.
- **`methodology/platform-assumptions.md`**: R21, el formato del transcript del que depende el medidor.

### Changed
- **`hooks/pricing.yml`**: modelos 5.x (Fable 5.1 y 5, Opus 5.5 y 5, Sonnet 5.5 y 5, Haiku 5.5 con su tramo de contexto largo), Opus 4.8 y 4.6, campo `cache_write_1h_per_mtok`; Opus 4.7 y Haiku 4.5 corregidos al precio vigente; Opus 4.5 y Sonnet 4.5, marcados sin verificar; el tramo largo de Haiku 5.5 sobre la caché, marcado `[asumido]`.
- **`process/delivery.md`** § "Antes de la entrega final", paso 3: llenar el bloque de uso con `/neb-usage --write`.
- **`workflow/metrics.md`**: § "Criterios de admisión" (4 de 5 = dato crudo); § "Señales evaluadas", con las señales nuevas; § "Tokens, costo y breakdown por modelo" (captura, desglose por agente, criterio 4); § "Costo por tipo de agente" nueva.
- **`templates/change.md.template`** § Reporte de cierre: el bloque nuevo (marcadores intactos).
- **`hooks/README.md`**: § "Medidor de uso (`/neb-usage`) — antes hook `usage-tracker`", y los ejemplos de activación sin `usage-tracker`.
- **`hooks/settings.template.json`**, **`templates/claude-settings.json.template`**, **`docs/user-guide.md`**, **`tooling/logbook.md`**, **`tooling/notify-on-stop.md`**, **`tooling/prompt-preprocessing.md`**, **`hooks/lib/subsession.py`**, **`hooks/lib/logbook.py`** (comentario): sin `usage-tracker`.

### Removed
- Hook `Stop` `usage-tracker`: su entrada en `hooks/hooks.json`, su rama en `hooks/neb-hook.py` y `hooks/usage-tracker.sh`.

## [6.28.1] - 2026-11-05

> **Patch**: R1 de `methodology/platform-assumptions.md` registra como verificado el arranque al iniciar y al compactar en sesiones interactivas de la app. En tres arranques y cuatro compactaciones (2.1.317, 2026-11-05), llegó completo en sus 9 partes, todas con la misma huella. Cierra la prueba de compactación del REQ que entregó el arranque en partes (6.21.0). `clear` sigue sin verificar.

### Changed
- **`methodology/platform-assumptions.md`** R1:
  - columna «Verificado»: el arranque al iniciar y al compactar en sesiones interactivas de la app, verificado (2.1.317 · app · 2026-11-05 · change MD del REQ `neb-arranque-en-partes` § Evidencia). `clear` y un agregado mayor de 152,000 caracteres siguen sin verificar;
  - «Cómo probarlo»: `/clear` y la compactación se leen en el transcript de una sesión interactiva, porque no corren en `-p`.
- **`hooks/README.md`** § "Bajo el plugin de Neb": solo `clear` queda sin verificar en sesión interactiva.

## [6.28.0] - 2026-11-04

> **Minor**: Re-entregas e Incidencias se cuentan con una sola regla en los REQs de un profile de proceso, y la acción del umbral de Re-entregas deja de suponer la causa, tras diagnóstico del defecto «Re-entregas se cuenta distinto y su acción supone la causa» (origen Fase 9, disparadores cuantitativos; tipo loop) en 6.19.0. En los REQs `self-applied` de una misma fecha, unos contaban como re-entrega cada re-revisión de gate y otros no, porque la revisión de roles es a la vez gate y validación del profile. Además, «Plan de pruebas insuficiente» no aplicó en ninguno de los disparos por re-revisiones: la causa ya estaba en el diagnóstico de defectos.
>
> - **Cambios de fuerza normativa** declarados (`methodology/principles.md` § "Declarar"):
>   - se **fija** qué cuenta como re-entrega en un profile de proceso: su validación empieza con la primera revisión de gate de Fase 4 o la primera prueba que juzga otro rol (un subagente o el dev), y falla con una revisión de gate de Fase 4 o 7 con hallazgos, una prueba del plan que no cumple su criterio o una entrega que el dev devuelve por un defecto, si obliga a corregir el entregable o su changelog. Lo que el rol principal corre y corrige antes es fix-revalidate local. No cuentan el plan-review de Fase 3, la corrección que solo toca el registro (salvo que el plan lo declare entregable) o la prueba, ni el cambio que el dev pide por preferencia o por información nueva;
>   - se **fija**, en el mismo alcance, qué cuenta como incidencia: una por cada elemento (archivo, sección, regla —también una fila de tabla o un hallazgo de research— o dependencia) que la entrega agrega o quita respecto del alcance aprobado, y por cada defecto ajeno a lo planeado que corrige, lo encuentre quien lo encuentre. Un elemento repartido en varios archivos cuenta uno; reescribir una regla planeada para corregir su defecto no cuenta. La métrica cuenta el desvío; si el cambio se tramita como incidencia durante el trabajo o vuelve a Fase 3 lo decide `process/execution.md`, y en los dos casos suma;
>   - se **precisa**, en todo profile, dónde termina un ciclo de Re-entregas: va de una validación que falla a la siguiente, y lo que falla a la vez y se corrige junto es un solo ciclo. En un profile de proceso, además, una falla corregida suma aunque no se vuelva a validar;
>   - **cambia la acción** del umbral de Re-entregas, en todo profile: antes suponía «Plan de pruebas insuficiente»; ahora es el diagnóstico de los defectos que causaron esos ciclos, con la mejora que deriva de su origen o ninguna. Como ya parte de la causa documentada, no se salta (`workflow/metrics.md` y `process/improvement.md` § "Disparadores cuantitativos" lo exceptúan).
> - **Adoptantes**: los registros cerrados antes de esta versión no se recuentan; sus cifras de Re-entregas e Incidencias no son comparables con las de esta regla.

### Changed
- **`workflow/metrics.md`**:
  - § "Tabla": la viñeta de Re-entregas dice dónde termina un ciclo y suma la regla de conteo en un profile de proceso;
  - § "Cuándo accionar": la acción de Re-entregas, y la de Re-entregas no se salta con causa documentada;
  - § "Definiciones operativas": Incidencias en un profile de proceso.
- **`process/improvement.md`** § "Disparadores cuantitativos": la acción de Re-entregas no se salta con causa documentada.
- **`methodology/principles.md`** § "Características": «re-entregas» (antes, «re-deployments»).

## [6.27.0] - 2026-11-04

> **Minor**: revisión de familia de la clase «corrección no propagada a sus dependientes» (`process/improvement.md` § "Recurrencia por familia (≥3 similares)"), tras diagnóstico del defecto 3 (origen Fase 3, tipo plan) en 6.22.0. En ese REQ, tres correcciones no llegaron a lo que dependía de ellas: la regla del día de la lista no llegó a lo que la revisión analiza, la que ataba el análisis a la lista no llegó a una de las propuestas, y el orden por fecha de cierre no llegó al cálculo que fechaba los topes. Los gates de F4 cazaron las tres, a costa de rondas extra.
>
> - **Cambios de fuerza normativa** declarados (`methodology/principles.md` § "Declarar"):
>   - se **agrega** el invariante de la clase: quien corrige una regla, un criterio, una cifra o una afirmación que el REQ ya había escrito en uno de sus artefactos actualiza, antes de presentar la corrección al dev o a una re-revisión, lo que depende de lo corregido en los artefactos de ese REQ: los pasajes que lo aplican o lo repiten, y las cifras, listas y órdenes calculados con el valor anterior. La actualización no alcanza lo que registra un momento, como el plan ya aprobado o una entrada fechada del registro;
>   - se **estrecha** el gate: en una re-revisión, el revisor reporta como hallazgo lo que dependa de una corrección y no la refleje, en los términos del bullet nuevo; con la condición de paso de F4 y F7, eso bloquea el gate. Para que el revisor llegue a esos dependientes y al bullet, el briefing lleva la ruta del registro del requerimiento, si ya existe, y siempre la del núcleo de Neb en uso y la del `deployment.md` del profile (supuesto R12). Antes, la del `deployment.md` iba solo si no estaba bajo el directorio de trabajo, condición que no distingue el núcleo de sus copias en el caché del plugin.

### Added
- **`methodology/principles.md`** § "Suposiciones explícitas antes de afirmar" › Output esperado: bullet «Corrección de un artefacto del REQ». En `self-applied`, remite al eje 3 de § "Coherencia global sobre cambio mínimo" los punteros a lo que se mueve o se renombra.
- **`process/plan-review.md`** § "Plantilla de briefing para subagentes": campo «Registro».

### Changed
- **`process/plan-review.md`** § "Plantilla de briefing para subagentes":
  - «Profile» lleva siempre la ruta del `deployment.md` del profile y la del núcleo de Neb en uso (en `self-applied`, el clon que se edita), y cita el supuesto R12;
  - «Tu tarea»: en una re-revisión, lo que dependa de una corrección y no la refleje es hallazgo, en los términos del bullet nuevo.
- **`agents/qa-process-engineer.md`** foco «Alineación con políticas existentes»: el `deployment.md` del profile se lee en la ruta que da el briefing, ya no bajo el directorio de trabajo.
- **`methodology/platform-assumptions.md`** R12: `process/plan-review.md` entre sus consumidores.

## [6.26.0] - 2026-11-04

> **Minor**: tras revisión agregada de 249 REQs al 2026-11-04. La utilidad de roles saturaba y dependía de que se anotara el Δ. Los revisores más invocados estaban en el tope (5.0). Ninguno de los −1 de la historia movió un score, porque cada uno llegó con un +1 del mismo REQ: un revisor con cuatro fallas post-cierre anotadas el mismo día seguiría en 5.0. Desde su creación en mayo de 2026, el score no sostuvo ninguna deprecación ni ninguna reformulación.
>
> - **Cambios de fuerza normativa** declarados (`methodology/principles.md` § "Declarar"):
>   - se **elimina** el score de utilidad de roles: la heurística (eventos, rangos, tope y score inicial), las columnas Utilidad y Última act. del resumen del catálogo y su verificación en la revisión agregada;
>   - se **cambia** el Δ por REQ de la Fase 9 por la línea «Aporte de roles» del registro del REQ: una por rol revisor despachado, con la etiqueta *aportó*, *sin hallazgos* o *debió cazar*. La etiqueta es una por REQ y resume el aporte del rol en todos los gates donde se despachó, como ya se anotaba el Δ. La línea *debió cazar* va en el REQ que descubre el defecto, aunque el rol no se haya despachado en él, y cita el REQ que lo introdujo;
>   - se **agrega** a § "Qué se revisa" de la revisión agregada la pertinencia de cada rol revisor. Con las etiquetas de esta revisión y la anterior, señala al rol que no se despachó aunque su profile tuvo REQs, al que solo aparece *sin hallazgos* y al que acumula *debió cazar* en más de un REQ. Si encuentra uno, propone deprecarlo, ajustar su foco o redefinir su pertinencia. La atribución del defecto en Fase 9 (§ "Evolución de roles") no cambia.
> - **Adoptantes**:
>   - § "Utilidad de roles" de `methodology/roles-catalog.md` ya no existe, y § "Resumen de utilidad" pasa a llamarse § "Resumen de roles";
>   - una tabla de utilidad propia de un profile en el overlay deja de tener destino normativo;
>   - la próxima revisión agregada no suma Δ: lee las anotaciones anteriores como etiquetas (+1 *aportó*, −0.1 *sin hallazgos*, −1 *debió cazar*).

### Changed
- **`process/improvement.md`**:
  - § "Disparadores cuantitativos": «Aporte de los roles despachados» sustituye a «Actualizar utilidad de roles invocados». La línea *debió cazar* va en el REQ que descubre el defecto y cita el REQ que lo introdujo;
  - § "Revisión agregada" › "Qué se revisa": la pertinencia de cada rol revisor;
  - § "Revisión agregada" › "Disparador" (párrafo «Registro»): sin el score asentado.
- **`methodology/roles-catalog.md`**: § "Resumen de utilidad" pasa a § "Resumen de roles", sin las columnas Utilidad y Última act.
- Punteros: `methodology/principles.md` (§ "Fronteras cohesivas deliberadas"), `methodology/index.md`, `general/agents.md` y `CLAUDE.md` (§ "Agregar un subagente").

### Removed
- **`methodology/roles-catalog.md`** § "Utilidad de roles".
- **`process/improvement.md`** § "Verificación de utilidad de roles".

## [6.25.0] - 2026-11-04

> **Minor**: el pre-push valida lo que se publica, no la copia. Hasta ahora, los gates 1, 2, 4, 5 y 6 leían el árbol de trabajo. En una copia compartida con trabajo sin commitear validaban una mezcla: pasaba un commit roto si la copia lo «arreglaba» (por ejemplo, un `CHANGELOG.md` regenerado sin commitear) y se bloqueaba uno sano por archivos ajenos. Además, sin upstream o desde un HEAD separado el hook salía con 0 sin correr nada, y validaba `HEAD` en lugar de la ref que se empujaba. Ahora el hook toma de su entrada estándar cada ref que se publica y corre los gates sobre el árbol de ese commit, extraído a un directorio temporal.
>
> - **Cambios de fuerza normativa** declarados (`methodology/principles.md` § "Declarar"):
>   - el pre-push **valida, y bloquea si hay defecto**, casos que antes no validaba: un push sin upstream o desde HEAD separado, el push de una ref que no es `HEAD` y un commit cuyo defecto solo estaba «arreglado» en la copia;
>   - el gate 6 mide el árbol del commit publicado, ya no «el working tree del clon» (texto de la 6.21.0).
> - **Adoptantes**: quien mantiene el núcleo recopia `hooks/pre-push-changelog` a `.git/hooks/pre-push`; `git pull` no lo reinstala. Con el hook viejo instalado, el defecto sigue sin avisar. Sin efecto para quien solo instala el plugin.

### Added
- **`hooks/tests/test_pre_push.py`**: repo temporal con gates stub y remoto bare. Cubre:
  - commit sano con la copia sucia y commit con defecto con la copia «arreglada», gate por gate;
  - que los gates reciben el árbol extraído y no la copia;
  - HEAD separado y el push de otra rama, con `git push` real;
  - el gate 3 por ref, incluidas dos refs al mismo SHA;
  - ref nueva, borrado, stdin vacío, varias refs, tag anotado, `remote sha` desconocido y push a una URL;
  - que el temporal se borra y que la copia y su índice quedan intactos.

### Changed
- **`hooks/pre-push-changelog`**:
  - el rango de cada ref sale de la entrada estándar del hook, no de `@{push}..HEAD`;
  - el árbol del commit se extrae con un índice temporal (`read-tree` + `checkout-index`), sin depender de `tar` ni de los atributos `export-*`;
  - los gates corren con los scripts de ese árbol;
  - los gates 1, 2, 5 y 6 corren una vez por commit, y el 3 y el 4 por ref;
  - en una ref nueva, los archivos salen de los commits que ninguna ref remota tiene (`--remotes` si el push va a una URL);
  - el mensaje de bloqueo nombra la ref y el SHA.
- **`hooks/README.md`** § "pre-push-changelog", **`process/version-control.md`** § "Gate pre-push" y **`docs/user-guide.md`** § "Contribuir al núcleo": qué valida el hook y que hay que reinstalarlo al actualizar.
- **`bootstrap/neb-bootstrap-context.py`**: docstring de `_check_size`.

## [6.24.0] - 2026-11-04

> **Minor**: revisión de familia de la clase «punteros a secciones movidas» (`process/improvement.md` § "Recurrencia por familia (≥3 similares)"), tras diagnóstico del defecto D1 (origen Fase 4 de `refactor-pureza-capas`, tipo ejecución) en neb 6.21.1. D1 es el 4.º de la familia, después de la división del archivo de roles y «Acciones destructivas» (6.19.0) y de los punteros de `workflow/pendings.md` (6.21.1). El chequeo de enlaces de cada caso no veía la «§». Incluye D5 del mismo diagnóstico (origen Fase 9 de 6.17.0, tipo loop): la familia se había marcado «Recurrente», un valor que la plantilla no tiene, y la revisión de familia no se disparó.
>
> - **Cambios de fuerza normativa** declarados (`methodology/principles.md` § "Declarar"):
>   - se **amplía** el eje 3 («Referencias») de § "Coherencia global sobre cambio mínimo" con el invariante de la clase. Las anclas y las citas de sección resuelven a un encabezado del archivo que nombran, y una «§» sin archivo, al propio. Mover, renombrar o dividir un archivo o una sección arrastra en el mismo REQ a sus consumidores de neb y del overlay;
>   - en `self-applied`, el eje 3 pasa de verificación turno a turno a **gate con extracto**: antes de F4 y F7, `bootstrap/check-references.py` corre y el gate exige cero rotos nuevos en cualquier archivo, incluidos los consumidores que el REQ no editó (exit 0, o ninguno fuera de la línea base si el árbol ya tenía rotos). Solo no bloquea un roto que Claude atribuye a otra sesión y anota en el registro. Si el adoptante tiene overlay y su raíz no aparece en el extracto, el gate no pasa;
>   - el campo «Patrón / aislado» del diagnóstico admite solo `aislado` o `≥3 similares`.

### Added
- **`bootstrap/check-references.py`**: verificador de enlaces relativos, anclas y citas de sección (`§ "T"`, `§ «T»`, `sección "T"` y enlace seguido del título) en los `.md` de neb y de los overlays de `NEB_WORKSPACE`, más los `@import` en línea propia y los enlaces con título. Imprime las raíces recorridas y avisa si no descubre ningún overlay. Excluye el código en línea y los bloques cercados. Atribuye la «§» al archivo citado junto a ella, y sin archivo, al propio. Lo que no localiza (otro repo, ruta ambigua) sale como aviso y no cuenta. `--save-baseline` / `--baseline` comparan por conteo de clave. Habría cazado los casos previos de la familia: sobre `3a92369` detecta los punteros de la división del archivo de roles y «Acciones destructivas», y sobre `691df12` los de `workflow/pendings.md`.
- **`profiles/self-applied/deployment.md`** § "Validación": viñeta «Verificador de referencias» (cuándo corre, extracto al briefing, criterio de bloqueo, raíz del overlay en el extracto, línea base solo con rotos previos).

### Changed
- **`methodology/principles.md`** § "Coherencia global sobre cambio mínimo": eje 3 con el invariante. La exclusión de cosméticos no exime del verificador. § "Relación con otros gates": QA audita en F3, F4 y F7, con el extracto del verificador.
- **`agents/qa-process-engineer.md`** foco «Consistencia entre archivos»: de «archivos que existen» a «archivos y secciones que existen»; coteja el extracto del verificador, y un roto nuevo es hallazgo (ajuste de foco).
- **`profiles/self-applied/roles.md`** § "Subagentes por fase": las filas 4 y 7 llevan el extracto del verificador.
- **`profiles/self-applied/deployment.md`** § "Validación" › Revisión de roles: nombra también el gate de Fase 4.
- **`process/improvement.md`** § "Recurrencia por familia" y **`templates/change.md.template`** (Diagnóstico de defectos): conjunto cerrado del campo «Patrón / aislado», con el detalle tras el valor. Otro valor no dispara la revisión de familia.

### Fixed
- Punteros a secciones movidas o renombradas:
  - `process/delivery.md` § "Punto de restauración" → `methodology/change-control-policy.md`;
  - `general/profile-detection.md` y `templates/CLAUDE.md.template` → § "Marcadores de proyecto";
  - `methodology/done-criteria.md` → `process/planning.md` § "Riesgo de regresión";
  - `general/index.md` → enlace a `process/phase-transitions.md`;
  - `workflow/changes.md` (2) → `templates/change.md.template`;
  - `process/execution.md` → `~/.claude/pendings.md`.

## [6.23.0] - 2026-11-04

> **Minor**: revisión de familia de la clase «obligación sin sujeto acotado» (`process/improvement.md` § "Recurrencia por familia (≥3 similares)"), tras diagnóstico del defecto 1 (origen Fase 3, tipo plan) en 6.20.0, el 3.º de la familia con los dos de `methodology/principles.md` en 6.17.0. En los tres, una regla heredaba pasos a todo REQ: reescribir menciones al editar el archivo, re-verificar filas de supuestos por usar el gate, y «el REQ ajusta el mecanismo» sin antecedente. Los tres se corrigieron antes de publicarse.
>
> - **Cambios de fuerza normativa** declarados (`methodology/principles.md` § "Declarar"):
>   - se **agrega** el invariante de la clase como regla de redacción. Una obligación deja en su misma oración a quién le toca: lo nombra su sujeto o lo identifica su disparador, y le toca a quien cambia su objeto o se apoya en él. Un evento del objeto no la acota por sí solo. Editar el archivo que la contiene no la dispara, salvo que su objeto sea la edición misma; usar el mecanismo vigente de un gate no dispara la que protege el supuesto de ese mecanismo. La obligación que recae en todo REQ de su alcance, o en cada fase, turno o fecha, lo dice con ese sujeto. Las obligaciones anteriores a la regla se ajustan cuando un REQ cambie la regla que las contiene;
>   - se **amplía** el foco «Verificabilidad de criterios» del `qa-process-engineer` a esa regla, en reglas de la metodología (ajuste de foco). QA la verifica en F3, F4 y F7. Dos de los tres casos nacieron después de F3.

### Added
- **`methodology/principles.md`** § "Lineamientos para editar MDs" › Claridad: bullet «Sujeto de una obligación».
- **`methodology/roles-catalog.md`** § "Evolución de roles" › Atribución del defecto: fila «Obligación sin sujeto acotado» → QA Process Engineer (sub-foco verificabilidad).

### Changed
- **`profiles/self-applied/roles.md`** foco de QA Process Engineer, «Verificabilidad de criterios y aceptación»: incluye a quién le toca cada obligación.
- **`agents/qa-process-engineer.md`** foco «Verificabilidad de criterios»: en reglas de la metodología, cada obligación nueva, movida, partida o corregida cumple «Sujeto de una obligación».

## [6.22.0] - 2026-11-04

> **Minor**: la revisión agregada (`process/improvement.md` § "Revisión agregada") se vuelve chequeable, tras diagnóstico del defecto «Loop tardío» (origen Fase 9, tipo loop) en 6.19.0. Existía desde mayo de 2026 y nunca había corrido: su disparador no guardaba la fecha de la última revisión ni fijaba cuándo se chequea. Incluye la primera revisión agregada (lista del 2026-11-04), que asienta scores de la tabla «Resumen de utilidad».
>
> - **Cambios de fuerza normativa** declarados (`methodology/principles.md` § "Declarar"):
>   - se **precisa** cuándo se chequea el disparador: en la Fase 9 de cada REQ, junto a los disparadores cuantitativos. Antes decía «Claude lo propone proactivamente al cumplirse la condición», sin un momento fijo. Ahora:
>     - si la revisión vence, Claude propone abrirla como REQ;
>     - si el dev la pospone, queda el pendiente del mes `[revision-agregada-<YYYY-MM>]`, que la revisión cierra al correr;
>   - se **agrega** el registro de cada revisión. Su change MD va en el `changes/` de la raíz del espacio de trabajo (`NEB_WORKSPACE`) y lleva:
>     - la línea `**Revisión agregada:** <YYYY-MM-DD>`;
>     - los `changes/` abarcados y cómo contó cada REQ una vez;
>     - la lista de los REQs que cubre: los cerrados antes del día de la lista que ninguna revisión anterior cubrió;
>     - el score de cada fila de utilidad que evaluó.
>
>     Lo que la revisión analiza (métricas, patrones, costo y Δ de roles) sale de esa lista;
>   - se **elimina** el disparador «N = 10 changes cerrados». Contarlos exigía recorrer, en cada cierre, todos los `changes/` del adoptante. La revisión vence al cambio de mes calendario:
>     - cuando la última revisión registrada es de un mes anterior al actual;
>     - si no hay ninguna, al primer cambio de mes después del primer REQ cerrado;
>   - se **precisa** la suma de la verificación de utilidad de roles:
>     - parte de los REQs que la revisión cubre (en la primera, los cerrados después de la «Última act.» de la fila);
>     - aplica el neto de cada día de cierre, con el tope tras cada día;
>     - asienta con su fecha solo las filas cuyo score cambia. Una fila sin cambio conserva su fecha, así que una revisión que no cambia scores no toca el núcleo.
> - **Adoptantes**:
>   - quien ya tiene REQs cerrados en meses anteriores tiene la revisión vencida desde su primera Fase 9 tras actualizar;
>   - esa primera revisión cubre todo su historial cerrado, y para los roles, los Δ desde la «Última act.» de cada fila;
>   - el registro de cada revisión es lo que permite chequear la siguiente;
>   - las 5 filas que asienta esta versión (fecha 2026-11-04) llevan los scores del mantenedor de neb. La primera revisión de cualquier adoptante parte de esas filas, así que en ellas no se suman sus Δ anteriores al 2026-11-04. Un adoptante que no mantiene el núcleo asienta el resultado en una tabla propia de su overlay (6.19.0).

### Changed
- **`process/improvement.md`**:
  - § "Disparadores cuantitativos": la Fase 9 chequea el disparador de la revisión agregada;
  - § "Revisión agregada" › "Disparador": cambio de mes, cuándo se chequea, pendiente del mes y registro de la revisión;
  - § "Qué se revisa": «de los REQs que cubre» (antes, «de los últimos N changes») y «re-entregas» (antes, «re-deployments»);
  - § "Output" y § "Trazabilidad": «N REQs al <fecha>» (antes, «N changes desde <fecha>»);
  - § "Verificación de utilidad de roles": ventana por la lista de la revisión, neto por día con tope y solo las filas que cambian;
  - § "Recurrencia por familia (≥3 similares)": independiente del disparador de la revisión agregada (antes, del umbral N = 10).
- **`methodology/roles-catalog.md`**:
  - § "Resumen de utilidad", con la primera revisión agregada (lista del 2026-11-04):
    - QA Process Engineer 0.0 → 5.0, Process Improvement Analyst 0.9 → 5.0 y Context Completeness Reviewer 0.0 → 5.0, que quedan como core;
    - Skill QA Engineer y Security Reviewer, 1.0 → 2.0;
    - las demás filas, sin cambio;
    - la introducción dice que la revisión asienta el score cuando cambia.
  - § "Trazabilidad" de "Evolución de roles": «tras revisión agregada de N REQs».

## [6.21.1] - 2026-11-04

> **Patch**: `workflow/pendings.md` § "Sesiones pausadas" remitía el procedimiento de pausar y reanudar una sesión a `workflow/metrics.md`, que ya no lo tiene: vive en `process/execution.md` § "Gestión de sesiones (handoff)" desde antes de 1.0.0. Sin cambio de contrato.

### Changed
- **`workflow/pendings.md`** § "Sesiones pausadas" cita el supuesto R10 (`/rename` y `claude --resume`), del que depende (`methodology/platform-assumptions.md` § "Mantenimiento": una regla que depende de una fila la cita por su ID).

### Fixed
- **`workflow/pendings.md`** § "Sesiones pausadas", punteros al procedimiento de handoff:
  - «Procedimiento completo» enlaza `process/execution.md` § "Pausar y reanudar la misma sesión Claude", en vez de `workflow/metrics.md`;
  - «Cuándo Claude elimina» nombra el archivo del paso 5, `process/execution.md` § "Retomar una sesión interrumpida". Sin archivo, la cita apuntaba a una sección que `pendings.md` no tiene.

## [6.21.0] - 2026-11-04

> **Minor**: el arranque llega completo a Claude. Hasta ahora, desde la primera versión del plugin, ninguna sesión lo había recibido completo. La plataforma topa cada salida de hook en 10,000 caracteres, y el arranque, de unos 62.8 k, llegaba como un adelanto de 2,000 más la ruta de un archivo que Claude no está obligado a leer. Ahora el `SessionStart` lo entrega en hasta 12 partes que caben en el tope, y un gate del pre-push bloquea publicar un arranque del núcleo que no quepa.
>
> - **Cambios de fuerza normativa** declarados (`methodology/principles.md` § "Declarar"):
>   - se **precisa** el criterio de la promesa 8 (`methodology/promises.md`). Las reglas siempre activas y el trigger de formalización deben estar completos en el contexto antes de la primera respuesta. El `@import` «garantizado» deja de ser el criterio, y el mecanismo pasa a «Dónde se materializa» (supuesto R1);
>   - se **agregan** dos instrucciones al arranque, que siempre está activo:
>     - si falta una parte o las huellas no coinciden, Claude avisa al dev;
>     - si el arranque no cupo en las 12 partes, Claude lee con Read lo que quedó fuera antes de responder y avisa al dev;
>   - se **agrega** el gate 6 del pre-push, bloqueante. Exige que el arranque del núcleo quepa en 8 de las 12 partes, medido sobre el working tree del clon (no `NEB_HOME`) y con una raíz de instalación de 100 caracteres;
>   - el arranque se **inyecta también tras `/clear`** (matcher `clear`). Antes, después de `/clear` la sesión quedaba sin arranque. Que la plataforma dispare `clear` y `compact` sigue sin verificar en una sesión interactiva (R1);
>   - se **precisan** `general/startup.md`, `general/index.md` y `general/profile-detection.md`. En lugar de una carga «garantizada y determinista», dicen lo que se exige (las reglas completas desde el primer prompt) y nombran el hook como mecanismo vigente.
> - **Adoptantes**:
>   - el cambio llega con `claude plugin update` y un reinicio de Claude Code, porque `hooks/hooks.json` y el script corren desde la caché del plugin;
>   - costo: cada sesión carga el arranque completo, unos 25–30 k tokens según una estimación (antes, un adelanto de 2,000 caracteres), y lo vuelve a cargar tras `/clear` y al compactar (sin verificar en sesión interactiva, R1). Las 12 entradas suman entre 0.6 y 1 s al iniciar;
>   - si el overlay y la configuración personal no caben en las 12 partes, la última lleva un aviso;
>   - quien mantiene el núcleo recopia `hooks/pre-push-changelog` a `.git/hooks/pre-push` para que corra el gate 6.

### Added
- **`hooks/tests/test_bootstrap_context.py`**. Cubre:
  - el corte sin pérdida y dentro del límite en UTF-16;
  - que no corte dentro de un bloque de código;
  - el corte duro de una línea larga y los caracteres fuera del BMP;
  - el desbordamiento;
  - las partes del script real, con la misma huella;
  - `neb: skip`, la subsesión, `--check-size` y `main()` dentro del proceso.
- **`hooks/pre-push-changelog`**: gate 6, `neb-bootstrap-context.py --check-size --root "$NEB_ROOT"`.

### Changed
- **`bootstrap/neb-bootstrap-context.py`** corta el arranque en partes de 9,000 unidades UTF-16 o menos, con la cabecera incluida:
  - corta en límites de sección, subsección, párrafo o línea, y no corta dentro de un bloque de código; la excepción es un bloque que no cabe solo en una parte o que queda sin cerrar, que se corta en duro;
  - cada parte abre con «parte k de n · huella», y la introducción pide avisar al dev si falta una parte o las huellas no coinciden;
  - nuevos modos `--part k` y `--check-size --root`;
  - la parte 12 lleva el aviso de desbordamiento;
  - la salida es UTF-8 con LF;
  - sin argumentos sigue emitiendo el arranque completo.
- **`hooks/hooks.json`**: el `SessionStart` pasa a tres grupos, `startup`, `clear` y `compact`, con 12 entradas cada uno, de `--part 1` a `--part 12`. Son matchers simples, sin alternancia, para no depender de que la versión de Claude Code acepte la alternancia: si no la aceptara, el arranque no llegaría.
- **`methodology/platform-assumptions.md`** R1: el tope de 10,000 caracteres por salida, la entrega en hasta 12 partes y su verificación (2.1.318 · CLI y 2.1.309 · motor de la app), más los consumidores nuevos.
- **`methodology/promises.md`** (promesa 8), **`general/startup.md`**, **`general/index.md`**, **`general/profile-detection.md`** y **`docs/how-it-works.md`**: la entrega en partes como mecanismo vigente.
- **`hooks/README.md`**: el `SessionStart` en partes y los 6 gates del pre-push; decía 4.
- **`hooks/tests/test_hooks_json.py`**: valida el `SessionStart` nuevo contra el `MAX_PARTS` del script.

## [6.20.0] - 2026-11-04

> **Minor**: la tabla de supuestos de plataforma (`methodology/platform-assumptions.md`) define su propio mantenimiento: quién cuenta como consumidor, cuándo entra, se re-verifica, se cita y sale una fila, y que un ID no se reutiliza. `methodology/principles.md` conserva el principio y remite a la tabla.
>
> - **Cambios de fuerza normativa** declarados (`methodology/principles.md` § "Declarar"):
>   - se **agrega** el retiro de filas: una fila sale cuando no le queda consumidor, un archivo del repo de Neb que nombra el mecanismo y depende del comportamiento (p. ej., una regla, un skill, un comando, un agente, un hook o su código, como los de R1, R5 y R14 en `hooks/`, `tooling/` y `agents/`); la retira el REQ que quita el último consumidor, o el que la encuentre si toca la tabla (si no, queda como pendiente); queda en § "Filas retiradas" y en el Removed del fragmento; estar sin verificar o desmentida no basta;
>   - se **promueve a regla** la no reutilización de los ID, que la 6.18.0 dejó como nota, junto con la asignación del siguiente ID y la conservación del ID de una fila desmentida;
>   - se **estrecha** la cita: una regla que depende de una fila la cita por su ID («supuesto R*n*»); la que no lo citaba antes de esta regla lo suma cuando un REQ la cambie.
> - El alta y la re-verificación de filas pasan, con la misma fuerza, de `principles.md` § "Reglas de proceso y mecanismos de plataforma" a `platform-assumptions.md` § "Mantenimiento". El alta conserva su alcance: una regla de proceso o un punto de customización que nombra un mecanismo de plataforma.

### Added
- **`methodology/platform-assumptions.md`** § "Mantenimiento": consumidor, alta, re-verificación, retiro e ID, con la cita «supuesto R*n*»; § "Filas retiradas", con la entrada de 6.18.0 (R8 y R19).

### Changed
- **`methodology/platform-assumptions.md`**: la intro remite a § "Mantenimiento" y deja de llamar «registro» a la tabla; el párrafo de formato dice quién la usa «en Neb»; la nota de retiradas bajo la tabla pasa a § "Filas retiradas".
- **`methodology/principles.md`**:
  - § "Reglas de proceso y mecanismos de plataforma": «Lo que se exige, primero» remite a § "Mantenimiento"; «Si un supuesto cambia, cambia el mecanismo» conserva solo el principio y nombra al REQ que se apoya en el supuesto;
  - § "Fronteras cohesivas deliberadas": suma `platform-assumptions.md` (tabla + mantenimiento).
- **`methodology/vocabulary.md`** «Supuesto de plataforma»: el comportamiento del que depende Neb, no solo una regla del núcleo; ✗ "registro de supuestos" en Sinónimos, porque el registro es el del requerimiento.
- **`methodology/index.md`**: la entrada de la tabla nombra su mantenimiento.

## [6.19.0] - 2026-11-04

> **Minor**: aplica las mejoras de la Fase 9 del REQ `neb-mecanismos-de-plataforma` (6.17.0). Atienden tres defectos de su diagnóstico:
> - correcciones aplicadas sin verificarlas contra su fuente (origen Fase 3–4, tipo ejecución, ≥3 similares);
> - una prueba que condicionaba el cierre a lo que el profile deja para Fase 9 (origen Fase 3, tipo plan, aislado);
> - punteros que quedaron apuntando al archivo equivocado cuando el archivo de roles se dividió en `process/roles-invocation.md` y `methodology/roles-catalog.md` (origen Fase 4 de esa división, tipo ejecución, recurrente).
>
> - **Cambios de fuerza normativa** declarados (`methodology/principles.md` § "Declarar"):
>   - se **estrecha** el uso del hallazgo de un rol delegado. La corrección que sale de él, en cualquier artefacto del REQ (plan, registro, entregable o changelog), se apoya en la fuente que leyó el rol principal, no en el reporte del rol. Si el rol principal no la encuentra, el hallazgo pasa al dev como pregunta. En los gates con re-revisión (F4, F7), su briefing cita la fuente (con su extracto, si el revisor no puede leerla) y el revisor coteja cada corrección con ella: la que no tenga fuente, cuya fuente no pueda leer y no traiga extracto, o cuya fuente no la sostenga es un hallazgo;
>   - se **precisa** la condición 2 de la confirmación autónoma. Los gates deterministas quedan con cada hallazgo corregido y vuelto a correr. El de subagente queda con la condición de paso de `process/execution.md` § "Cierre de Fase 4 (gate de subagente)", en vez de una copia que decía «re-revisado» sin «por un subagente del profile»;
>   - se **amplía** el foco «Alineación con políticas existentes» de `qa-process-engineer` al `deployment.md` del profile del REQ (ajuste de foco);
>   - se **elimina** la escritura del Δ de cada REQ en la tabla «Resumen de utilidad» del núcleo. El Δ se anota en el change MD y, si el profile en que se invocó el rol tiene tabla propia en el overlay con fila de ese rol, también ahí. La revisión agregada suma los Δ que no recibió una tabla propia y asienta el score con su fecha;
>   - se **elimina** la utilidad de métricas (score, heurística de ajuste y su verificación en la revisión agregada), sin ajustes desde mayo de 2026; la revisión agregada pregunta además por la métrica que no disparó en el período.
> - **Adoptantes**:
>   - una tabla de utilidad de roles propia de un profile en el overlay sigue recibiendo el Δ de los roles con fila en ella invocados bajo ese profile;
>   - un adoptante que no mantiene el núcleo asienta en una tabla propia de su overlay el score que calcula la revisión agregada;
>   - la sección «Heurística de ajuste de utilidad» de `workflow/metrics.md` ya no existe.

### Changed
- **`methodology/principles.md`** § "Suposiciones explícitas antes de afirmar": el hallazgo de un rol delegado que sostiene la corrección de un artefacto del REQ.
- **`process/plan-review.md`**:
  - el paso 3 remite a esa regla también para correcciones del plan;
  - la plantilla de briefing pide la ruta del `deployment.md` del profile cuando no está bajo el directorio de trabajo;
  - en una re-revisión, la plantilla pide la fuente de cada corrección (con su extracto, si el revisor no puede leerla), y el revisor la coteja.
- **`process/change-control-gate.md`**: condición 2 de la confirmación autónoma.
- **`agents/qa-process-engineer.md`** y **`profiles/self-applied/roles.md`**: el foco «Alineación con políticas existentes» suma el `deployment.md` del profile del REQ. El revisor señala la prueba o el criterio de cierre que exija lo que ese archivo deja para Fase 9.
- **`process/improvement.md`**:
  - «Actualizar utilidad de roles invocados» anota el Δ en el change MD;
  - § "Verificación de utilidad de roles" fija dónde vive el score y quién lo asienta;
  - § "Qué se revisa" pregunta por la métrica que no disparó en el período.
- **`methodology/roles-catalog.md`** § "Resumen de utilidad" y § "Utilidad de roles": la fila no recibe el Δ de cada REQ, y la heurística de roles ya no remite a la de métricas.

### Removed
- **`workflow/metrics.md`**: las columnas «Utilidad» y «Última act.» de «Cuándo accionar», § "Heurística de ajuste de utilidad" y el «Score inicial» de los datos informativos.
- **`process/improvement.md`**: «Actualizar utilidad de la métrica disparada» y § "Verificación de utilidad de métricas".

### Fixed
- **Punteros a `methodology/roles-catalog.md`**, para secciones que viven ahí desde que el archivo de roles se dividió (catálogo de dimensiones, foco de los roles, «Resumen de utilidad», «Implementación de roles», «Evolución de roles»): `process/improvement.md`, `process/planning.md`, `agents/process-improvement-analyst.md`, `profiles/profile-authoring/templates/roles.md.template`, `general/agents.md` y `CLAUDE.md`.
- **`workflow/metrics.md`**: la fila «Acciones destructivas» enlaza a `methodology/change-control-policy.md`, donde vive esa sección.

## [6.18.0] - 2026-11-04

> **Minor**: Claude ya no sale de auto mode al aprobar un plan ni al cerrar un requerimiento. La aprobación del plan y el OK que exige un gate rigen en cualquier modo de permisos de la sesión.
>
> - **Cambios de fuerza normativa** declarados (`methodology/principles.md` § "Declarar"):
>   - se **elimina** la salida de auto mode de `process/execution.md` § "Plan mode" y de `process/delivery.md` § "Cierre del requerimiento" (paso 7). Nombraba un mecanismo de plataforma sin decir qué exigía, y su motivo no consta; la aprobación del plan y el OK de los gates ya los exigen reglas que no dependen del modo. Según la documentación de Claude Code y la descripción de la herramienta de modo de la app de escritorio:
>     - en la CLI, al aprobar el plan, el dev elige con qué modo sigue la sesión;
>     - en la app, si Claude baja de modo, volver a auto con su herramienta pide una tarjeta de aprobación del dev;
>     - auto mode descarta al entrar las reglas `allow` amplias como `Bash(*)` y las restaura al salir, así que bajar de modo deja esos comandos aprobados por la regla, sin clasificador (la página de modos de permisos no aclara si también las descarta una sesión que arranca en auto por `defaultMode`).
>   - se **precisa** `process/phase-transitions.md` § "Implementación: propuesta aprobada antes de editar" (always-on): ningún modo de permisos reemplaza la aprobación del plan ni el OK que exige un gate; auto mode figura como ejemplo vigente (R9).

### Changed
- **`process/execution.md`** § "Plan mode": sin la salida de auto mode al ejecutar `ExitPlanMode`.
- **`process/delivery.md`** § "Cierre del requerimiento": el paso 7 queda «Proceder a Fase 8».
- **`process/phase-transitions.md`** § "Implementación: propuesta aprobada antes de editar": aplica en cualquier modo de permisos; auto mode como ejemplo vigente (R9).
- **`methodology/platform-assumptions.md`** R7: suma que Claude entra a plan mode con `EnterPlanMode` y que en auto mode esa entrada no le avisa al dev (S25), con `process/planning.md` § "Sugerencia de plan mode" como consumidor.

### Removed
- **`methodology/platform-assumptions.md`**: R8 y R19, cuyos consumidores eran la salida forzada. Lo que R19 registraba sobre `EnterPlanMode` pasa a R7. Bajo la tabla queda la nota de retiradas; sus ID no se reutilizan.

## [6.17.0] - 2026-11-04

> **Minor**: las reglas del núcleo se separan de los **mecanismos de plataforma** con que Claude Code las cumple. Nuevo registro `methodology/platform-assumptions.md` (R1–R20): cada comportamiento de la plataforma del que depende una regla, con la versión, la interfaz y la fuente donde se verificó, o «sin verificar». La evidencia es el spike `research/2026-11-04-orquestacion-subagentes-workflows-spike.md` (Claude Code 2.1.309).
>
> - **Cambios de fuerza normativa** declarados (`methodology/principles.md` § "Declarar"):
>   - se **estrecha** el cierre de Fase 4 y la pre-ejecución de Fase 7: la condición de paso explícita es cero hallazgos abiertos (cada uno corregido y re-revisado por un subagente del profile, o descartado con OK del dev), y el rol principal simulando al revisor no cumple el gate;
>   - se **precisa** el mecanismo de esos gates y del plan-review: el mismo subagente se lanza con la herramienta Agent o, si el dev pidió un workflow, como agente del workflow con `agentType`;
>   - se **elimina** la regla de no-anidamiento, falsa en 2.1.309: un subagente lanzado con Agent puede lanzar otros, y un agente de workflow no;
>   - se **elimina** § Tareas de `process/execution.md`: repetía la guía de la herramienta de tareas de cada interfaz, y `TaskCreate` no existe en la app de escritorio;
>   - se **corrige** lo que recibe un subagente: su briefing, las instrucciones de `CLAUDE.md` y la memoria automática; no la conversación ni el arranque de `SessionStart`;
>   - se **estrecha** el mecanismo de los gates (plan-review de F3, cierre de F4 y pre-ejecución de F7): bajar el modelo o el esfuerzo del revisor respecto de la sesión pide OK del dev (R20).
> - **Adoptantes**: los encabezados de los gates no cambian, así que las citas a «gate de subagente» de F4 y F7 siguen válidas.

### Added
- **`methodology/platform-assumptions.md`**: registro de supuestos de plataforma, uno por comportamiento (R1–R20), con consumidores, término de grep, verificación (versión · interfaz · fecha · fuente) y cómo probarlo.
- **`methodology/principles.md`** § "Reglas de proceso y mecanismos de plataforma": una regla dice lo que exige; si nombra un mecanismo de plataforma, lo presenta como el vigente y su supuesto tiene fila en el registro; no se reimplementa lo nativo; el costo es del mecanismo; si un supuesto cambia, cambia el mecanismo y no la regla.
- **`methodology/vocabulary.md`**: «Regla de proceso» (✗ «invariante»), «Mecanismo de plataforma» y «Supuesto de plataforma».
- **`research/2026-11-04-orquestacion-subagentes-workflows-spike.md`**: spike de modelo, esfuerzo, herramientas, anidamiento y permisos de subagentes y workflows.

### Changed
- **`process/execution.md`** § "Cierre de Fase 4 (gate de subagente)" y **`process/delivery.md`** § "Pre-ejecución de Fase 7 (gate de subagente)": condición de paso y mecanismo vigente.
- **`process/plan-review.md`** § Flujo: lanzamiento del revisor con Agent o como agente de workflow; la nota de anidamiento pasa a la razón vigente (los hallazgos se consolidan y se le preguntan al dev en el hilo principal).
- **`process/roles-invocation.md`** § "Agentes funcionales" y **`methodology/roles-catalog.md`** § "Implementación de roles" y § "Limitaciones de los subagentes": consumen el registro (R11–R13, R15, R16).
- **`process/version-control.md`** § "Comandos de entrega a servidores": sin la mención de modelo que dejó la política de modelos eliminada.
- **`general/agents.md`** § Catálogo: `general-purpose` recibe casi todas las herramientas; no las propias del hilo principal, como AskUserQuestion, plan mode y Workflow (R17).
- **Índices**: `methodology/index.md` (registro), `general/index.md` y `process/index.md` (descriptor de Execution).

### Removed
- **`process/execution.md`** § "Tareas".

## [6.16.0] - 2026-11-04

> **Minor**: la correspondencia a terceros sale de `general/communication.md` a un archivo propio, `general/correspondence.md`, que se sigue cargando en toda sesión vía `general/startup.md`. `communication.md` queda para la comunicación dev↔Claude.
>
> - **Normas nuevas**, medidas contra correos reales (borrador de Claude contra lo que el dev envió):
>   - el correo lleva lo que el destinatario necesita para entender, decidir o actuar, sin explicación lateral;
>   - no se le explica lo que ya sabe (lo que opera, lo que él escribió o ya se le dijo, sus propios recursos), salvo el dato que motiva el correo o que necesita para actuar; sin evidencia de que lo sabe se explica, y con varios destinatarios se mide desde quien debe actuar o decidir (si son varios, lo que alguno no sabe se explica; si nadie, desde los de Para);
>   - un propósito por correo, que incluye la misma causa en otros casos del destinatario si el correo la diagnostica, pero no en la respuesta a una pregunta puntual;
>   - sin índice del contenido en el primer párrafo.
> - **Cambios de fuerza normativa** declarados (`methodology/principles.md` § "Declarar"):
>   - se **relaja** «si el correo solo informa, aclara que no requiere acción»: ahora va solo si el destinatario podría creer que le toca actuar, y nunca junto a una petición ni a una oferta opcional;
>   - se **estrecha** «después van el porqué, el contexto y la evidencia»: ahora entran solo si el destinatario los necesita;
>   - se **estrecha** «los encabezados que nombran contenido sí se permiten»: ahora solo en los tipos de correo con estructura, y si nombran acción o resultado;
>   - se **estrecha** la forma de los tipos cortos (el aviso de que algo quedó corregido, el envío de un archivo, el visto bueno de algo ya aplicado, una sola petición): uno a tres párrafos, sin encabezados;
>   - se **agrega** al reporte del chat una línea con lo que se dejó fuera del cuerpo;
>   - se **precisa** el alcance de «el correo se sostiene solo»: frente al contexto de la sesión, sin repetirle al destinatario lo que ya sabe;
>   - el idioma y el registro por defecto del correo se declaran punto de customización;
>   - el adoptante puede **agregar** fichas de sus destinatarios.
> - **Adoptantes**: las referencias a `communication.md § Correspondencia a terceros` pasan a `correspondence.md`.

### Added
- **`general/correspondence.md`**: § Estructura (primer párrafo; «no requiere acción» con condición; a la medida del destinatario; sin explicarle lo que ya sabe; un propósito por correo; sin índice del contenido; sin rótulos de la técnica; sin jerga del método), § Idioma y registro, § Formato del cuerpo (HTML) y bloque **Punto de customización** (sustituye: idioma y registro por defecto, vía de copia, tipografía; agrega: restricciones del cliente de correo, fichas de destinatarios).

### Changed
- **`general/communication.md`**: H1 «Comunicación dev↔Claude»; el párrafo inicial se acota a esa conversación y remite a `correspondence.md`; § Idioma remite a `correspondence.md` § "Idioma y registro".
- **`general/startup.md`**: importa `correspondence.md`.
- **`general/index.md`**: descriptores de Communication y Correspondence.
- **`methodology/vocabulary.md`**: «Registro del requerimiento» y «Perfil» se desambiguan del registro de un correo y de la ficha de destinatario.
- **Sedes sincronizadas**:
  - `methodology/principles.md`: políticas canónicas y lista de puntos de customización.
  - `methodology/promises.md`: promesa 5.
  - `methodology/personal-vs-team.md`: preconfigurados, y los datos que una regla consume se agregan.
  - `templates/personal.md.template`: ejemplo.
  - `tooling/revision-editorial-externa.md`: Tier 2.
  - `agents/qa-process-engineer.md`: políticas transversales que revisa.

### Removed
- **`general/communication.md` § "Correspondencia a terceros"**: movida a `general/correspondence.md`.

## [6.15.0] - 2026-10-23

> **Minor**: el plugin registra los hooks opcionales, y un miembro con solo el plugin, sin clon ni `NEB_HOME`, puede usarlos. Son `logbook-sync`, `usage-tracker`, `save-approved-plan`, `notify-on-stop`, `notify-on-permission`, `ops-capture` y `preprocess-prompt`.
>
> - **Activación voluntaria.** Cada hook corre solo si se activa con `NEB_HOOKS` (lista personal) o `NEB_PROJECT_HOOKS` (lista del proyecto), y corre la versión instalada del plugin.
> - **Saneo.** Desde 6.15.0, un `NEB_HOME` que un `/wakeup` anterior a 6.14.3 fijó al caché del plugin se ignora en el arranque, el CLI de pendings y logbook, los scripts de bootstrap y los skills, y el arranque avisa.
> - **Skills.** Los skills resuelven el plugin con `${CLAUDE_PLUGIN_ROOT}`, que Claude Code sustituye al cargarlos, en lugar de buscar la versión más alta del caché.
>
> Sin las variables, nada cambia donde Claude Code corre los hooks en Git Bash (Windows) o en `sh` (macOS y Linux). Sin Git Bash en Windows, ver Notas.

### Added

- **`hooks/hooks.json` — una entrada por hook opcional**, en forma shell, con un gate al frente:
  `case ",$NEB_HOOKS,$NEB_PROJECT_HOOKS," in *,<hook>,*) python "${CLAUDE_PLUGIN_ROOT}/hooks/neb-hook.py" <hook> || python3 … ;; esac`
  - **Apagado.** El gate cuesta solo el shell que Claude Code ya lanza (~50 ms en Windows), sin arrancar Python. Así deja de ser intrusivo registrarlos para todos, que era la primera razón de `hooks/README.md` para no hacerlo.
  - **Un comando para los dos sistemas.** Claude Code corre la forma shell en Git Bash en Windows y en `sh` en macOS y Linux, con el stdin íntegro, así que basta una sola línea. La segunda razón de `hooks/README.md` (`"shell": "powershell"` en Windows) venía de `cmd /c`, que ya no se usa.
  - **Timeouts.** `notify-*` tiene 10 s y `preprocess-prompt` 35 s.
- **`NEB_HOOKS` y `NEB_PROJECT_HOOKS`.** Son listas separadas por comas, sin espacios. El gate evalúa su unión, porque en el `env` de Claude Code el valor de proyecto sustituye al de usuario.
  - `NEB_HOOKS` es la personal: va en `~/.claude/settings.json` o en `settings.local.json`.
  - `NEB_PROJECT_HOOKS` es la del proyecto: va en su `.claude/settings.json` versionado.
- **`hooks/neb-hook.py` — dispatcher por nombre de hook.** Corre con el código de su propio árbol, aplica el guard de subsesión y siempre sale con 0.
  - `logbook-sync` y `usage-tracker` → sus módulos de `hooks/lib/`. El directorio de proyecto de `usage-tracker` sale de `transcript_path`, que es exacto: Claude Code también convierte `.`.
  - `notify-*` → el `.ps1` en Windows (`-ExecutionPolicy Bypass`) o el `.sh`.
  - `ops-capture` → se lanza **desacoplado**: Claude Code da 1.5 s a los hooks de `SessionEnd` al salir, y el `timeout` de un hook de plugin no lo amplía.
  - `preprocess-prompt` → con `PYTHONIOENCODING=utf-8` y su stdout, para que un prompt con tildes o `→` no se pierda por cp1252.
- **`hooks/lib/approved_plan.py` — `save-approved-plan` en Python, sin `jq`**, que no viene en Git Bash. Misma ruta y mismo encabezado. El slug es ASCII completo: `slugify.sh` usa `iconv //TRANSLIT`, que en Git Bash trunca en el primer carácter no ASCII («Instalación» → `instalaci`).
- **`hooks/lib/neb_root.py`.** `resolve_neb_root()` sigue el orden `NEB_HOME`, `CLAUDE_PLUGIN_ROOT` y el árbol propio, y descarta un `NEB_HOME` dentro de `…/plugins/cache/…`.
- **Avisos del arranque.** Avisa de un `NEB_HOME` en el caché, y ofrece borrarlo y pasar a las variables los hooks que lo usen. Avisa también de un valor desconocido o con espacios en `NEB_HOOKS` / `NEB_PROJECT_HOOKS`.
- **Tests.** `hooks/tests/test_neb_hook.py` (29), `test_neb_root.py` (14) y `test_hooks_json.py` (9). En Windows ubican Git Bash como Claude Code, no el `bash` de WSL. Este último cruza el gate de cada entrada con el dispatcher y prueba el gate en un shell real.

### Changed

- **Los templates de settings** (`hooks/settings.template.json`, `templates/claude-settings.json.template` y `templates/claude-user-settings.json.template`) ya no traen bloques que invoquen scripts de neb desde `$NEB_HOME`: traen las variables en `env`. El template de usuario conserva sus `PreCompact` (`auto` y `manual`).
- **`NEB_SRC`** en `skills/{wakeup,logbook,pendings-review}/SKILL.md` y `commands/{wakeup,logbook}.md`.
  - Toma el clon de `NEB_HOME` si no está en el caché; si no, `${CLAUDE_PLUGIN_ROOT}`, que Claude Code sustituye al cargar el skill. La forma anterior, `${CLAUDE_PLUGIN_ROOT:-…}`, no se sustituía, y por eso siempre caía al glob.
  - Se quita el glob `ls -d …/plugins/cache/*/neb/*/ | sort -V | tail -1`: ignoraba `CLAUDE_CONFIG_DIR`, y con dos marketplaces ganaba el último alfabético.
  - Si la raíz no se resuelve (un Claude Code sin la sustitución), avisa que hay que actualizarlo.
- **Docs.** `hooks/README.md` (§ «Bajo el plugin de Neb», § Activación, § Agregar un hook nuevo y la nota cross-OS de § Filosofía), `README.md` y `docs/user-guide.md` (requisito de Git Bash al instalar), `skills/wakeup/SKILL.md`, `tooling/{index,logbook,notify-on-stop,notify-on-permission,prompt-preprocessing}.md`, `workflow/{approved-plans,metrics,traceability}.md` y `templates/{change,approved-plan}.md.template`. Activación por variables, requisito de Git Bash en Windows, aviso de duplicados y el nombre del hook en vez del wrapper `.sh`.

### Fixed

- **`NEB_HOME` fijado al caché por un `/wakeup` anterior a 6.14.3** (la nota manual de 6.14.3). Lo ignoran:
  - El arranque (`bootstrap/neb-bootstrap-context.py`, precedencia D4).
  - El esquema del CLI de pendings y logbook (`_db_for_cli`) y el sync manual de `logbook.py`.
  - `bootstrap/setup-workspace.sh` (resolución del núcleo) y `bootstrap/init-profile-subproject.sh`.
  - El `NEB_SRC` de los skills.

  Antes, cualquiera de ellos corría la versión fijada o fallaba cuando Claude Code borraba esa carpeta, 14 días después del update.

### Notas

- **Para activar un hook con solo el plugin**, agrega su nombre al `env` de `~/.claude/settings.json`, por ejemplo `"NEB_HOOKS": "logbook-sync"`, y abre una sesión nueva. Si tu `settings.json` ya lo invoca desde `$NEB_HOME`, quita esa entrada: Claude Code no deduplica un hook de plugin contra una entrada de settings, y correría dos veces.
- **Windows requiere Git Bash.** Sin Git Bash, Claude Code cae a PowerShell, que no parsea el gate: las 9 entradas nuevas fallan en cada evento, estén activadas o no.
  - En PowerShell 5.1 tampoco parsea el `||` del `SessionStart`, así que Neb ya no arrancaba ahí; lo nuevo es el ruido de las otras entradas.
  - Con `pwsh` 7 y sin Git Bash, el `SessionStart` sí funcionaba, y estas entradas fallan: es una regresión, no verificada (no se tuvo `pwsh` 7 a mano).
  - Los snippets bash de los skills también requieren Git Bash.
- **El `.claude/settings.json` versionado de un proyecto** que invoque hooks desde `$NEB_HOME` falla en cada evento para un miembro solo-plugin. Reemplaza sus bloques por `"env": {"NEB_PROJECT_HOOKS": "…"}` en cuanto los miembros con clon tengan 6.15.0: con un plugin anterior, la variable no activa nada, y la entrada vieja ya fallaba para los miembros solo-plugin.
- **El maintainer con clon** puede conservar sus entradas de settings y no activar las variables. Los hooks activados con las variables corren el plugin cargado; para probarlos desde el clon, usa `claude --plugin-dir <clon>`.
- Validación:
  - **Suite.** 352 OK con y sin `NEB_HOME`, desde Git Bash y desde PowerShell; la línea base es 300.
  - **E2E con Claude Code real** (2.1.277, Windows) en un HOME simulado solo-plugin: el árbol en `…/plugins/cache/<mkt>/neb/6.15.0/` y pasado con `--plugin-dir`, sin `NEB_HOME` ni `NEB_WORKSPACE` y sin login. Las variables entraron por `--settings`, por el settings de usuario y por el del proyecto; `"NEB_HOOKS": ""` en `settings.local.json` apagó el de usuario.
    - `SessionStart`, `UserPromptSubmit` y `SessionEnd` del plugin corrieron en Git Bash, y `logbook-sync` escribió en el `neb.db` del HOME simulado.
    - `ops-capture` siguió vivo 6 s después de que terminó `claude`.
    - `preprocess-prompt` pasó intacto un contexto con tildes y `→`.
    - Sin las variables, el dispatcher no se invocó.
    - Los tres skills cargaron `NEB_SRC` con la ruta sustituida.
  - **`Stop`, `PreCompact`, `Notification` y `PostToolUse`**, simulados con el comando exacto de `hooks.json`, dejaron sus efectos: el costo en el draft, el work en `neb.db` y el plan aprobado.
  - **Una entrada vieja de settings** corre igual sin las variables; con `NEB_HOOKS` del mismo hook, corren las dos.
  - **macOS**, razonado: comandos POSIX (`sh -c`, con `python3` como fallback) y `start_new_session`.

## [6.14.3] - 2026-10-23

> **Patch**: `/wakeup` ya no fija `NEB_HOME` al caché del plugin en una máquina que solo tiene el plugin. El script dejaba de guardarlo solo si veía `CLAUDE_PLUGIN_ROOT`, y esa variable no llega a los comandos del Bash tool, desde donde `/wakeup` lo corre. Así quedaba `NEB_HOME=<config>/plugins/cache/<marketplace>/neb/<versión>` en `~/.claude/settings.json`. Como el arranque prefiere `NEB_HOME` (D4), Neb seguía en esa versión después de `claude plugin update` y se rompía cuando Claude Code limpiaba la carpeta vieja del caché. La intención de 2.1.0 («`NEB_HOME` no se persiste cuando resuelve al caché del plugin») no cambia: ahora el script la cumple. Lo que `/wakeup` y los skills corren desde el Bash tool ya no necesita `NEB_HOME`: los CLI de `/pendings-review` y `/logbook` y el script de profiles toman su esquema y sus templates del árbol de su misma versión.

### Fixed

- **`bootstrap/setup-workspace.sh` — criterio por ruta**: `NEB_HOME` no se persiste cuando resuelve dentro de `…/plugins/cache/…`, esté o no `CLAUDE_PLUGIN_ROOT` en el entorno. El patrón cubre también un directorio de configuración propio (`CLAUDE_CONFIG_DIR`). Es el único criterio: la condición anterior («`CLAUDE_PLUGIN_ROOT` presente y `NEB_HOME` ausente») nunca se cumplía desde el Bash tool. Un clon se sigue persistiendo, venga de `NEB_HOME` o del directorio del script. Dos cambios al invocarlo a mano con `CLAUDE_PLUGIN_ROOT`:
  - Con `CLAUDE_PLUGIN_ROOT` en el caché y `NEB_HOME` en un clon, ya no pisa el clon con la ruta del caché.
  - Con `CLAUDE_PLUGIN_ROOT` en un clon (`--plugin-dir`), ahora persiste `NEB_HOME=<clon>` como cualquier clon. Antes no lo guardaba, aunque «Listo» lo mostraba.
- **`hooks/lib/pendings.py` y `hooks/lib/logbook.py` — esquema del CLI** (`_db_for_cli`): sin `NEB_HOME`, el esquema sale del árbol del propio módulo. Antes salía de `~/.claude/neb`, que con solo el plugin no existe, y con una base nueva `/pendings-review` y `/logbook` fallaban con «no such table». Con `NEB_HOME` no cambia nada.
- **`bootstrap/init-profile-subproject.sh`** (opción 2 de `/wakeup`): sin `NEB_HOME`, los templates salen del árbol del script. Antes salían del `git toplevel` del cwd, que para un miembro es su workspace, y fallaba con «directorio de templates no encontrado». Corrido desde el caché, corta sin escribir nada en dos casos en que el destino caería dentro del caché: si falta `NEB_WORKSPACE` (la opción 2 en la misma sesión que la 1, antes de que cargue el `settings.json` nuevo) o con `--core`, que requiere un clon.
- **Salida «Listo»**: dice `NEB_HOME: no se persiste` en vez de mostrar la ruta del caché. `/wakeup` lee esa salida y ya no reporta como guardada una variable que no se guardó.
- **Docs que describían el defecto como comportamiento**: `docs/user-guide.md` § «Configurar el entorno» decía que el script establece dos variables y que `NEB_HOME` apunta al directorio del plugin instalado, y `docs/how-it-works.md` repetía lo segundo. Ahora dicen que `NEB_HOME` solo se establece cuando el núcleo viene de un clon.

### Changed

- **Hooks opcionales bajo el plugin**: `docs/user-guide.md` § «Retomar y relevar trabajo», `hooks/README.md` § «Bajo el plugin de Neb» y `skills/wakeup/SKILL.md` (paso 1: el plugin solo registra el `SessionStart`) dicen que estos hooks requieren un clon de neb con `NEB_HOME` apuntando a él. Son `logbook-sync` y los demás de los templates de settings, que los invocan desde `$NEB_HOME`. Con solo el plugin funcionaban únicamente porque el defecto dejaba `NEB_HOME` en el caché, y corrían el código de la versión fijada.

### Notas

- **Si ya corriste `/wakeup` con solo el plugin antes de 6.14.3**, borra `NEB_HOME` del bloque `env` de `~/.claude/settings.json` cuando apunte a `…/plugins/cache/…`. Si un hook opcional lo usa, apúntalo a un clon en vez de borrarlo. El update no lo corrige solo: `/wakeup` resuelve el script con `NEB_HOME` primero, así que corre el de la versión fijada.
- Validación:
  - 11 escenarios `--dry-run` en un HOME simulado con la estructura del caché, partiendo de un entorno sin `CLAUDE_PLUGIN_ROOT` ni `NEB_HOME`; 6 de ellos inyectan alguna de las dos. Contra 6.14.2 fallan 8, entre ellos los tres caminos de `/wakeup` solo-plugin (por defecto, `--existing` y `--base`); con 6.14.3 pasan los 11 y el clon se sigue persistiendo.
  - Una corrida real con `HOME` y `USERPROFILE` en el HOME simulado deja `settings.json` con `NEB_WORKSPACE` y sin `NEB_HOME`.
  - `init-profile-subproject.sh --dry-run` desde el caché: con `NEB_WORKSPACE` resuelve el overlay; sin ella, o con `--core`, corta con rc 1 sin escribir. Desde el clon, `--core` resuelve a `profiles/` del clon, como antes.
  - Tests: `hooks/tests/test_cli_schema_fallback.py` (2), que fallan contra el código de 6.14.2. Suite: 300 OK, con y sin `NEB_HOME` en el entorno.
  - macOS (bash 3.2), razonado: los cambios de bash son un `case` con un patrón POSIX, un `if [ ]` y el mismo `cd "$(dirname "${BASH_SOURCE[0]}")…" && pwd` que `setup-workspace.sh` ya usaba (`BASH_SOURCE` existe desde bash 3.0).

## [6.14.2] - 2026-10-21

> **Patch**: el sync del logbook vuelve a respetar el opt-in por proyecto al drenar. Lo lanzaba un proyecto con el marcador, pero publicaba los works y subía los transcripts de toda la máquina, incluidas sesiones de repos sin marcador. La regla de los docs ("el proyecto lo declara") no cambia, ahora la cumple también el drenaje: el work de un REQ es de su repo, y el transcript es de su sesión, cuyo proyecto es el dir donde arrancó. Origen: fix de Alfredo Estrada sobre 6.4.1, llevado al drenaje por sesión de 6.12.

### Fixed

- **`hooks/lib/logbook.py` — opt-in al drenar** (`_OptIn`):
  - El work de un REQ sale solo si su repo trae el marcador. El repo es el primer path absoluto de «Path del proyecto», que en la memoria es texto libre (`` `C:\…\repo` (rama `main`) ``). Una ruta con espacios solo se reconoce entre comillas o backticks.
  - Un exploratorio sale si su sesión **arrancó** en un dir con marcador (primer `cwd` del `.jsonl`), no según el `cwd` del primer Stop, que se mueve con los `cd`.
  - El transcript de una sesión sube solo si la sesión arrancó en un dir con marcador y su work atribuido sale. Antes, una sesión abierta en un home sin marcador subía su conversación a través de los REQ activos de su memoria.
  - El filtro cubre las tres rutas de 6.12: `_drain_works`, `_drain_transcripts` (antes del tope por envío, para no dejar avisos) y la adopción de huérfanas, que ya no crea works de sesiones sin opt-in.
  - La atribución de una sesión (`_work_rank`) trata un work sin opt-in como no publicado, así que una sesión con opt-in prefiere un work que sí sube.
  - Sin `cwd` de arranque conocido, nada sale. Lo que no tiene opt-in queda local (`dirty`, cursor sin avanzar). Si después gana el marcador, sale todo lo acumulado. Lo ya publicado no se toca: purgarlo es decisión del backend central.
- **`session_sync.root_cwd`** (columna nueva, migración idempotente en `_db_shared._migrate`): guarda una vez el `cwd` de arranque de cada sesión. El `.jsonl` puede borrarse después, y sin él no habría con qué decidir. La llenan la captura, el backfill del sync y la adopción.
- **`sync-status`**: lo que se queda local por opt-in ya no aparece como pendiente para siempre (con la nota falsa «nunca lo publicó con éxito») ni deja `attention > 0` por un fallo viejo. No se lista, y una nota dice cuántos works y sesiones quedan locales.
- **`_is_shared("")`/`_is_shared(None)`** devuelven `False`: sin ruta no se resuelve contra el cwd del proceso.
- **`_upsert_req`** refresca `repo_path` con el «Path del proyecto» vigente; vacío conserva el anterior.
- **CLI en UTF-8**: con stdout entubado en cp1252 (Windows), un carácter fuera de la página dejaba la salida de `/logbook` vacía con exit 0. `cli_main` reconfigura stdout/stderr como `pendings.cli_main`.
- **Docs del logbook**:
  - `search` opera en local desde 6.4.0, pero `tooling/logbook.md`, `skills/logbook/SKILL.md` y `docs/user-guide.md` decían que requería central. El user-guide decía lo mismo de `renombrar`, que opera en local desde 3.7.0.
  - El user-guide prometía el transcript "sin las salidas de herramientas", pero el cliente envía el tramo crudo (`content`) además del texto indexado.

### Changed

- **`tooling/logbook.md`** es la fuente de la regla de opt-in al drenar y separa **qué se publica** (el marcador) de **contra qué opera el CLI** (las variables; con cualquiera de las dos vacía, todo es local). `workflow/logbook.md`, `workflow/memory.md` («Path del proyecto» decide si el REQ se publica), `hooks/README.md`, `skills/logbook/SKILL.md` y `bootstrap/env.example` llevan una línea con enlace. `docs/user-guide.md` corrige `search`/`renombrar` y la promesa sobre el transcript. El skill advierte que, para operar en local con el central configurado, cada verbo del flujo lleva el prefijo `NEB_LOGBOOK_ENDPOINT=`.

### Notas

- Tests: `hooks/tests/test_logbook_cli_and_drain.py` (29). Contra el código de 6.14.1, 27 fallan o dan error; pasan los 2 que documentan el modo local, que ya existía. Los 269 previos pasan sin cambios de aserción: sus módulos tratan todo dir como marcado porque no prueban el opt-in. Suite: 298 OK.
- El hook `logbook-sync` corre desde `$NEB_HOME`: el filtro rige en cuanto el checkout tiene este código.

## [6.14.1] - 2026-10-21

> **Patch**: saneo de privacidad del repo público. Sin cambio normativo ni de contrato.

### Removed

- **`changes/`** sale del repo: los registros de requerimiento de Neb viven en el workspace privado del maintainer y Neb documenta sus cambios en `CHANGELOG.md`. Los 22 registros que quedaban se trasladaron intactos a ese workspace.

### Fixed

- **`hooks/ops-capture.py`** (`GENERIC_PROMPT`): el campo `destino` de cada delta ya no sugiere archivos, skills ni profiles de un adoptante concreto, que en otros proyectos no existen; ahora pide `<archivo, skill o profile donde se documenta esa operación>`. Quien define su propio prompt con `NEB_OPS_CAPTURE_PROMPT_FILE` no ve cambio.
- **`changelog.d/1.2.0.md`, `3.9.0.md` y `6.12.1.md`** (y `CHANGELOG.md`, regenerado): se quitan el nombre de un proyecto de un adoptante, el hash de un commit de un repo privado y rutas de un overlay privado. La ruta del overlay queda con el placeholder `<neb-parent>/<overlay>/overlays/…`, como en 3.0.0.

## [6.14.0] - 2026-10-21

> **Minor**: dos excepciones nuevas al OK del dev, que define el núcleo con un piso no relajable y que **solo un adoptante activa** (en su overlay o en el `deployment.md` de un profile). Sin activación, nada cambia. La **confirmación autónoma** (`process/change-control-gate.md`) permite confirmar un commit de código sin OK cuando: el commit está dentro del plan aprobado y persistido (rutas exactas), los gates de cierre de Fase 4 están en verde sobre el contenido exacto, solo lleva cambios propios con procedencia verificable, el delta está íntegro (EOL, codificación, binarios), no toca secretos ni rutas sensibles, cae en la rama del plan sin dependencia pendiente, y el dev ve cada commit autónomo por su SHA en un gate con OK antes de que salga del clon local. La **integración autónoma** (`process/version-control.md` § "Integración a la rama principal") permite publicar en la rama principal remota un cambio ya validado sin OK, por fast-forward exacto al SHA validado, sin crear commits. Los requisitos: validación aprobada con SHA anclado, solo commits del REQ (los autónomos, ya mostrados al dev), sin dependencias pendientes, sin disparar una entrega y sin efectos colaterales en git. **Cambio de fuerza normativa** declarado (`methodology/principles.md` § "Declarar"): dos gates que eran incondicionales —el OK por confirmación de Fase 4 y el OK del push después de validar— pasan a tener una excepción declarable. Origen: un adoptante que integra sin pull requests pidió no pedir autorización para integrar lo ya probado, y luego para el commit dentro del plan aprobado.

### Added

- **`process/change-control-gate.md`**: bullet «Excepción — confirmación autónoma declarada por el adoptante». Trae siete condiciones del piso, reporte (la confirmación se anota marcada como autónoma y el registro va en una confirmación aparte) y «No cubre» (reescritura de historia, clones en servidores, contenido traído de otro ambiente). También un puntero: la integración no es una confirmación.
- **`process/version-control.md` § "Confirmación autónoma — concretización git"**:
  - comando `git --literal-pathspecs commit --only` con rutas exactas y sin stage previo;
  - archivos nuevos (`add --intent-to-add`), borrados y renombres;
  - procedencia (archivo limpio antes de la primera edición; `hash-object` fijado tras los gates);
  - delta íntegro;
  - patrón de secretos;
  - guarda de rama en el mismo comando;
  - hooks;
  - trailer `Confirmacion-autonoma: <slug>`;
  - verificación posterior y recuperación con OK.
- **`process/version-control.md` § "Integración a la rama principal"**:
  - definición: fast-forward al SHA validado, desde una rama propia o desde la principal local, sin checkout ni merge;
  - excepción declarable;
  - piso de seis condiciones, tras un `git fetch`;
  - rechazo (sin reintentos por otra vía);
  - reporte con `git ls-remote`;
  - alcance: solo el REQ activo; no son ramas de release, aparcadas ni de otro dev; no pasa por el gate F7; el arnés prevalece.
- **`process/version-control.md` § Push**: bullet «Confirmaciones autónomas en un push». Antes de cualquier push se buscan, por su trailer, confirmaciones autónomas que el dev aún no vio; si hay, el push pide OK y muestra su diff.
- **`methodology/vocabulary.md`**: términos **Integración** y **Confirmación autónoma**.
- **`templates/change.md.template`**: campos **SHA validado**, «Diff mostrado al dev» (en Entregas › Revisión) y **Rama**; **Commits** admite un SHA por línea marcado (autónomo) u (OK).

### Changed

- **`process/change-control-gate.md`** l.9 y «Granularidad»: el OK por confirmación rige «salvo las excepciones de abajo».
- **`process/version-control.md`**:
  - § Commits: la lista de excepciones incluye la confirmación autónoma;
  - commits mixtos `.md` + código: siguen el gate del código (OK o confirmación autónoma);
  - § Push: tres bullets («Push solo cuando…», «Después de validar», «Entrega final y acciones que afectan a otros») remiten a la integración autónoma, que quita solo el OK del push de integración.
- **`process/phase-transitions.md` § "Gates de cola"** (always-on): el espejo de «Confirmación» remite a las excepciones de `change-control-gate.md` y aclara que la integración no es una confirmación.
- **`process/execution.md` § "Confirmación del cambio en Fase 4"** y **`methodology/change-control-policy.md`** (confirmaciones mixtas): mismos punteros.
- **`process/delivery.md`**: en § "Pre-ejecución de Fase 7", `git push` cuenta como entrega final solo cuando lo es en el profile. En § "Cierre del requerimiento", paso 6, el «push único» aplica a los profiles cuyo glosario define el push como entrega final; la integración previa sigue su propia sección.
- **`process/phase-transitions.md` § "Conflictos y vacíos normativos"** (always-on): activar una excepción que el núcleo define con piso no relajable no es un override que relaje el baseline.
- **`profiles/self-applied/deployment.md`** y **`process/version-control.md`** (profiles de proceso): el componente de código de un commit mixto sigue el gate del código (OK, o confirmación autónoma si está activada y se cumple su piso).

### Notas

- Cierra el fuera de alcance (a) de 3.9.0: «relajar el gate de confirmación para plan aprobado + cambio de bajo riesgo/recuperable». El incidente de origen fue un commit confirmado sin revisión, justificado en el plan aprobado. Con este piso no habría calificado: se hizo en Fase 3, sin gates ni lista de rutas.
- Sin plan persistido (complejidad baja, trivial o no formal), la confirmación autónoma no aplica: se pide OK por confirmación.
- Fuera de alcance: la lista de exenciones del preámbulo de `hooks/preprocess-prompt.py` (hook apagado por defecto; la lista ilustra «donde el gate ya exime»); un script determinista que ejecute el piso.

## [6.13.0] - 2026-10-19

> **Minor**: en toda pregunta al dev —también la que cierra un turno en prosa— y en todo menú (el menú de selección, la lista numerada a la que degrada y los botones de respuesta del entorno, p. ej. la caja de cierre de turno de la app de escritorio), «yo» es el dev y Claude se nombra «Claude» (`general/communication.md` § "Elecciones: menú de selección", bullet «Quién actúa»). Lo que el dev solo lee va sin primera persona y con «Claude» como sujeto de sus acciones; la etiqueta es la respuesta del dev (su 1.ª persona del singular es el dev; una orden en ella va a Claude; fuera de la orden, sin segunda persona); una etiqueta sin actor corresponde a quien nombre la pregunta o a Claude, y toda etiqueta con otro actor lo deja explícito. **Cambio de fuerza normativa** declarado (`methodology/principles.md` § "Declarar"): quién actúa en preguntas y opciones pasa de implícito a obligatorio —es fondo, porque elegir autoriza una rama—, y el ejemplo «verifico X primero» y las plantillas de pregunta del núcleo se reescriben porque modelaban el defecto. Origen: queja del dev de un adoptante («no sé si "yo" se refiere a mí o a Claude»); en 60 días de sus sesiones, 449 textos con «yo» en preguntas y botones: 308 eran Claude, 111 el dev y 30 ambiguos, con 44 menús de voces mezcladas.

### Added

- **`general/communication.md` § "Elecciones: menú de selección"**: bullet «Quién actúa: "yo" es el dev; Claude se nombra "Claude"» (alcance, lo que se lee, la etiqueta, actor de cada opción, fuera de alcance, ejemplo).

### Changed

- **`general/communication.md`**, bullet «Opciones ancladas al estado real, no a hipótesis»: el ejemplo de opción pasa de «verifico X primero» a «Claude verifica X primero».
- **Plantillas de pregunta sin primera persona**: `process/phase-transitions.md` § "Trigger de formalización", `general/profile-detection.md` (avisos de profile pendiente y desconocido), `process/delivery.md` (cierre), `profiles/research/conventions.md` (sugerencia de research), `process/improvement.md` (métricas, roles y mejora sugerida), `templates/change.md.template` (reporte de cierre).
- **`general/onboarding.md` § "Opciones del recorrido"** y **`skills/wakeup/SKILL.md` § 3**: opciones del recorrido en forma impersonal («Montar el overlay», «Definir el primer profile», «Versionar la configuración personal»).
- **`skills/pendings-review/SKILL.md`** paso 3: opciones entre comillas; «aplicar con los ajustes que indique el dev» pasa a «Aplicar con mis ajustes».

## [6.12.1] - 2026-10-19

> **Patch**: el `description` del subagente `context-completeness-reviewer` se entrecomilla. El valor sin comillas contenía `: ` ("Complementario a otros revisores: ellos auditan…"), lo que lo vuelve YAML inválido (`mapping values are not allowed here`). Hoy cargaba solo porque el fallback de Claude Code lo rescata en archivos LF; en un checkout CRLF (`core.autocrlf=true` en Windows) el frontmatter se leía vacío y el agente desaparecía sin error. Un overlay privado tenía el mismo defecto en sus agentes y lo corrige aparte. Sin cambio de texto ni de contrato.

### Fixed

- **`agents/context-completeness-reviewer.md`**: `description` entre comillas dobles, texto idéntico (el valor no contiene comillas dobles ni backslashes que escapar). Verificado: el frontmatter de los 9 `agents/*.md` y `skills/*/SKILL.md` pasa `yaml.safe_load` con LF y con CRLF y trae `name` + `description`.

## [6.12.0] - 2026-10-09

> **Minor**: el transcript sube al central con un **cursor por sesión** (`session_sync`) en vez de un cursor por par (sesión, work). Antes, el drenaje subía solo la sesión que cada work apuntaba en ese momento. Como cada captura reapunta todos los REQ activos del directorio, una sesión que otra pisaba antes de un sync perdía su cola para siempre, y una sesión que tocaba N REQ subía N veces, más un re-envío completo cada vez que un work nuevo arrancaba en el byte 0. Ahora cada sesión sube una vez, atribuida a un solo work. Se agregan además un candado de sync por máquina, un tope por envío y un presupuesto por sync, para que destrabar las colas atascadas no sature el backend central. Sin cambios en el servidor. Origen: medición en la máquina de un adoptante, con decenas de sesiones cuya cola nunca subió.

### Added

- **`hooks/logbook-schema.sql`**: tabla `session_sync`: cursor monótono, ruta del `.jsonl`, work atribuido y fallo vigente del canal `/transcript`, todo por sesión.
- **`hooks/lib/logbook.py`** (captura): la fila de la sesión se registra en la misma transacción. Nace sembrada con lo ya subido según `transcript_cursor`. La atribución prefiere un work publicado y sin conflicto (`409`) y se fija; solo cambia si aparece uno estrictamente mejor (el actual no está publicado, está en conflicto o ya no existe).
- **`hooks/lib/logbook.py`** (sync):
  - Backfill idempotente desde el estado heredado: punteros de `work` y pares de `transcript_cursor`, con `MAX` sobre todas las filas, sin bajar nunca un cursor.
  - **Adopción** de sesiones del corpus local que quedaron sin work: reciben un exploratorio propio, marcado `adopted`, y suben en el mismo sync.
  - Si la ruta guardada del `.jsonl` ya no existe, se busca por nombre en `~/.claude/projects/*/`.
  - **Candado de instancia única**, `neb-logbook-sync.lock` junto a la DB; uno de más de 10 min se considera rancio.
- **`sync-status`**: lista `sessions`, con `status` `error` / `esperando-work` / `jsonl-ausente` (la pérdida queda visible) y `pending_bytes`.

### Changed

- **`_drain_transcripts`**:
  - Recorre sesiones, no works, de menor a mayor pendiente.
  - Lee exactamente el tramo medido.
  - Tope de **6 MiB de cuerpo serializado** por envío. Lo que no cabe espera con un error de texto fijo, para que `*_at` siga diciendo desde cuándo.
  - Presupuesto de **32 MiB por sync**.
  - Timeout de **30 s** para `/transcript`; el resto sigue en 5 s.
  - Ninguna transacción queda abierta durante la red.
  - Cada `200` escribe también `transcript_cursor` para el work atribuido: volver a un cliente anterior no re-envía lo ya subido por ese work (los otros works que apunten a la sesión se comportan como antes de 6.12).
  - Un central caído (sin respuesta, `502`/`503`/`504`) corta los envíos de ese sync; el dueño del candado refresca su mtime antes de cada envío y al terminar solo borra el candado si sigue siendo suyo.
- **Canal `/transcript` de sync-status**: pasa de `work.transcript_error` (heredado; el sync lo limpia) a `session_sync.transcript_error`. Los `works` de `sync-status` ya no traen campos de transcript.
- **`_http`**: acepta `body=` (cuerpo ya serializado) y `timeout=`.
- **`_upsert_req` / `_upsert_exploratory`**: devuelven el id local del work.
- **Documentación**: `hooks/README.md`, `tooling/logbook.md`, `skills/logbook/SKILL.md` y `commands/logbook.md`.

### Removed

- La cuarentena manual de una sesión con `work.transcript_path = NULL` deja de tener efecto: el drenaje ya no lee esa columna. Una sesión demasiado grande para un envío la retiene el tope, visible en `sync-status`, hasta que exista la subida fragmentada.

## [6.11.0] - 2026-10-09

> **Minor**: un plan con riesgo medio o alto que lee o escribe registros con un campo de estado lista todos los valores del estado y declara qué hace el flujo con cada uno, incluidos los que no toca y si un registro ya procesado puede volver a entrar o seguir cambiando (`process/planning.md` § "Riesgo de regresión"). **Cambio de fuerza normativa** declarado (`methodology/principles.md` § "Declarar"): es una obligación nueva antes de aprobar el plan, hermana de la enumeración de dependientes; un estado que el plan no menciona cuenta como dependiente sin enumerar. Origen: diagnóstico de Fase 9 de un REQ del adoptante (pipeline por lotes sobre filas con estado). Dos defectos de origen Fase 3, tipo plan defectuoso, y dos hallazgos de diseño compartían la misma causa: el plan solo contemplaba dos de los estados que el flujo encontraba en operación.

### Added

- **`process/planning.md` § "Riesgo de regresión"**: viñeta «registros con un campo de estado» (listar valores, qué hace el flujo con cada uno, re-entrada).

## [6.10.0] - 2026-10-05

> **Minor**: la premisa de una pregunta o menú al dev se verifica con fuentes locales de solo lectura **antes** de preguntar, y cuando la premisa atribuye intención a un estado existente, el estado real es su motivo **reconstruido** (a quién sirve, para qué, si sigue vivo), no el mensaje de la confirmación del cambio (`general/communication.md` § "Elecciones: menú de selección"). El hallazgo de un rol delegado (subagente o paso de workflow) que sostiene una pregunta u opción al dev lleva la fuente leída por el rol principal o va `[asumido]` (`methodology/principles.md` § "Suposiciones explícitas antes de afirmar"). **Cambio de fuerza normativa** declarado (`methodology/principles.md` § "Declarar"): la verificación local pasa de opción («verifico X primero») a obligación previa al menú; la suficiencia del motivo y la cita propia de un hallazgo heredado son obligaciones nuevas. Origen: tras diagnóstico del defecto «pregunta al dev con el motivo de un estado deliberado a medio reconstruir» (origen Fase 3, tipo plan, ≥3 similares) en un REQ de software del adoptante; la revisión-de-familia (invariante + checklist) queda en su repo de metodología.

### Added

- **`general/communication.md` § "Elecciones: menú de selección"**: sub-bullet «Motivo de un estado que parece deliberado» (condición, criterio «reconstruido», fuentes, línea de premisa, consecuencia).
- **`agents/context-completeness-reviewer.md` § "Brecha de contexto"**: foco «Afirmaciones sobre el motivo de un estado» (puntero).

### Changed

- **`general/communication.md`**: el bullet «Opciones ancladas al estado real, no a hipótesis» fija la verificación local antes del menú y declara sin verificar la premisa heredada de un rol delegado; § "Hilo conductor y captura de tangentes": el «menú ahora» de bloqueo/seguridad lleva la premisa de § "Elecciones".
- **`methodology/principles.md` § "Suposiciones explícitas antes de afirmar"**: define evidencia del turno y «rol delegado»; «el motivo de un estado existente» entra en la clase «Estado concreto sin verificar»; cuarto output «Pregunta o menú al dev» (puntero).
- **`process/plan-review.md` § "Flujo" paso 3** y **`process/planning.md` § "Clarificación"**: punteros de una línea.

## [6.9.0] - 2026-09-30

> **Minor**: en la correspondencia a terceros (`general/communication.md`), la vía de copia por defecto pasa del portapapeles al **archivo adjunto que se abre renderizado**, y el contrato del archivo pasa de fragmento a **documento con `<meta charset="utf-8">`** cuyo `<body>` es solo el cuerpo del correo. **Cambio de fuerza normativa** declarado (`methodology/principles.md` § "Declarar"): el charset pasa a ser obligatorio y un fragmento suelto deja de cumplir el contrato (no es compatible con 6.8.0); repetir el cuerpo en el chat pasa de exigido a prohibido; el portapapeles pasa de vía principal a vía a pedido. Origen: retroalimentación en uso de 6.8.0 — el dev copia desde el render del adjunto en la app de escritorio de Claude Code; cargar solo el portapapeles no le deja ver el correo antes de pegarlo, y un archivo sin charset expone los acentos a la heurística del visor.

### Changed

- **`general/communication.md` § "Correspondencia a terceros"**: el archivo es un documento con `<meta charset="utf-8">` y solo el cuerpo del correo en `<body>` (destinatarios, CC, asunto y notas para el dev van en el chat, no en el `<body>`); por defecto se adjunta a la respuesta para abrirlo renderizado y copiar desde la vista, con la ruta para el navegador si el entorno no muestra adjuntos; el portapapeles queda como vía adicional a pedido o declarada por el entorno; el chat reporta una línea de qué es o qué cambió, destinatarios/CC/asunto y el adjunto (o su ruta), sin repetir el cuerpo; cada corrección regenera y vuelve a adjuntar el archivo (y recarga el portapapeles, si se usó). El bloque **Punto de customización** nombra la vía de copia (antes, «recurso de copia al portapapeles»).
- **Sedes de customización**: `methodology/promises.md` (promesa 5) y `templates/personal.md.template` alineadas a «vía de copia».

## [6.8.0] - 2026-09-29

> **Minor**: norma de correspondencia a terceros en `general/communication.md`. El primer párrafo del correo lleva la petición, la decisión o el cambio y la acción esperada del destinatario, sin rotular la técnica («BLUF», «TL;DR», «Resumen:») ni usar jerga del método; el cuerpo se genera como fragmento HTML con estilos inline y se copia desde el render (portapapeles o navegador), nunca desde el código. **Cambio de fuerza normativa** declarado (`methodology/principles.md` § "Declarar"): la conclusión primero se extiende del chat a los correos, y la exclusión de la forma queda acotada a la conversación dev↔Claude. Origen: borradores reales abrían con el rótulo literal de la técnica en el cuerpo, y la vía de copia con formato se reinventaba en cada sesión.

### Added

- **`general/communication.md` § "Correspondencia a terceros"**: estructura (primer párrafo = qué se pide/decidió/cambió + acción esperada; lo sin confirmar en lenguaje llano, no con marcadores), sin rótulos de la técnica ni jerga del método, formato del cuerpo (solo el cuerpo en un `.html`, estilos inline, sin `<style>`/`<script>`/`class`/`id`/recursos externos, destinatarios y asunto fuera del archivo, copia por render, regeneración en cada corrección), excepción para respuestas de una o dos líneas, encargo explícito al delegar la redacción; bloque **Punto de customización** (el recurso de copia y la tipografía se sustituyen; las restricciones del cliente de correo se agregan).

### Changed

- **`general/communication.md`** párrafo inicial (l.5): la exclusión de la forma se acota a la conversación dev↔Claude.
- **`general/communication.md`** § "Idioma": el idioma y el registro de un correo a terceros los fija el destinatario o el hilo; sin indicación, español.
- **`general/index.md`**: descriptor de Communication.
- **Puntos de customización** sincronizados: `methodology/personal-vs-team.md` (preconfigurados), `methodology/promises.md` (promesa 5: recurso de copia y tipografía de correos), `templates/personal.md.template` (ejemplo).

## [6.7.2] - 2026-09-29

> **Patch**: aclaración de alcance. Los gates de Fase 4 y Fase 7 detectan dimensiones sobre los archivos del entregable aunque no haya habido plan-review. Si esa detección no activa ningún subagente, el piso lo cubre el revisor default del profile, o un override explícito del dev si el profile no define uno para esa fase. Antes, la regla del paso 2 de plan-review («invocar solo si su dimensión fue detectada en el paso 0») se extendía a F4/F7 por «la misma mecánica», y con el plan-review opcional en complejidad baja eso se leía como «sin paso 0, sin subagente». La lectura contradecía el piso de ≥1 subagente de `roles-invocation.md` § "Cobertura mínima por fase". Sin cambio de contrato: `execution.md` y `delivery.md` ya exigían ese piso sin condición, y la matriz de cobertura ya nombraba al Code Reviewer como default de F4/F7 en profiles de software.

### Changed

- **`process/plan-review.md` § "Nota de alcance"**: dos oraciones nuevas. En F4/F7 el paso 0 se corre sobre los archivos del entregable, haya habido plan-review o no. Si no activa ningún subagente, el piso se cubre con el revisor default del profile (u override del dev si el profile no define uno). Origen: un adoptante cerró F4 y F7 de un fix de complejidad baja sin ningún subagente revisor ni override del dev; su profile de software había copiado la condición «solo si se detectó en el paso 0 del plan-review».

## [6.7.1] - 2026-09-22

> **Patch**: el parser de campos `- **Label:** valor` de la memoria del REQ activo (`_db_shared._field`, hot path del hook `logbook-sync` en cada Stop) deja de capturar la línea siguiente cuando el campo está vacío. Es el mismo defecto corregido en `pendings._field_value` en 6.7.0 (H18 del REQ `pendings-taxonomia-cliente-topico`), ahora con una sola variante en ambas funciones y un borde adicional cerrado. Sin cambio de contrato: los valores en la misma línea parsean igual (verificado además contra los `active_*.md` y `project_*.md` reales del dev — salida de `find_active_reqs` idéntica antes y después).

### Fixed

- **`hooks/lib/_db_shared.py` `_field`** (PD-517): separadores `[ \t]*` en vez de `\s*` — el `\s*` cruzaba el salto de línea, así que una línea `- **Estado:**` vacía devolvía `- **Plan resumido:** X` como estado y `logbook-sync` lo publicaba al catálogo (`req_state`, `plan`, `next_steps`, `pending_delivery`). Además la captura pasa de `(.+?)` a `(.*?)`: ante una línea vacía **sin espacio final**, `\**` retrocedía un asterisco y el valor salía `'*'` (copiar solo el separador de 6.7.0 no bastaba). `usage-tracker` se beneficia igual: un `Draft changes MD:` vacío ya no apunta a la línea siguiente.
- **`hooks/lib/pendings.py` `_field_value`**: mismo `(.*?)` — un `compas.md` editado a mano con `- **Temas:**` sin espacio final daba `'*'` como tema (el test de 6.7.0 pasaba porque `write_compas` siempre deja un espacio). Docstring actualizado: ambas funciones son ahora la misma variante.
- **Tests**: `test_active_reqs.py` (+6: campo vacío seguido de otro campo → `''` y el siguiente conserva su valor; variantes vacías con espacio final, CRLF y última línea sin salto; valores en la misma línea sin cambio; etiqueta sin `:` no es campo; REQ con `Estado:` vacío se encuentra con `state == ''`; el template `templates/active-req.md.template` parsea con sus placeholders) y `test_pendings_taxonomy.py` (+1: compas a mano con `Temas:` vacío sin espacio final).

## [6.7.0] - 2026-09-22

> **Minor**: los pendientes se clasifican en dos **ejes curados** —cliente y tópico— en vez de heredar como "temas" los slugs de REQ viejos que el matching por keywords ligaba a medio backlog (un solo tema tocaba 325 pendientes y `triage` devolvía un grupo de 400+). La clasificación decidida por el dev (`curated=1`) manda: el matching pasa a ser **sugerencia** solo para lo no curado, la **banda curada** manda sobre la brújula, la cita canónica `[slug]` gana columna propia y los grupos salen de vínculos explícitos. Incluye el script de siembra desde un pase de triage, con respaldo verificado y rollback. Cambios de **fuerza normativa** declarados (ver `methodology/principles.md` § "Declarar"): la cita canónica pasa a ser `pending.slug`; `classify()` pasa de clasificación a sugerencia; la banda curada queda por encima de `compas.md`.

### Added

- **`hooks/logbook-schema.sql` + `hooks/lib/_db_shared.py`**: columnas `pending.slug` (cita canónica persistida) y `pending_topic.curated` (0 = sugerencia del matching, 1 = curado), migradas por `_migrate` con guard por existencia real de tabla (`sqlite_master`) y el índice único parcial `uq_pending_slug` (creado en `_migrate`, no en el `.sql`: en una DB existente el script corre antes de las columnas). `_migrate` sigue siendo solo DDL.
- **`hooks/lib/pendings.py`**: `AXIS_ROOTS` (`cliente`, `topico`) como raíces de `topic.parent_id`; `curate()` / `PD curate <id|slug> [--cliente] [--topico] [--slug] [--band] [--relacionado]...` (una fila curada por eje, `is_primary` solo en el tópico, la banda se aplica a todas las filas curadas del pendiente y sobre uno sin curar exige los ejes, slug único, vínculos `related`; la cita de escritura debe ser exacta —`PD-<id>` o slug completo, nunca substring—; salida siempre JSON por stdout y nada persiste ante error); `backfill_slugs()` / `PD backfill-slugs` (rellena `pending.slug` desde el tag `[slug]` inicial solo cuando es único; modo conteo para el dry-run del seed); `pending_axes()` y `axis_catalog()`; `parse_compas`/`write_compas` **v2** con la línea opcional `- **Clientes:** alpha=+15` (bonus aditivo por cliente; v1 sigue parseando); `PD triage --cliente <c> --topico <t>` (un filtro fuera del catálogo es error JSON) y salida con `slug`, `cliente`, `topico`, `curated`, `suggestions` por item más los conjuntos `suggested` y `catalog`; `PD rank` devuelve además `slugs` (id → slug).
- **`bootstrap/seed-pendings-taxonomy.py`**: siembra desde un `triage.json` (id, slug, cliente, topico, grupo, prioridad) + `taxonomy.json` (catálogo por eje, del adoptante — el núcleo no trae nombres): dry-run por defecto (también sobre una DB sin migrar); `--apply` toma respaldo con la API `backup()` sobre conexión plana (nunca copia de archivo), lo verifica (`integrity_check` + conteos; un respaldo fallido se borra) y calcula el plan y siembra en **una** transacción (raíces + hijos con reuso de temas homónimos, archivo del resto, filas curadas con banda P0–P3 heredando el score previo cuando la banda coincide, slugs, vínculos en estrella por grupo, backfill); salta los ya curados salvo `--force`, y sin `--force` también los items cuyo tema del catálogo sigue archivado (se reportan); un `--db` inexistente es error, no una DB nueva; `--rollback <bak>` restaura lógicamente `pending.slug` y `last_reviewed_at`, `pending_topic`, `topic`, `topic_link` y `pending_link`, también desde un respaldo tomado antes de la migración.
- **`hooks/tests/test_pendings_taxonomy.py`**: 36 tests (migración legacy/parcial/solo-logbook/idempotente/slugs duplicados, `.sql` ↔ migraciones, índice único, backfill y su modo conteo, resolución, curaduría vs matching, curaduría sobre tema archivado, raíces, triage disjunto + catálogo, compas v2 y v1, banda curada > compas, `curate` —reemplazo por eje, banda con un solo eje, banda sin ejes, cita no exacta, rollback transaccional del CLI—, seed dry-run/apply/idempotente/force/tema archivado/`--db` inexistente/rollback incluido el pre-migración + invariante de bandas y scores).

### Changed

- **Cita canónica = `pending.slug`** (`tooling/pendings.md` § "Cómo citar"): `resolve_pending_ref` resuelve 1º por la columna (kind `slug`), 2º por el tag exacto en `context_origin`, 3º por substring — las citas históricas siguen resolviendo; `context_origin` no se toca.
- **`classify()` = sugerencia** (`curated=0`): no escribe sobre un pendiente con curaduría, borra solo sus propias filas sobre temas activos (las de temas archivados quedan como historial), nunca sugiere las raíces. `reclassify()` toma como delta a los abiertos sin curar sin sugerencia vigente (o nunca revisados), no solo `last_reviewed_at IS NULL`.
- **Jerarquía de prioridad**: prompt > **banda curada** (`source='curated'`, sin compas ni intrínsecas) > `compas.md` (peso solo del eje tópico + bonus solo del eje cliente; sin doble conteo) > intrínsecas. Para un pendiente **sin curar** cuenta solo la **mejor sugerencia por eje** (por score del matching), no el máximo de todas las sugerencias: un texto largo matchea decenas de temas y cualquiera que rozara un tópico de peso alto subía a "alta" (visto en dogfooding). `triage` expone `suggested_cliente`/`suggested_topico` y acota `suggestions` a 3 por eje. `infer_objectives` propone solo temas activos fuera del eje cliente. Motivo de la jerarquía: una brújula por tema no reproduce un juicio por pendiente (techo medido ~65 %).
- **`triage_pass()`**: agrupa por `pending_link` (cualquier relación) **solo entre abiertos** — el tema compartido dejó de agrupar; `unclassified` pasa a ser "abierto sin curar y sin sugerencia" y aparece `suggested` (disjuntos). Tests de `test_pendings_classify.py` ajustados.
- **Matching**: las keywords y el nombre de un tema se puntúan sin stopwords ni tokens de menos de 3 letras (`_match_tokens`): una keyword multi-palabra como "aviso al cliente" aportaba `al`, `a`, `con`, que matchean cualquier texto y hacían ganar a ese tema en casi todos los pendientes (visto en dogfooding). El seed, cuando el catálogo cambia (keywords/nombres/ejes), borra las sugerencias no curadas para que el siguiente `triage` las recalcule — afinar keywords = editar `taxonomy.json` + `--apply`.
- **`_pending_topics()`** ignora temas archivados y devuelve el eje de cada tema. "Curado" significa fila `curated=1` sobre un tema **activo** (mismo predicado en `classify`, `reclassify`, `triage_pass` y el seed): un pendiente cuya curaduría quedó sobre un tema archivado vuelve al flujo de curación. `reclassify` reconstruye el índice FTS una sola vez por pase.
- **Skill `pendings-review`** (6.7.0): presentación por ejes, filtros por cliente/tópico vía `triage`, una sola confirmación por pase para curar los nuevos (`PD curate` en lote, "curar después" no bloquea), grupos = vínculos, `write-compas` v2. **`agents/pendings-recommender.md`**: briefing con ejes y banda + origen; una banda curada se objeta con evidencia, no se recalcula.
- **Docs**: `tooling/pendings.md` (§ "Ejes curados", glosario tema/eje/tópico/cliente, compas v2, jerarquía, siembra/rollback), `workflow/pendings.md`, `skills/README.md`, `profiles/self-applied/skills.md`.

### Fixed

- **`parse_compas`** ponderaba solo el **primer** tema de cada objetivo: `normalize()` no recorta espacios, así que del segundo en adelante quedaban como `' beta'` y nunca matcheaban un slug. Y con una línea `Temas:` vacía, `_field_value` capturaba la línea siguiente como valor (el `\s*` cruzaba el salto de línea). Ambos con test de regresión.

## [6.6.0] - 2026-09-21

> **Minor**: el cliente de la bitácora publica `req_state` **normalizado al ENUM** del requerimiento. El backend central declara esa columna como ENUM (`VARCHAR(64)`, modo estricto: rechaza en vez de truncar), pero la memoria del proyecto redacta el `Estado:` como *ENUM + nota en prosa*, y publicarlo crudo hacía que el central rechazara el work en **cada** sync — desde 6.5.0 visible en `sync-status`, antes mudo. Ahora solo el payload se normaliza: la bitácora local conserva el texto completo y la prosa viaja aparte, así que el catálogo no pierde información y los works atascados se publican solos en el siguiente sync.

### Added

- **`hooks/lib/logbook.py`**: `_normalize_req_state` — reconoce al inicio del `Estado:` uno de los 4 valores canónicos de `methodology/vocabulary.md` § "Estados del requerimiento" (sin distinguir mayúsculas ni acentos, tolerando envoltorios markdown y el alias documentado `Listo para producción`); conserva el sufijo `(bloqueado …)` como `(bloqueado)`; devuelve `NULL` si el texto no empieza por ninguno. Todo valor publicado mide ≤ 64. `_payload_json_with_note` agrega la prosa a la copia saliente de `payload_json` como **`req_state_note`** (`LONGTEXT` en el central); si el `payload_json` local no es un objeto JSON, se manda tal cual y el publish no se pierde.
- **`hooks/tests/test_logbook_req_state_enum.py`**: 20 tests (valores exactos, mayúsculas/acentos, markdown, bloqueado en dos formas, alias, sin prefijo, frontera de palabra, vacío, propiedad ≤ 64, payload normalizado con la fila local intacta, `payload_json` inválido, exploratory sin estado, E2E contra un central que rechaza > 64).

### Changed

- **`hooks/lib/logbook.py`** (`_drain_works`): el payload de `/work/publish` manda `req_state` normalizado y `payload_json` con `req_state_note` cuando hay prosa. **La fila local no cambia** (`work.req_state` y `work.payload_json` conservan lo capturado).
- **`tooling/logbook.md`** (contrato HTTP) y **`workflow/memory.md`** (campo `Estado:`): documentan qué viaja al central y dónde queda la nota.

## [6.5.0] - 2026-09-21

> **Minor**: los fallos de sync al backend central dejan de ser **mudos**. Hasta ahora el drenaje del outbox solo distinguía `200` y `409`: cualquier otro resultado (sin respuesta, `4xx`, `5xx`) dejaba el work en `dirty=1` sin registrar nada, y como el `stderr` del sync detached y del hook se descarta, un rechazo **permanente** del central era indistinguible de un corte de red y podía reintentarse indefinidamente sin que nadie lo supiera. Ahora el fallo vigente se **persiste por canal** en el `work` local y un verbo nuevo lo expone. **El reintento no cambia**: `dirty` se conserva (solo el `409` lo corta, como antes), de modo que cuando la causa se corrige en el central el work se publica solo.

### Added

- **`hooks/logbook-schema.sql`** + **`hooks/lib/_db_shared.py`** (`_migrate`): columnas `last_error`/`last_error_at` (canal de publicación) y `transcript_error`/`transcript_error_at` (canal de transcript) en `work`. Dos pares y no uno: ambos drenajes pueden tocar la misma fila en un mismo sync, y con un solo slot el segundo pisaría la causa del primero. `*_at` = **desde cuándo** falla (no se reescribe mientras el texto no cambie). Son solo locales: no viajan al central.
- **`hooks/lib/logbook.py`**: verbo **`sync-status`** (`/logbook estado-sync`) — lista los works pendientes de publicar, en conflicto o con un fallo vigente, con `transcript_pending_bytes` calculado al vuelo. Lee **siempre** la DB local y nunca hace red. Reporta `local_id` (nunca `id`: con central los demás verbos interpretan ids remotos) y las precondiciones `endpoint_set`/`token_set` como booleanos. Salida ASCII (`ensure_ascii=True`): en un pipe cp1252 un carácter fuera de la página producía salida vacía con `rc=0`, es decir, un falso "nada atascado".
- **`skills/logbook/SKILL.md`**: `/logbook` sin argumentos corre además `sync-status` y **antepone un aviso** si hay conflictos o fallos vigentes, o si hay endpoint sin token. Sin una superficie proactiva el estado ya era consultable y nadie lo miraba.
- **`hooks/tests/test_logbook_sync_errors.py`**: 53 tests — resultados 200/409/4xx/5xx/sin respuesta, secuencia 500→500→200, dos canales sin pisarse, fallos rancios por syncs concurrentes, **candado real** (otra conexión escribiendo mientras el sync registra, limpia o confirma), 200 tardío contra una versión nueva, migración sobre DDL legado congelado / parcial / carrera, `sync_main` completo sobre una DB migrada, el `.sql` vivo parsea, verbo local sin red y sus ramas sin endpoint / sin token / sin DB. Las aserciones leen con una conexión distinta a la que escribió (un `commit` de menos rompe tests). Toda la red simulada; el entorno real no se hereda.

### Changed

- **`hooks/lib/logbook.py`** (`_drain_works`, `_drain_transcripts`): ramas explícitas por resultado. Registrar el fallo **nunca propaga** (antes esa rama no hacía nada y no podía fallar; un `database is locked` al registrar habría abortado el drenaje de los works sanos) y no registra fallos rancios (si otro sync ya publicó el work o avanzó el cursor durante el POST). Cada iteración de ambos bucles absorbe además un `database is locked` en sus ramas `200`/`409`/cursor: antes abortaba el resto del lote y todos los transcripts, sin rastro. El `200` de publicación lleva **guard de versión** (`payload_version` + `updated_at` del snapshot): si el work se re-capturó durante el POST, lo publicado es una versión vieja y no baja `dirty` ni borra un fallo que otro sync registró para la nueva. Un `200` **sin `remote_id`** no cuenta como publicación (se registra como fallo y conserva el `remote_id` previo). El `200` de transcript limpia su par dentro de la misma transacción del cursor, sin depender del snapshot; también se limpia cuando ya no hay nada que reintentar (archivo ausente o al día), de forma condicional para no emitir escrituras por filas sanas.
- **`hooks/lib/logbook.py`** (`_http`): sin código HTTP utilizable devuelve el tipo de excepción y su mensaje en vez de `{}` — DNS, TLS, timeout y un `2xx` con cuerpo no-JSON dejan de ser indistinguibles. Captura también `http.client.HTTPException` (respuesta truncada, línea de estado inválida) y la construcción del `Request` (un endpoint sin esquema): antes ambos escapaban y abortaban el drenaje en silencio. El token se enmascara en el mensaje (un token con CR/LF lo hacía aparecer en el `ValueError` de `http.client`) y `_central()` lo normaliza con `strip()`.
- **`hooks/lib/logbook.py`** (`sync_main`): un `sync` manual sin central configurado avisa por `stderr` en vez de salir mudo. `cli_sync_status` responde con un JSON `{"error": …}` por stdout ante cualquier excepción: una salida vacía se leería como «nada atascado».
- **`tooling/logbook.md`**, **`hooks/README.md`**, **`docs/user-guide.md`**, **`process/execution.md`**, **`commands/logbook.md`**: documentan los fallos de sync, el verbo y la diferencia con el conflicto (el `409` corta el reintento porque exige una decisión humana; un fallo de sync no, porque su causa está fuera del work).

### Fixed

- **`hooks/lib/_db_shared.py`** (`_migrate`): el patrón comprobar-y-luego-`ALTER` no es atómico entre procesos; el perdedor de la carrera recibía `duplicate column name`, `_connect` devolvía `None` y esa captura se perdía en silencio. Ahora el chequeo es por columna (una migración parcial se completa sola) y ese error se tolera; cualquier otro se sigue propagando para conservar el invariante "conexión devuelta = esquema completo".

## [6.4.1] - 2026-07-07

> **Patch**: higiene de wording — el núcleo deja de nombrar un comando concreto de un overlay al describir el destino de los deltas de `ops-capture`. El nombre del comando de aplicación lo define cada adoptante en su overlay; el núcleo solo garantiza que la aplicación es **gated**. Doc/comentarios, sin cambio funcional del hook.

### Changed

- **`hooks/ops-capture.py`** (docstring), **`hooks/README.md`** (§ ops-capture) y **`hooks/settings.template.json`** (`_os_note` de Windows): la referencia al consumidor de los deltas pasa de un comando nombrado a "un comando de revisión definido por el adoptante en su overlay". Alinea el núcleo con su neutralidad de dominio (no presupone artefactos del overlay).

## [6.4.0] - 2026-07-03

> **Minor**: la bitácora local ahora **persiste el corpus buscable**. El `text_plain` de las sesiones (user/assistant, sin `tool_result`) queda en la DB local (`transcript_local`), no solo el puntero al `.jsonl` efímero — así el corpus sobrevive al archivado/purga del `.jsonl`. El hook `logbook-sync` lo indexa **incrementalmente** en cada captura (cursor local = `MAX(byte_to)`), y `/logbook search` funciona **sin backend central** (FTS5 si está disponible, con fallback `LIKE`). Antes, buscar el corpus requería el central.

### Added

- **`hooks/logbook-schema.sql`**: tabla `transcript_local` (`text_plain` por tramo, idempotente por rango).
- **`hooks/lib/logbook.py`**: `_index_local` (indexado incremental en la captura), `_ensure_transcript_fts` + `_search_local` (FTS5 on-demand, fallback `LIKE`).
- **`hooks/tests/test_transcript_local.py`**: 4 tests (extracción sin `tool_result`, idempotencia, incremental, búsqueda local).

### Changed

- **`hooks/lib/logbook.py`** (`cli_search`): sin `NEB_LOGBOOK_ENDPOINT`, busca en el corpus local en vez de abortar.

## [6.3.0] - 2026-07-02

> **Minor**: endurece la prevención de regresiones por **cambios de configuración global / transversales** — los que alteran cómo se resuelve un comportamiento (resolución de rutas/referencias, codificación, enrutamiento) y cuyos dependientes no son callers de un símbolo sino una clase dispersa de consumidores. Derivado del diagnóstico de un defecto recurrente de esa clase (origen Fase 4 — clasificación de riesgo mal aplicada + loop tardío; 4ª ocurrencia de su familia). Los acoples concretos del dominio viajan en los profiles/overlays correspondientes, no en el núcleo.

### Changed

- **`methodology/vocabulary.md`** § "Niveles de riesgo de regresión": la fila **Alto** nombra explícitamente la **directiva/configuración global que altera cómo se resuelve un comportamiento transversal** (rutas/referencias, codificación, enrutamiento), cuyos dependientes son consumidores dispersos y no se enumeran con grep de callers. La taxonomía ya cubría "refactor transversal" pero sin este caso, por lo que un cambio de una línea de este tipo se auto-clasificaba bajo.
- **`process/execution.md`** § "Incidencias durante el trabajo": un cambio de **configuración global / alto radio de impacto** NO califica como incidencia — exige volver a Fase 3 aunque el diff sea de una línea y aunque lo dispare un incidente. Cierra el bypass que salta plan-review + enumeración de dependientes.
- **`agents/context-completeness-reviewer.md`** foco "Dependientes invisibles": nuevo sub-foco **"Dependientes sin símbolo (config global)"** — para cambios sin símbolo grep-eable, enumerar los consumidores de la semántica alterada por inventario, no por grep de callers ("no hay callers" ≠ "no hay dependientes").
- **`process/improvement.md`** § "Diagnóstico de origen del defecto": nueva sub-sección **"Recurrencia por familia (≥3 similares)"** — marcar ≥3 similares en el Diagnóstico dispara una **revisión-de-familia obligatoria** (consolidar invariante + checklist de regresión reutilizable), independiente del umbral `N=10` de la revisión agregada.

## [6.2.0] - 2026-06-29

> **Minor**: el backend central de la bitácora de relevo (`server/`) se traslada a un repositorio dedicado. El núcleo conserva el **cliente** (hook `logbook-sync` + `hooks/lib/logbook.py`), que sigue operando contra el central vía `NEB_LOGBOOK_ENDPOINT`/`NEB_LOGBOOK_TOKEN`; la bitácora **local** (SQLite) no cambia. **Migración** para quien auto-hospede el central: el código del servidor vive ahora en su repositorio dedicado; el central ya desplegado no se ve afectado.

### Removed

- **`server/`** (backend central de referencia: `logbook_server.py`, `purge.py`, `schema.sql`, `INSTALL.md`, `requirements.txt`, `.env.example`) — trasladado a un repositorio dedicado.

### Changed

- Referencias a `server/` reapuntadas a "backend central en un repositorio dedicado" en `tooling/logbook.md`, `workflow/logbook.md`, `hooks/logbook-schema.sql`, `hooks/README.md`, `skills/logbook/SKILL.md`, `bootstrap/env.example`, `docs/user-guide.md`, `tooling/revision-editorial-externa.md`.

## [6.1.0] - 2026-06-25

> **Minor**: documenta la convención (antes implícita) de **finalizar el registro del requerimiento dentro del commit que entrega el entregable**, anotando `**Commits:** esta confirmación` en vez del hash literal. Evita un cierre `.md`-only posterior que dispara el Gate 3 del pre-push (todo `changes/` cuenta como normativo y exige fragment) y obligaría a `--no-verify`. Surge de la Fase 9 del REQ de eliminación de la política de modelos (v6.0.0), donde el cierre tardío del registro requirió bypass.

### Added

- **`workflow/changes.md`** (§ "Ciclo de vida del draft", fila "Cierre"): convención de cerrar el registro en el mismo commit del entregable con `**Commits:** esta confirmación` (sin hash literal); el cierre en commit aparte solo aplica cuando el registro ya se entregó antes (entrega temprana).

### Changed

- **`templates/change.md.template`** (§ Trazabilidad, `**Commits:**`): ofrece `esta confirmación` como opción (cierre dentro del release) junto a `<hash>`/`<rango>`.

## [6.0.0] - 2026-06-25

> **Major (ruptura de import):** se elimina la política transversal de modelos (`general/models.md`) del kernel. Razón: el agente del loop principal no puede conmutar su propio modelo (lo fija el dev/config), así que una política always-on que orientara la "selección de modelo según contexto" no aporta lineamiento accionable por el agente; la elección de modelo queda fuera de la metodología, en la configuración de Claude Code del dev. Se retira el `@import` de `general/startup.md` y se depuran todas las referencias vivas. Major porque elimina un archivo importado (cambio incompatible del kernel, ver `CLAUDE.md` § "Versionado SemVer").

### Removed

- **`general/models.md`** — eliminado. Con él se retiran del baseline la guía "mecánico→modelo económico / alto valor→modelo capaz", la nota de riesgo de model lock-in y el puntero a `~/.claude/settings.json`.
- **`general/startup.md`**: se quita la directiva `@models.md` (la política dejaba de cargarse al arranque).

### Changed

- **`general/index.md`**: se quita el ítem "Models — selección de modelo según contexto" de las transversales inyectadas al arranque.
- **`methodology/principles.md`**: `models.md` sale de la lista de políticas transversales canónicas (queda solo `communication.md`) y de la lista de puntos de customización (canónica por diseño, ahora toda materializada, sin pendientes).
- **`methodology/promises.md`**: "modelos" sale de las perillas de personalización enumeradas en la promesa 5.
- **`process/execution.md`**: se elimina la línea "Selección de modelo en plan mode: ver models.md".
- **`tooling/revision-editorial-externa.md`**: `models` sale del set "No revises" `general/{…}` (referencia colgante por brace-expansion).
- **`changes/2026-06-25-puntos-customizacion-sync.md`**: el pendiente "materializar el bloque de models.md" (generado en v5.11.0) se marca **superado** por esta eliminación.

## [5.11.0] - 2026-06-25

> **Minor**: los **puntos de customización** se enumeraban en 3 sedes paralelas desincronizadas (follow-up de Fase 9 de v5.10.0). Se designa `methodology/principles.md § "Puntos de customización"` como **lista canónica por diseño**, que declara además el **estado de materialización** de cada punto (con bloque `> Punto de customización` vs pendiente). Las sedes que enumeran lo materializado (`promises.md` p5, `personal-vs-team.md` preconfigurados) espejan ese subconjunto. Hace **visible** el gap "declarado pero no materializado" (lo tiene hoy `models.md`).

### Added

- **`methodology/principles.md § "Puntos de customización"`**: declaración de lista **canónica por diseño** + estado de materialización (materializados: coding-standards, git-conventions, done-criteria, communication; **pendiente**: models) + regla "al agregar un punto o materializar uno pendiente, sincroniza las sedes afectadas".

### Changed

- **`methodology/promises.md`** (promesa 5, celda "Dónde se materializa"): reetiquetada como "Materializado (subconjunto de principles.md)"; lista los puntos con bloque (sin `models`, que está declarado pero no materializado). La prosa de "Criterio verificable" (conceptos customizables por diseño, incluye modelos) se mantiene.
- **`methodology/personal-vs-team.md`** (puntos preconfigurados): reetiquetada como subconjunto materializado de la canónica; se quita `models` (no preconfigurado); path a `principles.md` corregido a idiomático (intra-`methodology/` sin `../`).

### Fixed

- Desincronía entre las 3 sedes: `models.md` figuraba en la canónica pero faltaba en las otras dos. Reencuadrado como pendiente de materializar (visible en la canónica), no como omisión silenciosa.

## [5.10.0] - 2026-06-24

> **Minor**: el idioma se vuelve personalizable por niveles (individuo / adoptante / núcleo). El **idioma base del núcleo es español**; la **variedad regional, el registro y la tolerancia a extranjerismos** (mexicano/tuteo/no-voseo para este repo) pasan de baseline duro a **punto de customización** (promesa 5), sustituible en `personal/<usuario>.md` (individuo) o el overlay (adoptante). Respeta la sede única de la política (`communication.md`, REQ 5.6.0): estratifica dentro, no dispersa. Cambio de fuerza normativa (el default deja de imponer variedad) → Minor, no Patch.

### Added

- **`methodology/personal-vs-team.md`** § "Puntos de customización vs reglas de proceso": distingue **regla de proceso** (tiene eje de severidad → estrecha/agrega, nunca relaja) de **punto de customización** (sin eje de severidad → el override sustituye). Resuelve que `permitir_voseo: true` en un `personal.md` sea legítimo (sustitución de preferencia, no relajación de un control).
- **`general/communication.md` § "Idioma"**: bloque **Punto de customización** (promesa 5) con destinos individuo (`personal/<usuario>.md`, o por-proyecto `<proyecto>/.claude/personal.md`) y adoptante (overlay); esquema y perillas en `tooling/redaccion-es.md`. Materializa el gap promesa↔archivo (las otras personalizaciones ya tenían su bloque; comunicación no).

### Changed

- **`general/communication.md` § "Idioma"**: el idioma base pasa a **español** (agnóstico de variedad); variedad/registro/extranjerismos = customización. Se separan los ámbitos antes fusionados: conversación + errores (canal, customizable), prosa de `.md` (variedad del repo/adoptante), código/identifiers/commits/términos (inglés). La variedad de este repo (`variedad: mexico`, `permitir_voseo: false`, tuteo) se declara como valor de customización, no como baseline del núcleo.
- **`methodology/principles.md` § "No tocar"**: la línea de idioma se reblandece — **español** en prosa (variedad de repo mexicano/tuteo como punto de customización), inglés en identifiers/commits/comandos/paths/términos. Cambio de fuerza normativa de una invariante de "No tocar" → declarado.
- **`methodology/personal-vs-team.md`**: "Preferencias de comunicación más estrictas" → "preferencias (idioma, variedad, registro, formato) que sustituyen el default"; `communication.md § Idioma` sumado a los puntos de customización preconfigurados.
- **`methodology/promises.md`** (promesa 5): la columna "Dónde se materializa" suma `communication.md`; el criterio distingue reglas de proceso (estrecha/agrega/nunca relaja) de puntos de customización (se sustituyen).
- **`tooling/revision-editorial-externa.md`**: el idioma se reencuadra de "español mexicano (tuteo)" (regla universal) a **español, variedad de este repo: mexicano/tuteo** (punto de customización). El valor que el revisor externo aplica no cambia (la prosa del repo sigue en mexicano/tuteo); cambia el encuadre.
- **`templates/personal.md.template`** § "Preferencias de comunicación": ejemplo concreto de preferencia sustituible (variedad/permitir_voseo/registro + formato de salida).

## [5.9.3] - 2026-06-23

> **Patch**: corrige un drift doc↔script en `docs/user-guide.md` (detectado al revisar el barrido 5.9.2): el script `setup-workspace.sh` escribe en `~/.claude/settings.json`, no en el "shell profile", y el efecto se toma al abrir una sesión nueva de Claude Code, no al reiniciar el shell.

### Fixed

- **`docs/user-guide.md`** § "Configurar el entorno": "establece dos variables en tu shell profile (con backup)" → "en `~/.claude/settings.json` (merge no-destructivo)"; "Reinicia tu shell para que surtan efecto" → "Abre una sesión nueva de Claude Code…". Alinea la guía con el comportamiento real del script (`setup-workspace.sh` L192/L209: el shell profile ya no se edita).

## [5.9.2] - 2026-06-23

> **Patch**: barrido terminológico repo-wide en los docs **de cara al humano** — traducción de los 4 anglicismos pervasivos (`workspace`/`opt-in`/`tour`/`dry-run`) decididos en v5.9.1. ~70 ediciones en 18 docs; identifiers, flags, filenames, comillas de output y frontmatter conservados. Validado con plan-review (completitud + consistencia).

### Changed

- **Docs de cara al humano** (`README`, `docs/{user-guide,how-it-works}`, `commands/wakeup`, `general/{onboarding,index}`, `skills/wakeup/{SKILL,validation-prompts}`, `skills/pendings-review/SKILL`, `profiles/self-applied/skills`, `server/INSTALL`, `tooling/{index,logbook,notify-on-stop,notify-on-permission,prompt-preprocessing}`, `methodology/{principles,vocabulary}`): `workspace`→"espacio de trabajo", `opt-in`→"opcional" (o "de activación voluntaria por proyecto/perfil" cuando es activación afirmativa, no mera opcionalidad), `tour`→"recorrido", `dry-run` (prosa)→"simulación".
- **Conservados** (sin tocar): identifier `NEB_WORKSPACE`, archivo `setup-workspace.sh`, dir de ejemplo `neb_workspace/`, flag `--dry-run`, código/inline-code, comillas de output literal del script ("Workspace existente detectado…"), frontmatter `name:`/`description:` de skills/commands y el skill name `wakeup`.
- **Fuera de alcance** (retienen el inglés por decisión de alcance): docs agent-normativos (`process/`, `workflow/`, `general/profile-detection`, `profiles/self-applied/deployment`), `hooks/`, `bootstrap/`, `CHANGELOG`/`changelog.d`/`changes`/`research`, y scripts `*.py`/`*.sh`/`*.json`/`*.template`.
- **`tooling/revision-editorial-externa.md`**: la nota de barrido pasó de "pendiente" a "ejecutado en v5.9.2" con el mapeo final y las reglas de conservación.

## [5.9.1] - 2026-06-23

> **Patch**: revisión editorial de `commands/wakeup.md` (anglicismos de prosa → español) — **1.ª validación en uso de la guía endurecida v5.9.0**: el agente externo NO reportó estructura (la declaró fuera de alcance). Allowlist de la guía ampliada; 4 términos pervasivos (`workspace`/`opt-in`/`tour`/`dry-run`) diferidos a un barrido repo-wide.

### Changed

- **`commands/wakeup.md`**: customizable→personalizable, fallback→ruta de reserva (+ precisión "una instalación reciente"), re-detectes→repitas la detección, config→configuración, refiriendo→remitiendo.
- **`tooling/revision-editorial-externa.md`**: allowlist += customizable→personalizable, fallback→ruta de reserva, config→configuración, y el mapeo canónico de los 4 términos del barrido pendiente (`workspace`→espacio de trabajo, `opt-in`→opcional/voluntario, `tour`→recorrido, `dry-run`→simulación) con sus excepciones de conservación (`NEB_WORKSPACE`, `setup-workspace.sh`, flag `--dry-run`); regla anti-prefijo `re-` calcado.

## [5.9.0] - 2026-06-23

> **Minor**: endurecimiento de `tooling/revision-editorial-externa.md` para erradicar la alucinación de estructura del agente externo, que reincidió pese a la lección en prosa de 5.8.1–5.8.2. Tres lineamientos nuevos en el flujo de revisión.

### Changed

- **`tooling/revision-editorial-externa.md`**: el agente externo ahora (1) **relee la guía en crudo antes de cada documento** —cierra el ciclo de "documento vivo": antes trabajaba con la copia del briefing inicial y nunca recibía las lecciones/allowlist agregadas a media sesión—; (2) **lee la guía y el documento en crudo** (`raw.githubusercontent.com`) en vez de la vista renderizada de GitHub, que le hacía perder los saltos de línea; (3) tiene la **estructura/formato fuera de alcance** como regla dura —solo revisa redacción—. La lección de estructura se reformuló en consecuencia y el prompt recurrente del § "Para el maintainer" pasó a URLs en crudo.

## [5.8.2] - 2026-06-23

> **Patch**: revisión editorial de `CONTRIBUTING.md` (anglicismos de prosa → español) vía el flujo de `tooling/revision-editorial-externa.md`, + 2ª evolución de esa guía. El gate de verificación volvió a rechazar hallazgos de estructura **alucinados** por el agente externo (esta vez colapsó todos los saltos de línea del archivo, no solo una tabla; el archivo estaba intacto).

### Changed

- **`CONTRIBUTING.md`**: bumps→incrementos, gap→brecha, triage/triar/tría→clasificar/clasificación, transcripts→transcripciones, naming→convención de nombres, imports→`@imports`, ownership→propiedad; `self-applied` marcado como código; corte de la promesa futura de `CODE_OF_CONDUCT.md`.
- **`tooling/revision-editorial-externa.md`** (evolución desde `PROPUESTAS PARA LA GUÍA`): allowlist ampliada (bump→incremento, gap→brecha, triage/triar/tría→clasificar/clasificación, transcripts→transcripciones, naming→convención de nombres, ownership→propiedad); lección de estructura reforzada (el agente colapsa saltos de línea en todo el archivo, no solo tablas, y omite emojis); queda `done` como único caso a decidir repo-wide.

## [5.8.1] - 2026-06-23

> **Patch**: revisión editorial de `methodology/promises.md` (anglicismos de prosa → español, idiom, corte de redundancia) aplicada vía el flujo de `tooling/revision-editorial-externa.md`, + primera **evolución** de esa guía a partir de las `PROPUESTAS PARA LA GUÍA` del agente externo y de lo aprendido en el pase. El gate de verificación rechazó hallazgos de estructura de tabla **alucinados** por el agente (la tabla estaba intacta).

### Changed

- **`methodology/promises.md`**: "Customizable"→"Personalizable" (alinea con `principles.md`), loop→ciclo, defaults→valores por defecto, customización→personalización, forkear→hacer fork, scaffolding→estructura base, extension points→puntos de extensión, always-on→siempre activas; "imports"→`@imports` (marcado como mecanismo); corte de "el repo se aplica a sí mismo (dogfooding)" (redundante con la celda anterior).
- **`tooling/revision-editorial-externa.md`** (evolución desde `PROPUESTAS PARA LA GUÍA`): allowlist ampliada (forkear→hacer fork, loop→ciclo, always-on→siempre activas, extension points→puntos de extensión, scaffolding); `trigger` y `@import`/`@imports` movidos a "conservar"/protecciones; nueva lección "no alucines estructura de tabla"; `done` anotado como caso a decidir repo-wide.

## [5.8.0] - 2026-06-22

> **Minor**: nuevo recurso opt-in `tooling/revision-editorial-externa.md` — **briefing dirigido al agente LLM externo** (ChatGPT u otro) que actúa como consultor editorial de los `.md` de Neb. El maintainer apunta al agente a este doc; el doc define rol, reglas, contrato de salida `[ACTUAL]`/`[PROPUESTO]` con banderas, qué revisar, allowlist de anglicismos + protecciones, lecciones aprendidas (primer pase v5.5.1–5.6.0) y la norma de **evolución**: el contrato cierra con una sección `PROPUESTAS PARA LA GUÍA` (el agente sugiere mejoras a este briefing en cada reporte) que Claude evalúa y promueve a norma.

### Added

- **`tooling/revision-editorial-externa.md`**: guía de revisión editorial por agentes externos, registrada en `tooling/index.md`. Referencia (no duplica) la política de idioma (`general/communication.md § "Idioma"`), la doctrina editorial (`methodology/principles.md`), el vocabulario canónico (`methodology/vocabulary.md`) y la taxonomía (`tooling/redaccion-es.md`). Lecciones clave: verificar `[ACTUAL]` (el agente externo puede servir caché o normalizar el texto), aplicar allowlist en vez de las sugerencias del agente a ciegas (no ve consistencia repo-wide), proteger bloques `<!-- human -->`/citas/headings, y pasar las sugerencias por un gate in-repo antes de un barrido grande.

## [5.7.0] - 2026-06-22

> **Minor**: el canal de contribución se reorienta a **issues de GitHub** con esquema guiado. Se retira del `CONTRIBUTING.md` el flujo fork → rama → `changelog.d` → bump SemVer → Pull Request (ceremonia interna del mantenedor que se presentaba, falsamente, como guía para externos) y se establece como canal único abrir un issue con plantilla. Nuevo lineamiento de contribución → Minor.

### Added

- **`.github/ISSUE_TEMPLATE/01-defecto.yml`**: GitHub issue form de reporte de defecto con esquema claro — resumen (BLUF), componente de Neb, versión y entorno, comportamiento observado (hechos) vs esperado, pasos para reproducir, evidencia (sin PII/datos de cliente/marcas/rutas), hipótesis de causa marcada como tal, severidad/impacto y confirmaciones. Refleja `methodology/principles.md § "Suposiciones explícitas"` (separa hechos de hipótesis); la escala de impacto está inspirada en P1/P2 de `general/incidents.md`, adaptada a tres niveles para triage de issues (no es correspondencia directa).
- **`.github/ISSUE_TEMPLATE/02-mejora.yml`**: issue form de propuesta de mejora/fricción/gap (resumen, componente, fricción observada, propuesta, alternativas e impacto).
- **`.github/ISSUE_TEMPLATE/config.yml`**: desactiva issues en blanco (`blank_issues_enabled: false`) y enlaza README/Guía del usuario y Discussions.

### Changed

- **`CONTRIBUTING.md`**: reescrito. Canal único = abrir un issue con plantilla; explica el modelo real (núcleo mantenido por el equipo bajo `self-applied`, sin PRs externos, con SemVer/`CHANGELOG`/bumps como ceremonia interna del mantenedor) y el triage post-issue. Se conserva la regla "sin PII, datos de cliente, marcas ni rutas absolutas" reubicada en "Qué hace un buen reporte". Se elimina el `> Stub inicial (MVP)`.

## [5.6.0] - 2026-06-22

> **Minor**: política de idioma codificada + barrido repo-wide. Se establece que la prosa de los `.md` va en **español mexicano (tuteo)** y que solo se conservan en inglés identifiers/comandos/paths/commits y términos tecnológicos; el resto de anglicismos de prosa se traducen. La política vive en `general/communication.md § "Idioma"` (referenciando `tooling/redaccion-es.md`), con enlace desde `methodology/principles.md`. Cambio de fuerza normativa (endurece la regla de idioma del baseline) → Minor, no Patch.

### Changed

- **`general/communication.md § "Idioma"`** + **`methodology/principles.md § "No tocar"`**: prosa de los `.md` = español mexicano (tuteo, nunca voseo); inglés solo en identifiers/comandos/paths/commits y términos tecnológicos (commit, prompt, hook, plugin, deploy…); el resto de anglicismos de prosa se traducen. Sede canónica en `communication.md`; `principles.md` enlaza; referencia a `tooling/redaccion-es.md` (ya en `variedad: mexico`, `permitir_voseo: false`).
- **Barrido repo-wide (~45 `.md` de prosa)**: voseo→tuteo mexicano + traducción de anglicismos por **allowlist** (markers→marcadores, setea→establece, setup→configuración, runtime→tiempo de ejecución, scaffold→estructura base, troubleshooting→resolución de problemas, system prompt→prompt de sistema, gitignored→ignorada por Git, commitear→hacer commit, rename→renombre, full-text→texto completo, outputs→salidas, fragment→fragmento, cache→caché, deprecado→obsoleto, default→por defecto). Intactos: anglicismos canónicos (`gate`/`profile`/`overlay`/`workflow`/`override`/`baseline`), términos tecnológicos, identifiers/comandos/paths/filenames, headings citados ("Default por profile"), code spans, la ilustración del voseo rioplatense en `redaccion-es.md`, y bloques `<!-- human -->`.

## [5.5.1] - 2026-06-22

> **Patch**: correcciones de redacción en docs de adopción (`README.md`, `docs/user-guide.md`) — sintaxis, claridad, anglicismos de prosa → español, inicio de tuteo — a partir de una revisión editorial externa (ChatGPT) aplicada como deltas gated. Sin cambio de sentido ni de alcance normativo. El barrido repo-wide de tuteo + anglicismos y la codificación de la política de idioma quedan para una versión posterior (5.6.0).

### Changed

- **`README.md`**: 9 correcciones. Dentro del pitch `<!-- human -->` con OK del dev (comma splice, claridad de la enumeración, "definición de tus proyectos"); fuera del bloque (completar "ejecuta" antes de los bloques de comando, "setup" → "configuración inicial", referente "que Neb describe"). Separadores ornamentales `---` y "la Nebuchadnezzar" conservados por decisión del dev.
- **`docs/user-guide.md`**: 23 correcciones — gramática/claridad + anglicismos de prosa → español (markers→marcadores, setea→establece, setup→configuración, runtime→tiempo de ejecución, scaffold→estructura base, troubleshooting→resolución de problemas, system prompt→prompt de sistema, gitignored→ignorada por Git, commitear→hacer commit, rename→renombre, full-text→texto completo, outputs→salidas, fragment→fragmento, cache→caché, deprecado→obsoleto, default→por defecto) + "por vos" → "por ti".

## [5.5.0] - 2026-06-22

> **Minor**: cuadro pedagógico de los 3 modos de redacción (Normativa / Explicativa / Adopción) en `docs/user-guide.md` § "Contribuir al núcleo". Material explicativo de cara al contribuidor; la fuente canónica sigue siendo `methodology/principles.md` § "Lineamientos para editar MDs" — el cuadro **ilustra**, no duplica la regla. Cierra el REQ-4 (opcional) del roadmap vocabulario+editorial.

### Added

- **`docs/user-guide.md` § "Contribuir al núcleo (mantenedores)" > "Cómo se redactan los MDs"**: tabla de los 3 modos de redacción por consumidor (agente austero en el núcleo vs documentación de cara al humano en `docs/`/`README` con más contexto), enlazando a `methodology/principles.md` como fuente canónica. El cuadro vive en `docs/` (capa de adopción, exenta del test M/P) — es contenido modo "adopción" que ejemplifica su propia categoría.

## [5.4.0] - 2026-06-22

> **Minor** (cambio de comportamiento de default): el hook `preprocess-prompt` (`UserPromptSubmit`, opt-in personal) ahora arranca en modo **`off`** por defecto — se instala pero queda **inerte** hasta que el dev lo enciende con `/preprocess full|fast` o fija `"mode"` en su `preprocess.json`. Antes arrancaba en `full` (corrección + eco + confirmación) apenas se copiaba el bloque del template. Motivado por el riesgo de que el corrector altere texto pegado de propuestas ya definidas que no deben modificarse.

### Changed

- **`hooks/preprocess-prompt.py`**: `DEFAULTS["mode"]` `"full"` → `"off"`; fallback de `resolve_mode` alineado a `"off"`.
- **`tooling/prompt-preprocessing.md`** + **`commands/preprocess.md`**: default `off` coherente en las 8 sedes de doc — tabla de modos (§4), ejemplo + tabla de config (§5), precedencia + nota de `$$` (§6), snippets de instalación PowerShell/bash (§7), nota de activación (§7), nota + escenario #5 (§11), y el slash command. Los snippets de §7 escribían `preprocess.json` con `"full"`, que por precedencia (archivo personal > default) habría anulado el cambio del código.

### Notas

- El template `claude-user-settings.json.template` **no cambia**: el hook se sigue instalando; solo arranca inerte. Activación explícita por dev.
- `.claude-plugin/plugin.json` se sincroniza a 5.4.0 (corrige drift preexistente con `VERSION`, que iba en 5.3.1).

## [5.3.1] - 2026-06-22

> **Patch** (ajuste de foco de rol — `roles-catalog.md` § Evolución/Acciones: "ajustar foco con sub-foco nuevo = REQ `docs:` patch"): el subagente `qa-process-engineer` gana un sub-foco de **precisión terminológica** dentro de su foco de vocabulario canónico ya existente. Audita contra el § "Índice de términos canónicos" de `vocabulary.md` (columnas "No confundir con" + "Sinónimos"): detecta sinónimos no declarados, mezcla de conceptos vecinos (REQ/registro/change MD/plan/entregable/commit) y términos nuevos sin clasificar. **No agente nuevo** (regla anti-role-inflation: ajustar foco antes que crear rol).

### Changed

- **`agents/qa-process-engineer.md`** + **`profiles/self-applied/roles.md`**: el foco "Vocabulario canónico" se desdobla en *(a)* agnóstico del profile [existente] y *(b)* precisión terminológica [nuevo], con las columnas "No confundir con"/"Sinónimos" del Índice como oráculo verificable. `description` del agente actualizada.
- **`methodology/roles-catalog.md`** § "Atribución del defecto": nueva fila routea "sinónimo no declarado / término canónico mezclado" a QA (sub-foco precisión terminológica).

## [5.3.0] - 2026-06-22

> **Minor**: política editorial en `methodology/principles.md` § "Lineamientos para editar MDs". Absorbe los lineamientos de redacción del REQ `md-redaction-guidelines` (tría de ejemplos + subsección `### Claridad`) y agrega el contrapeso de **suficiencia** (anti-"escuetez falsa") como contrato de output, más el calibre por **consumidor** (agente austero vs documentación de cara al adoptante en `docs/` y `README.md`, que admite más contexto). Generaliza el criterio de corte de "comportamiento del LLM" a "del consumidor" (cambio de fuerza normativa declarado, no Patch). Plan-review (qa-process-engineer + process-improvement-analyst + context-completeness-reviewer) descartó una tabla de "3 modos" por duplicar la excepción `docs/`, y reformuló la suficiencia para no prescribir razonamiento interno.

### Changed

- **§ "Lineamientos para editar MDs" (intro)**: criterio de corte generalizado a "comportamiento del **consumidor**". El consumidor por defecto es el agente (redacción austera); la documentación de cara al adoptante (`docs/`, `README.md`) admite más contexto/ejemplos (no es lineamiento que el agente aplique). Se declara el **piso inferior** de suficiencia.
- **§ "Lineamientos para editar MDs" > Eliminar**: el bullet de ejemplos pasa a una **tría** convertir/cortar/conservar (un ejemplo con un matiz de conducta no enunciado se eleva a regla; si solo re-ilustra, se corta; cita literal se conserva).

### Added

- **§ "Lineamientos para editar MDs" > `### Claridad`** (nueva subsección): regla-como-contrato-de-output; término-canónico-una-acepción (enlaza a § "Coherencia global" eje 1); claridad-sobre-compresión; y **suficiencia** (una regla normativa enuncia condición · acción · consecuencia; cortar por debajo es escuetez falsa, no austeridad). Canoniza la noción "redacción suficiente" que el changelog 5.2.0 usó inline.

## [5.2.0] - 2026-06-22

> **Minor**: nuevo índice de términos canónicos en `methodology/vocabulary.md` — mapa operativo de los conceptos que cambian comportamiento (fases, gates, artefactos, estados, perfiles, roles, entregas, validaciones, excepciones), con glosa en español llano (anglicismos → equivalente) y desambiguación (`No confundir con` + sinónimos). Cierra dos huecos: `Fase` y `Gate` no eran términos canónicos. Cambio aditivo; no toca las secciones ni anclas existentes.

### Added

- **`methodology/vocabulary.md` § "Índice de términos canónicos"**: tabla de 13 términos con esquema mínimo (Tipo · Glosa · No confundir con · Sinónimos · Canónico). Alta de `Fase` y `Gate` como términos canónicos (antes solo delegados por puntero). Glosa en español llano para lectores no técnicos; anglicismos (gate, profile, commit, ENUM, push, lock…) anotados con su equivalente. El índice **no duplica definiciones**: la columna *Canónico* enlaza a la fuente de verdad de cada término (sección interna del archivo, o `general/`, `process/`, `workflow/`, `profiles.md`, `roles-catalog.md`). Dos consumidores justifican la "redacción suficiente" por encima de la austeridad: el lector humano (comprensión de anglicismos) y el futuro revisor terminológico/editorial.

## [5.1.0] - 2026-06-19

> **Minor**: nuevo hook opt-in `ops-capture` (`SessionEnd`) que captura el conocimiento operativo descubierto en una sesión a un inbox efímero, para revisión y aplicación **gated** por un comando del adoptante (p.ej. `/ops-review`). Mecanismo genérico; el dominio (qué es operativo, dónde aterriza) lo parametriza el overlay vía env vars. Implementa la pieza 2a de la metodología de memoria operativa.

### Added

- **Hook `ops-capture`** (`hooks/ops-capture.py`, `SessionEnd`, tipo `command` Python cross-OS, **opt-in**). Lee el transcript de la sesión, aplica un **gate barato** (extrae fragmentos con señales operativas; sin señales no invoca el modelo), e invoca un subagente vía `claude -p` que extrae **deltas propuestos** a un **inbox efímero** (`~/.claude/ops-inbox/`, configurable con `NEB_OPS_INBOX_DIR`). NO toca ninguna fuente de verdad. Guard de subsesión interna (`NEB_INTERNAL_SUBSESSION`) para no recursar al invocar `claude -p`. Defensivo: `exit 0` siempre.
- **Helper `hooks/lib/ops_inbox.py`** — lógica determinística: resolución del inbox, naming sanitizado cross-OS, parse del transcript JSONL y el gate de actividad operativa (vocabulario genérico, ampliable con `NEB_OPS_SIGNALS_EXTRA`).
- **Parametrización por el overlay**: `NEB_OPS_CAPTURE_PROMPT_FILE` (prompt de detección con vocabulario de dominio), `NEB_OPS_SIGNALS_EXTRA` (regex extra del gate), `NEB_OPS_CAPTURE_MODEL` (modelo, default Haiku).
- **Cobertura**: `hooks/tests/test_ops_capture.py` (14 tests del helper).
- **Registro**: bloque opt-in en `hooks/settings.template.json` (`SessionEnd`, Windows + Linux) y sección en `hooks/README.md`.

## [5.0.0] - 2026-06-17

> **Major**: la memoria de un requerimiento pasa de una sección `## Requerimiento activo` dentro de `project_<nombre>.md` a un **archivo por REQ** (`active_<proyecto>_<slug>.md`), habilitando **varios REQ activos del mismo proyecto en paralelo** en la bitácora de relevo. Además, los hooks ahora **respetan `autoMemoryDirectory`** (setting nativo de Claude Code) para una memoria única independiente del cwd. **Compatible hacia atrás**: los hooks siguen leyendo la sección legacy durante la transición. El major es por el cambio de vocabulario/estructura canónica de la memoria; no hay ruptura de imports.

### Added

- **`active_<proyecto>_<slug>.md` — un archivo por REQ activo.** La bitácora (`work`) ahora captura **N REQ activos por proyecto** (el esquema ya lo soportaba vía `(project, req_slug)`; faltaba el capturador, que asumía un único REQ por cwd). Plantilla nueva: `templates/active-req.md.template`.
- **`_db_shared.find_active_reqs(memory_dir)`** (plural) — escanea `active_*.md` + compat legacy (`project_*.md` con `## Requerimiento activo`), dedup por `(project_path, name)` prefiriendo `active_*`, ordena por mtime. Fuente única compartida por `logbook.py` y `usage-tracker.py` (antes había 2 copias divergentes de `find_active_req`).
- **`_db_shared.resolve_memory_dir(home, cwd, encoded)`** — respeta `autoMemoryDirectory` de `settings.json` (precedencia Local > Project > User; fallback al path derivado del workspace). Memoria única independiente del cwd de arranque; opt-in personal, no se impone. Scopes `managed`/`--settings` fuera de alcance del hook (limitación documentada).
- **Cobertura**: `hooks/tests/test_active_reqs.py` (N REQ, compat legacy, dedup, parser robusto, `resolve_memory_dir` por scope + fallback + expansión `~`).

### Changed

- **`logbook.py`**: `main()` itera todos los REQ activos y hace upsert por cada uno; `memory_dir` vía `resolve_memory_dir`.
- **`usage-tracker.py`**: `memory_dir` vía `resolve_memory_dir` (user scope); con varios REQ activos atribuye el costo del turno al de mtime más reciente. Los archivos de sesión (`.jsonl`/`offset`/`state`) **siguen** ubicándose por cwd (no se mueven con `autoMemoryDirectory`; el `.jsonl` no vive en el dir de memoria custom).
- **"Pendiente de entrega"** se mueve de `project_<nombre>.md` al `active_*.md` del REQ (es por-REQ); `project_<nombre>.md` queda con contexto duradero.
- **Vocabulario y docs** (sección → archivo, singular → plural): `workflow/memory.md` (canónico), `hooks/README.md`, `general/communication.md`, `workflow/{changes,metrics,logbook,index,traceability}.md`, `methodology/{vocabulary,done-criteria}.md`, `process/{execution,documentation}.md`, `templates/project-memory.md.template`.

### Fixed

- **`usage-tracker` no atribuía costos con el formato real de la memoria.** Su `_extract_field` solo matcheaba `Field: value` plano, no `- **Field:** value` (el formato del template) → en la práctica nunca encontraba el REQ activo. Al unificar en `find_active_reqs` (regex `_field` robusto a viñeta/negrita), queda corregido.

## [4.10.1] - 2026-06-17

> **Patch**: corrige dos defectos que dejaban el CLI/skill `/logbook` inoperante en servidores con Python < 3.12 (p.ej. Amazon Linux 2023: `python3` 3.9, `python3.11` vía uv, sin 3.12). Sin cambio de fuerza normativa ni de imports. De paso sincroniza `plugin.json` con `VERSION` (venía en 4.9.0 desde 4.10.0).

### Fixed

- **`SyntaxError` por backslash en expresión de f-string (PEP 701) — bloqueaba el import del módulo.** En `hooks/lib/_db_shared.py`, `posix_to_win` usaba `f"{path[1].upper()}:\\{path[2:].replace('/', '\\')}"`; el backslash dentro de `{…}` solo es válido en Python ≥ 3.12. En 3.9/3.11 lanza `SyntaxError: f-string expression part cannot include a backslash`, y al ser error de parseo el módulo entero no carga (ni en Linux, aunque `posix_to_win` solo actúe en Windows) — tumbando el CLI y, por importación, `logbook.py`/`pendings.py`/`usage-tracker.py`. Se precomputan `drive` y `rest` en variables y el f-string queda sin backslash en sus expresiones. Comportamiento idéntico en Windows; no-op en Linux/Mac. Validado con `py_compile` en 3.9 y 3.11 (exit 0).
- **Wrapper `LB()` del skill `/logbook` sin fallback a `python3`.** `LB() { py … || python …; }` daba exit 127 (`python: command not found`) en cajas que solo tienen `python3` (Amazon Linux 2023 no provee `py` ni `python`), impidiendo que el skill ejecutara el CLI aun con la sintaxis corregida. Se agrega `|| python3 …` como último fallback (Windows sigue usando `py` primero; Linux/Mac caen a `python3`).

## [4.10.0] - 2026-06-15

> Refactor de `general/communication.md` hacia una política orientada a decisiones (BLUF como principio rector, gates por **propiedad de la acción**, captura de tangentes por impacto). Adopta el rediseño del borrador, validado por análisis multi-lente adversarial + revisión de roles (`qa-process-engineer`, `process-improvement-analyst`). **Minor**: cambia la fuerza normativa de varias reglas y agrega lineamientos; no rompe imports (solo anclas de sección intra-archivo de path estable).

### Changed

- **Estilo de respuesta: de obligación a libertad del dev.** Se retiran como obligaciones del baseline las reglas de la antigua § "Tono y forma" — "Respuestas concisas. Sin padding.", "Sin emojis salvo que el usuario los pida.", "Una oración por update mientras trabajas.", "Sin clichés". `communication.md` ahora norma **el fondo** de la comunicación, no la **forma**; el estilo (longitud, tono, formato) queda a libertad del dev. Cambio de fuerza normativa **declarado** (no Patch). El `"¿OK?" en prosa` NO se relaja: se conserva y refuerza en § "Elecciones" ("sin disyuntiva en prosa").
- **Reestructura y reordenamiento de secciones.** "Tono y forma" + "Hilo de la metodología" → "Principio rector", "Hilo conductor y captura de tangentes", "Avance del trabajo: ejecuta-y-reporta vs. gate", "Elecciones: menú de selección", "Pendientes en saludos y conversación trivial", "Reporte de error o bloqueo", "Handoff de sesión", "Idioma", "Delegaciones". Orden **abstracto→concreto + procedural**: principios → foco/hilo conductor → avance → mecánica de elecciones → protocolos situacionales → convención (Idioma) y punteros (Delegaciones). Referencias reapuntadas en `general/index.md`, `hooks/README.md`, `process/execution.md`, `workflow/pendings.md`, `general/onboarding.md`, `skills/wakeup/SKILL.md`, `process/phase-transitions.md`.
- **"Cierre de turno"** pierde el cuantificador "1–2 oraciones" (contradecía "no se norma estilo") y ahora **mantiene el hilo conductor**: reporta qué cambió/qué sigue con el foco en el asunto de fondo y, cuando el fondo concluye, ofrece cerrar como menú (no disyuntiva en prosa).

### Added

- **Confianza en la conclusión** (reposiciona una obligación existente, no inventa eje): cuando la conclusión BLUF descansa en una suposición sin verificar, su marcador (`[asumido]`/`[dominio sin research]` de `principles.md` § "Suposiciones explícitas antes de afirmar") va en la primera línea.
- **Contrato de desacuerdo / push-back** (bullet en § "Avance del trabajo"): objetar con evidencia antes de proceder; no-bloquea → nómbrala y procede; bloquea → la objeción es una opción del menú; el dev puede override.
- **Tangente del dev consolidada** → se ofrece como menú (§ "Elecciones"): formalizar vs. retomar el foco.
- **Captura de tangente menor**: mención específica (qué/dónde) + alta en `neb.db` con el contexto disponible, sin desviarse a investigarla en el momento (norma elevada desde el ejemplo que se eliminó). Los menores capturados se recuerdan por prioridad **al agotarse el foco (antes del cierre)** y en saludos — no se difieren al olvido hasta el próximo arranque.
- **Transición de fase/paso sin gate no se consulta**: se reporta el paso cerrado y se continúa (no "¿procedo a la siguiente?"). Hace explícito el ejecuta-y-reporta en las transiciones de fase y **resuelve la asimetría diferida** en 3.9.0 (b) / 3.10.0 (donde "¿Procedo a Fase X?" se había dejado sin cambiar). Norma elevada desde el ejemplo que se eliminó.
- **Reporte de error/bloqueo**: además de "qué falla / qué bloquea / qué opciones", incluye impacto y estado (reversibilidad; noción de `incidents.md` § "Severidad"), qué se intentó y descartó, y separa lo confirmado/citable de la causa hipotética.
- **Granularidad del tradeoff en gates de alto impacto**: cada opción explicita qué se gana / qué cuesta o arriesga / cuán reversible es (por la misma propiedad que define el gate).

### Fixed

- **Delegación circular del aviso `autoCompactEnabled`**: el borrador delegaba el aviso a `hooks/README.md`, que lo delegaba de vuelta a `communication.md` (sin SessionStart hook ejecutable) → comportamiento huérfano. Se conserva el failsafe inline en § "Pendientes en saludos y conversación trivial"; § "Delegaciones" deja al hook solo el refresco automático del draft (`PreCompact`).
- **Poda de coherencia** (criterio de corte de `principles.md`): coletilla de degradación sin-UI duplicada, eslogan "capturar → priorizar → re-superficiar", prosa justificativa de context-completeness, glose de notación de cita de pendiente (vive en el canónico), anglicismo "on-topic" → "dentro del foco", ejemplo redundante "entrega a producción → menú", coletilla "ni descarrila…", "el loop se cierra solo" (relleno + anglicismo), y "el hilo" → "el hilo conductor" (consistencia de término tras la revisión final de redacción).

## [4.9.0] - 2026-06-15

### Added

- **Notación canónica de cita de pendientes** (`tooling/pendings.md` § "Cómo citar un pendiente"): la cita canónica es el **`[slug]`**; el número, si se usa, es el `id` de `neb.db` como `PD-<id>`. El `#NNN` del `pendings.md` histórico queda **retirado** — la migración a SQLite asignó `id` autoincrement y descartó el número del markdown, que colisiona y no resuelve contra `neb.db`. Reflejado en `general/communication.md` (recordatorio de pendientes), `skills/pendings-review/SKILL.md` (triage) y `workflow/pendings.md` (nota de deprecación del modelo plano).
- **`pendings.py show` resuelve por id o por slug**: nueva `resolve_pending_ref()` acepta `<id|#id|PD-id|[slug]|slug>` (tag exacto → substring), reporta ambigüedad con candidatos y aclara en "no encontrado" que el `#NNN` markdown no resuelve. Tests `TestResolvePendingRef` (suite 77/77).

### Fixed

- **Defecto de comunicación raíz**: las ~100 referencias `#NNN` a pendientes en `MEMORY.md` y memorias `project_*.md` usaban la numeración markdown muerta (0 de 23 en `MEMORY.md` resolvían bien). Reescritas a `[slug]` y notación canónica establecida para que no recurra.

## [4.8.0] - 2026-06-15

### Changed

- **`general/communication.md` § "Tono y forma" (menú de selección):** se nombra explícitamente el anti-patrón **disyuntiva en prosa** — no formular elecciones como «¿A o B?» / «¿seguimos o lo dejamos?» (tampoco al cerrar el turno), porque invitan a respuestas ambiguas («ok», «sí») que no mapean a una rama. Toda elección, incluida la de continuación/cierre, va como menú; si el dev responde ambiguo a una elección, el defecto es de la pregunta, no de la respuesta. Complementa el sub-bullet "Premisa verificada" (4.7.0).

## [4.7.0] - 2026-06-15

### Changed

- **`general/communication.md` § "Tono y forma" (menú de selección):** las opciones ofrecidas al dev deben tener **premisa verificada** — comprobar con lecturas baratas (git/grep/read) que cada opción aplica, antes de enumerarlas. Nada especulativo "por si acaso": una opción cuya validez no se comprobó traslada al dev el costo de descubrir que no aplica. Si la premisa es incierta y cara de comprobar, la opción se formula como «verifico X primero» (la verificación es la acción), no como una rama equivalente. Es el principio context-completeness (no asumir; verificar) aplicado al diseño de opciones.

## [4.6.0] - 2026-06-15

### Fixed

- **El corrector de prompts ya no "responde" en vez de corregir.** La subinvocación `claude -p` (Haiku) de `preprocess-prompt.py` heredaba el `SessionStart` del dev, así que `neb-bootstrap-context.py` le inyectaba el arranque de Neb (instrucciones de asistente + pendientes); con un prompt-pregunta, Haiku respondía la consulta en lugar de corregir ortografía. Ahora `neb-bootstrap-context.py` es inerte dentro de la subsesión interna del corrector. Origen: dogfooding del REQ `neb-pendings-ruteo-consulta-gap`.

### Changed

- **Contrato "hooks inertes en subsesión interna del corrector"** generalizado y documentado. Toda subinvocación `claude -p` del corrector queda marcada y **ningún hook de Neb con efectos de sesión** actúa en ella:
  - Nuevo helper compartido [`hooks/lib/subsession.py`](hooks/lib/subsession.py) (`is_internal_subsession`, `mark_internal_subsession`) — fuente única de los nombres de bandera y la lógica de detección.
  - **Bandera renombrada** `CLAUDE_PREPROCESS_RECURSION` → `NEB_INTERNAL_SUBSESSION`, con la vieja como **alias legacy** (deprecado, retiro diferido a un major). `preprocess-prompt.py` setea **ambas** y todos los consumidores chequean **ambas**, para tolerar plugins de distinta versión en el equipo durante la transición.
  - Guarda **añadida** donde faltaba: `bootstrap/neb-bootstrap-context.py` (SessionStart), `hooks/usage-tracker.sh` (no contar tokens de Haiku contra el REQ activo), `hooks/logbook-sync.{sh,ps1}` (no escribir la subsesión a la bitácora).
  - Guarda **migrada** al nombre nuevo (manteniendo legacy) en `notify-on-stop.{sh,ps1}` y `notify-on-permission.{sh,ps1}`.
  - Doc: contrato canónico en `tooling/prompt-preprocessing.md` § 9; actualizados `hooks/README.md`, `tooling/notify-on-stop.md`, `tooling/notify-on-permission.md`, `templates/claude-user-settings.json.template`.
  - Tests: `hooks/tests/test_subsession.py` (helper + bootstrap inerte con bandera nueva/legacy + inyecta sin bandera). Suite total 72 verde.

## [4.5.0] - 2026-06-15

### Changed

- **Ruteo de consultas de pendientes hacia la capa de valor.** Una consulta de lectura simple ("cuáles son mis pendientes") debe encaminarse por el skill [`pendings-review`](skills/pendings-review/SKILL.md) —que prioriza por banda y aplica la brújula `compas.md`— y no por el `pendings.py list` crudo, que omite priorización y el nudge de `compas.md`. Ajustes:
  - `skills/pendings-review/SKILL.md`: la `description` ahora dispara también en consultas de lectura simple y declara el skill como ÚNICA vía de consulta del dev; el CLI `list`/`show` queda como acceso de bajo nivel/debug. Se eliminó la cláusula de exclusión "pendings.md plano" (fuente ya migrada a `neb.db`, generaba duda de activación).
  - `general/communication.md`: el disparador de saludos/conversación trivial recuerda los pendientes **más relevantes** (top por prioridad, no volcado) desde `neb.db` vía el skill, y encamina a `/pendings-review` para el pase completo. Antes citaba `pendings.md` plano y empujaba al volcado.
  - `tooling/pendings.md`: nueva sección "Vía de consulta del dev: el skill, no el CLI crudo" — `list`/`show` son bajo nivel/debug, no vía equivalente.
  - `skills/wakeup/validation-prompts.md`: ejemplo "Hola" alineado (capa de prioridad, no volcado).
  - `workflow/pendings.md`: el flujo "Lee… cuando el dev pide pendientes" se sirve por el skill sobre `neb.db`, no leyendo el `.md` plano.
  - `profiles/self-applied/skills.md`: celda "Aplica en" del skill incluye los disparadores de lectura simple y declara el skill como única vía de consulta.

  Origen: dogfooding del REQ `neb-pendings-sqlite` — la prueba de validación expuso que la consulta terminaba en el volcado plano y se perdía la brújula. Detalle en el change MD `2026-06-15-neb-pendings-ruteo-consulta-gap.md` (workspace `methodology`).

## [4.4.0] - 2026-06-15

### Added

- **Migrador `pendings.md` → SQLite** (`bootstrap/migrate-pendings-md.py`). Parsea el `pendings.md` (secciones `## …` → temas; ítems numerados → pendings; sub-ítems `(a)/(b)…` → pendings propios ligados al padre vía `pending_link`), migra **solo los activos** (omite los cerrados), idempotente (de-dup por `context_origin`), con **dry-run** por defecto y `--apply` transaccional. Reusa `hooks/lib/pendings.py` + `_db_shared.py` (sin reimplementar schema ni patrón de escritura). Tests: `hooks/tests/test_migrate_pendings_md.py`.

### Fixed

- **CLI de `pendings.py` en Windows**: `cli_main` reconfigura `stdout`/`stderr` a UTF-8 (`errors='replace'`). Antes `list`/`show`/`triage` crasheaban con `UnicodeEncodeError` en consola cp1252 al imprimir `context_origin` con caracteres como `→`/`↔`.

## [4.3.0] - 2026-06-15

### Added

- **Pendientes en SQLite (`neb.db`) — núcleo.** Nuevo backend de pendientes del dev sobre la misma DB del logbook: **6 tablas relacionales** (`pending`, `pending_note`, `pending_link`, `topic`, `topic_link`, `pending_topic`; enums en inglés) en `hooks/logbook-schema.sql`, módulo compartido `hooks/lib/_db_shared.py` (resolver dual-mode `neb.db ∨ neb-logbook.db`, `_connect` con `busy_timeout`, `begin_immediate`) y `hooks/lib/pendings.py` (CRUD + ciclo de vida reversible con bitácora append-only, matching de temas con **FTS5 on-demand + fallback LIKE**, y triage). Migración one-shot idempotente `bootstrap/migrate-neb-db.py` (rename `neb-logbook.db` → `neb.db`, dual-mode permanente para máquinas sin migrar).
- **Recomendador de pendientes (`/pendings-review`) + brújula `compas.md`.** Nuevo skill `pendings-review` que opera el pase unificado sobre `neb.db`: marca obsoletos (señal dura auto-archivada con causa; juicio = sugerencia con confirmación), recomienda prioridad **por tema**, agrupa relacionados como candidatos a REQ conjunto y hace fan-out a soluciones profundas (top-K) vía el agente funcional `pendings-recommender`. La prioridad sigue la jerarquía **prompt > `compas.md` > señales intrínsecas**. `~/.claude/compas.md` (local, no versionado, mantenido por Claude) es la **fuente única** del peso de cada tema; un objetivo puede delegar el orden fino al roadmap real de un proyecto (`roadmap`, frontmatter `priority`/`subsystems`, normalización slug↔subsistema sin acentos y por token, override `NEB_ROADMAP_DIR`). Si la brújula es insuficiente, el recomendador infiere objetivos, pregunta al dev y la escribe — no inventa pesos.
- **Agente funcional `pendings-recommender`** (tools Read/Grep/Glob): invocado por el skill, propone abordaje de solución sin escribir la DB. Registrado en `process/roles-invocation.md` § "Agentes funcionales" (sede nueva; no entra en la cobertura por fase).

### Changed

- **Rename de la bitácora `neb-logbook.db` → `neb.db`** reflejado en la documentación: `docs/how-it-works.md`, `docs/user-guide.md`, `tooling/logbook.md`, `workflow/index.md` (+ nota del dual-mode en `workflow/logbook.md`). El resolver dual-mode (`neb.db ∨ neb-logbook.db`) introducido en la sub-entrega A queda como contrato permanente.
- **`profiles/self-applied/index.md`**: se reconcilia "Sin código ejecutable" — el profile sí produce código ejecutable (los hooks/módulos de `neb.db`), validado con tests unitarios (`py -m unittest`); el supuesto general (entregable markdown, validación roles + coherencia) sigue aplicando al resto.

## [4.2.0] - 2026-06-14

### Added

- **Pre-push: 5° gate — sincronía `plugin.json.version` ↔ `VERSION`.** `hooks/pre-push-changelog` ahora bloquea el push si el campo `version` de `.claude-plugin/plugin.json` no coincide con `VERSION`. Cierra el hueco que permitió publicar el plugin desincronizado: `claude plugin update` compara el semver de `plugin.json.version`, así que un campo congelado hace que el manager reporte "already at latest" y ningún marketplace que liste el plugin entregue las versiones nuevas, aunque `main` esté adelante. El único chokepoint de publicación (el push a la raíz del repo) ahora rechaza un `plugin.json` desincronizado. Usa el mismo resolver de Python que los gates 1 y 4.

### Changed

- **`bootstrap/bump-version.sh` ya no degrada en silencio sin Python.** Antes, si no encontraba intérprete de Python, dejaba `plugin.json.version` sin sincronizar con solo un aviso "hacelo a mano" — la causa raíz de la deriva de versión. Ahora verifica el intérprete **al inicio**, antes de escribir `VERSION` o crear el fragment, y aborta ruidoso si `.claude-plugin/plugin.json` existe y no hay Python, en vez de dejar el repo a medio bumpear. Junto con el 5° gate del pre-push, la sincronía de `plugin.json` queda garantizada en el camino feliz y forzada en el chokepoint de publicación.

### Fixed

- **`plugin.json.version` quedó congelado en 3.8.0 desde 3.9.0.** Los bumps 3.9.0 → 4.1.0 avanzaron `VERSION` y `changelog.d/` pero no el campo `version` de `.claude-plugin/plugin.json` (la sincronización dependía de encontrar Python en el equipo que bumpeaba y se omitió). Como `claude plugin update` compara ese campo, el manager reportaba "already at latest 3.8.0" y bloqueaba la llegada del contenido nuevo al plugin instalado. Sincronizado a la versión publicada en este release. Todo marketplace resuelve el plugin desde el mismo HEAD del repo, así que el catch-up en la raíz basta para destrabar la actualización en todos ellos, sin tocar ningún `marketplace.json`.

## [4.1.0] - 2026-06-14

### Changed

> Cambio de **fuerza normativa** declarado (ver `methodology/principles.md` § "Declarar (nunca Patch)"). Minor: ajusta el lineamiento de comunicación de transiciones de fase.

- **Transiciones de fase: comunicar por acción, no por número; alinear con el modelo de § "Tono y forma".** `general/communication.md` § "Hilo de la metodología": el ejemplo `"Listo Fase 4. ¿Procedo a validar (Fase 5)?"` se reemplaza por comunicar el avance por la **acción** (implementar/validar/entregar), con el número de fase como anotación opcional, siguiendo el modelo **ejecuta-y-reporta / menú** de § "Tono y forma" (el "¿procedo?" en prosa queda retirado también aquí). Cierra la **asimetría** que 3.10.0 dejó fuera de scope: § "Tono y forma" había retirado el "¿OK?"/"¿procedo?" en prosa pero § "Hilo de la metodología" seguía modelándolo. Motivo: el número de fase es jerga interna opaca de cara al dev (evidencia de uso: el propio autor no resolvió "Fase 4" en el flujo).

### Notes

- Afecta `general/communication.md` (§ "Hilo de la metodología").
- Revierte —con evidencia de uso— la decisión "fuera de scope" de 3.10.0 § Notes sobre transiciones de fase: no era falsable que la asimetría no estorbara; estorbó.
- Cierra `pendings.md` #208(c).

## [4.0.0] - 2026-06-14

### Changed

> Cambio de **fuerza normativa Major** declarado (ver `methodology/principles.md` § "Declarar (nunca Patch)" y `CLAUDE.md` § "Versionado SemVer"). Major: elimina un tipo del ENUM de **Tipos de validación** (no el ENUM de estados, que se mantiene) y el criterio de cierre por sesiones en todos los profiles.

- **Eliminada la "validación diferida en uso"** como tipo de validación y criterio de cierre, en **toda la metodología** (`self-applied` + overlays `research`/`skill-authoring`/`profile-authoring` + el template de profiles nuevos). Motivo: "≥N sesiones sin reporte negativo" no es un criterio formal sino un **proxy de su ausencia** — no es falsable, no tiene instrumentación que lo corrobore y produce REQs en limbo "En validación". Era observación post-entrega, no validación.
- **Reemplazo — validación verificable al entregar + cierre inmediato; señal-en-uso → Fase 9.** Cada profile cierra con su mecanismo verificable: `self-applied` por revisión de roles (`qa-process-engineer`) + coherencia estática + dogfooding; `research` por `fact-check-reviewer` (F4); `skill-authoring` por smoke load + `validation-prompts` (F5). La observación en uso (utilidad, triggering, fricción) es retroalimentación de Fase 9 —que sí está instrumentada (disparadores en `process/improvement.md`)—, no un gate que difiera cierre ni push.
- **El push del entregable ya no se difiere** (`process/version-control.md` § Push): en `self-applied` el commit/push del entregable `.md` es autónomo por el **ownership de `.md`** (no por una validación diferida). Resuelve de paso la inconsistencia entre `profiles/self-applied/deployment.md` y `process/change-control-gate.md`/`version-control.md` sobre la autonomía del commit en `self-applied`. La **entrega temprana del registro** sobrevive solo como mecanismo de **relevo cross-dev** (entorno compartido), desacoplada del cierre.

### Notes

- Afecta: `methodology/vocabulary.md`, `methodology/skills.md`, `methodology/roles-catalog.md`, `methodology/change-control-policy.md`, `process/version-control.md`, `process/change-control-gate.md`, `process/delivery.md`, `process/improvement.md`, `process/phase-transitions.md`, `profiles/self-applied/index.md`, `profiles/self-applied/deployment.md`, `profiles/research/index.md`, `profiles/research/deployment.md`, `profiles/research/roles.md`, `profiles/skill-authoring/index.md`, `profiles/skill-authoring/skill-creator-integration.md`, `profiles/profile-authoring/index.md`, `profiles/profile-authoring/deployment.md`, `profiles/profile-authoring/templates/deployment.md.template`, `profiles/index.md`, `templates/change.md.template`.
- **Cierre retroactivo**: los REQs antes "En validación" diferida (#204/#205/#207/#208 en `pendings.md`) cierran porque su **validación verificable al entregar ya está satisfecha** (gate `qa-process-engineer` + commit/push hechos en cada uno). No se invoca "sin reporte negativo en N sesiones" — sería el proxy que este REQ invalida.
- Los `changelog.d/*.md` históricos que mencionan "validación diferida" no se reescriben (registro histórico).

## [3.10.1] - 2026-06-14

### Fixed

- **Referencia rota en `process/planning.md`.** La tabla "Cuándo aplica cada aprobación" (fila "No-formal") citaba `general/communication.md` § "Tono de respuesta según trigger de formalización", sección **inexistente** — el contenido canónico vive en `process/phase-transitions.md` § "Trigger de formalización" (`communication.md:53` solo lo enlaza). Se reapunta la referencia al canónico. Detectado en el plan-review de 3.10.0 (reportar-no-fix).

## [3.10.0] - 2026-06-14

### Changed

> Cambio de **fuerza normativa** declarado (ver `methodology/principles.md` § "Declarar (nunca Patch)"). Minor: no rompe imports. Evoluciona el lineamiento de comunicación de decisiones a partir de su **validación en uso**.

- **Comunicación de decisiones: gate de altitud + menú de selección, retirando el "¿OK?" en prosa.** `general/communication.md` § "Tono y forma": se reemplazan los bullets "Default + binaria" y "Numeración" por tres reglas planas. (a) **Altitud anclada a gate observable**: Claude ejecuta-y-reporta toda decisión que no requiera input que solo el dev tenga ni dispare un gate de autorización (entrega que toca el entregable del destino) — el criterio deja de ser el juicio introspectivo "reversible/bajo riesgo" (anti-patrón `principles.md` § "prescribir el razonamiento interno"). (b) **Menú de selección** para cualquier elección enumerable (en Claude Code, `AskUserQuestion`), con **degradación a lista numerada en prosa** cuando no hay UI interactiva (headless, cron, remoto); la recomendada primero, la inacción como opción explícita, y en un gate la selección de aprobación constituye el OK explícito. (c) El **"¿OK?" en prosa queda retirado**: todo punto de decisión es ejecuto-y-reporto o menú. Origen: el bullet previo producía confirmaciones ambiguas ("ok"/"ve con eso") y comprimía bifurcaciones ocultando opciones — defecto detectado por la validación-en-uso del propio lineamiento (subsume `pendings.md` ítem 114).

### Notes

- Afecta `general/communication.md`, `general/onboarding.md`, `skills/wakeup/SKILL.md` (las dos últimas alinean "opciones numeradas" → "menú de selección"; la numeración sobrevive como fallback, así que sus referencias no quedan huérfanas).
- **Término neutro** "menú de selección" en el cuerpo normativo (con `AskUserQuestion` nombrado una sola vez como implementación en Claude Code) para no acoplar el lineamiento baseline a un tool del harness — `communication.md` es punto de customización para adoptantes externos.
- **Vocabulario agnóstico de profile**: el gate se ancla a "entrega que toca el entregable del destino" (commit, deploy, migración, config), no a "commit/deploy", para cubrir profiles sin deploy (`self-applied`, `research`).
- **Fuera de scope** (decisión del dev): § "Hilo de la metodología" — las transiciones de fase ("¿Procedo a Fase X?") **no cambian**; persiste la asimetría aceptada conscientemente. Consistente con el follow-up (b) diferido en 3.9.0.
- Validación diferida en uso (profile `self-applied`): tag `[neb-decisiones-menu-y-altitud-validacion-uso]` en `pendings.md`.

## [3.9.0] - 2026-06-14

### Changed

> Cambio de **fuerza normativa** declarado (ver `methodology/principles.md` § "Declarar (nunca Patch)"). Minor: no rompe imports. Reancla el ownership en el rol/función **sin mover la frontera** de lo autónomo (enfoque Aditivo).

- **Ownership de `.md` reanclado en la función, no en la extensión.** `methodology/change-control-policy.md` § "Ownership de archivos `.md`": el criterio primario de autonomía pasa a ser el **rol** del artefacto —lo que Neb genera y administra (registros del requerimiento, `pendings`, planes, métricas)—; el formato `.md` queda como criterio **derivado**. Alinea la política con `methodology/vocabulary.md` § "Discriminador registro vs entregable: el rol, no la extensión", que ya predicaba rol-sobre-extensión pero no estaba reflejado en la política de ownership. **Enfoque Aditivo**: la frontera de lo autónomo no cambia (todo artefacto que Neb genera es hoy `.md`); el cambio nombra *por qué* esos artefactos son de Claude y resiste casos futuros donde un artefacto de proceso no sea `.md`.
- **Hook `preprocess-prompt` (modo `full`): el preámbulo defiere al gate en vez de exigir OK genérico.** `hooks/preprocess-prompt.py` (`build_preamble`): el punto 2 ya no pide confirmación antes de *toda* escritura —lo que endurecía el gate más que la propia metodología y forzaba OK incluso para registros y cambios `.md`-only—; ahora remite al gate de autorización del baseline (que ya exime artefactos que Neb genera, `.md`-only y autonomías declaradas por proyecto). Corrige el anti-patrón de duplicar el gate del baseline sin sus excepciones (`methodology/principles.md` § Anti-patrones).

### Notes

- Afecta `methodology/change-control-policy.md`, `process/change-control-gate.md`, `process/version-control.md`, `workflow/changes.md`, `profiles/self-applied/deployment.md`, `hooks/preprocess-prompt.py`, `tooling/prompt-preprocessing.md`.
- Comportamiento neto sin cambio (Aditivo): un `.md` de documentación de producto del cliente sigue siendo autónomo como antes; lo que cambia es el fundamento y, vía el hook, que Claude deja de pedir OK para los registros que Neb ya tenía permitido confirmar.
- **Fuera de scope** (REQ-patch separados — ver `pendings.md`): (a) relajar el gate de confirmación para "plan aprobado + cambio de bajo riesgo/recuperable" (con antecedentes de incidentes en producción); (b) comunicar transiciones de fase por **acción** y no por número de fase desnudo de cara al dev (`general/communication.md` § "Hilo de la metodología").

## [3.8.0] - 2026-06-14

### Changed

> Cambio de **fuerza normativa** declarado (ver `methodology/principles.md` § "Declarar (nunca Patch)"). Minor: no rompe imports. Corrige el diseño del disparador introducido en 3.7.0.

- **Disparador del backend central: de opt-out a OPT-IN por proyecto.** El central (compartido) ahora se usa **solo** cuando hay `NEB_LOGBOOK_ENDPOINT` **y** el proyecto lo declara con el marcador `<!-- neb-logbook: central -->` en su `CLAUDE.md`. Sin el marcador, la bitácora queda **local-only** (el default). Invierte el comportamiento de 3.7.0 (que publicaba todo por default salvo opt-out `<!-- neb-logbook: local -->`). Razón: la **bitácora local (REQ A) ya cubre el relevo del propio dev**, así que el central —que publica el trabajo al catálogo del equipo— debe ser una decisión deliberada por proyecto, no el default. Privacidad por defecto.
- **Modo exploratorio: vuelve a local-only por default.** Las sesiones exploratorias solo se publican al catálogo si el proyecto activó el central (opt-in); sin el marcador no salen de la máquina.

### Notes

- El marcador `<!-- neb-logbook: local -->` de 3.7.0 queda **obsoleto**, reemplazado por su inverso `<!-- neb-logbook: central -->`.
- Afecta `hooks/lib/logbook.py` (`_is_shared`), `general/profile-detection.md`, `workflow/logbook.md`, `tooling/logbook.md`, `process/version-control.md`, `workflow/changes.md`, `docs/user-guide.md`, `hooks/README.md`, `server/INSTALL.md`, `bootstrap/env.example`.
- El **despliegue** del central (servidor, DB, exposición tras proxy) no cambia; solo el disparador del cliente.

## [3.7.0] - 2026-06-14

### Added

- **Backend central de referencia de la bitácora de relevo (REQ B).** Servidor `server/logbook_server.py` (stdlib `http.server` + PyMySQL) + DDL MariaDB `server/schema.sql` (`work`/`event`/`transcript`; unicidad por modo vía columna generada `identity_key`; `FULLTEXT(text_plain)`; `ROW_FORMAT=COMPRESSED`) + `server/INSTALL.md` + retención manual `server/purge.py` + `server/.env.example` + `server/requirements.txt`. Contrato HTTP con auth `Bearer NEB_LOGBOOK_TOKEN`: `publish`/`claim`/`release`/`request-takeover`/`forced-release`/`rename`/`archive`/`transcript`/`search`/`work`. Habilita el **relevo cross-dev real** (lock atómico cross-máquina + transcript buscable). El despliegue concreto en la infra del adoptante queda fuera del núcleo.
- **Cliente remoto** en `hooks/lib/logbook.py`: modo `sync` (drena el outbox de works `dirty` —`req` y `exploratory`— + sube el transcript incremental, con parser `text_plain` que excluye `tool_result` y líneas estructurales) disparado detached por el hook; `_project_id` derivado del git remote (`host/owner/repo`); `cli_search`/`cli_request`/`cli_rename` reales contra el central; columna `conflict` (migración idempotente) para reportar el 409 sin loop.

### Changed

> Cambios de **fuerza normativa** declarados (ver `methodology/principles.md` § "Declarar (nunca Patch)"). Minor: no rompen imports.

- **Lock de la bitácora: de informativo a enforcement atómico cross-dev.** Con backend central, el lock se arbitra atómicamente (`UPDATE … WHERE lock_state IN(...)`, veredicto por `rowcount`; nunca read-then-write); `solicitar el mando` y `search` quedan operativos. En local-only el lock sigue informativo (sin cambio).
- **Modo exploratorio: de local-only a compartido por default.** Con central configurado y sin opt-out, las sesiones exploratorias también se publican al catálogo (visibilidad + búsqueda del corpus; **no** relevables cross-dev — `claude_session_id` solo vale en su máquina origen). Antes el exploratorio no subía al central (`workflow/logbook.md` § Dos modos).
- **Disparador del "entorno compartido": de juicio de Claude a determinista.** Con `NEB_LOGBOOK_ENDPOINT` configurado y sin **opt-out por proyecto** (marcador `<!-- neb-logbook: local -->` en el `CLAUDE.md`), el trabajo se publica al central por default. Reemplaza el disparador por juicio de Claude que 3.6.0 dejó como temporal.

### Notes

- **Acota la promesa de 3.6.0**: el disparador determinista per-profile/proyecto que 3.6.0 dejó asignado a REQ B se entrega aquí **por presencia de endpoint + opt-out por proyecto**; el **opt-out por perfil** queda diferido a un REQ posterior (el hook no conoce el perfil de forma trivial).
- **Privacidad**: montar el central comparte todo el trabajo por default (incl. exploratorias); el opt-out por proyecto es el escape. Un dev que trabaja solo no necesita el central. Ver `server/INSTALL.md`.

## [3.6.1] - 2026-06-14

### Changed

- Homologación de redacción (residuos del modelo proyección-no-identidad): `workflow/memory.md` ("draft del changes MD" → "draft del change MD (el registro del requerimiento)") y el comentario de `hooks/usage-tracker.sh` ("draft del REQ activo" → "draft del change MD (registro) del REQ activo"). Sin cambio de fuerza normativa.

## [3.6.0] - 2026-06-14

### Changed

- **Entrega temprana del registro del requerimiento** — el registro (change MD; ver `methodology/vocabulary.md` § "Registro del requerimiento") puede **confirmarse y entregarse (push) de forma autónoma desde que existe el draft** (al aprobar el plan / entrada a Fase 4), **desacoplado** de la entrega del entregable, **cuando el entorno de validación es compartido** (lo determina Claude; señal determinista: el `work` se publica a una bitácora compartida — backend central). Relaja la regla previa "El draft no se confirma hasta el cierre" (`workflow/changes.md` § Ciclo de vida del draft). La autonomía deriva del ownership de `.md` ya existente. **Carve-out**: la validación diferida del **entregable** (p. ej. los `.md` de la metodología misma en `self-applied`) mantiene su gate intacto — son `.md` distintos (el registro documenta *sobre* el REQ; el entregable es lo producido). Invariantes preservados: gate de OK para entregable/código, commits/pushes mixtos por componente más restrictivo, `--no-verify` prohibido, `push --force` a `main`/`master` con gate.
- Archivos alineados a la nueva regla: `workflow/changes.md` (§Ciclo de vida — núcleo), `process/version-control.md` (§Push), `profiles/self-applied/deployment.md`, `methodology/change-control-policy.md` (§Ownership `.md`), `workflow/logbook.md` (§Relación — `work` publicado ⟹ registro entregado), `process/change-control-gate.md`, `process/documentation.md`, `process/delivery.md`, `methodology/vocabulary.md`.

### Notas

- El disparador determinista per-profile/proyecto del entorno compartido (config del backend central de la bitácora) lo implementa el REQ B de la bitácora (handoff); hoy aplica el disparador por juicio de Claude.

## [3.5.0] - 2026-06-14

### Added

- **`methodology/vocabulary.md` — secciones "Requerimiento (REQ)" y "Registro del requerimiento"**: definen el REQ como **unidad abstracta de trabajo** (no un documento) y el change MD como su **registro** (proyección documental versionada, relación 1↔1 incluso cross-repo). Modelo **proyección-no-identidad**, consolidando por referencia ~20 propiedades del REQ (estados, complejidad, riesgo, cross-repo, definición de done, validación diferida, formas especiales, proyecciones en memoria/bitácora/pendings, métricas). "Registro del requerimiento" = término agnóstico para la subclase documental (change MD canónico + incident MD variante), discriminada del entregable por el **rol, no la extensión `.md`**.

### Changed

- **Reconciliación identidad→proyección en el core** — resuelve la inconsistencia interna (`traceability.md` afirmaba "un requerimiento es un Change MD" mientras `logbook.md`/`how-it-works.md` ya usaban proyección-no-identidad). Cardinalidad 1↔1 preservada en todos los casos:
  - `workflow/traceability.md`: "un requerimiento es un Change MD" → "a un requerimiento le corresponde un único Change MD que lo registra (1↔1)"; "el eje" → "eje documental"; grafo nominal y caso cross-repo en lenguaje de registro.
  - `workflow/changes.md`: título → "registros de requerimientos por proyecto"; "un MD por requerimiento" reexpresado como cardinalidad de registro; incident MD = variante con su propia 1↔1.
  - `workflow/index.md`: fila "Requerimiento" → "Change MD (registro del requerimiento)".
  - `process/phase-transitions.md`: la fase es propiedad del REQ; el change MD la **registra**, no la define.
  - `methodology/done-criteria.md`: las condiciones se verifican sobre el registro (change MD) del REQ.
  - `methodology/vocabulary.md` §Estados: estado y fase son propiedades del REQ que el artefacto registra.
  - `general/communication.md`: "draft del requerimiento" → "draft del change MD (registro del requerimiento)".

## [3.4.0] - 2026-06-13

### Added

- **Bitácora de relevo (`logbook`)** — registro cross-dev de trabajos a medias para retomar una sesión interrumpida (tokens agotados, corte de luz/red, handoff a otro dev) **en otra máquina o cuenta**, conservando el contexto vía el transcript. Backend **pluggable**: SQLite local por defecto (`hooks/logbook-schema.sql`, universal, sin infra) que además es outbox; el backend central (servidor de referencia + API) llega en un REQ posterior. Modelo de **ownership** (lock `owned`/`released`/`takeover_requested`; operaciones tomar/liberar/solicitar + `liberar --forzado` con confirmación humana). **Dos modos**: con-REQ (relevo cross-dev) y exploratorio (registro liviano + `--resume` local). Piezas: artefacto `workflow/logbook.md`; mecánica `tooling/logbook.md`; comando + skill `/logbook`; hook `logbook-sync` (`Stop`/`SessionEnd`/`PreCompact`, opt-in, captura estado + transcript a SQLite). Plan: epic "bitácora de relevo" (REQ A — núcleo + backend local).

### Changed

- **`process/execution.md` §"Gestión de sesiones (handoff)"**: nuevo apartado de **relevo cross-dev** (publicar/retomar/relevar) y **Capa C** (trabajo en vuelo) documentada como **prosa que el agente redacta al pausar** (los procesos no se serializan; el hook no los introspecta).
- **`methodology/vocabulary.md`**: declarado el ENUM de lock de la bitácora **ortogonal** al ENUM de estados del requerimiento (un `work` archivado no altera el estado canónico del REQ).
- **`workflow/pendings.md` / `workflow/metrics.md`**: frontera explícita entre "Sesiones pausadas" (reanudar la propia sesión local con `--resume`) y la bitácora (relevo cross-dev / cross-máquina).

# 3.3.1

## Corregido

- **Fallback de `NEB_SRC` marketplace-agnóstico** (`commands/wakeup.md`, `skills/wakeup/SKILL.md`): el glob del cache del plugin asumía instalación desde el marketplace `neb` (`cache/neb/neb/*/`). Generalizado a `cache/*/neb/*/` — el primer segmento es el nombre del marketplace de instalación, que puede ser cualquiera (p. ej. un marketplace interno de equipo que liste este plugin).

## [3.3.0] - 2026-06-11

### Added

- **Simetría del kernel always-on** (de la auditoría: el arranque era duro en la entrada del flujo y blando en la cola). `process/phase-transitions.md` (inyectado en toda sesión) ahora trae: **mapa numerado de las 9 fases** + regla de escalamiento de contexto ("los archivos de fase se leen al entrar a la fase; la fase actual se determina del Estado del change MD activo"); **gates de cola espejo** (OK explícito por confirmación que toca el entregable · no entregar a producción sin Fase 5 o salto con OK · no `Cerrado` sin validación) — el detalle sigue canónico en `change-control-gate.md`/`delivery.md`; **cláusula de conflictos y vacíos normativos** (reportar con alternativas, nunca resolver en silencio) y **no-relajar por override** desde el núcleo.

### Changed

- **Eliminada la doble carga en sesiones del repo neb** (~4,600 tokens/sesión, re-aplicada tras cada compactación): `CLAUDE.md` ya no importa `@general/startup.md` ni `@workflow/index.md` (el hook del plugin los inyecta); conserva `@profiles/self-applied/index.md`. Contribuidor sin plugin: instalarlo (comentario en el CLAUDE.md).
- **`general/index.md` § Orden de lectura alineado con la carga real**: las transversales se separan en "inyectadas al arranque" (las 6 que `startup.md` importa de verdad) y "on-demand con cláusula espejada" (agents, incidents, change-control-gate) — elimina la promesa "(siempre)" sin mecanismo detectada por la auditoría.

## [3.2.0] - 2026-06-11

### Added

- **Pre-push endurecido — único punto de enforcement bloqueante** (de la auditoría externa de carga/adherencia: las 2 reglas de mayor costo-de-fallo eran las peor protegidas). `hooks/pre-push-changelog` ahora encadena 4 gates: (1) **integridad del kernel** — `assemble-startup.py --check` (modo estricto nuevo: exit 1 ante import faltante en la cadena del arranque; el runtime sigue defensivo, pero el maintainer ya no puede publicar un kernel degradado silenciosamente); (2) **términos vetados** — extension point del overlay (`$NEB_WORKSPACE/*/scripts/scan-forbidden-terms.sh` si existe; el guardrail privado corre sin publicarse, con aviso si se omite); (3) **fragment obligatorio** — cambios normativos (fuera de `changelog.d/`, `CHANGELOG.md`, `research/`) exigen un fragment en el mismo push ("Cualquier cambio entra al CHANGELOG" pasa de texto a gate); (4) sincronía `CHANGELOG.md` ↔ `changelog.d/` (gate preexistente). Bypass `--no-verify` se conserva como excepción autorizada. `hooks/README.md` declara explícito que ningún hook del plugin bloquea.

## [3.1.0] - 2026-06-11

### Added

- **Lineamiento "Declarar (nunca Patch)"** en `methodology/principles.md` § "Lineamientos para editar MDs": cambiar la fuerza o el alcance normativo de una regla del baseline (relajar/endurecer, recomendación ↔ obligación, o promover un ejemplo/hipótesis/prosa explicativa a regla) no es redacción — se declara como cambio normativo en el plan y en el fragment del CHANGELOG, y clasifica Minor o Major, nunca Patch. Cierra la clase de cambio que se disfraza de edición editorial pero altera el comportamiento de Claude en sesiones futuras (en un framework auto-aplicado, eso es un cambio metodológico encubierto). Único vacío real detectado por el análisis de autoedición (15 reglas evaluadas: 10 ya existían en forma más fuerte, 1 conflictuaba con artefactos por diseño, 3 se fusionan en este lineamiento). Mapa de redacción de `self-applied` actualizado.

## [3.0.2] - 2026-06-11

### Fixed

- **Review de redacción post-3.0.0** (3 revisores por área; veredicto general: redacción sana, sweep limpio): (1) link roto en `research/README.md` a las convenciones de research (apuntaba al path pre-rename `stacks/` — el README es doc vivo aunque las notas de research sean históricas); (2) `general/profile-detection.md` aclara la coexistencia de los dos marcadores de opt-out (`neb: skip` prevalece sobre `neb-profile: none`); (3) la nota histórica del rename en `methodology/profiles.md` ahora enlaza al CHANGELOG § 3.0.0 (trazabilidad).

## [3.0.1] - 2026-06-11

### Added

- **Mapa de redacción en el profile `self-applied`** (`profiles/self-applied/index.md`): índice de los 4 documentos que norman la redacción/edición de los MDs de Neb (`methodology/principles.md` § "Lineamientos para editar MDs", `CLAUDE.md` del repo, `profiles/profile-authoring/conventions.md`, `methodology/change-control-policy.md`) con cuándo aplica cada uno. Los lineamientos estaban correctamente aislados por capa pero sin descubribilidad — nada decía que eran cuatro lugares. Como `CLAUDE.md` importa el index de `self-applied`, el mapa se carga automáticamente en toda sesión dentro del repo.

## [3.0.0] - 2026-06-11

Cambio mayor: el concepto central **stack** pasa a llamarse **profile** en todo el framework (prosa, paths, identifiers, markers). Razón: "stack" colisionaba con el "tech stack" genérico — las propias heurísticas de detección hablan del stack tecnológico — y el concepto cubre más que tecnología (proceso, roles, deploy, convenciones): es un *perfil de trabajo*. Corte limpio: 3.0.0 solo reconoce los nombres nuevos.

### Changed (BREAKING)

- **Renombres de estructura**: `stacks/` → `profiles/` (con `stack-authoring` → `profile-authoring`); `general/stack-detection.md` → `general/profile-detection.md`; `methodology/stacks.md` → `methodology/profiles.md`; `bootstrap/init-stack-subproject.sh` → `bootstrap/init-profile-subproject.sh`.
- **Marker de workspace**: el overlay del adoptante ahora se descubre por `*/overlays/detect-profile.local.sh` (antes `detect-stack.local.sh`). Consumidores actualizados: `neb-bootstrap-context.py` (discovery del hook), `setup-workspace.sh` (detección, barrido y scaffold).
- **Marcador de opt-out**: `<!-- neb-profile: none -->` (antes `neb-stack: none`). `<!-- neb: skip -->` **no cambia**.
- **Identifiers**: `detect_profile_local`, `get_private_profile_imports`, `PROFILE_NAME`, `PROFILE_DIR`, placeholder de template `{{PROFILE_BASE}}`.
- **Prosa e interfaces**: "profile activo", anuncios `[profile: <X> → <Y>]`, columna "Profile(s) aplicable(s)" en `skills/README.md`, tour de `/wakeup` ("Definir tu primer profile"). Los CHANGELOG/fragments < 3.0.0 conservan el término viejo (la historia no se reescribe).

### Removed (BREAKING)

- **Scripts del modelo clone eliminados** (deprecados desde 2.0.0): `bootstrap/install.sh`, `bootstrap/link-into-project.sh`, `bootstrap/install-skills.sh`, `bootstrap/install-agents.sh`. El plugin auto-descubre skills/agents/commands; el workspace se monta/conecta con `setup-workspace.sh` (vía `/wakeup`).

### Migración 2.x → 3.0

| Qué | Acción |
|---|---|
| Workspace existente | Renombrar `<overlay>/overlays/detect-stack.local.sh` → `detect-profile.local.sh` y dentro: `detect_stack_local` → `detect_profile_local`, `get_private_stack_imports` → `get_private_profile_imports` |
| Imports de profiles propios en CLAUDE.md de proyectos | Si tu overlay renombró su dir (`stacks/` → `profiles/`), actualizar los `@import` |
| Marcador de opt-out | `<!-- neb-stack: none -->` → `<!-- neb-profile: none -->` |
| Plugin | `claude plugin update neb@neb` + sesión nueva |

## [2.2.0] - 2026-06-10

### Added

- **Barrido de workspaces bajo `$HOME`** (nivel 2a de la cascada de `/wakeup`): cuando la raíz actual no es un workspace y no se pasó `--base`, `setup-workspace.sh` barre `$HOME` en una sola pasada de `find` (raíz del workspace a profundidad ≤3; poda ocultos, `node_modules`, `AppData` y `*.bak`) buscando el mismo marker estructural (`*/overlays/detect-stack.local.sh`) y lista lo encontrado en vez de crear a ciegas. El tour ofrece conectar el único resultado o elegir de una lista numerada — el usuario ya no teclea paths a mano. Medido: ~0.2s en Linux, ~4.5s en un home grande de Windows (corre una sola vez, en onboarding).

## [2.1.0] - 2026-06-10

### Added

- **Detección de workspace existente** en `bootstrap/setup-workspace.sh`: en modo default y `--dry-run`, si la raíz actual (git toplevel o cwd) ya es un workspace (markers estructurales: `*/overlays/detect-stack.local.sh` — el mismo glob que usa `neb-bootstrap-context.py` en runtime — o `<overlay>/startup.md`), el script lo reporta y sugiere conectarlo en vez de crear uno adentro. Habilita el flujo de equipo: clonar el repo workspace + `/wakeup` → "Conectar este workspace".
- **`docs/user-guide.md` § "Conectarse al workspace del equipo"** — adopción de un miembro en 3 pasos: instalar el plugin, clonar el repo workspace del equipo, `/wakeup` para conectarlo (+ abrir sesión nueva).

### Changed

- **`--existing` completa el setup del miembro**: además de setear `NEB_WORKSPACE`, crea `personal/<usuario>.md` desde template si falta (antes solo lo hacía el modo create — un miembro que conectaba el workspace del equipo quedaba sin su capa personal).
- **`NEB_HOME` ya no se persiste cuando resuelve al cache del plugin** (path version-specific): por la precedencia D4 (`NEB_HOME` > `CLAUDE_PLUGIN_ROOT`) quedaba sombreando al plugin tras un update. Solo se persiste si el usuario ya lo tenía en env (maintainer con clon) o si el script corre desde un clon.
- **El shell profile ya no se edita**: `settings.json` basta para las sesiones de Claude Code; el script imprime los exports opcionales para shells sueltas. (Elimina el paso manual fantasma en Windows y la contaminación del profile.)
- **`skills/wakeup` + `commands/wakeup`**: cascada de detección explícita (ya conectado → workspace detectado → preguntar/crear) y resolución del script con fallback `NEB_HOME` → `CLAUDE_PLUGIN_ROOT` → cache del plugin — un miembro recién instalado (sin env previo) puede correr `/wakeup` de inmediato.
- **`CLAUDE.md` del repo con imports relativos** (`@stacks/...`, `@general/...`, `@workflow/...`) en lugar de `@~/.claude/neb/...` — el contexto del repo carga en cualquier ubicación del clon (verificado empíricamente).
- **`docs/user-guide.md` § "Contribuir al núcleo"** reescrito a clone-first: clon normal + `git push` directo (+ hook `pre-push` del CHANGELOG); el layout subtree queda como nota histórica.

### Fixed

- `setup-workspace.sh` devolvía exit code 1 en corridas exitosas sin `--dry-run` (un `[ cond ] && cmd` como última línea del script).

## [2.0.4] - 2026-06-10

### Fixed

- **Revertida la declaración `"hooks"` de `plugin.json`** (introducida en 2.0.3 sobre un diagnóstico equivocado). Los hooks de un plugin **se auto-descubren** desde `hooks/hooks.json`; el campo `hooks` del manifest es solo para archivos hook **adicionales**, así que apuntarlo al `hooks/hooks.json` estándar dispara `[ERROR] Duplicate hooks file detected` + `hook-load-failed` (los hooks registran igual porque Claude Code lo salta, pero ensucia el log y marca el plugin como no disponible para MCP). Los plugins oficiales de Anthropic (`explanatory-output-style`, `security-guidance`) traen `SessionStart` **sin** clave `hooks` en `plugin.json`. **Causa real del `0 hooks`/`0 skills` reportado antes**: el plugin estaba **deshabilitado** (`enabledPlugins: { "neb@neb": false }` en `settings.local.json`, que precede al `true` de `settings.json`). Habilitado, el log muestra `Registered 2 hooks from 1 plugins` + `Loaded 1 skills` + `Loaded 5 agents` + `Loaded 1 commands` y el arranque se inyecta. Verificado en Claude Code v2.1.170.

### Added

- **Comando `/wakeup`** (`commands/wakeup.md`) — slash-command que dispara el tour de bienvenida. Antes `wakeup` existía solo como skill (`skills/wakeup/SKILL.md`), por lo que escribir `/wakeup` literal daba "Unknown command"; el comando cierra esa brecha (el skill sigue activándose por intención en lenguaje natural).

## [2.0.3] - 2026-06-09

### Fixed

- **(SUPERSEDED — ver 2.0.4)** Se declaró `"hooks": "./hooks/hooks.json"` en `plugin.json` creyendo que los hooks de un plugin no se auto-descubrían. **El diagnóstico era incorrecto**: los hooks de plugin **sí** se auto-descubren desde `hooks/hooks.json`; el `0 hooks` observado se debía a que el plugin estaba **deshabilitado** en `settings.local.json` (`enabledPlugins: { "neb@neb": false }`, que precede a `settings.json`), no a falta de declaración. La declaración resultó **redundante y dañina** (dispara `Duplicate hooks file detected` + `hook-load-failed`) y se **revierte en 2.0.4**.

## [2.0.2] - 2026-06-09

### Changed

- **Quitado el prompt de username del install** — se eliminó `userConfig.username` de `plugin.json`. Pedía un "nombre de usuario Neb" al instalar, lo cual confundía y era opcional. El hook `SessionStart` deriva el identificador de `personal/<username>.md` directamente del usuario del SO (`$USER` / `$USERNAME`). La consistencia cross-máquina (mismo identificador aunque el usuario del SO difiera entre máquinas) queda como mejora futura.

## [2.0.1] - 2026-06-09

### Fixed

- **`plugin install` clona por HTTPS** — el `source` del plugin en `.claude-plugin/marketplace.json` pasó de `{"source":"github","repo":"stradinov/neb"}` a `{"source":"url","url":"https://github.com/stradinov/neb.git"}` (URL HTTPS explícita). Con `source: github`, `claude plugin install` clonaba por **SSH sin fallback a HTTPS** (a diferencia de `marketplace add`), y fallaba con "Host key verification failed" en máquinas con git orientado a SSH o sin la host key de github.com — incluso para un repo público. La URL HTTPS explícita fuerza el clone anónimo. (Si la máquina del adoptante tiene además un rewrite git `insteadOf` https→ssh, debe resolverlo en su entorno: `ssh-keyscan github.com >> ~/.ssh/known_hosts` o quitar el rewrite.)

## [2.0.0] - 2026-06-09

Cambio mayor: Neb pasa del modelo "clone" (imports `@import` en cada `CLAUDE.md`) a un **plugin de Claude Code** que inyecta el arranque por un hook `SessionStart`.

### Added

- **Plugin de Claude Code**: manifests `.claude-plugin/{plugin.json,marketplace.json}` + `hooks/hooks.json` (`SessionStart`, matchers `startup`/`compact`). Al instalar el plugin, el hook inyecta el arranque (framework + overlay + personal) con peso vinculante; skills/agents/commands se auto-descubren.
- `bootstrap/neb-bootstrap-context.py` — orquestador del arranque (ensambla framework desde `$NEB_HOME` + overlay y personal desde `$NEB_WORKSPACE`).
- `bootstrap/assemble-startup.py` — resuelve los `@import` del arranque y reescribe links relativos a rutas absolutas.
- `bootstrap/set-neb-env.py` — merge no-destructivo de `NEB_HOME`/`NEB_WORKSPACE` en `settings.json`.
- `bootstrap/setup-workspace.sh` — crea el workspace del adoptante (overlay + personal + changes) en modos default/`--base`/`--existing`.
- `bootstrap/bump-version.sh` — bump SemVer + sync `plugin.json.version` + fragment de CHANGELOG.
- Marcador **`<!-- neb: skip -->`** activo: el hook lo detecta en el `CLAUDE.md` del proyecto (vía `CLAUDE_PROJECT_DIR`) y no inyecta el arranque (opt-out por proyecto).
- `general/startup.md` ahora incluye `workflow/index.md` (mapa de workflow + ENUM de estados, always-on).

### Changed

- **BREAKING — modelo de consumo**: el arranque se inyecta por el hook `SessionStart`, **no** por `@import` del framework en cada `CLAUDE.md`. Los `CLAUDE.md` de proyecto ya no importan `general/startup.md` ni `workflow/index.md`; conservan solo imports de stack + contenido propio.
- **Adopción**: `/plugin marketplace add` + `/plugin install` + `/wakeup` (reemplaza el flujo `install.sh` + `link-into-project.sh`).
- Comando del hook portable cross-OS: `python` con fallback a `python3`.
- Scaffolders overlay-aware (`init-stack-subproject.sh` default→overlay, `--core`); `install-{skills,agents}.sh` con glob dinámico + extension point de overlay.

### Deprecated

- Modelo "clone": `bootstrap/install.sh`, `link-into-project.sh`, `install-skills.sh`, `install-agents.sh` quedan marcados `[DEPRECADO]` (se conservan para referencia). El plugin auto-descubre skills/agents y el hook reemplaza el enganche por `@import` en `CLAUDE.md`.

## [1.5.0] — 2026-06-03

### Added

- **`bootstrap/setup-workspace.sh`** — idempotent setup of an adopter's governance workspace: scaffolds the overlay (`overlays/detect-stack.local.sh` stub), `personal/` and `changes/`, sets the environment variables in the shell profile (with backup), and verifies `~/CLAUDE.md` without overwriting it. Flags `--overlay <name>` and `--dry-run`. Covers new adopters, migration from an older layout, and reset.
- **Two canonical environment variables** — `NEB_HOME` (the neb checkout: hooks at `$NEB_HOME/hooks`, templates, bootstrap) and `NEB_WORKSPACE` (the governance root: overlay, `personal/`, `changes/`). Documented in `docs/user-guide.md` § "Configurar el entorno".

### Changed

- **`bootstrap/link-into-project.sh`** — the private overlay is now discovered generically: a glob over `$NEB_WORKSPACE/*/overlays/detect-stack.local.sh` (falling back to `dirname(NEB_HOME)`), replacing the previously hardcoded path. An adopter's overlay is picked up regardless of its directory name, without editing the nucleus.
- **`skills/wakeup`** — the tour delegates environment detection and setup to `setup-workspace.sh` (`--dry-run` to detect, then a real run to configure) instead of re-implementing the detection logic.

## [1.4.0] — 2026-06-03

### Changed

- **Adoption/onboarding model reworked.** `docs/user-guide.md` is now the single source for the adoption steps (install → mount overlay → define your first stack, with a support skill and reviewer agents as derivatives of the stack). `general/onboarding.md` no longer spells out the tour steps — it defines only the passive-offer trigger and lists the options that point to the user guide. The tour skill executes those steps interactively, with installation-state detection (installed / overlay mounted / propose reinstall).
- **`welcome` skill renamed to `wakeup`** — the command is now `/wakeup` (Matrix/Nebuchadnezzar theme: "wake up"). Adopters who installed the old `welcome` skill should re-run `bootstrap/install-skills.sh`; the stale `welcome/` skill dir can be removed.

### Removed

- **Adoption levels (L1/L2/L3) removed.** The tour no longer asks the user to choose an adoption level; the construct was never wired to runtime behavior. Mounting an overlay and defining a stack is now the minimal setup to use neb.
- **Promise #8 ("Adopción guiada" / incremental adoption) removed** from `methodology/promises.md` (a user-facing contract change). The remaining promises were renumbered 9→8, 10→9, 11→10 — the framework now declares 10 promises.

## [1.3.0] — 2026-06-03

### Added

- **`docs/user-guide.md`** — adopter how-to guide: mounting your own overlay (git subtree), adding stacks/skills/subagents, versioning your `personal/` config, and where change MDs live. Extracts the "how-to" content from `docs/how-it-works.md` (Diátaxis split: explanation vs. how-to).
- **`docs/` layer documented** — `methodology/principles.md` and `general/index.md` now state that `docs/` (adopter-facing documentation) sits outside the layer-pertinence test; its files are not classified as Methodology/Process.

### Changed

- **`docs/how-it-works.md`** — now explanation-only; the extension how-to moved to `user-guide.md`.

## [1.2.0] — 2026-06-02

### Added

- **`link-into-project.sh` overlay hooks** — three stub functions (`detect_stack_local`, `get_private_stack_imports`, `get_framework_imports`) allow adopters to extend stack detection and import generation without modifying the nucleus. The script sources `<neb-parent>/<overlay>/overlays/detect-stack.local.sh` when present (sibling-dir convention for neb-as-subtree deployments). Implements P8 (Expandible) for `link-into-project.sh`.

### Fixed

- **`hooks/pre-push-changelog`** — hook auto-detects when `neb` is a git subtree inside a parent repo (checks for `$ROOT/neb/changelog.d`). Previously used hardcoded `$ROOT/bootstrap/assemble-changelog.py` which broke when neb lives under a `neb/` prefix. Now selects the correct `ASSEMBLER` and `CHANGELOG_D` path automatically.

## [1.1.0] - 2026-06-03

### Changed
- **Anti-desviación al núcleo always-on**: `process/phase-transitions.md` ahora establece que, ante una instrucción de implementación o entrega, Claude entra a Propuesta (clarifica + plan) y **no crea ni edita archivos del entregable hasta la aprobación del dev** — regla always-on (cargada vía `@import` desde `general/startup.md`), independiente de `personal/<usuario>.md`. Antes la regla vivía solo en `process/execution.md` (on-demand), por lo que un install limpio sin overrides personales podía saltar directo a editar.

### Fixed
- **Path de hooks en `settings.json`**: los templates usaban `$NEB_HOME/hooks/...`, que resolvía a `/hooks/...` cuando la variable no estaba en el entorno de la sesión de Claude. Ahora usan `${NEB_HOME:-$HOME/.claude/neb}/hooks/...` (fallback a la ruta convencional del clon). Corrige el `Stop hook error: /hooks/usage-tracker.sh: No such file or directory`.

## [1.0.0] - 2026-06-02

Primera versión pública de **neb** — corte open source del núcleo del framework.

### Added
- Núcleo agnóstico del framework: `general/`, `methodology/`, `process/`, `workflow/`, `tooling/`.
- Stacks publicables: `self-applied`, `requirements-analysis`, `stack-authoring`, `skill-authoring`, `research`.
- Subagentes revisores transversales: `qa-process-engineer`, `process-improvement-analyst`, `skill-qa-engineer`, `fact-check-reviewer`, `context-completeness-reviewer`.
- Skill de bienvenida (`/welcome`) para onboarding guiado.
- Andamiaje OSS: `LICENSE` (MIT), `README`, `CONTRIBUTING`.
- Instalador Modelo A (`bootstrap/install.sh`): clona el repo, enlaza los `@import` en el `CLAUDE.md` del adoptante e instala skills, agents y hooks.
- Plantillas de artefactos (`templates/`) y hooks de soporte (`hooks/`).

### Notes
- Esta versión publica una **copia saneada** del núcleo; el set público no contiene PII, marcas ni stacks de dominio privados.
- Idioma de los lineamientos: español (la traducción a inglés es trabajo futuro).
