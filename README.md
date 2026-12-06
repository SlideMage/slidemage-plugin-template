# SlideMage plugin template

A starting point for a [SlideMage](https://slidemage.org/) plugin. It has the layout,
the build and the release workflow the plugin catalogue expects; the
[conventions](https://slidemage.org/plugins/submit/) explain each rule.

> SlideMage doesn't load plugins yet. The plugin API (`slidemage.plugin_api`) will be documented with the
> first SlideMage release that supports plugins.

## Using this template

1. **Use this template → Create a new repository**, named `slidemage-plugin-<id>`. Choose an id that is
   2–32 lowercase letters, digits or hyphens, starting with a letter; it never changes.
2. Rename the package folder `example/` to your id, with hyphens as underscores (id `my-plugin`, folder
   `my_plugin/`).
3. Fill in `plugin.toml`: every field, including `needs` (what the user must have) and `network` (everything
   the plugin contacts). SlideMage shows both before a user installs the plugin. If the plugin needs TeX packages
   beyond SlideMage's own or starts a program, add `needs_tex` and `needs_programs` (commented out in
   `plugin.toml`; SlideMage's PLUGIN_GUIDE.md, "TeX packages and programs your plugin needs"): SlideMage 1.1
   and later check for them and offer to install missing TeX packages.
4. Write the plugin in the package. Import only `slidemage.plugin_api`, the Python standard library, PySide6
   and your own modules, and keep it pure Python.
5. Replace the top of this README, up to the `## Development` heading, with what your plugin does: the
   website shows that part as the plugin's description. Keep a `## Development` section; everything from
   there on stays on GitHub.
6. Replace `website/icon.svg` (an SVG without scripts, or `website/icon.png`, square, at least 128 px), and
   add up to 6 screenshots as `website/screenshots/*.png` (at most 1 MB each), if you like.
7. Start `CHANGELOG.md` with your first version, and check that the license (`LICENSE`, GPL-3.0-or-later
   here) is the one you want; it must be GPL-compatible.
8. Write the plugin's slides for the SlideMage manual (below, "Manual slides"): a release needs them.

Then release (below) and [submit the plugin](https://slidemage.org/plugins/submit/).

## Development

`python build.py --check` checks the plugin against the catalogue's conventions: `plugin.toml`, the package
and its `activate(host)`, the imports, no compiled files, the manual slides, and a `CHANGELOG.md` entry for the
version. The **Check** workflow runs it on every push.

`python build.py` checks and then builds `dist/<id>-<version>.smplugin` (a zip of `plugin.toml`, `LICENSE`,
the package and `manual/`) and its `.sha256`. The build is reproducible: the same files always give the same hash.

`tests/test_smoke.py` loads the plugin through SlideMage's own loader, and `tests/test_package.py` builds the
package and installs it with SlideMage's installer, manual slides included. Run them against a SlideMage checkout:
`PYTHONPATH=<SlideMage>/src:. python -m pytest -q`. Add your own tests beside them.

### Manual slides

Every plugin explains itself in the SlideMage manual: a few slides that SlideMage 1.3 and later add to the user's
manual when the plugin is installed, update with it and remove with it (older SlideMage installs the plugin without
them). A release needs them; SlideMage's plugin guide (`docs/PLUGIN_GUIDE.md`, "Manual slides") has the rules.

1. **Reserve an id block** for your plugin: add `"<block>" = "plugin:<id>"` to `catalogue/manual-id-blocks.toml` in
   the [website repository](https://github.com/SlideMage/slidemage-website) by a pull request, also for a plugin
   you won't list. A block is a digit 3 to 9 and a letter other than e (`"3c"`); its 32 slide ids are the block
   plus one more character. The catalogue refuses a release whose block is not reserved for it.
2. **Replace the template's example**: delete `manual/slides/9za-EN-Example-current.tex`, run
   `python build.py --scaffold-manual <block>`, and put the two lines it prints into `plugin.toml` in place of
   `manual_block = "9z"` and its `manual_slides`. A release with the example block `9z` is refused.
3. **Fill in the slide**, and add more as `manual/slides/<block><char>-EN-<Title>-current.tex` (the next ids
   `b`, `c`, ...), each listed in `manual_slides` in deck order. Pictures go to `manual/media/`, code panels to
   `manual/snippets/`. To see the slides in the manual while you write them, start SlideMage with
   `SLIDEMAGE_EDIT_MANUAL=1` and edit them there, then copy the files back into `manual/`.

### Looking like SlideMage

Build your UI from the host's widgets (`host.Card`, `host.Chip(..., mono=True)`, `host.Label`,
`host.IconButton(..., faint=True)` with `set_faint`); they follow the app's theme by themselves. For
anything you style or paint yourself, read the values from `host.theme()` rather than writing numbers:

```python
t = host.theme()
layout.setContentsMargins(t.space_xl, t.space_xl, t.space_xl, t.space_xl)
layout.setSpacing(t.space_md)
title.setStyleSheet(f"QLabel#myTitle {{ font-size: {t.font_heading}px; color: {t.text}; }}")
button.setIcon(host.icon("refresh", t.text_2))
dot_color = t.accents["teal"]          # categories; red and amber mean error and warning
host.on_theme_changed(lambda tokens: restyle(tokens))   # repaint when the user switches light/dark
```

Style only your own object names (`setObjectName("myTitle")`); SlideMage's internal ones are not API.
These need `requires_slidemage = ">=0.14.36"`. SlideMage's plugin guide (`docs/PLUGIN_GUIDE.md`) has the
full list.
See the [SlideMage design handbook](https://github.com/SlideMage/SlideMage/tree/main/docs/design-handbook) for
colour roles, scales and themed widget examples.

### Logging

`host.log(message, level="info")` writes to SlideMage's own log, under the area `plugins.<id>`; `level` is
`"debug"`, `"info"`, `"warning"` or `"error"`. `host.debug_enabled()` says whether the user has turned the
debug log on. Both need `requires_slidemage = ">=0.13.5"`. Check `debug_enabled()` before building an
expensive debug line, so the plugin stays quiet while the user has it off:

```python
if host.debug_enabled():
    host.log(f"loaded {len(items)} items", level="debug")
```

### Releasing a version

1. Raise `version` in `plugin.toml` and add a line to the end of `CHANGELOG.md`:
   `v1.2.0 (2026-11-02, reason): What changed.`
2. Commit, then tag and push: `git tag v1.2.0 && git push origin v1.2.0`.
3. The **Release** workflow checks that the tag matches the version, builds the asset and publishes the
   GitHub release with it.

A published version never changes: never replace or delete its asset; a fix is a new version. Drafts and
pre-releases are not listed in the catalogue.
