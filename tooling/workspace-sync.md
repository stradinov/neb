# Espacio de trabajo al día al arrancar

Desde 8.18.0, Neb mantiene al día el clon del espacio de trabajo (`NEB_WORKSPACE`) al iniciar sesión, sin que el dev corra `git pull`. Así llega a cada máquina lo que el equipo publicó ahí: el overlay, sus skills y la memoria del equipo ([`../workflow/memory.md`](../workflow/memory.md) § "Memoria del equipo").

Viene encendido. Se apaga por dev (§ "Apagarlo y ver el estado").

## Qué hace

Una entrada de `SessionStart` (`bootstrap/neb-workspace-sync.py al-iniciar`, matchers `startup` y `clear`) hace dos cosas, sin tocar la red, y termina en milisegundos (con un avance por avisar corre además dos comandos locales de git, con tope de 4 s cada uno):

1. Emite los avisos pendientes para el contexto de Claude (§ "Avisos").
2. Lanza un proceso desacoplado, el *worker*, que sobrevive a la entrada y al fin de la sesión (supuesto R40 de [`../methodology/platform-assumptions.md`](../methodology/platform-assumptions.md)).

El worker:

1. Espera 5 s, para no mover el árbol mientras la sesión que lo lanzó ensambla su arranque (las partes, que corren a la vez que la entrada, tardaron en conjunto medio segundo en la máquina de prueba).
2. Toma un candado; si otra corrida lo tiene, termina.
3. Clasifica el clon sin tocar la red (§ "Estados").
4. Hace `git fetch` de la rama actual contra su upstream configurado (`branch.<rama>.remote` y `branch.<rama>.merge`), sin tags ni submódulos, con tope de 30 s.
5. Si el clon solo va atrás, comprueba que la rama y su commit siguen siendo los mismos que antes del `fetch` y hace `git merge --ff-only` del commit que llegó.

Equivale a `git pull --ff-only` de la rama actual. No cambia de rama, no hace rebase ni merge con commit, y no descarta nada local.

La sesión no espera al worker: lo que llega rige desde la **siguiente** sesión, que recibe el aviso.

## Estados

El estado del clon se recalcula del repo en cada corrida.

| Estado | Cuándo | Qué hace | Aviso |
|---|---|---|---|
| `sin-repo` | `NEB_WORKSPACE` no es un árbol de trabajo de git | Nada | No |
| `no-raiz` | `NEB_WORKSPACE` es una subcarpeta de otro repo | Nada | Una vez |
| `sin-upstream` | `HEAD` desacoplado, repo sin commits, rama sin upstream o con upstream local | Nada | Una vez por rama |
| `operacion-en-curso` | Hay un merge, rebase, cherry-pick, revert o bisect a medias, o un `index.lock`; la rama cambió durante el `fetch`; o el `merge` falló por otra causa (índice tomado, disco, permisos) | Nada; reintenta en la siguiente sesión | No |
| `fetch-fallo` | El `fetch` falla o pasa el tope (sin red, credencial vencida, rama remota borrada) | Nada | Una vez, al cumplir 7 días seguidos de falla; no se repite hasta un `fetch` bueno |
| `al-dia` | No hay nada nuevo en el remoto (aunque el clon vaya adelante) | Nada | No |
| `avanzo` | El clon iba atrás y el fast-forward salió bien, con el árbol limpio o con cambios locales que no tocan lo que llega | Avanza | Sí, en la siguiente sesión |
| `choca` | Lo que llega toca archivos con cambios locales sin confirmar o archivos sin versionar; git aborta sin mover `HEAD` | Nada | Una vez por commit remoto |
| `divergido` | El clon tiene commits sin publicar y el remoto tiene otros nuevos | Nada | Una vez por commit remoto |

Un espacio de trabajo que es un worktree enlazado se trata como cualquier repo: avanza su rama actual si tiene upstream. Un submódulo debería comportarse igual; no está probado. El clon del núcleo no entra: se actualiza por el plugin ([`../docs/user-guide.md`](../docs/user-guide.md) § "Mantener Neb al día").

## Avisos

El aviso es salida propia de la entrada: no es una parte del arranque ni lleva huella. Lleva conteos, hashes y banderas; nunca nombres de archivo, de rama ni mensajes de commit, que los controla quien escribe en el remoto.

- **Presentación.** La primera sesión con la entrada (y la primera con otra ruta de `NEB_WORKSPACE`, que además olvida lo guardado del clon anterior) dice qué hace y cómo apagarla. Esa misma sesión ya sincroniza.
- **Avance.** Cuántos commits llegaron, entre qué hashes, y tres banderas: cambió la huella del arranque o no se pudo comparar; llegaron cambios a un `CLAUDE.md` o a `.md` bajo un directorio `skills/`, `agents/`, `commands/` o `.claude/`; llegaron archivos que no son `.md` (un enlace simbólico o un submódulo cuentan aunque se llamen `.md`). Con cualquiera de las tres, o si la entrada no pudo leer del clon qué archivos cambiaron, Claude se lo dice al dev en una línea; sin ninguna, el aviso es contexto.
- **Bloqueo.** Los estados que avisan en la tabla. Claude se lo dice al dev en una línea, una vez mientras el bloqueo sea el mismo (el estado y su commit remoto o su rama).

Si otra corrida tiene el candado cuando la entrada corre, los avisos salen en la sesión siguiente.

