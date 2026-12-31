# Definición de done

Criterios que determinan cuándo un **requerimiento** está terminado. Lo que se termina es el requerimiento (la unidad de trabajo); las condiciones se verifican sobre su **registro** —el Change MD que lo registra (relación 1↔1, también cross-repo: un único MD en el repo central; ver [`../workflow/traceability.md`](../workflow/traceability.md))—. Son **condiciones** (qué debe cumplirse), no pasos — el gate que las verifica vive en [`../process/delivery.md`](../process/delivery.md) § "Cierre del requerimiento".

> **Punto de customización**: un adoptante puede estrechar o ampliar estos criterios para su contexto (p. ej. exigir cobertura de tests, aprobación de QA, o checklist de accesibilidad) declarándolo en su `profiles/<profile>/` o `personal/<usuario>.md`. No puede relajar los obligatorios del baseline.

## Obligatorios (bloquean el cierre)

- [ ] **Plan de pruebas completado** — según complejidad, verificado en el registro del requerimiento (Change MD):
  - **Media/alta**: tabla `### Resultado` del [`change.md.template`](../templates/change.md.template) sin ❌. Un ❌ se resuelve con fix + revalidar o con la aceptación del dev («Fila aceptada sin cumplir», abajo).
  - **Baja**: checklist `- [x]` del Plan de pruebas suficiente; un ítem aceptado sin cumplir queda `- [ ]` con la anotación de «Fila aceptada sin cumplir».
  - **Validación implícita** (sin artefactos, ver [`../process/delivery.md`](../process/delivery.md) § "Validación"): se omite la tabla; cierre por confirmación inline del dev, que es un flujo que solo el dev puede validar: con la clave `closure` cubierta por un modo de operación, el REQ conserva su estado ([`../general/operation-modes.md`](../general/operation-modes.md) § "Claves").
  - **Fila aceptada sin cumplir**: el dev puede entregar y cerrar con una fila del plan de pruebas que no cumple si la pregunta que lo autoriza dice qué fila es, si es `[crítico]`, qué se midió contra qué criterio y que la alternativa es corregir y revalidar. La fila queda en ⚠️ con el dato medido, la fecha del OK y el pendiente que la sigue, o «no admite corrección».
    - El criterio de un flujo no se cambia después de su primera medición: ✅ es solo lo que cumple ese criterio. Un flujo que cambia después entra como fila `(agregada)`, y la fila original conserva su resultado.
    - La aceptación no alcanza un flujo sin medir (cerrar sin evidencia de la entrega final sigue § "Confirmación post-entrega", punto 2) ni un gate, y cede ante la regla más estricta de un profile.
- [ ] **Flujos críticos** — si el riesgo de regresión es `medio`/`alto` (ver [`../process/planning.md`](../process/planning.md) § "Riesgo de regresión"): la tabla `### Resultado` incluye ≥1 fila con prefijo `[crítico]` (en media/alta, copiado del plan de pruebas del plan aprobado) y todas las filas `[crítico]` están en ✅ o en ⚠️ por aceptación del dev. Un `[crítico]` con ❌ bloquea el cierre.
- [ ] **Validación superada** — usuario o Claude confirmó (o cliente aprobó, según profile). Claude registra fecha.
- [ ] **Sin tareas abiertas** — todas en `completed`, ninguna `in_progress`.

## Checkpoint (no bloquea)

**"Pendiente de entrega"** — la sección del `active_<proyecto>_<slug>.md` del REQ (ver [`../workflow/memory.md`](../workflow/memory.md)). Si tiene ítems, el cierre los notifica y espera decisión: resolver antes de cerrar, o cerrar igual.

## Confirmación post-entrega (no bloquea, salvo complejidad alta)

El OK del dev a la pregunta de cierre con evidencia de la entrega final ([`../process/delivery.md`](../process/delivery.md) § "Cierre del requerimiento", paso 4) cuenta como la señal del punto 1 y como la confirmación explícita del punto 3. En profiles donde prueba = producción (como `self-applied`), la evidencia de su validación ya es la de la entrega final.

1. **Señal positiva del dev** — agradecimiento o reconocimiento explícito. Si hay varios requerimientos en paralelo, Claude infiere por contexto.
2. **Seguimiento diferido** — si el dev decide cerrar sin evidencia de que la entrega final funciona (Claude no pudo medirla y el dev no la confirmó), Claude cierra con su OK y da de alta un pendiente en `neb.db` ([`../workflow/pendings.md`](../workflow/pendings.md)): «Confirmar que <req> está aprobado en la entrega final — validado <fecha>». El pendiente persiste hasta que el dev confirma la aprobación explícitamente; no se auto-elimina por paso del tiempo.
3. **Excepción (complejidad alta, 7+ elementos / arquitectura / regresión alta)** — solicitar confirmación explícita antes de cerrar, con la evidencia de la entrega a la vista: el OK que autorizó la entrega no la cubre. No aplica el seguimiento diferido. En un modo de operación que cubre la clave `closure`, esa confirmación la da el OK del plan, con la evidencia medida ([`../general/operation-modes.md`](../general/operation-modes.md) § "Claves").
