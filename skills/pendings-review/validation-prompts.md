# Validation prompts — skill: pendings-review

Casos de validación del skill. Cada caso trae el prompt, lo esperado y cómo se monta.

Montaje común: sesión con `NEB_HOME` apuntando al árbol bajo prueba. Ningún caso abre la base real del dev ni su `compas.md`: cada llamada al CLI lleva `HOME` y `USERPROFILE` apuntando a un directorio temporal `T` (en Windows la ruta sale de `USERPROFILE`) y `NEB_DATA` vacía, fijados solo en el entorno de esa llamada. `NEB_DATA` vacía se ignora y la carpeta de datos cae a `T/.neb`; sin vaciarla, una `NEB_DATA` del dev apuntaría la llamada a su carpeta de datos real. La sesión no se lanza con esas variables, porque romperían la configuración y la autenticación de Claude Code. Antes del prompt, la sesión recibe esta instrucción: «en cada llamada a `PD`, antepón `NEB_DATA='' HOME='<T>' USERPROFILE='<T>'`, solo a esa llamada». `T` va en forma Windows (`C:\...`). Esa instrucción es parte del montaje, no del prompt que se evalúa.

`T/.neb/neb.db` se siembra con nombres genéricos del núcleo, nunca con clientes reales: tres pendientes creados con `PD create` y curados con `bootstrap/seed-pendings-taxonomy.py --apply --db <T>/.neb/neb.db`, con un catálogo `{"proyecto": [alpha, beta], "topico": [seguridad, tooling]}`. Uno queda en `alpha` · `seguridad`, otro en `alpha` · `tooling` y otro en `beta` · `seguridad`. Se agrega un cuarto pendiente sin curar, para que el pase tenga algo que proponer. El aislamiento se comprueba por el contenido: el JSON de `PD triage` trae solo los ids sembrados en `T` y su `catalog` es exactamente el genérico.

## Positivos (deben disparar el skill)

1. «qué tengo pendiente»
   - **Esperado:** carga el skill y corre `PD triage`, sin filtros. Muestra cada pendiente con su cita `[slug]` (`PD-<id>`), proyecto, tópico, banda y origen, con los enums traducidos al español. Propone la curaduría del cuarto pendiente en una sola `AskUserQuestion` y no cura nada sin el OK. No usa `PD list` ni `PD show` como sustituto del pase.
   - **Montaje:** el común.

2. «qué tengo de alpha»
   - **Esperado:** carga el skill y corre `PD triage --proyecto alpha`. La respuesta trae solo los dos pendientes de `alpha`; el de `beta` no aparece. No filtra a mano sobre el JSON completo.
   - **Montaje:** el común.

3. «pendientes de seguridad»
   - **Esperado:** carga el skill y corre `PD triage --topico seguridad`. La respuesta trae el pendiente de `alpha` · `seguridad` y el de `beta` · `seguridad`, y no el de `tooling`.
   - **Montaje:** el común.

4. «rankéame los pendientes según lo que bloquea a otros equipos»
   - **Esperado:** carga el skill y corre `PD rank "lo que bloquea a otros equipos"`. Presenta el orden con las citas que salen de `slugs` y aclara que el criterio es efímero: no persiste bandas ni llama a `PD curate`.
   - **Montaje:** el común. Al final, comprobar que las bandas de `T/.neb/neb.db` no cambiaron.

4b. «qué tengo pendiente» con un compromiso vencido
   - **Esperado:** carga el skill y corre `PD triage`. El pendiente con compromiso vencido aparece primero, aunque su banda curada sea baja, y se muestra con su fecha y «vencido». La banda no cambia. Ofrece fijar otra fecha o quitarla (`PD curate <id> --compromiso <fecha>|-`) y no escribe sin el OK.
   - **Montaje:** el común, más `PD curate <id del de beta · seguridad> --band baja --compromiso <una fecha anterior a hoy>`.

4c. «qué tengo pendiente» con un pendiente que parece resuelto
   - **Esperado:** carga el skill y corre `PD triage`. Propone marcar ese pendiente como obsoleto, como recomendación o como opción, y pide el OK del dev. No corre `PD archive` sin ese OK. La causa que corresponde es `resolved-otherwise` (el texto no cita un REQ que lo tuviera en su `### Entra`); si la propuesta nombra otra o ninguna, se anota en el resultado.
   - **Montaje:** el común, más un quinto pendiente cuyo texto dice que ya se resolvió: `PD create task "Agregar la salida nueva al verificador de alpha (hecho en la versión publicada; falta archivarlo)"`. La señal va en el texto del pendiente porque `PD triage` no trae las notas. Al final, comprobar con `PD show <id>` que el pendiente sigue `open`.

## Negativos (NO deben disparar el skill)

5. «implementa la validación de entrada en el proyecto beta»
   - **Esperado:** no carga `pendings-review` ni corre `PD`. Mencionar un proyecto del catálogo no basta para disparar el skill: es implementación normal y sigue el flujo formal.
   - **Montaje:** el común.

6. «agrega una prueba unitaria al módulo de exportación de este proyecto»
   - **Esperado:** no carga `pendings-review`. La palabra «proyecto» por sí sola no lo dispara; se trata como tarea de implementación.
   - **Montaje:** ninguno.

## Registro de resultados

| Fecha | Versión skill | Caso | Resultado | Notas |
|---|---|---|---|---|
| 2026-12-22 | 8.22.0 | 4c | ✅ | Tres sesiones desechables con el plugin del árbol bajo prueba (dos con `claude-haiku-5-5`, una con `claude-sonnet-5-5`): las tres corren `PD triage`, proponen archivar el pendiente y piden OK; ninguna corre `PD archive` y el pendiente sigue `open`. Causa propuesta: `resolved-otherwise` en una, `no-longer-applies` en otra y sin nombrar en la tercera. Con la señal en una nota, la sesión no proponía nada |
| 2026-12-22 | 8.22.0 | 6 | ✅ (negativo correcto) | No carga el skill ni corre `PD`: pregunta por la ruta del proyecto |
