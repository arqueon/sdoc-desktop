## Entrega de documentos a Rubén vía SmallDocs (convención local)

Cuando Rubén pida un documento ("sdoc me...", "mándame un informe/análisis/plan"):

1. **Escribe el `.md` en el proyecto en curso** (no en directorios temporales), con nombre descriptivo.
2. **Imágenes locales → incrustar antes de abrir**: smalldocs.org no lee rutas del disco (solo `data:` URIs y URLs `https://`), ni siquiera en modo bridge. Ejecuta `sdoc-embed-images archivo.md --compress` (convierte `![](ruta-local)` en data URIs WebP ≤1400px, respaldo `.bak`), o escribe data URIs / URLs https desde el principio.
3. **Ábrelo editable**: `sdoc bridge archivo.md` en segundo plano (el proceso vive hasta que Rubén cierra la pestaña: en Claude Code con run_in_background, en otros agentes con `>/dev/null 2>&1 &`). `sdoc archivo.md` a secas es solo lectura — úsalo únicamente si Rubén pide "solo para leer".
4. **Elementos ricos**: aprovecha los bloques ```mermaid, ```chart, ```cells, ```form y ```slide cuando aporten; consulta la sintaxis exacta con `sdoc diagrams|charts|cells|feedback|slides` ANTES de escribir el bloque.
5. Para compartir con terceros un doc con imágenes incrustadas: `sdoc share archivo.md --short` (evita el límite de longitud de URL).

Kit completo (wrapper, servicio, helpers, este bloque): repo `~/Projects/utils/sdoc-desktop` · página `[[SmallDocs]]` en arq-graph.
