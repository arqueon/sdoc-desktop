# sdoc-desktop — SmallDocs desktop integration

Installable kit that integrates the [`sdoc` (SmallDocs)](https://smalldocs.org)
CLI with a Linux session: an always-alive library agent (user systemd service),
`.md` files opening in an editable bridge from the file manager, a helper to
embed local images, and the delivery convention written into the AI agents'
config files (Claude Code, Codex, Gemini CLI, opencode, Kimi Code).

## Install

```bash
git clone https://github.com/arqueon/sdoc-desktop && cd sdoc-desktop
bin/sdoc-desktop install    # idempotent: installs or repairs only what differs
bin/sdoc-desktop doctor     # live checks
```

Requirements: `sdoc` installed (`curl -fsSL https://smalldocs.org/install | sh`),
user systemd, `curl`. Optional: ImageMagick (for `--compress`),
[lnk](https://github.com/yarlson/lnk) (if `~/.config/lnk` exists, pieces are
written there, registered in its `.lnk` manifest, and symlinked; otherwise
copied directly). If `sdoc` is missing, the installer still repairs the desktop
pieces and exits non-zero while leaving the service disabled.

## What it installs

| Piece | Destination | Purpose |
|---|---|---|
| `wrapper` | `~/.local/bin/sdoc-open` | Wrapper: no args = headless library agent; with a file = editable bridge |
| `bridge-shortcut` | `~/.local/bin/md` | Short terminal command for `sdoc bridge` |
| `embed-helper` | `~/.local/bin/sdoc-embed-images` | Embeds a markdown file's local images as data URIs |
| `service` | `~/.config/systemd/user/sdoc-library.service` | Library agent with `Restart=on-failure` (enabled + started) |
| `desktop` | `~/.local/share/applications/sdoc.desktop` | Default handler for `text/markdown` → editable bridge |
| `styles` | `~/.sdocs/styles.yaml` | Default theme (Almagre editorial) applied to plain markdown files opened with `sdoc` |
| Convention block | `CLAUDE.md` / `AGENTS.md` / `GEMINI.md` / `~/.kimi-code/AGENTS.md` | How agents deliver documents via sdoc (versioned `sdoc-desktop-local` markers) |

## Subcommands

```bash
bin/sdoc-desktop install     # install/repair everything
bin/sdoc-desktop status      # piece-by-piece state (ok / differs / missing)
bin/sdoc-desktop doctor      # diagnostics: agent alive, service, mime, PATH, extras
bin/sdoc-desktop agents      # only the convention block in the agent configs
bin/sdoc-desktop uninstall   # revert (keeps ~/.sdocs and the library index)
```

## Local images in sdoc documents

The page renders at `smalldocs.org`: **it cannot read paths on your disk**
(not even in bridge mode — the bridge only syncs the text). Images must be
`data:` URIs or `https://` URLs:

```bash
sdoc-embed-images doc.md              # in place, .bak backup
sdoc-embed-images doc.md --compress   # WebP max 1000px, quality 72 (ImageMagick)
sdoc-embed-images doc.md -o out.md    # original untouched
```

For `sdoc share` with embedded images prefer `--short` (the doc travels
compressed and encrypted; avoids URL length limits).

## Patches to the upstream CLI

`patches/` carries local fixes. The installer idempotently reapplies the CLI
patch after an upstream update:

- `sdoc-cli-large-doc-url.patch` — big documents (embedded images) used to ride
  whole inside the URL fragment; past ~128 KiB Linux rejects the `xdg-open`
  argument (`E2BIG`) and the CLI's fallback dumped the megabyte-long URL to the
  terminal. The patch skips the read-only `md=` snapshot when the URL would
  exceed 100 000 chars (the bridge delivers the live document on connect — the
  page stays blank until the browser accepts the local-network prompt) and
  truncates the console fallback. `sdoc <file>`, `sdoc bridge` and
  `sdoc feedback` all go through this path, so forms with heavy previews now
  open normally.

  **Upstream status**: the same class of bug (URL truncated between `xdg-open`
  and the browser) is tracked in
  [espressoplease/smalldocs#24](https://github.com/espressoplease/smalldocs/issues/24)
  and fixed more generally in
  [PR #25](https://github.com/espressoplease/smalldocs/pull/25): every inline
  `#md=` document opens through a private local bootstrap file (`0600`), with
  no size cap, so no transport limit (Linux `MAX_ARG_STRLEN`, Chrome's 32 KiB
  process-singleton buffer, Windows `cmd.exe` 8 191 chars) applies. Planned
  for `sdocs-dev@1.15.1` — once that ships this patch becomes unnecessary.
  Until then the installer keeps it applied (a CLI update silently reverts it;
  re-run `bin/sdoc-desktop install`).

  **Manual fallback with an unpatched CLI**: launch `sdoc bridge file.md` in
  the background, take the URL it prints and cut it at `&md=` (keeping
  `bridge=`, `token=`, `file=`), then open that short URL with `xdg-open`.
  In bridge mode the `md=` snapshot is progressive enhancement only — the
  live document arrives over the bridge socket on connect.

- `smalldocs-form-dual-theme.patch` targets the upstream SmallDocs source tree,
  not the npm CLI tarball (which deliberately omits `public/` and `test/`). It
  must be integrated upstream before packaging and is not applied locally.

## Operation

```bash
systemctl --user status sdoc-library          # agent state
journalctl --user -u sdoc-library -e          # logs
curl -s http://127.0.0.1:47843/api/library/health   # health (loopback)
sdoc library status / rebuild                 # index
```

## Notes

- The agent listens on loopback only (port 47843); nothing leaves the machine
  except `sdoc share`.
- `sdoc library autostart` (native autostart) is macOS-only; on Linux the
  autostart comes from this kit's systemd unit.
- The wrapper is idempotent: if the agent is already running it won't duplicate.
- Architecture and roadmap of the configurator: [ARCHITECTURE.md](ARCHITECTURE.md).
