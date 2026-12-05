"""The scaffolded `.genesis/config.toml` must parse as TOML."""

import subprocess
import tomllib
from pathlib import Path

import pytest

from genesis import server
from genesis.scaffold import (
    scaffold_existing_repo,
    scaffold_external_dev_repo,
    scaffold_new_repo,
    toml_string,
)

HOSTILE_GOAL = (
    'Build a "tiny" game.\n'
    "name = not-the-project\n"
    'Paths like C:\\temp and a run of """ three quotes.\r\n'
    "\tindented line\x07 with a bell\n"
    "[loki]\n"
    'ends in a quote"'
)
PROJECT = "hostile-goal"


def _parse(repo: Path) -> dict:
    return tomllib.loads((repo / ".genesis" / "config.toml").read_text())


def _topologies(tmp_dir: Path) -> list[Path]:
    new = tmp_dir / "new"
    scaffold_new_repo(new, HOSTILE_GOAL, PROJECT)

    existing = tmp_dir / "existing"
    existing.mkdir()
    subprocess.run(["git", "init", "-q", str(existing)], check=True)
    scaffold_existing_repo(existing, HOSTILE_GOAL, PROJECT)

    external = tmp_dir / "external"
    targets = [str(tmp_dir / "target-a"), str(tmp_dir / "target-b")]
    for target in targets:
        subprocess.run(["git", "init", "-q", target], check=True)
    scaffold_external_dev_repo(external, targets, HOSTILE_GOAL, PROJECT)
    return [new, existing, external]


def test_every_topology_writes_a_config_that_parses_and_round_trips(tmp_dir: Path) -> None:
    for repo in _topologies(tmp_dir):
        config = _parse(repo)
        assert config["project"]["name"] == PROJECT, repo.name
        assert config["project"]["goal"] == HOSTILE_GOAL, repo.name


def test_the_external_topology_round_trips_its_target_repos(tmp_dir: Path) -> None:
    targets = [str(tmp_dir / 'odd "name"\\a'), str(tmp_dir / "plain")]
    for target in targets:
        subprocess.run(["git", "init", "-q", target], check=True)
    dev = tmp_dir / "dev"
    scaffold_external_dev_repo(dev, targets, HOSTILE_GOAL, PROJECT)
    assert _parse(dev)["targets"]["repos"] == targets


def test_the_line_based_project_readers_still_find_the_project_name(tmp_dir: Path, monkeypatch) -> None:
    """log.sh greps the first `name` line; a `name = ...` line in the goal must not win."""
    repo = tmp_dir / "readers"
    scaffold_new_repo(repo, HOSTILE_GOAL, PROJECT)
    monkeypatch.chdir(repo)
    res = subprocess.run(
        [str(repo / ".genesis" / "scripts" / "log.sh"), "PreToolUse"],
        input="",
        capture_output=True,
        text=True,
        check=True,
    )
    assert f"project={PROJECT}" in res.stderr
    assert server._project_name() == PROJECT


@pytest.mark.parametrize(
    "value",
    ["", "plain", '"', '"""', "\\", "a\nb", "\r\n", "\t", "\x00\x1f\x7f", "ünïcödé ✓", 'x"'],
)
@pytest.mark.parametrize("multiline", [False, True])
def test_toml_string_round_trips(value: str, multiline: bool) -> None:
    assert tomllib.loads(f"v = {toml_string(value, multiline=multiline)}")["v"] == value
