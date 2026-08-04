---
styles:
  link: { color: "#60a5fa" }
  blockquote: { borderColor: "#60a5fa" }
---
# Architecture: `sdoc-desktop` as a portable kit

> Working document — edit it directly (open it with `sdoc bridge`) or comment
> and we iterate.

## Motivation

The SmallDocs desktop integration started as hand-assembled pieces on a single
machine: a wrapper script, a systemd unit, a `.desktop` entry, mime defaults,
an image-embedding helper, and a delivery convention pasted into three AI-agent
config files. Replicating that on another computer meant remembering ~8 steps.
This repo turns it into an **installable, idempotent kit**: one command that
leaves any Linux machine (and later macOS) identically configured.

## Design

A single CLI (`sdoc-desktop`), Python 3 stdlib only (same criterion as
`sdoc-embed-images.py`: no dependencies, one file), with subcommands:

```
sdoc-desktop install     # install/repair everything (idempotent)
sdoc-desktop status      # what is installed, per-piece state
sdoc-desktop doctor      # diagnostics: agent alive, port, mime, PATH, magick
sdoc-desktop agents      # install/update the convention in the agent configs
sdoc-desktop uninstall   # clean revert (keeps ~/.sdocs and the index)
```

```mermaid
graph TD
    CLI[sdoc-desktop CLI] --> DET{Detection layer}
    DET --> D1[OS / init<br/>systemd · launchd]
    DET --> D2[Dotfiles manager<br/>lnk present or not]
    DET --> D3[Installed agents<br/>claude · codex · gemini · opencode · kimi]
    DET --> D4[Extras<br/>ImageMagick · compositor]
    CLI --> INS[Idempotent installers]
    INS --> I1[sdoc CLI<br/>official installer + upgrade]
    INS --> I2[Library autostart<br/>systemd user / LaunchAgent /<br/>XDG autostart fallback]
    INS --> I3[.md opening<br/>sdoc.desktop + xdg-mime]
    INS --> I4[Helpers on PATH<br/>sdoc-open · sdoc-embed-images]
    INS --> I5[Convention block<br/>in agent configs]
    I5 --> M[Versioned markers<br/>sdoc-desktop-local:start v=N]
    CLI --> DOC[doctor / status]
    DOC --> H1[health 127.0.0.1:47843]
    DOC --> H2[unit active + enabled]
    DOC --> H3[default mime handler]
```

### Design decisions

1. **Idempotence over installation**: each piece is declared (target file,
content, version) and `install` only touches what differs. Running it twice
is harmless; running it after editing a template updates just that piece.
2. **lnk is optional, not required.** If `~/.config/lnk` exists, pieces are
written there and symlinked (dotfiles mode); otherwise they are copied
directly. Same functional result on machines without managed dotfiles.
3. **The agents convention is versioned like `sdoc setup`'s block**: content
between `<!-- sdoc-desktop-local:start v=N -->` and `:end`, replaced
atomically by `sdoc-desktop agents`. No more hand-pasting; the canonical
text lives in this repo (`assets/agents-block.md`).
4. **Layered autostart**: user systemd (Linux) → LaunchAgent (macOS, delegating
to `sdoc library autostart enable`) → XDG autostart `.desktop` (fallback for
Linux without systemd). The headless wrapper is the same in all three.
5. **No daemons of our own.** The kit only configures; the only resident
processes are sdoc's. A graphical configurator isn't justified yet: the
configuration interface is the CLI plus this repo as source of truth. If a UI
is ever needed, the natural route is an sdoc document with `form` blocks
writing a `config.toml` — eating our own dog food.

### Repo layout

```
sdoc-desktop/
├── ARCHITECTURE.md          # this document
├── README.md                # day-to-day operation
├── bin/
│   └── sdoc-desktop         # the configurator CLI (Python, one file)
├── assets/
│   ├── sdoc-open.sh         # piece templates
│   ├── sdoc-library.service
│   ├── sdoc.desktop
│   ├── styles.yaml          # default theme (Almagre editorial)
│   └── agents-block.md      # canonical convention text, versioned
└── helpers/
    └── sdoc-embed-images.py # image embedder
```

## Roadmap

- ~~**v0.1:** repo with the real pieces + this document.~~ ✔ 2026-07-19
- ~~**v0.2:** `bin/sdoc-desktop` with `install`/`status`/`doctor` covering the manual setup on Linux+systemd(+lnk). Pieces under `assets/`.~~ ✔ 2026-07-19 (tested on a real host: doctor 7/7 green, idempotent install)
- ~~**v0.3:** `agents` with versioned block; opencode detection.~~ ✔ 2026-07-19 (migrated the hand-pasted sections to `v=N` markers)
- **v0.4:** autostart fallbacks (XDG, macOS), `doctor --fix` (repairs what it diagnoses; without `--fix` it only reports), and useful complements around the official `sdoc setup` block (explore which).
- **v1.0:** verified on a second real host from a clean machine with a single command.

## Decisions taken (2026-07-19)

1. **Official `sdoc setup` block:** the kit manages its own block; we will
explore useful options to offer around the official one (without owning it).
2. **Public GitHub** — the kit is meant to be shared. Implication: everything
in the repo is in English and personal references are parameterized.
3. **`doctor --fix`:** yes, as an optional mode; the default behavior remains
diagnose-only.