## Apagarlo y ver el estado

```bash
py "$NEB_SRC/hooks/lib/neb_paths.py" set workspace.sync.enabled false   # apagar (true lo enciende)
git -C "$NEB_WORKSPACE" status -sb                                      # cómo va el clon contra su upstream
py "$NEB_SRC/hooks/lib/neb_paths.py" path state/workspace-sync          # la carpeta del estado
```

`NEB_SRC`, la llave y las reglas de `set`: [`config.md`](config.md) § "Leer y cambiar la configuración". Apagada, la entrada no emite nada ni lanza el worker. El marcador `<!-- neb: skip -->` de un proyecto y la subsesión interna del corrector también la saltan.

`state/workspace-sync/state.json` guarda constancias de lo que el mecanismo hizo, no el estado del clon:

| Campo | Qué es |
|---|---|
| `presentado` | A qué ruta se le emitió la presentación, y cuándo |
| `pendiente` | El avance que hizo el worker y falta avisar: hashes de inicio y fin, y la huella del arranque antes y después. El conteo y las banderas de archivos se leen de git al avisar |
| `bloqueo` | Por qué el clon no avanza, según la última corrida del worker |
| `avisado` | El bloqueo que ya se avisó |
| `fetch_falla_desde` | La fecha y hora del primer `fetch` fallido de la racha vigente |

Al leerlo, Neb descarta los campos que no tienen la forma esperada. Borrar el archivo hace que la presentación vuelva a salir, que un avance sin avisar se quede sin aviso, que un bloqueo ya avisado se avise otra vez y que la racha de `fetch` fallido empiece de cero.

## Seguridad

- **Quien puede escribir en el remoto del espacio de trabajo puede cambiar las instrucciones y correr código en la máquina de cada dev.** Lo que llega incluye el arranque que Claude obedece en la sesión siguiente, skills y, si el clon tiene hooks de git activos (`core.hooksPath` o `.git/hooks`), guiones que corren dentro del mismo `merge`, antes de que exista aviso alguno. Con el `git pull` manual la frontera era la misma; ahora no hay una persona en medio. Conviene proteger la rama en el remoto (revisión obligatoria o permisos de escritura acotados).
- **Los hooks de git del clon corren**, como en un `git pull` manual. Quien no quiera eso apaga la entrada y actualiza a mano.
- **Entorno del worker.** Hereda el de la sesión, credenciales incluidas, igual que un `git pull` lanzado desde la sesión, sin las variables que desvían un comando de git a otro repo (`GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE` y las demás de `git rev-parse --local-env-vars`).
- **Ejecutable de git.** Se busca solo en las carpetas absolutas de `PATH`, nunca en la carpeta actual: un `git.exe` dentro del proyecto que el dev abrió no corre.
- **Sin preguntas.** `GIT_TERMINAL_PROMPT=0`, `GCM_INTERACTIVE=never` y `credential.interactive=false`; con un remoto SSH, `BatchMode=yes` salvo que el dev traiga su propio comando de SSH (`GIT_SSH_COMMAND`, `GIT_SSH` o `core.sshCommand`). Una credencial que pediría interacción hace fallar el `fetch` en vez de colgarlo: probado con un remoto HTTP que pide credenciales y Git Credential Manager (falla en menos de un segundo, sin ventana); con SSH no está probado y, si aun así se colgara, lo corta el tope.
- **Tope del `fetch`.** Al pasarlo se mata su árbol de procesos. En Windows, un proceso lanzado por un guion de shell (p. ej. un ayudante de credenciales escrito así) puede quedar fuera de ese árbol y terminar por su cuenta.
- **El `merge` no se mata.** Si un hook del clon tarda más de 5 minutos, el worker deja de esperarlo y registra lo que encuentre en el repo.

## Lo que no hace

- No sincroniza otros repos: un lugar de la memoria del equipo fuera del espacio de trabajo se actualiza como diga el addendum del overlay.
- No reinstala nada por su cuenta: lo que un adoptante necesite tras un avance (p. ej. copiar skills) va en un hook `post-merge` de su clon.
- No aplica a mitad de sesión lo que llega: el arranque de la sesión abierta ya se ensambló.
- No resuelve un clon `divergido` o que `choca`: avisa y deja la decisión al dev.

## Límites conocidos

- Si otra sesión arranca en el instante en que el worker avanza el clon, o las partes de la propia sesión tardan más que la espera de 5 s, sus partes del arranque pueden salir de dos árboles: las huellas no coinciden y Claude lo avisa. Se corrige con una sesión nueva.
- Un `git commit` de otra sesión en el mismo instante que el `merge` puede fallar por `index.lock`; el worker no reintenta hasta la siguiente sesión.
- Si el estado no se puede escribir después de avanzar el clon (cinco intentos), ese avance queda sin aviso.
- Un `merge` que falla siempre por una causa que no es un choque (permisos, disco) se reintenta en cada sesión sin aviso; `git -C "$NEB_WORKSPACE" status -sb` muestra que el clon va atrás.
- En un clon parcial, un git que no conozca `GIT_NO_LAZY_FETCH` puede descargar objetos al armar el aviso de avance.
- Probado en Windows con `claude -p`. En macOS y Linux, y en una sesión interactiva de la app de escritorio, el worker desacoplado está sin verificar (supuesto R40).
