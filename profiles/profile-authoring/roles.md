# Roles (profile: profile-authoring)

Hereda los revisores del profile `self-applied`. Sin subagentes propios adicionales.

## Rol principal — Profile Author — `persona`

Rol activo al crear o modificar un profile. Mandato:

- Diseña la estructura del profile: archivos, heurística de detección, glosario, fases adaptadas.
- Mantiene coherencia entre el profile y los acoples cross-cutting (`profiles/index.md`, `general/profile-detection.md`, `process/roles-invocation.md`).
- Aplica las convenciones de `profiles/profile-authoring/conventions.md` al redactar.
- Genera el plan inicial en Fase 3 antes de la revisión paralela.

## Revisores — heredados de `self-applied`

Se invocan como subagentes en plan-review. Ver [`profiles/self-applied/roles.md`](../self-applied/roles.md) para el mandato completo de cada uno y sus archivos de definición en `agents/`.

### Code Reviewer — `subagente` (`agents/code-reviewer.md`)

Con el indicador «toca código» y las convenciones de [`self-applied`](../self-applied/roles.md) § "Code Reviewer" (p. ej. un `bootstrap/init-<nombre>-subproject.sh`), en las Fases 3 y 4.

### QA Process Engineer — `subagente` (`agents/qa-process-engineer.md`)

Foco al revisar un profile nuevo o modificado:

- Consistencia entre `profiles/index.md`, `general/profile-detection.md` (detección en tiempo de ejecución) y los acoples de `process/roles-invocation.md` / `general/`.
- Verificabilidad de la heurística de detección (sin ambigüedad de prioridad, sin falsos positivos evidentes).
- Casos borde: ¿el overlay se activa sobre directorios no previstos? ¿el profile raíz colisiona con otro?
- Vocabulario canónico: el glosario del profile concretiza — no contradice — el vocabulario abstracto de `methodology/vocabulary.md`.

### Process Improvement Analyst — `subagente` (`agents/process-improvement-analyst.md`)

Foco al revisar un profile nuevo o modificado:

- ¿El profile agrega valor real o es fragmentación innecesaria?
- ¿Las fases adaptadas agregan ceremonia sin cubrir un gap real?
- ¿Los archivos propuestos podrían vivir en `general/` o como extensión de un profile existente?

## Subagentes por fase

| Fase | Subagente | Momento de activación |
|---|---|---|
| 3 Plan-review | `qa-process-engineer` + `process-improvement-analyst` (en paralelo) + `code-reviewer` si el plan toca código (mismo indicador que [`self-applied`](../self-applied/roles.md) § "Code Reviewer"; p. ej. un `bootstrap/init-<nombre>-subproject.sh`) | Tras generar el plan inicial, antes de pedir OK al dev |
| 4 Cierre (gate) | `qa-process-engineer` (+ `code-reviewer` si el entregable toca código) | Tras completar edición de archivos, antes de declarar Fase 4 lista |
| 7 Pre-ejecución (gate) | `qa-process-engineer` | Antes de `git push` — verifica CHANGELOG, versión bumped, acoples completos |
| 9 Improvement | `process-improvement-analyst` | Al detectar defecto no cazado por ningún rol |
| Incidentes P1/P2 | `process-improvement-analyst` | En análisis raíz del proceso tras incidente en producción |
