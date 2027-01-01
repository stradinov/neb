@profiles/self-applied/index.md
<!-- El arranque del framework (startup + workflow) lo inyecta el plugin neb (hook SessionStart)
     — no se importa aquí para no cargarlo dos veces. Contribuidor sin plugin: instálalo
     (/plugin marketplace add stradinov/neb + /plugin install neb@neb). -->
# CLAUDE.md (este repo)

Meta-instrucciones para Claude cuando edita la metodología misma.

## Al editar este repo

- **Eres recursivo**: la metodología que editas es la que aplicas. Sigue las fases (clarificación → propuesta → implementación → commit) usando la metodología actual.
- **Cualquier cambio entra al `CHANGELOG.md`** antes del tag. El CHANGELOG se gestiona vía fragmentos en `changelog.d/<version>.md` ensamblados por `bootstrap/assemble-changelog.py` — ver flujo en [`process/version-control.md`](process/version-control.md) § "CHANGELOG fragmentado".
- **Sin permiso de escritura en el repo** (clon para aportar por pull request; cómo se comprueba: [`process/improvement.md`](process/improvement.md) § "Aplicar un ajuste"): rige [`process/upstream-contribution.md`](process/upstream-contribution.md). El aporte no lleva CHANGELOG ni incremento de versión, que asigna el mantenedor al incorporarlo, y nada se publica sin OK del dev.
- **Versionado SemVer**:
  - Patch (1.0.0 → 1.0.1): redacción, typos, aclaraciones.
  - Minor (1.0.x → 1.1.0): nuevos lineamientos, profiles, hooks.
  - Major (1.x.y → 2.0.0): rupturas de imports (renombrar archivos importados), cambios incompatibles, quitar una característica de `methodology/principles.md` § "Características".

## Convenciones internas

- Archivos: `kebab-case.md`, sin prefijos numéricos.
- Cada carpeta de lineamientos (`general/`, `methodology/`, `process/`, `workflow/`, `tooling/`, `profiles/` y cada `profiles/<profile>/`) tiene su `index.md` con orden de lectura. Las demás llevan `README.md` (`skills/`, `hooks/`, `research/`, `migrations/`) o ninguno (`agents/`, `.claude/agents/`, `commands/`, `docs/`, `bootstrap/`, `templates/`).
- Forma única de términos y de citas de sección (`§ "Título"`): la verifica `bootstrap/check-style.py` en el pre-push; los canónicos viven en [`methodology/vocabulary.md`](methodology/vocabulary.md) § "Índice de términos canónicos".
- Forma de los issues relacionados de [`methodology/platform-assumptions.md`](methodology/platform-assumptions.md): la verifica `bootstrap/check-issue-links.py` en el pre-push.
- Imports internos: paths relativos (`../methodology/principles.md`). Los del propio `CLAUDE.md` también son relativos — funcionan en cualquier ubicación del clon.
- Proyectos externos **no importan el framework**: lo inyecta el plugin (hook `SessionStart`).

## Referencias en MDs de este repo

Los MDs no asumen una ruta local fija (cada dev clona donde prefiere).

| Tipo | Cómo escribirla |
|---|---|
| Archivo dentro de este repo | Path relativo: `general/index.md`, `../methodology/principles.md` |
| Archivo en otro repo del equipo | Nombre + repo. Ej: "`proyectos-activos-ambientes.md` en `deployment`" |
| Path local del clon (si necesario) | Etiquetar como convencional. Ej: "convencionalmente `~/.claude/neb/`, ajusta al directorio de tu clon" |
| Paths absolutos de la máquina del dev | **Solo en `personal/*.md`** |

Para localizar un repo en la máquina del dev, consultar primero "Directorio de repos locales" del `personal/<usuario>.md` activo. Si no está, sugerir `git clone` con la URL del repo.

## No editar a mano

