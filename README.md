# sdoc-desktop — integración de SmallDocs con el escritorio

Kit instalable que integra el CLI [`sdoc` (SmallDocs)](https://smalldocs.org) con
una sesión Linux: agente de library siempre vivo (systemd de usuario), apertura
de `.md` en modo bridge editable desde el gestor de archivos, helper para
incrustar imágenes locales, y la convención de entrega escrita en los configs
de los agentes de IA (Claude Code, Codex, Gemini CLI, opencode).

## Instalación

```bash
git clone <este-repo> && cd sdoc-desktop
bin/sdoc-desktop install    # idempotente: instala o repara solo lo que difiera
bin/sdoc-desktop doctor     # comprobaciones en vivo
```

Requisitos: `sdoc` instalado (`curl -fsSL https://smalldocs.org/install | sh`),
systemd de usuario, `curl`. Opcional: ImageMagick (para `--compress`),
[lnk](https://github.com/yarlson/lnk) (si `~/.config/lnk` existe, las piezas se
escriben ahí y se symlinkan; si no, se copian directo).

## Qué instala

| Pieza | Destino | Función |
|---|---|---|
| `sdoc-open` | `~/.local/bin/` | Wrapper: sin args = agente library headless; con archivo = bridge editable |
| `sdoc-embed-images` | `~/.local/bin/` | Incrusta imágenes locales de un `.md` como data URIs |
| `sdoc-library.service` | `~/.config/systemd/user/` | Agente de library con `Restart=on-failure` (enabled + started) |
| `sdoc.desktop` | `~/.local/share/applications/` | Handler por defecto de `text/markdown` → bridge editable |
| Bloque de convención | `CLAUDE.md` / `AGENTS.md` / `GEMINI.md` | Cómo entregar documentos vía sdoc (marcadores versionados `sdoc-desktop-local`) |

## Subcomandos

```bash
bin/sdoc-desktop install     # instala/repara todo
bin/sdoc-desktop status      # estado pieza a pieza (ok / distinta / falta)
bin/sdoc-desktop doctor      # diagnósticos: agente vivo, servicio, mime, PATH, extras
bin/sdoc-desktop agents      # solo el bloque de convención en los agentes
bin/sdoc-desktop uninstall   # revierte (conserva ~/.sdocs y el índice del library)
```

## Imágenes locales en documentos sdoc

La página renderiza en `smalldocs.org`: **no puede leer rutas del disco**
(ni en modo bridge — solo sincroniza el texto). Las imágenes deben ser
`data:` URIs o URLs `https://`:

```bash
sdoc-embed-images doc.md              # in situ, respaldo .bak
sdoc-embed-images doc.md --compress   # recomprime a WebP máx 1400px (ImageMagick)
sdoc-embed-images doc.md -o out.md    # sin tocar el original
```

Para `sdoc share` con imágenes incrustadas conviene `--short` (el doc viaja
comprimido y cifrado; evita límites de longitud de URL).

## Operación

```bash
systemctl --user status sdoc-library          # estado del agente
journalctl --user -u sdoc-library -e          # logs
curl -s http://127.0.0.1:47843/api/library/health   # salud (loopback)
sdoc library status / rebuild                 # índice
```

## Notas

- El agente escucha solo en loopback (puerto 47843); nada sale de la máquina
  salvo `sdoc share`.
- `sdoc library autostart` (autoarranque nativo) es solo macOS; en Linux el
  autoarranque lo da la unidad systemd de este kit.
- El wrapper es idempotente: si el agente ya corre, no duplica.
- Arquitectura y hoja de ruta del configurador: [ARQUITECTURA.md](ARQUITECTURA.md).
