---
title: Ecosistema y Kit Desktop de SmallDocs — Guía Completa de Réplica
sdocs-library: true
tags: [smalldocs, sdoc, linux, desktop, almagre, setup]
styles:
  fontFamily: Lora
  baseFontSize: 17
  background: "#f7f2e8"
  color: "#1d2a42"
  lineHeight: 1.8
  headers: { color: "#202d49", marginBottom: 0.5 }
  h1: { fontSize: 2.35, fontWeight: 700, color: "#a8202a" }
  h2: { fontSize: 1.55, fontWeight: 700, color: "#202d49" }
  h3: { fontSize: 1.15, fontWeight: 700, color: "#6e792d" }
  p: { lineHeight: 1.85, marginBottom: 1.15 }
  link: { color: "#a8202a" }
  code: { background: "#eee6d7" }
  blockquote: { borderColor: "#b5212b", background: "#efe7d7", color: "#374258" }
  blocks: { background: "#efe7d7", color: "#27324a" }
  table:
    color: "#1d2a42"
    headerBackground: "#e7dcc8"
    oddBackground: "#f9f5ed"
    evenBackground: "#f1eadc"
    border: "#c9baa2"
  dark:
    background: "#171b24"
    color: "#ece7dc"
    h1: { color: "#ef7d78" }
    h2: { color: "#e8e2d8" }
    h3: { color: "#c8d27c" }
    h4: { color: "#e8e2d8" }
    link: { color: "#ef928d" }
    blocks: { background: "#252b38", color: "#eee8dc" }
    blockquote: { background: "#252b38", color: "#eee8dc", borderColor: "#ef7d78" }
    code: { background: "#252b38", color: "#b7c0d4" }
    table:
      color: "#eee8dc"
      headerBackground: "#303746"
      oddBackground: "#1d222d"
      evenBackground: "#252b38"
      border: "#495164"
---

# Kit e Integración de Escritorio SmallDocs (sdoc-desktop)

> **Resumen del sistema:** Esta guía reúne todos los componentes, atajos, manejadores MIME, helpers de imágenes, perfiles de estilo y reglas de agentes creados para hacer de **SmallDocs** el estándar de lectura, edición fluida (*bridge*) y toma de decisiones en Linux.

---

## 1. Arquitectura de Componentes del Kit (`sdoc-desktop`)

El repositorio central de configuración vive en `~/Projects/utils/sdoc-desktop` e incluye:

| Componente | Ubicación en Sistema | Propósito y Funcionamiento |
| :--- | :--- | :--- |
| **`sdoc-open`** | `~/.local/bin/sdoc-open` | Wrapper inteligente. Si recibe un `.md`, abre en **modo bridge** editable en el navegador. Si recibe un `.txt` u otro archivo plano, redirige a **Sublime Text** (`subl`). |
| **`sdoc-embed-images`** | `~/.local/bin/sdoc-embed-images` | Helper de imágenes locales. Convierte referencias `![](ruta)` a Data URIs comprimidos WebP (máx 1000px, calidad 72) para visualización inmediata en `smalldocs.org`. |
| **`sdoc-library.service`**| `~/.config/systemd/user/` | Servicio daemon en segundo plano que mantiene vivo el índice `sdoc library` en `127.0.0.1:47843`. |
| **`sdoc.desktop`** | `~/.local/share/applications/` | Enlazador MIME para el sistema gráfico y enlaces `file:///`. Registra `text/markdown`, `text/x-markdown` y `text/plain` sin restricción `NoDisplay`. |
| **Atajo `md`** | `~/.local/bin/md` | Atajo rápido de terminal para invocar `sdoc bridge <archivo.md>` en segundo plano. |
| **Bloque Agentes IA** | `CLAUDE.md`, `AGENTS.md`, `GEMINI.md` | Marcador de protocolo versión `v=2` para instruir a los agentes a entregar documentos vía SmallDocs con imágenes incrustadas. |

---

## 2. Tratamiento de Imágenes Locales y Rendimiento

Dado que `smalldocs.org` renderiza en el navegador de manera *client-side*, el navegador no puede leer rutas de disco locales (`file://` o `/tmp/`).

Para solucionarlo de forma transparente:
1. Ejecutar antes de abrir:
   ```bash
   sdoc-embed-images documento.md --compress
   ```
2. Esto reduce las imágenes a WebP ≤ 1000px (calidad 72), logrando pesos típicos de 40–70 KB por imagen y evitando superar el límite `MAX_ARG_STRLEN` de Linux (128 KB) en `xdg-open`.

---

## 3. Perfil Editorial Canónico (Almagre)

Para entregas, informes y compuertas de decisión, se utiliza el perfil **Almagre** (papel cálido `#f7f2e8`, azul tinta `#1d2a42`, almagre `#a8202a` y olivo `#6e792d`):

```yaml
styles:
  fontFamily: Lora
  baseFontSize: 17
  background: "#f7f2e8"
  color: "#1d2a42"
  lineHeight: 1.8
  headers: { color: "#202d49", marginBottom: 0.5 }
  h1: { fontSize: 2.35, fontWeight: 700, color: "#a8202a" }
  h2: { fontSize: 1.55, fontWeight: 700, color: "#202d49" }
  h3: { fontSize: 1.15, fontWeight: 700, color: "#6e792d" }
  blockquote: { borderColor: "#b5212b", background: "#efe7d7", color: "#374258" }
  blocks: { background: "#efe7d7", color: "#27324a" }
  dark:
    background: "#171b24"
    color: "#ece7dc"
    h1: { color: "#ef7d78" }
```

---

## 4. Proceso de Réplica e Instalación en Otros Equipos

Para aplicar este entorno completo en un nuevo equipo Linux:

```bash
# 1. Obtener o clonar el kit en la ruta de utilidades
git clone https://github.com/arqueon/sdoc-desktop ~/Projects/utils/sdoc-desktop
cd ~/Projects/utils/sdoc-desktop

# 2. Ejecutar la instalación idempotente
bin/sdoc-desktop install

# 3. Verificar que el diagnóstico esté 100% verde (7/7 checks)
bin/sdoc-desktop doctor
```

Con esto, el nuevo equipo queda configurado con el servicio systemd, los MIME handlers, la discriminación inteligente para `xdg-open` / Anytype y los snippets de reglas para agentes.