- `personal/<usuario>.md` (ignorada por Git, lo gestiona cada dev).
- Archivos generados por hooks.
- Segmentos delimitados por `<!-- human -->` … `<!-- /human -->` dentro de cualquier `.md` — contenido bajo control directo de un humano, cuya voz e intención se preservan intactas; Claude propone deltas inline pero no los edita sin OK. Ver [`methodology/change-control-policy.md`](methodology/change-control-policy.md) § "Ownership de archivos `.md`".

## Agregar un profile nuevo

Correr primero para estructura base inicial: `bash bootstrap/init-profile-subproject.sh <nombre> [--overlay-base self-applied|none]`

El script crea `profiles/<nombre>/` con los 6 archivos mínimos desde templates e imprime la checklist de acoples pendientes. Ver teoría (cuándo crear, tipos, nombramiento) en [`methodology/profiles.md`](methodology/profiles.md) y convenciones de contenido en [`profiles/profile-authoring/conventions.md`](profiles/profile-authoring/conventions.md).

Acoples de roles (todo profile nuevo):
- Definir rol principal en `profiles/<nombre>/roles.md`; decidir herencia de revisores (overlay) o propios.
- Si define revisores propios como subagentes: seguir "Agregar un subagente" abajo.
- Agregar fila en `process/roles-invocation.md` tabla "Default por profile" + matriz "Cobertura mínima por fase".

Para profiles que viven como **overlays por path** dentro de un repo ya detectado:
- Actualizar la heurística de detección por path en `profiles/index.md` + `general/profile-detection.md` paso 0 (fila prioritaria en `profiles/index.md`).
- Bump **major** si el nuevo profile introduce cambios en el ENUM de estados o vocabulario de `general/`.

Para profiles con **subproyectos anidados** que necesitan init propio:
- Crear `bootstrap/init-<nombre>-subproject.sh` siguiendo el patrón de los scripts de init existentes.

## Agregar un skill nuevo

1. Crear `skills/<nombre>/SKILL.md` con frontmatter `name` + `description` preciso. Bajo el plugin, el skill se expone solo por existir en `skills/<nombre>/SKILL.md` (auto-discovery; no hay registro en un script).
2. Agregar archivos hermanos de contenido y scripts si aplica.
3. Registrar en `skills/README.md` (tabla de skills disponibles).
4. Registrar en `profiles/<profile>/skills.md` del profile correspondiente.
5. Bump minor + nuevo fragmento `changelog.d/<version>.md` + correr `py bootstrap/assemble-changelog.py`.

Ver lineamiento completo en `methodology/skills.md`.

## Agregar un subagente

1. Crear `agents/<nombre>.md` con frontmatter `name`, `description` (cuándo invocarlo) y `tools: [Read, Grep, Glob]` (ampliar solo si el rol necesita una capacidad fuera de ese set — escritura, o lectura de red como `WebFetch` para `fact-check-reviewer` — justificándola en el body). Todo agente que revisa lleva además `model: inherit`, sin `effort:` (supuesto R20 de [`methodology/platform-assumptions.md`](methodology/platform-assumptions.md)). Body = prompt de sistema del rol, que cita o referencia el foco ya definido en `methodology/roles-catalog.md` o `profiles/<profile>/roles.md` — sin duplicar contenido; la metodología sigue siendo fuente única. Bajo el plugin, el agente se expone solo por existir en `agents/<nombre>.md` (auto-discovery; no hay registro en un script).
2. En `methodology/roles-catalog.md` tabla "Resumen de roles": cambiar columna "Impl." de `persona` a `**subagente** (\`<nombre>\`)` para el rol correspondiente.
3. En `profiles/<profile>/roles.md` del profile que usa el subagente: anotar `— \`subagente\` (\`agents/<nombre>.md\`)` junto al nombre del rol.
4. Verificar que `process/plan-review.md` paso 2 cubra la lógica de despacho para el nuevo subagente (no debería requerir cambio si el algoritmo ya distingue por presencia de `.md` en `agents/`).
5. Al crear un agente o editar el frontmatter de uno, Claude corre `py -m unittest discover -s hooks/tests -p test_agents_frontmatter.py`: la prueba falla si un agente no lleva `model: inherit`. Si el agente no revisa —su rol no figura como revisor en la columna «Tipo» de `methodology/roles-catalog.md` § "Resumen de roles" ni en el `roles.md` de ningún profile que lo despacha—, Claude lo suma a `EXENTOS` en esa prueba; un agente funcional que revisa, como `correspondence-fact-checker`, no es exento.
6. Bump minor + nuevo fragmento `changelog.d/<version>.md` + correr `py bootstrap/assemble-changelog.py`.

