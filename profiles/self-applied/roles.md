# Roles (profile: self-applied)

Roles fijos, sin detección por dimensiones salvo el indicador «toca código» (§ "Code Reviewer"): el entregable es markdown, salvo el código de la infraestructura propia de Neb, que agrega al Code Reviewer.

> **Nota sobre nombres de rol**: los nombres "Process Architect", "QA Process Engineer" y "Process Improvement Analyst" (y sus agentes `qa-process-engineer`, `process-improvement-analyst`) conservan la palabra "Process". Aquí "Process" se refiere al concepto general de **proceso de metodología** (Process Architect = arquitecto del proceso metodológico), no al nombre actual del profile. La etiqueta sobrevive al renombre del profile por inercia conceptual; el renombre de roles se evalúa en REQ separado si aparece fricción real (ver `process/roles-invocation.md` § "Nota sobre nombres de rol").

## Rol principal — Process Architect — `persona`

Rol persistente al trabajar sobre la metodología (`methodology` o MDs cargados via `@import` desde `CLAUDE.md`). Mandato:

- Diseña y refactoriza la estructura: fases, políticas, artefactos, imports entre MDs.
- Mantiene coherencia entre fases, políticas y artefactos al introducir o modificar lineamientos.
- Aplica los criterios de [principles.md](../../methodology/principles.md) (qué eliminar, qué conservar, anti-patrones a evitar) al redactar.
- Genera el plan inicial en Fase 3 antes de la revisión paralela (ver [plan-review.md](../../process/plan-review.md)).

## Revisores — subagentes

Se invocan como subagentes reales en plan-review (ver [plan-review.md](../../process/plan-review.md) § "Plantilla de briefing"). Sus archivos de definición se distribuyen en el plugin (`agents/`), auto-descubiertos al instalarlo.

### QA Process Engineer — `subagente` (`agents/qa-process-engineer.md`)

Foco:

- Consistencia entre archivos.
- Verificabilidad de criterios y aceptación, incluido a quién le toca cada obligación ([principles.md](../../methodology/principles.md) § "Claridad", «Sujeto de una obligación»).
- Casos borde.
- Alineación con políticas existentes, incluido el `deployment.md` del profile del REQ.
- **Vocabulario canónico** (dos caras): *(a) agnóstico del profile* — estados, fases y artefactos no asumen un profile ni tipo de proyecto particular (verificar contra los 3 tipos de validación de [delivery.md](../../process/delivery.md) y el principio "agnóstica del profile en su core" de [principles.md](../../methodology/principles.md)); *(b) precisión terminológica* — cada término canónico en una acepción, sin mezclar conceptos vecinos ni sinónimos no declarados; oráculo: § "Índice de términos canónicos" de [vocabulary.md](../../methodology/vocabulary.md) (columnas "No confundir con" y "Sinónimos").
- **Coherencia ubicación ↔ clasificación M/P/Mixto**: cuando el plan agrega, mueve o renombra archivos en el repo, validar que la ubicación propuesta es coherente con la categoría (Metodología / Proceso / Mixto) declarada. Ver [`../../methodology/principles.md`](../../methodology/principles.md).

### Process Improvement Analyst — `subagente` (`agents/process-improvement-analyst.md`)

Foco: valor agregado vs fricción introducida, alineación con [principles.md](../../methodology/principles.md), detección de role inflation o ceremonia innecesaria, y detección de instrucciones procedimentales que prescriben el razonamiento interno de Claude (ver `principles.md` Anti-patrones).

### Context Completeness Reviewer — `subagente` (`agents/context-completeness-reviewer.md`) — transversal

Revisor transversal (no exclusivo de `self-applied` — aplica a todos los profiles). Foco: detectar suposiciones del autor que no se verificaron — estado concreto local sin lectura/grep (brecha de contexto) o dominio sin antecedente en skills/memoria/research vigente (dominio desconocido). Complementa al `qa-process-engineer` (que audita lo escrito) auditando lo que NO se leyó/investigó.

En `self-applied` se invoca cuando el plan introduce concepto/término nuevo, referencia archivo no leído en la sesión, o agrega regla con efecto cross-file. Criterios de invocación por fase y frontera con `qa-process-engineer`: [`../../process/plan-review.md`](../../process/plan-review.md) § "Cuándo aplica el `context-completeness-reviewer`".

### Code Reviewer — `subagente` (`agents/code-reviewer.md`)

Foco: [`roles-catalog.md`](../../methodology/roles-catalog.md) § "Code Reviewer". Se despacha cuando el plan, el diff de un PR entrante o el entregable **toca código**. Es un indicador propio del profile, que extiende [`roles-catalog.md`](../../methodology/roles-catalog.md) § "Dimensiones del plan" y que encuentra el paso 0 de [plan-review.md](../../process/plan-review.md) § "Flujo". «Código» en este profile:

