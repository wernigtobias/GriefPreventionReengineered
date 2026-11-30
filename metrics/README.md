# Metrics

This subproject compares metrics from the original project version and the reengineered version.

We use Designite to get the code metrics, which are then visualized in Python.

## CodeCharta

Interactive 3D code-city, dependency, and domain visualizations via [CodeCharta](https://codecharta.com/) (requires Node.js and Java):

- Baseline map: `metrics/codecharta/export-original/griefprevention.cc.json.gz`
- Reengineered map (gitignored): `metrics/codecharta/export-reengineered/griefprevention.cc.json.gz`

Generate the reengineered map:

```bash
uv run codecharta
```

Generate and open the local CodeCharta viewer in the browser (preloads both original and reengineered maps for direct comparison):

```bash
uv run codecharta --open
```

Open the viewer without regenerating maps:

```bash
uv run codecharta --view-only
```

Regenerate the original baseline map (from commit `dfb0003`):

```bash
uv run codecharta --original
```
