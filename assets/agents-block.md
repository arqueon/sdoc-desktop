## Delivering documents to the user via SmallDocs (local convention)

When the user asks for a document ("sdoc me...", "send me a report/analysis/plan"):

1. **Write the `.md` inside the current project** (not in temp directories), with a descriptive name.
2. **Local images → embed before opening**: smalldocs.org cannot read disk paths (only `data:` URIs and `https://` URLs), not even in bridge mode. Run `sdoc-embed-images file.md --compress` (converts `![](local-path)` references into WebP data URIs ≤1400px, keeps a `.bak` backup), or write data URIs / https URLs from the start.
3. **Open it editable**: `sdoc bridge file.md` in the background for read/write live editing (the process lives until the user closes the tab: in Claude Code use run_in_background, in other agents append `>/dev/null 2>&1 &`). Plain `sdoc file.md` is read-only — use it only when the user asks for read-only.
4. **Rich elements**: use ```mermaid, ```chart, ```cells, ```form and ```slide blocks when they help; check the exact syntax with `sdoc diagrams|charts|cells|feedback|slides` BEFORE writing the block.
5. **Interactive forms (`form` blocks / decisions / VoBo)**: Do NOT use `sdoc bridge` (`md`) alone for forms. Run `sdoc feedback file.md` (in foreground or a monitored background task) so the bridge listens to stdout/exit events. Ensure the submit button sets `final: true` (or single final button) so the bridge saves the submission and exits 0 upon receive, unblocking the agent.
6. To share a doc with embedded images with third parties: `sdoc share file.md --short` (avoids URL length limits).

Full kit (wrapper, service, helpers, this block): https://github.com/arqueon/sdoc-desktop