Un agente que solo sirve para mantener este repo va en `.claude/agents/`, que el plugin no carga, y se registra en [`process/roles-invocation.md`](process/roles-invocation.md) § "Agentes funcionales"; los pasos 2 a 5 no le aplican. Hoy: los dos de [`profiles/self-applied/platform-adaptation.md`](profiles/self-applied/platform-adaptation.md).

Ver definición técnica del modelo persona/subagente en [`methodology/roles-catalog.md`](methodology/roles-catalog.md) § "Implementación de roles".

## Agregar un paso de base

Cuándo toca y qué declara la versión: [`process/version-control.md`](process/version-control.md) § "Flujo al cerrar REQ". Mecánica:

1. Un paso de base al final de `STEPS` en `hooks/lib/_migrations.py` y `SCHEMA_VERSION` al mismo número; `hooks/logbook-schema.sql` (esquema inicial) no se edita. Atributos y forma de `aplicar`: [`tooling/migrations.md`](tooling/migrations.md) § "Escribir un paso".
2. Pruebas en `hooks/tests/` con la lista de pasos inyectable (`_connect(..., steps=...)`), cada una vista fallar con su falla sembrada, y el paso sobre una copia de una base real antes del gate de Fase 4 ([`profiles/self-applied/deployment.md`](profiles/self-applied/deployment.md) § "Validación"). La evidencia va por prueba: quien implementa anota en el registro del REQ qué falla sembrada hace caer cada prueba nueva, y declara ahí como guarda de regresión (protege lo que ya funcionaba; no verifica el cambio) la aserción que ninguna hace caer.
3. Bump minor; major si sube la mínima compatible. El fragmento declara el paso.

## Agregar una migración guiada

Cuándo toca y qué declara la versión: [`process/version-control.md`](process/version-control.md) § "Flujo al cerrar REQ". Mecánica:

1. `migrations/<X.Y.Z>.md` (el prompt) y `migrations/<X.Y.Z>.py` (`STEPS` con los pasos guiados), con la versión del REQ; fila en el índice de `migrations/README.md`. Formato: [`migrations/README.md`](migrations/README.md); qué corre solo y qué pide al dev: [`tooling/migrations.md`](tooling/migrations.md) § "Migración guiada".
2. Para lo que el catálogo no cubre, un paso libre; si hace falta una operación nueva en `hooks/lib/_machine.py`, va con su detección, su respaldo (o «pide al dev») y sus pruebas en `test_machine_config.py`.
3. Pruebas de la migración en `hooks/tests/`, también ante un error inyectado, cada una vista fallar con su falla sembrada (evidencia por prueba: § "Agregar un paso de base", paso 2). Quién revisa en Fase 4: [`profiles/self-applied/roles.md`](profiles/self-applied/roles.md) § "Subagentes por fase".
   - Si un paso compara, escribe, mueve o borra rutas del dev: [`hooks/README.md`](hooks/README.md) § "Rutas del dev: identidad y escritura", con una prueba por variante de `alias_variants` (`hooks/tests/_alias.py`).
4. Bump minor (major si la versión también sube la mínima compatible). El fragmento declara la migración.

## Cambiar paths o nombres de archivos importados

Rompe lo que referencia a esos archivos por ruta desde fuera del árbol versionado, como el overlay del adoptante o lo que un `settings.json` o un `CLAUDE.md` tomen del clon. Considerar alias o redirección antes de hacerlo; si no hay forma, justifica un major.
