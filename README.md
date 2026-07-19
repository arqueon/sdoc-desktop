# sdoc-desktop — integración de SmallDocs con el escritorio

Integración del CLI `sdoc` (SmallDocs) con la sesión Linux (Niri + systemd):
agente de library siempre vivo, apertura de `.md` desde el gestor de archivos,
y modo headless para que nada abra el navegador en el arranque.

> **Fuente de verdad: lnk** (`~/.config/lnk/...`, symlinks en su sitio real).
> Los archivos de este directorio son **copias de referencia** (2026-07-19);
> si editas, edita en lnk y refresca la copia aquí.

## Piezas

| Archivo | Ubicación canónica (lnk) | Instalado en |
|---|---|---|
| `sdoc-open.sh` | `.config/niri/scripts/` | `~/.config/niri/scripts/` |
| `sdoc-library.service` | `.config/systemd/user/` | `~/.config/systemd/user/` |
| `sdoc.desktop` | `.local/share/applications/` | `~/.local/share/applications/` |

- **`sdoc-open.sh`** — wrapper unificado:
  - sin args → `sdoc library` headless (enmascara `xdg-open` con `/bin/true` en
    `/tmp/sdoc-noop` y exporta `BROWSER=true` para que no abra navegador);
  - con archivo → asegura el agente de library y abre `sdoc bridge <archivo>`
    (edición viva, el proceso muere al cerrar la pestaña).
- **`sdoc-library.service`** — unidad systemd de usuario que lanza el wrapper
  sin args. `Restart=on-failure`, `WantedBy=default.target`. Sustituye a la
  entrada de `niri/startup.kdl`, que quedó comentada con nota.
- **`sdoc.desktop`** — handler por defecto de `text/markdown` (`NoDisplay=true`);
  ejecuta el wrapper con `%f` → bridge editable.

## Alta en un host nuevo (con lnk ya desplegado)

```bash
systemctl --user daemon-reload
systemctl --user enable --now sdoc-library.service
xdg-mime default sdoc.desktop text/markdown   # si se quiere sdoc para .md
```

## Operación

```bash
systemctl --user status sdoc-library          # estado
journalctl --user -u sdoc-library -e          # logs
curl -s http://127.0.0.1:47843/api/library/health   # salud del agente
sdoc library status                            # entradas e índice
sdoc library rebuild                           # reindexar $HOME
```

## Imágenes locales en documentos sdoc

La página renderiza en `smalldocs.org`: **no puede leer rutas del disco**
(ni en modo bridge — solo sincroniza el texto). Las imágenes deben ser
`data:` URIs o URLs `https://`. El helper **`sdoc-embed-images.py`** (aquí
mismo) incrusta las referencias locales de un `.md` como data URIs:

```bash
sdoc-embed-images.py doc.md              # in situ, respaldo .bak
sdoc-embed-images.py doc.md --compress   # recomprime a WebP máx 1400px (ImageMagick)
sdoc-embed-images.py doc.md -o out.md    # sin tocar el original
```

Para `sdoc share` con imágenes incrustadas conviene `--short` (el doc
viaja comprimido, evita límites de longitud de URL). Alternativa para
assets grandes o permanentes: servirlos por https propio (p. ej. un
subdominio estático de arqueonautis.org) y referenciarlos por URL.

## Notas

- El agente escucha solo en loopback, puerto **47843**; la UI vive en
  `smalldocs.org/library` y se conecta localmente — nada sale de la máquina.
- `sdoc library autostart` (autoarranque nativo) es **solo macOS**; en Linux
  el autoarranque lo da esta unidad systemd.
- `sdoc library` es idempotente: si el agente ya corre, no duplica.
- Cualquier `sdoc <archivo>` relanza el agente si estaba caído (vía wrapper).
