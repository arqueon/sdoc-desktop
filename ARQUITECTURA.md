---
styles:
  link: { color: "#60a5fa" }
  blockquote: { borderColor: "#60a5fa" }
---
# Arquitectura propuesta: `sdoc-desktop` como kit portable

> Propuesta v0.1 — 2026-07-19. Documento de trabajo: edítalo directamente
(está abierto en bridge) o coméntalo y lo iteramos.

## Motivación

Hoy la integración de SmallDocs con el escritorio vive repartida en piezas que
se montaron a mano en `casa-cachyos`: wrapper en niri/scripts, unidad systemd,
`.desktop`, mimetypes, helper de imágenes y la convención escrita en tres
configs de agentes. Replicarlo en otra computadora exige recordar ~8 pasos.
Este repo debe convertirse en un **kit instalable e idempotente**: un comando
que deje cualquier máquina Linux (y después macOS) igual que esta.

## Estado actual (v0 — manual)

| Pieza | Instalada en | Gestión |
| --- | --- | --- |
| `sdoc-open.sh` (wrapper headless/bridge) | `~/.config/niri/scripts/` | lnk |
| `sdoc-library.service` | `~/.config/systemd/user/` | lnk + enable manual |
| `sdoc.desktop` + mimetypes | `~/.local/share/applications/` | lnk + xdg-mime manual |
| `sdoc-embed-images.py` | este repo | copia suelta |
| Convención de entrega (agentes) | `CLAUDE.md` / `AGENTS.md` / `GEMINI.md` | pegada a mano, sin versión |

## Diseño objetivo

Un solo CLI (`sdoc-desktop`), Python 3 stdlib (mismo criterio que
`sdoc-embed-images.py`: sin dependencias, un archivo), con subcomandos:

```
sdoc-desktop install     # instala/repara todo (idempotente)
sdoc-desktop status      # qué está instalado, versión de cada pieza
sdoc-desktop doctor      # diagnósticos: agente vivo, puerto, mime, PATH, magick
sdoc-desktop agents      # instala/actualiza la convención en los configs de agentes
sdoc-desktop uninstall   # revierte limpio (conserva ~/.sdocs y el índice)
```

#sdoc-mermaid-3{font-family:'Inter',system-ui,sans-serif;font-size:16px;fill:#e7e5e2;}#sdoc-mermaid-3 .error-icon{fill:#303335;}#sdoc-mermaid-3 .error-text{fill:#cfccca;stroke:#cfccca;}#sdoc-mermaid-3 .edge-thickness-normal{stroke-width:2px;}#sdoc-mermaid-3 .edge-thickness-thick{stroke-width:3.5px;}#sdoc-mermaid-3 .edge-pattern-solid{stroke-dasharray:0;}#sdoc-mermaid-3 .edge-pattern-dashed{stroke-dasharray:3;}#sdoc-mermaid-3 .edge-pattern-dotted{stroke-dasharray:2;}#sdoc-mermaid-3 .marker{fill:#76726e;stroke:#76726e;}#sdoc-mermaid-3 .marker.cross{stroke:#76726e;}#sdoc-mermaid-3 svg{font-family:'Inter',system-ui,sans-serif;font-size:16px;}#sdoc-mermaid-3 .label{font-family:'Inter',system-ui,sans-serif;color:#e7e5e2;}#sdoc-mermaid-3 .cluster-label text{fill:#e7e5e2;}#sdoc-mermaid-3 .cluster-label span,#sdoc-mermaid-3 p{color:#e7e5e2;}#sdoc-mermaid-3 .label text,#sdoc-mermaid-3 span,#sdoc-mermaid-3 p{fill:#e7e5e2;color:#e7e5e2;}#sdoc-mermaid-3 .node rect,#sdoc-mermaid-3 .node circle,#sdoc-mermaid-3 .node ellipse,#sdoc-mermaid-3 .node polygon,#sdoc-mermaid-3 .node path{fill:#303335;stroke:#60a5fa;stroke-width:1px;}#sdoc-mermaid-3 .flowchart-label text{text-anchor:middle;}#sdoc-mermaid-3 .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#sdoc-mermaid-3 .node .label{text-align:center;}#sdoc-mermaid-3 .node.clickable{cursor:pointer;}#sdoc-mermaid-3 .arrowheadPath{fill:#e0e2e5;}#sdoc-mermaid-3 .edgePath .path{stroke:#76726e;stroke-width:2.0px;}#sdoc-mermaid-3 .flowchart-link{stroke:#76726e;fill:none;}#sdoc-mermaid-3 .edgeLabel{background-color:#1f1d1a;text-align:center;}#sdoc-mermaid-3 .edgeLabel rect{opacity:0.5;background-color:#1f1d1a;fill:#1f1d1a;}#sdoc-mermaid-3 .labelBkg{background-color:rgba(31, 29, 26, 0.5);}#sdoc-mermaid-3 .cluster rect{fill:#312e2b;stroke:#80a4d1;stroke-width:1px;}#sdoc-mermaid-3 .cluster text{fill:#e7e5e2;}#sdoc-mermaid-3 .cluster span,#sdoc-mermaid-3 p{color:#e7e5e2;}#sdoc-mermaid-3 div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:'Inter',system-ui,sans-serif;font-size:12px;background:#303335;border:1px solid hsl(204, 0%, 9.8039215686%);border-radius:2px;pointer-events:none;z-index:100;}#sdoc-mermaid-3 .flowchartTitleText{text-anchor:middle;font-size:18px;fill:#e7e5e2;}#sdoc-mermaid-3 :root{--mermaid-font-family:"trebuchet ms",verdana,arial,sans-serif;}sdoc-desktop CLICapa de detecciónSO / init  
systemd · launchdGestor de dotfiles  
lnk presente o noAgentes instalados  
claude · codex · gemini · opencodeExtras  
ImageMagick · compositorInstaladores idempotentessdoc CLI  
installer oficial + upgradeAutostart del library  
systemd user / LaunchAgent /  
XDG autostart fallbackApertura de .md  
sdoc.desktop + xdg-mimeHelpers en PATH  
sdoc-open · sdoc-embed-imagesBloque de convención  
en configs de agentesMarcadores versionados  
sdoc-desktop-local:start v=Ndoctor / statushealth 127.0.0.1:47843unidad activa + enabledmime por defecto

