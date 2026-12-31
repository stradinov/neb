# Compact instructions

Al compactar una sesión de Neb, el resumen conserva con su valor literal:

- el REQ activo: su `active_<proyecto>_<slug>.md`, su Change MD, la fase y el estado;
- cada OK del dev a un plan o a un gate (qué aprobó), el modo de operación y lo que sigue esperando OK;
- las decisiones del dev, con su motivo.

## Tras compactar

- El detalle se recupera del `active_*.md` y del Change MD del REQ; del transcript, solo con búsquedas puntuales, nunca leyéndolo completo.
- Un OK que el resumen no registra no se da por dado: se vuelve a pedir.
- Con un REQ activo, Claude vuelve a leer el archivo de la fase en curso (`process/`) y, en un modo de operación distinto de `normal`, [`operation-modes.md`](operation-modes.md), antes de su siguiente acción en esa fase.

Hoy lo cumple la compactación de Claude Code: esta sección le llega con el arranque (supuesto R22 de [`platform-assumptions.md`](../methodology/platform-assumptions.md)), y el tope de contexto que la dispara lo fija la plataforma (`auto`), o `autoCompactWindow` si el dev fija uno (supuesto R23).
