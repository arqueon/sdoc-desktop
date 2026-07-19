#!/usr/bin/env python3
"""sdoc-embed-images — incrusta imágenes locales de un .md como data URIs.

SmallDocs renderiza en smalldocs.org y no puede leer rutas del disco:
solo carga `data:` URIs y URLs https. Este script reescribe las
referencias ![alt](ruta-local) de un markdown incrustando la imagen
en base64, para que el documento sea autocontenido.

Uso:
    sdoc-embed-images.py archivo.md            # reescribe in situ (respaldo .bak)
    sdoc-embed-images.py archivo.md --compress # además recomprime a WebP (máx 1400px)
    sdoc-embed-images.py archivo.md -o out.md  # escribe a otro archivo, sin tocar el original

Notas:
  - Solo toca rutas locales; deja intactas las http(s): y data:.
  - Las rutas relativas se resuelven respecto al directorio del .md.
  - --compress requiere ImageMagick (`magick`); útil sobre ~200 KB.
  - Con el bridge abierto, el cambio en disco se refleja en la pestaña al guardar.
"""

import argparse
import base64
import mimetypes
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

IMG_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)(\s+\"[^\"]*\")?\)")
SKIP_PREFIXES = ("http://", "https://", "data:")
COMPRESS_THRESHOLD = 200 * 1024  # avisar por encima de esto si no se comprime


def to_data_uri(path: Path, compress: bool) -> tuple[str, int]:
    data = path.read_bytes()
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    if compress and shutil.which("magick") and mime.startswith("image/") and mime != "image/svg+xml":
        with tempfile.NamedTemporaryFile(suffix=".webp", delete=False) as tmp:
            tmp_path = Path(tmp.name)
        try:
            subprocess.run(
                ["magick", str(path), "-resize", "1400x1400>", "-quality", "82", str(tmp_path)],
                check=True, capture_output=True,
            )
            webp = tmp_path.read_bytes()
            if len(webp) < len(data):
                data, mime = webp, "image/webp"
        except subprocess.CalledProcessError as e:
            print(f"  aviso: magick falló con {path.name}, se incrusta sin comprimir ({e.stderr.decode(errors='replace').strip()})", file=sys.stderr)
        finally:
            tmp_path.unlink(missing_ok=True)
    b64 = base64.b64encode(data).decode("ascii")
    return f"data:{mime};base64,{b64}", len(data)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file", type=Path, help="archivo .md a procesar")
    ap.add_argument("--compress", action="store_true", help="recomprimir a WebP (máx 1400px) con ImageMagick")
    ap.add_argument("-o", "--output", type=Path, help="escribir aquí en vez de in situ")
    args = ap.parse_args()

    md_file = args.file.resolve()
    if not md_file.is_file():
        print(f"error: no existe {md_file}", file=sys.stderr)
        return 1

    text = md_file.read_text(encoding="utf-8")
    base_dir = md_file.parent
    embedded, missing = [], []

    def repl(m: re.Match) -> str:
        alt, src, title = m.group(1), m.group(2), m.group(3) or ""
        if src.startswith(SKIP_PREFIXES):
            return m.group(0)
        img_path = Path(src.removeprefix("file://")).expanduser()
        if not img_path.is_absolute():
            img_path = (base_dir / img_path).resolve()
        if not img_path.is_file():
            missing.append(src)
            return m.group(0)
        uri, size = to_data_uri(img_path, args.compress)
        if size > COMPRESS_THRESHOLD and not args.compress:
            print(f"  aviso: {img_path.name} pesa {size // 1024} KB; considera --compress", file=sys.stderr)
        embedded.append(f"{img_path.name} ({size // 1024} KB)")
        return f"![{alt}]({uri}{title})"

    new_text = IMG_RE.sub(repl, text)

    if not embedded and not missing:
        print("nada que incrustar: no hay referencias de imagen locales")
        return 0

    if args.output:
        args.output.write_text(new_text, encoding="utf-8")
        dest = args.output
    else:
        shutil.copy2(md_file, md_file.with_suffix(md_file.suffix + ".bak"))
        md_file.write_text(new_text, encoding="utf-8")
        dest = md_file

    for name in embedded:
        print(f"  incrustada: {name}")
    for src in missing:
        print(f"  NO ENCONTRADA (se deja tal cual): {src}", file=sys.stderr)
    print(f"listo → {dest}" + ("" if args.output else f" (respaldo en {md_file.name}.bak)"))
    return 0 if not missing else 2


if __name__ == "__main__":
    sys.exit(main())
