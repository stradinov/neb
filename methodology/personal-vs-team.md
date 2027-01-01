# Personal vs equipo

## Punto de extensión

Este archivo define el contrato de customización de Neb (característica «Personalizable», [principles.md](principles.md) § "Características"). Para adaptar defaults y reglas a tu contexto sin forkear el núcleo, crea `personal/<usuario>.md` a partir de [`templates/personal.md.template`](../templates/personal.md.template).

Pasos:

1. Guárdalo en `personal/` de tu espacio de trabajo con tu nombre de usuario del sistema (`/wakeup` lo crea así): se carga con el arranque, sin importarlo — ver § "Orden de carga".
2. Cada override en `personal/<usuario>.md` estrecha o agrega sobre `general/`; nunca lo relaja — ver § "Regla central".
3. Puntos de customización preconfigurados —con bloque listo; subconjunto materializado de [principles.md](principles.md) § "Puntos de customización"—: [coding-standards.md](coding-standards.md), [git-conventions.md](git-conventions.md), [done-criteria.md](done-criteria.md), [communication.md](../general/communication.md) § "Idioma", [correspondence.md](../general/correspondence.md), [`../workflow/memory.md`](../workflow/memory.md) § "Memoria del equipo" (la declara solo el overlay del adoptante; lo personal solo la estrecha o agrega).

Criterio verificable: un override en `personal/<usuario>.md` cambia un comportamiento sin editar ningún archivo bajo `general/` ni `methodology/`. La memoria del equipo se comprueba en el overlay: su addendum la declara sin editar el núcleo.

## Regla central

> Las reglas de `general/` son **baseline del equipo**. Un override personal puede **estrechar** o **agregar**, **nunca relajar**.

| Caso | ¿Permitido? |
|------|-------------|
| Personal: "siempre commit con `--signoff`" | ✅ Estrecha |
| Personal: "agrega revisión de accesibilidad antes de validación" | ✅ Agrega |
| Personal: "no necesito plan de pruebas en complejidad baja" | ❌ Relaja |
| Personal: "puedo usar `--no-verify` si el hook molesta" | ❌ Relaja |

Declarar un **modo de operación** ([`../general/operation-modes.md`](../general/operation-modes.md)) no es un override: es activar una excepción que el núcleo define, con sus límites. Lo que el modo cubre lo autoriza el OK explícito del dev al plan de cada requerimiento, no la declaración; un override sigue sin poder relajar un gate. El OK que una regla personal agrega lo cubre ese OK al plan en modo desatendido, salvo la regla que diga «también en modo desatendido» o que el dev lo diga en el prompt ([`../general/operation-modes.md`](../general/operation-modes.md) § "Configuración", «Reglas personales»): no relaja el baseline ni es una contradicción de § "Detección de contradicciones".

## Puntos de customización vs reglas de proceso

La "Regla central" (estrechar/agregar/nunca relajar) gobierna las **reglas de proceso** — las que tienen un eje de severidad (gates, plan de pruebas, firma de commits, revisión). Un **punto de customización** (idioma/variedad/registro, formato de salida, alias) no tiene eje de severidad: el override lo **sustituye**, no lo estrecha. Los datos que una regla consume —restricciones del cliente de correo, fichas de destinatarios— se **agregan**: alimentan la regla sin sustituirla ni relajarla.

| Tipo | Override personal | Ejemplos |
|------|-------------------|----------|
| **Regla de proceso** (tiene eje de severidad) | Estrecha o agrega, **nunca relaja** | gates, plan de pruebas, firma de commits, revisión |
| **Punto de customización** (sin eje de severidad) | **Sustituye** el default | idioma/variedad/registro, formato de salida, alias |

Por eso `permitir_voseo: true` del individuo es legítimo aunque el default del equipo sea no-voseo — sustituye una preferencia, no relaja un control.

El modo de operación tampoco es un punto de customización, aunque el individuo lo declare en `config.json` (sección `operation`): toca reglas de proceso, y por eso lo acotan § "Regla central" y lo que el overlay fija ([`../general/operation-modes.md`](../general/operation-modes.md) § "Configuración").

La memoria del equipo tiene las dos partes ([`../workflow/memory.md`](../workflow/memory.md) § "Memoria del equipo"). Sus lugares son un punto de customización que declara solo el overlay del adoptante: un override personal no los declara ni los sustituye. Cómo la mantiene Claude es regla de proceso: el overlay o lo personal la estrechan o agregan, nunca la relajan.

## Idioma del individuo

Las seis perillas de idioma —`base`, `variedad`, `registro`, `tratamiento`, `permitir_voseo` y `extranjerismos`— se declaran de forma estructurada en la sección `language` de `config.json`, en la carpeta de datos de Neb (convencionalmente `~/.neb`; ver [`../tooling/config.md`](../tooling/config.md) § "Sección language"). Las demás perillas de [`../tooling/redaccion-es.md`](../tooling/redaccion-es.md) (estrictez, dominio, tipografía, estilo…) siguen en prosa en `personal/<usuario>.md` § "Preferencias de comunicación" o en `<proyecto>/.claude/personal.md`.

- **Precedencia**: núcleo → overlay del adoptante → individuo (`language` de `config.json`) → proyecto (`<proyecto>/.claude/personal.md`, solo en ese proyecto). Cada nivel sustituye lo que declara; lo que no declara lo hereda del anterior.
- **Perilla en `null`**: no se declara; rige el overlay o, sin él, el núcleo.
- **La misma perilla en `personal/<usuario>.md` y en `config.json`**: gana `config.json`. Claude recomienda al dev borrarla del `personal/<usuario>.md`, para que no quede una declaración que no rige. En `<proyecto>/.claude/personal.md` es un override de ese proyecto: gana sobre `config.json` y se conserva.
- **Alcance**: la conversación con el dev. La prosa de los `.md` sigue la convención del repo, y la correspondencia a terceros, [`../general/correspondence.md`](../general/correspondence.md) § "Idioma y registro".

## Detección de contradicciones

Si una instrucción del `personal.md` contradice una regla general, Claude avisa antes de aplicarla:

> "Tu personal.md dice X, pero la regla general dice Y. ¿Confirmas que quieres aplicar tu regla personal en este caso?"

Si el conflicto es recurrente, proponer cambio a la regla general (loop de refinamiento) en lugar de mantener el override.

## Orden de carga

El arranque se arma en este orden: el núcleo y, si existen en el espacio de trabajo (`NEB_WORKSPACE`), el overlay del adoptante y `personal/<usuario>.md`. Sus partes pueden llegar en otro orden (supuesto R1 de [platform-assumptions.md](platform-assumptions.md)). Ninguno se importa en el `~/CLAUDE.md` del dev: hoy los inyecta el plugin.

Override solo para un proyecto: `<proyecto>/.claude/personal.md` (ignorada por Git, importado al final del `CLAUDE.md` del proyecto).

## Qué va en el personal

- Atajos personales (alias mentales, formatos de salida).
- Preferencias de comunicación (formato de salida y las perillas de redacción que no van en `config.json`, § "Idioma del individuo"): sustituyen el default del equipo.
- Convenciones individuales (firma de commits, herramientas).
- Notas privadas.

## Qué NO va

- Reglas que beneficiarían al equipo → propongan cambio a `general/`.
- Convenciones de un proyecto → `CLAUDE.md` del proyecto.
- Datos sensibles (credenciales, paths confidenciales).
