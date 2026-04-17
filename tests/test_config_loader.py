from __future__ import annotations

from pathlib import Path

import pytest

from vibecoder.engine.config_loader import (
    _get_nested,
    _validate_red_line_rules,
    deep_merge,
    load_config,
    load_scaffold_config,
)


def test_config_loader_platform_config_loads(repo_root: Path) -> None:
    loaded = load_config(repo_root)
    assert loaded.merged["springBootVersion"] == "4.0.3"
    assert loaded.merged["qualityGates"]["requireManifest"] is True


def test_config_loader_deep_merge_overrides_correctly() -> None:
    base = {"a": 1, "b": {"c": 2, "d": 3}, "e": 5}
    override = {"b": {"c": 99}, "e": 10}
    result = deep_merge(base, override)
    assert result == {"a": 1, "b": {"c": 99, "d": 3}, "e": 10}


def test_config_loader_team_config_merges_with_platform(repo_root: Path) -> None:
    loaded = load_config(repo_root, team_name="platform")
    assert loaded.merged["qualityGates"]["requireManifest"] is True
    assert loaded.team["qualityGates"]["requireManifest"] is True


def test_config_loader_red_line_rules_cannot_be_disabled(repo_root: Path) -> None:
    with pytest.raises(ValueError, match="Red-line rule"):
        _validate_red_line_rules(
            platform={"qualityGates": {"requireManifest": True}, "redLineRules": ["qualityGates.requireManifest"]},
            merged={"qualityGates": {"requireManifest": False}},
        )


def test_config_loader_red_line_rules_pass_when_true() -> None:
    _validate_red_line_rules(
        platform={"qualityGates": {"requireManifest": True}, "redLineRules": ["qualityGates.requireManifest"]},
        merged={"qualityGates": {"requireManifest": True}},
    )


def test_config_loader_get_nested() -> None:
    data = {"a": {"b": {"c": 42}}}
    assert _get_nested(data, "a.b.c") == 42
    assert _get_nested(data, "a.b.missing") is None
    assert _get_nested(data, "x.y.z") is None


def test_config_loader_load_scaffold_config(repo_root: Path) -> None:
    scaffold_config = load_scaffold_config(repo_root, "lightweight-layered")
    assert scaffold_config["architectureMode"] == "lightweight-layered"
    assert scaffold_config["version"] == "0.1.0"
    assert len(scaffold_config["baseDependencies"]) >= 4
