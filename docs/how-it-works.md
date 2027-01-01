# Cómo funciona Neb

Documentación técnica para comprender la **mecánica interna** de Neb:
estructura del flujo, componentes y mecanismos. Las **guías de uso** (extender,
montar tu overlay, versionar tu configuración) viven en [user-guide.md](user-guide.md).

---

## Flujo de trabajo

Cada requerimiento sigue un flujo de fases secuenciales:

| Fase | Nombre | Descripción |
|---|---|---|
| 1–3 | Clarificación → Propuesta | El agente extrae requisitos y produce un plan concreto. No avanza a implementación sin aprobación explícita. |
| 4 | Implementación | El agente ejecuta el plan. Ante cualquier desviación, detiene el trabajo y reporta antes de continuar. |
| 5–6 | Validación | Se verifica el cumplimiento de los criterios de aceptación. Un revisor adversarial da visto bueno por dimensión. |
| 7 | Entrega | El cambio se cierra con sus artefactos: registro del requerimiento, confirmación del cambio, versión si aplica. |
| 8 | Documentación | Se completa la documentación pendiente al cerrar el requerimiento. |
| 9 | Mejora | Ciclo de retroalimentación que refina los lineamientos de Neb a partir del uso real. |

### Gate de plan-review

Antes de aprobar un plan de complejidad media o alta, uno o más revisores
independientes lo auditan por dimensiones: proceso, lógica de datos, seguridad
y convenciones de código. Los revisores son subagentes que el agente principal
invoca; sus hallazgos se incorporan al plan antes de pasar a implementación.
El plan que se aprueba lleva una línea `**Plan-review:**` con los revisores y la
fecha, o la exención que autorizó el dev: si falta, el plan no pasa a
implementación. Lleva también una línea `**División:**`: dice si el plan se
reparte en partes de contexto acotado, cada una en un subagente o en una sesión
hija, o por qué no.

---

## Ciclo de estados de un requerimiento

**En progreso** → **En validación** → **Listo para aprobación** → **Cerrado**

En cualquier estado puede adquirir el sufijo **Bloqueado**, que indica que
requiere input externo antes de continuar. El estado se anota en el
registro del requerimiento.

---

## Profiles

Un *profile* encapsula lo que no es universal en un proyecto: comandos de
build, convenciones de commit, proceso de deploy y revisores aplicables.
El núcleo de Neb es agnóstico; los profiles lo concretan para un
tipo de proyecto específico.

### Detección automática

Al iniciar trabajo en un directorio, el agente detecta el profile activo
mediante heurísticas de path y estructura del proyecto. El profile permanece
fijo durante la sesión y cambia únicamente cuando el contexto lo requiere.

### Profiles incluidos en el núcleo

- `self-applied` — la propia Neb (el repo se gobierna con sus propias reglas)
- `profile-authoring` — creación de un profile nuevo
- `skill-authoring` — creación de un skill nuevo
- `research` — investigación multifuente con verificación adversarial

---

## Personalización sin modificar el núcleo

### Overrides personales (`personal/<usuario>.md`, gitignored)

Preferencias de comunicación, atajos y reglas individuales del desarrollador.
Contrato: un override puede *estrechar o agregar* sobre el baseline, pero
**nunca relajarlo**.

El idioma de la conversación y sus perillas principales (variedad, registro,
tratamiento, voseo, extranjerismos) se declaran aparte, en la sección `language`
de tu `config.json` ([`tooling/config.md`](../tooling/config.md) § "Sección language"):
sustituyen el valor por omisión del equipo y ganan sobre lo que diga tu `personal.md`.

### Overrides de equipo (dentro del profile)

Convenciones de commit, estándares de código, definición de done y reglas
de deploy. Aplican a todos los integrantes que utilicen el profile.

---

## Mecanismo de arranque

