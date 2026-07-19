# Arquitectura propuesta: `sdoc-desktop` como kit portable

> Propuesta v0.1 — 2026-07-19. Documento de trabajo: edítalo directamente
> (está abierto en bridge) o coméntalo y lo iteramos.

## Motivación

Hoy la integración de SmallDocs con el escritorio vive repartida en piezas que
se montaron a mano en `casa-cachyos`: wrapper en niri/scripts, unidad systemd,
`.desktop`, mimetypes, helper de imágenes y la convención escrita en tres
configs de agentes. Replicarlo en otra computadora exige recordar ~8 pasos.
Este repo debe convertirse en un **kit instalable e idempotente**: un comando
que deje cualquier máquina Linux (y después macOS) igual que esta.

## Estado actual (v0 — manual)

| Pieza | Instalada en | Gestión |
|---|---|---|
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

```mermaid
graph TD
    CLI[sdoc-desktop CLI] --> DET{Capa de detección}
    DET --> D1[SO / init<br/>systemd · launchd]
    DET --> D2[Gestor de dotfiles<br/>lnk presente o no]
    DET --> D3[Agentes instalados<br/>claude · codex · gemini · opencode]
    DET --> D4[Extras<br/>ImageMagick · compositor]
    CLI --> INS[Instaladores idempotentes]
    INS --> I1[sdoc CLI<br/>installer oficial + upgrade]
    INS --> I2[Autostart del library<br/>systemd user / LaunchAgent /<br/>XDG autostart fallback]
    INS --> I3[Apertura de .md<br/>sdoc.desktop + xdg-mime]
    INS --> I4[Helpers en PATH<br/>sdoc-open · sdoc-embed-images]
    INS --> I5[Bloque de convención<br/>en configs de agentes]
    I5 --> M[Marcadores versionados<br/>sdoc-desktop-local:start v=N]
    CLI --> DOC[doctor / status]
    DOC --> H1[health 127.0.0.1:47843]
    DOC --> H2[unidad activa + enabled]
    DOC --> H3[mime por defecto]
```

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

- **v0.1 (ya):** repo con las piezas reales + este documento. Instalación aún manual pero documentada en README.
- **v0.2:** `bin/sdoc-desktop` con `install`/`status`/`doctor` cubriendo exactamente lo que hoy se hace a mano en Linux+systemd(+lnk). Mover piezas a `assets/`.
- **v0.3:** `agents` con bloque versionado; detección de opencode y de agentes nuevos.
- **v0.4:** fallbacks de autostart (XDG, macOS) y `uninstall`.
- **v1.0:** probado en un segundo host real (el criterio de éxito: de máquina limpia a integración completa con un solo comando).

## Preguntas abiertas

1. ¿El repo debe absorber también la gestión del **bloque oficial** de `sdoc setup` o solo el nuestro? (Propongo: solo el nuestro; el oficial ya tiene dueño.)
2. ¿Publicarlo en GitHub (privado) para clonarlo fácil en otros hosts, o basta con Nextcloud que ya lo sincroniza?
3. ¿Interesa un `sdoc-desktop doctor --fix` que repare solo, o mejor que solo diagnostique y sugiera?
