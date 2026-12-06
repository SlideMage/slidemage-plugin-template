# SPDX-FileCopyrightText: 2026 Your Name
# SPDX-License-Identifier: GPL-3.0-or-later
"""The package build.py makes is one SlideMage installs, its manual slides included; build.py's own manual check
(it runs without SlideMage in the release workflow) agrees with SlideMage's.

Run against a SlideMage checkout: PYTHONPATH=<SlideMage>/src:. python -m pytest -q
"""
import tomllib
import zipfile

import pytest

import build

META = tomllib.loads((build.ROOT / "plugin.toml").read_text(encoding="utf-8"))


def test_slidemage_installs_the_package_with_its_manual_slides(tmp_path, monkeypatch):
    pytest.importorskip("slidemage.manual_slides", reason="this SlideMage has no manual slides yet (1.3)")
    from slidemage import project
    from slidemage.plugins import installer

    monkeypatch.setattr(project, "config_dir", lambda: tmp_path / "config")
    asset = build.build(META, tmp_path / "dist")
    with zipfile.ZipFile(asset) as archive:
        names = archive.namelist()
    assert {f"manual/slides/{s}-current.tex" for s in META["manual_slides"]} <= set(names)
    manifest = installer.install(asset, app_version="1.3.0")
    assert manifest.id == META["id"] and manifest.manual.block == META["manual_block"]
    assert list(manifest.manual.slides) == META["manual_slides"]


def test_build_checks_the_manual_as_slidemage_does():
    manual_slides = pytest.importorskip("slidemage.manual_slides", reason="this SlideMage has no manual slides yet")

    assert build.check_manual(META) == []
    names = [p.relative_to(build.ROOT).as_posix() for p in build.files(META)]
    manual = [n for n in names if n.startswith("manual/")]
    manual_slides.check_names(manual, manual_slides.read_spec(META))

    block = META["manual_block"]
    missing = dict(META, manual_slides=[*META["manual_slides"], f"{block}z-EN-Not-There"])
    assert any(f"{block}z-EN-Not-There" in p for p in build.check_manual(missing))
    with pytest.raises(manual_slides.ManualError):
        manual_slides.check_names(manual, manual_slides.read_spec(missing))
    for wrong in ("3e", "2b", "3", "abc"):
        assert build.check_manual(dict(META, manual_block=wrong))
        with pytest.raises(manual_slides.ManualError):
            manual_slides.read_spec(dict(META, manual_block=wrong))


def test_a_release_needs_manual_slides_in_a_block_of_its_own():
    assert "a release needs manual slides" in build.check_manual(
        {k: v for k, v in META.items() if not k.startswith("manual_")})[0]
    tag = f"v{META['version']}"
    example = dict(META, manual_block=build.EXAMPLE_BLOCK)
    assert not any("example" in p for p in build.check(example))
    assert any("the template's example" in p for p in build.check(example, tag))


def test_scaffold_writes_a_first_slide_and_the_manifest_lines(tmp_path, monkeypatch):
    monkeypatch.setattr(build, "ROOT", tmp_path)
    path, lines = build.scaffold_manual({"name": "My_Plugin & Co"}, "4c")
    assert path == tmp_path / "manual" / "slides" / "4ca-EN-My-Plugin-Co-current.tex"
    text = path.read_text(encoding="utf-8")
    assert text.startswith("%% Included in decks: slidemage-manual\n%%\n\\setSlideVersion{1-0-0}\n")
    assert "\\begin{standardframe}{My\\_Plugin \\& Co}" in text
    meta = tomllib.loads(lines)
    assert meta == {"manual_block": "4c", "manual_slides": ["4ca-EN-My-Plugin-Co"]}
    assert build.check_manual(meta) == []
    path.write_text("mine", encoding="utf-8")
    assert build.scaffold_manual({"name": "Other"}, "4c")[0] is None
    assert path.read_text(encoding="utf-8") == "mine"
    with pytest.raises(ValueError):
        build.scaffold_manual({"name": "x"}, "4e")