### Decisiones de diseño

1. **Idempotencia sobre instalación**: cada pieza se declara (archivo destino,
contenido, versión) y `install` solo toca lo que difiere. Correrlo dos veces
es inofensivo; correrlo tras editar una plantilla actualiza solo esa pieza.
2. **lnk es opcional, no requisito.** Si `~/.config/lnk` existe, las piezas se
escriben ahí y se symlinkan (modo actual); si no, se copian directo al
destino. Mismo resultado funcional en máquinas sin dotfiles gestionados.
3. **La convención de agentes se versiona igual que `sdoc setup`**: bloque
entre `<!-- sdoc-desktop-local:start v=N -->` y `:end`, reemplazado
atómicamente por `sdoc-desktop agents`. Se acabó el pegado a mano; el
texto canónico vive en este repo (`agents-block.md`).
4. **Autostart por capas**: systemd user (Linux) → LaunchAgent (macOS, delega
en `sdoc library autostart enable`) → XDG autostart `.desktop` (fallback
para Linux sin systemd). El wrapper headless es el mismo en los tres.
5. **Sin demonios propios.** El kit solo configura; los únicos procesos
residentes son los de sdoc. Un "configurador" gráfico no se justifica aún:
la interfaz de configuración es el propio CLI + este repo como fuente de
verdad. Si algún día hace falta UI, la vía natural es un doc sdoc con
bloques `form` que escriba un `config.toml` — comería su propia comida.

### Estructura de repo propuesta

```
sdoc-desktop/
├── ARQUITECTURA.md          # este documento
├── README.md                # operación día a día (ya existe)
├── bin/
│   └── sdoc-desktop         # el CLI configurador (Python, un archivo)
├── assets/
│   ├── sdoc-open.sh         # plantillas de las piezas
│   ├── sdoc-library.service
│   ├── sdoc.desktop
│   └── agents-block.md      # texto canónico de la convención, versionado
└── helpers/
    └── sdoc-embed-images.py # incrustador de imágenes (ya existe)
```

## Hoja de ruta

- ~~**v0.1:** repo con las piezas reales + este documento.~~ ✔ 2026-07-19
- ~~**v0.2:** `bin/sdoc-desktop` con `install`/`status`/`doctor` cubriendo lo manual en Linux+systemd(+lnk). Piezas en `assets/`.~~ ✔ 2026-07-19 (probado en casa-cachyos: 7/7 doctor en verde, install idempotente)
- ~~**v0.3:** `agents` con bloque versionado; detección de opencode.~~ ✔ 2026-07-19 (migró las secciones manuales a marcadores `v=1`)
- **v0.4:** fallbacks de autostart (XDG, macOS), `doctor --fix` (repara lo diagnosticado; sin `--fix` solo muestra el estado) y complementos útiles alrededor del bloque oficial de `sdoc setup` (explorar cuáles).
- **v1.0:** probado en un segundo host real desde máquina limpia con un solo comando. Publicación en GitHub.

## Decisiones tomadas (respuestas de Rubén, 2026-07-19)

1. **Bloque oficial de `sdoc setup`:** el kit gestiona el nuestro; además exploraremos qué opciones útiles podemos ofrecer alrededor del oficial (sin adueñarnos de él).
2. **GitHub público** — el kit es para compartirse. (Implica: revisar que nada personal/host-specific quede en las piezas; el bloque de agentes personalizado puede parametrizarse.)
3. **`doctor --fix`:** sí, como modo opcional; el comportamiento por defecto sigue siendo solo diagnosticar.
