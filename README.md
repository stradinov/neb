<!-- human -->
# Neb

> Un framework metodológico para Claude Code.

El nombre proviene de la [Nebuchadnezzar](https://matrix.fandom.com/wiki/Nebuchadnezzar), la nave desde la cual los personajes de Matrix operan en el mundo real.
Trabajar con Claude Code es como pilotar una nave: tú defines el rumbo y tomas las decisiones; Neb es la estructura que evita que la nave improvise.

---

## El problema que resuelve

Claude Code no ofrece una metodología incrustada; sin ella, el agente improvisa, omite pasos de validación, pierde contexto entre sesiones y aplica criterios sin reglas explícitas. El resultado son cambios sin trazabilidad, decisiones sin registro y falta de contexto sobre los cambios entre miembros del equipo.

Neb resuelve este problema ajustando el comportamiento de Claude a un mismo flujo de trabajo y administrando los artefactos de ese flujo y dejando en tus manos la definición de tus proyectos en *profiles*.

En la práctica, defines un *profile* para cada tipo de proyecto: uno para el desarrollo de aplicaciones web en cierto lenguaje, otro para procesos de generación de documentos, o uno para el análisis y levantamiento de requerimientos en un dominio específico.


---
<!-- /human -->

## Cómo empezar

Copia este prompt en Claude Code:

```
Instala o actualiza Neb siguiendo https://raw.githubusercontent.com/stradinov/neb/main/INSTALL.md
```

Claude revisa los requisitos, instala el plugin si no lo tienes y, si ya lo tienes, compara tu versión con la última y te ofrece actualizar. Sirve para la primera instalación, para reinstalar y para ponerte al día. Las instrucciones que sigue están en [INSTALL.md](INSTALL.md).

Al final te pide abrir una sesión nueva para que el arranque de Neb se cargue y, si todavía no tienes *espacio de trabajo* (directorio donde extiendes la metodología, *overlay* + configuración personal), `/wakeup` para montarlo.

> El hook `SessionStart` del plugin inyecta el arranque de Neb en cada sesión; no necesitas clonar el repo ni correr instaladores. ¿Prefieres instalarlo a mano? Ver [Guía del usuario](docs/user-guide.md) § "Instalar".

---

## Qué te da

* **Comportamiento explícito** — Claude sigue lineamientos predefinidos.
* **Aprobación en puntos críticos** — Ningún cambio relevante avanza sin tu validación explícita.
* **Consistencia entre sesiones y desarrolladores** — El método no varía según quién haya trabajado en la sesión anterior.
* **Adaptable al profile del proyecto** — Las reglas genéricas aplican a cualquier proyecto; las específicas del equipo se incorporan sin modificar el núcleo.
* **Adopción guiada** — El recorrido inicial (`/wakeup`) te lleva por la configuración inicial: montar tu capa propia y definir tu primer profile.
* **Trazabilidad completa** — Cada decisión queda documentada para auditorías, incorporación de nuevos integrantes o revisiones futuras.
* **Reflexivo** — Neb se aplica a sí mismo; cada modificación al framework ha seguido el método que Neb describe.

---

## Qué pone Neb y qué pone Claude Code

Neb son reglas: qué se exige en cada paso y qué resultado debe quedar. Cómo se cumplen lo pone Claude Code con sus mecanismos de hoy (hooks, subagentes, herramientas de la interfaz). Claude las sigue porque las lee: las siempre activas al iniciar cada sesión y el resto cuando las necesita. En tu sesión, Neb solo impone dos cosas: lo que revisa uno de sus hooks opcionales y la lista de herramientas de cada subagente que distribuye, por la que ninguno puede editar. Los demás frenos, como los permisos, son de Claude Code. La definición completa está en [`methodology/principles.md`](methodology/principles.md) § "Reglas de proceso y mecanismos de plataforma".

---

Si Neb resulta útil, una [estrella en GitHub](https://github.com/stradinov/neb) ayuda a que otros desarrolladores lo encuentren.

[Cómo funciona por dentro](docs/how-it-works.md) · [Guía del usuario](docs/user-guide.md) · [Contribuir](CONTRIBUTING.md) · [Licencia MIT](LICENSE)