- todo archivo que no es `.md` bajo `hooks/`, `bootstrap/`, `migrations/`, `skills/<x>/` o `.github/workflows/`, pruebas incluidas (`hooks/tests/`: el falso verde es parte de su foco);
- los prompts que mandan ejecutar: `migrations/<X.Y.Z>.md` y los `commands/*.md`;
- `templates/*.json.template`, que configuran hooks.

No cuentan como código `VERSION`, `.claude-plugin/`, lo demás de `.github/` ni las plantillas `.md`.

Convenciones de código que aplica: el [`CLAUDE.md` del repo](../../CLAUDE.md) § "Agregar un paso de base" y § "Agregar una migración guiada", y [`hooks/README.md`](../../hooks/README.md) § "Rutas del dev: identidad y escritura".

## Subagentes por fase

| Fase | Subagente | Momento de activación |
|---|---|---|
| 3 Plan-review | `qa-process-engineer` + `process-improvement-analyst` (siempre, salvo cosméticos) + `context-completeness-reviewer` (cuando el plan introduce concepto/término nuevo, referencia archivo no leído, o agrega regla cross-file) + `code-reviewer` (cuando el plan toca código, § "Code Reviewer") | Tras generar el plan inicial, antes de pedir OK al dev |
| 4 Cierre (gate) | `qa-process-engineer` (+ `code-reviewer` si el entregable toca código, § "Code Reviewer"; + `context-completeness-reviewer` si el artefacto difiere del plan en ≥1 archivo no listado o sección no descrita, o se tomaron decisiones no planeadas; + Security Reviewer, [`roles-catalog.md`](../../methodology/roles-catalog.md) § "Security Reviewer", si la versión trae una migración guiada con un paso libre que corre solo: es código que se ejecuta en la máquina del dev sin preguntar, [`tooling/migrations.md`](../../tooling/migrations.md) § "Migración guiada") | Tras completar edición de MDs, antes de declarar Fase 4 lista; el briefing lleva el extracto del verificador de referencias ([deployment.md](deployment.md) § "Validación") |
| 7 Pre-ejecución (gate) | `qa-process-engineer` + `context-completeness-reviewer` | Antes de `git push` — verifica CHANGELOG, versión bumped, enlaces, citas de sección e imports sin rotos (extracto del verificador, [deployment.md](deployment.md) § "Validación") y suposiciones residuales |
| 9 Improvement | `process-improvement-analyst` | Al detectar defecto no cazado por ningún rol (patch retrospectivo, reporte en uso) |
| Incidentes P1/P2 | `process-improvement-analyst` | En análisis raíz del proceso tras incidente en producción |

**Aporte por pull request.** En un clon donde el dev no tiene permiso de escritura, las filas de Fase 3, 4 y 7 no aplican como están: antes de publicar, Claude comprueba que el aporte no toca los archivos reservados (en vez de verificar CHANGELOG y versión) y el `context-completeness-reviewer` revisa los textos que se publican ([`../../process/upstream-contribution.md`](../../process/upstream-contribution.md) § "Procedimiento"). El `qa-process-engineer` y el `process-improvement-analyst`, más el `code-reviewer` si el diff toca código, revisan el aporte del lado del mantenedor ([deployment.md](deployment.md) § "Incorporar un PR").

## Agentes funcionales (no revisores de fase)

- **Pendings Recommender** — `subagente` (`agents/pendings-recommender.md`). Invocado por el skill `pendings-review` para el fan-out de soluciones profundas (top-K). No es revisor de fase ni entra en la cobertura por fase; ver `process/roles-invocation.md` § "Agentes funcionales".
- **Correspondence Fact-Check Reviewer** — `subagente` (`agents/correspondence-fact-checker.md`), transversal. Lo invoca `general/correspondence.md` § "Verificación de los hechos" cuando un correo a un tercero atribuye una causa. No es revisor de fase ni entra en la cobertura por fase; ver `process/roles-invocation.md` § "Agentes funcionales".
- **Platform Reader** y **Platform Editor** — `subagentes` del proyecto (`.claude/agents/`), que el plugin no carga. Los lanza solo el workflow de la adecuación a la plataforma ([platform-adaptation.md](platform-adaptation.md) § "Corrida"). No son revisores: a su trabajo lo revisan `qa-process-engineer` y `context-completeness-reviewer`, y a una corrección de código, que escribe la sesión, además `code-reviewer`. Ahí cubren los gates de Fase 4 y de Fase 7.
