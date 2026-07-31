---
title: "Compuerta · Tema Almagre en claro y oscuro"
subtitle: "Integración del contraste de Forms en SmallDocs"
date: "2026-07-28"
lang: "es-MX"
sdocs-library: "false"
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
  code: { background: "#eee6d7", color: "#27324a" }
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

# Tema Almagre en claro y oscuro

> El perfil volvió a utilizar el selector normal de SmallDocs. Ya no se fuerza
> la vista clara: papel cálido y azul tinta en claro; azul carbón y marfil en
> oscuro.

## Resultado local

| Componente | Vista clara | Vista oscura |
| --- | --- | --- |
| Página | Papel cálido | Azul carbón |
| Texto | Azul tinta | Marfil |
| Acento | Almagre profundo | Almagre coral |
| Continuidad | Olivo terroso | Olivo claro |
| Botón propuesto | Almagre con texto papel | Almagre claro con texto azul carbón |

Las dos paletas pasan WCAG AA. El botón propuesto alcanza **6.48:1** en claro y
**7.52:1** en oscuro.

La corrección sustituye el acento general de la interfaz por los colores del
propio documento:

```css
background: var(--md-link-color);
color: var(--md-bg);
```

El parche y su prueba automatizada están conservados localmente. Todavía no se
ha publicado ni enviado al proyecto SmallDocs.

```form
id: compuerta-upstream-almagre
fields:
  - name: decision
    type: radio
    label: Decisión sobre la integración upstream
    required: true
    options:
      - Autorizar la preparación y apertura de un PR hacia SmallDocs
      - Mantener el parche local sin abrir un PR por ahora
      - Solicitar ajustes antes de decidir

  - name: ajustes
    type: textarea
    label: Ajustes o condiciones
    rows: 4
    placeholder: Puede quedar vacío si se autoriza la primera opción sin condiciones.

buttons:
  - name: registrar_decision
    label: Registrar decisión
    final: true
```

## Registro de autorización

El bridge no recibió una entrega persistida del formulario. Rubén confirmó
explícitamente en el chat la autorización para preparar y abrir el PR.

- Estado: autorizado y ejecutado.
- PR: https://github.com/espressoplease/smalldocs/pull/29
- Rama: `arqueon:agent/fix-form-button-theme-contrast`
- Commit: `2ce5bde6d639212ada10c5a257f01b0aea288634`