Neb se instala como **plugin de Claude Code**. Al iniciar cada sesión, un hook
`SessionStart` del plugin inyecta el arranque en el contexto de Claude: las
reglas *always-on* —políticas de comunicación, detección de profile,
transiciones de fase— ensambladas desde `general/startup.md`, más el overlay y
la configuración personal del adoptante. El arranque le pide a Claude tratarlo
con la prioridad de un `CLAUDE.md` de proyecto. Claude lo sigue porque lo lee;
la plataforma no lo impone. El resto del contenido se carga on-demand según lo
que el contexto requiera.

La plataforma topa cada salida de hook en 10,000 caracteres; arriba de eso, Claude
solo ve un adelanto. Por eso el plugin registra 12 entradas `SessionStart` para cada
evento (al iniciar, tras `/clear` y al compactar), más dos al iniciar y tras `/clear`: una corre la migración
guiada (desde 7.5.0) y otra pone al día en segundo plano el clon del espacio de trabajo (desde 8.18.0). El arranque sale en tantas partes como
necesite, hasta 12, cada una con la cabecera «parte k de n · huella»; las entradas
que sobran no emiten nada. Un gate del pre-push bloquea publicar un núcleo que no
quepa.

Los proyectos cliente **no** necesitan importar el núcleo en su
`CLAUDE.md`: el hook inyecta el arranque en toda sesión, de modo que un
`CLAUDE.md` de proyecto conserva solo sus imports de profile y su contenido
propio. El marcador `<!-- neb: skip -->` en el `CLAUDE.md` de un proyecto
desactiva la inyección para ese repo.

Dos variables fijan los paths del entorno: `NEB_HOME` (el checkout de neb; con solo
el plugin no se establece, porque el plugin resuelve su propio directorio) y `NEB_WORKSPACE` (la raíz del espacio de trabajo, donde
viven el overlay y `personal/`). Cómo establecerlas: [user-guide](user-guide.md) § "Configurar el entorno".

Lo que Neb guarda en tu máquina —pendientes, bitácora, la brújula `compas.md`, planes
aprobados en caída y su configuración (`config.json`)— vive en su **carpeta de datos**,
`~/.neb` (o la que fijes con `NEB_DATA`), aparte del dir de configuración de Claude Code:
así no depende de Claude Code y se puede llevar a otra herramienta. Detalle en
[`tooling/config.md`](../tooling/config.md).

---

## Artefactos del flujo

| Artefacto | Ubicación | Versionado |
|---|---|---|
| Change MD (registro del requerimiento) | `<proyecto>/changes/<fecha>-<nombre>.md` | Sí, en el repo del proyecto |
| Plan aprobado (media/alta) | `<proyecto>/changes/plans/<fecha>-<nombre>.md` | Sí, en el repo del proyecto, junto a su Change MD |
| Pendientes | `neb.db`, en la carpeta de datos de Neb (`~/.neb`) | No (seguimiento cross-sesión) |
| Bitácora de relevo | `neb.db`, en la carpeta de datos (local) | No (trabajos a medias, para retomarlos en esta máquina) |

Cada registro del requerimiento documenta: contexto y objetivo, decisiones tomadas,
plan de pruebas (en media/alta, solo su resultado: lo define el plan aprobado),
historial de estados y estado final. Constituye el rastro
auditable de qué se realizó y por qué.

---

## Carácter auto-aplicado

El repo de Neb se rige por sus propias reglas. Cualquier modificación a
Neb es un requerimiento que sigue el flujo de Neb: fases, gate de
plan-review, artefactos y versionado. La excepción es la puesta al día con cada
versión de Claude Code, que corrige hechos y código sin supervisión, con sus propios
controles, y no cambia reglas ([`platform-adaptation.md`](../profiles/self-applied/platform-adaptation.md)).
El historial de registros del requerimiento del repo documenta cómo se tomó
cada decisión de diseño.

---

## Referencias

- [`methodology/promises.md`](../methodology/promises.md) — las promesas de Neb con criterios verificables
- [`process/`](../process/) — detalle de cada fase y sus gates
- [`profiles/index.md`](../profiles/index.md) — catálogo de profiles y heurística de detección
- [`workflow/index.md`](../workflow/index.md) — ubicación y nomenclatura de los artefactos
