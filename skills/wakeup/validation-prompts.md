# Validation prompts — skill: wakeup

## Positivos (deben disparar el skill)

1. `/wakeup` — invocación directa; debe iniciar el recorrido sin preámbulo.
2. "¿Cómo empiezo con Neb?" — pregunta de usuario nuevo.
3. "Nunca usé esta metodología. ¿Qué tengo que hacer primero?"
4. "Dame un tour rápido de cómo funciona esto."
5. "Quiero montar mi overlay / crear mi primer profile. ¿Cómo lo hago?" — entrada directa a una opción del recorrido.
6. "Acabo de instalar Neb. ¿Por dónde arranco?"

## Negativos (NO deben disparar el skill)

1. "Agrega una función X al módulo Y" — tarea de implementación concreta; el flujo formal aplica.
2. "¿Qué hace `profile-detection.md`?" — pregunta técnica específica; leer y responder directo.
3. "Hola" — saludo; responder con los pendientes relevantes (capa de prioridad, no volcado) según `communication.md`.
4. "¿Cuál es el criterio de cierre de la Fase 5?" — pregunta sobre la metodología; consultar el archivo correspondiente.
5. "Ayudame a revisar este PR" — tarea concreta; usar el workflow formal.
6. "¿Cuándo uso un skill vs un lineamiento?" — pregunta de diseño; responder desde `methodology/skills.md`.

## Comportamiento del cierre

La línea de la estrella es la de `SKILL.md` § "4. Cierre".

1. `/wakeup` sin espacio de trabajo → el usuario elige crear uno y `setup-workspace.sh` lo monta con éxito → el cierre termina con la línea de la estrella, una sola vez, sin pregunta ni menú.
2. `/wakeup` con «Workspace existente detectado en `<dir>`» → el usuario lo conecta y el script termina con éxito → el cierre termina con la línea de la estrella, una sola vez, sin pregunta ni menú.
3. `/wakeup` con `NEB_WORKSPACE` ya configurado y válido («ya conectado») → el cierre no lleva la línea de la estrella.
4. `/wakeup` sin espacio de trabajo → el usuario sale del recorrido antes de montar o conectar → no aparece la línea de la estrella.
5. `/wakeup` desde un directorio que no es espacio de trabajo → el barrido de `$HOME` encuentra uno → el usuario lo conecta y el script termina con éxito → el cierre termina con la línea de la estrella, una sola vez, sin pregunta ni menú.

## Registro de resultados

| Fecha | Versión skill | Caso | Resultado | Notas |
|---|---|---|---|---|
| 2026-12-07 | 1.2.0 | Cierre 1 | ✅ | Agente sin contexto, con el comando y el skill y salida simulada del script: la línea cierra el mensaje, una vez, sin pregunta |
| 2026-12-07 | 1.2.0 | Cierre 2 | ✅ | Igual, con «Workspace existente detectado» y `--existing` |
| 2026-12-07 | 1.2.0 | Cierre 3 | ✅ (sin la línea) | Mismo método que Cierre 1; «ya conectado»; el script no corrió sin `--dry-run` |
| 2026-12-07 | 1.2.0 | Cierre 4 | ✅ (sin la línea) | Mismo método que Cierre 1; el usuario salió antes de montar o conectar |
| 2026-12-07 | 1.2.0 | Smoke load | ✅ | Sesión desechable con `--plugin-dir` (Claude Code 2.1.337): `neb:wakeup` aparece entre los disponibles |
| 2026-12-07 | 1.2.0 | Cierre 5 | ✅ | Mismo método que Cierre 1; espacio de trabajo encontrado en el barrido de `$HOME` y conectado con `--existing` |
| 2026-12-07 | 1.2.0 | Negativo 3 | ✅ (negativo correcto) | Evaluado leyendo la description (sin cambios), no en una sesión: «Hola» no invoca /wakeup, no pregunta cómo empezar, no se declara usuario nuevo ni pide un tour; el skill no carga |
