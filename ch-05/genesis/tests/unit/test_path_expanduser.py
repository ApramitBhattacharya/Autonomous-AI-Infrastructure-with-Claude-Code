"""Unit tests verifying ~ expansion across scaffold and GitHub entrypoints."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from genesis import github, scaffold


@pytest.fixture()
def fake_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("GENESIS_CONFIG_DIR", "~/custom-genesis-cfg")
    monkeypatch.setenv("GIT_AUTHOR_NAME", "Test User")
    monkeypatch.setenv("GIT_AUTHOR_EMAIL", "test@example.com")
    monkeypatch.setenv("GIT_COMMITTER_NAME", "Test User")
    monkeypatch.setenv("GIT_COMMITTER_EMAIL", "test@example.com")
    return home


def test_scaffold_new_repo_expands_tilde(
    fake_home: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    work = tmp_path / "cwd"
    work.mkdir()
    monkeypatch.chdir(work)

    scaffold.scaffold_new_repo(Path("~/git/MaKlaude"), "Build MaKlaude", "MaKlaude")

    assert (fake_home / "git" / "MaKlaude" / ".genesis" / "config.toml").is_file()
    assert (fake_home / "custom-genesis-cfg" / ".env").is_file()
    assert not (work / "~").exists()


def test_scaffold_existing_repo_expands_tilde(
    fake_home: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    existing = fake_home / "git" / "existing-app"
    existing.mkdir(parents=True)
    subprocess.run(["git", "init", str(existing)], check=True, capture_output=True)
    (existing / "app.txt").write_text("hello\n")
    subprocess.run(["git", "-C", str(existing), "add", "-A"], check=True, capture_output=True)
    subprocess.run(
        ["git", "-C", str(existing), "commit", "-m", "init"],
        check=True,
        capture_output=True,
    )

    work = tmp_path / "cwd"
    work.mkdir()
    monkeypatch.chdir(work)

    scaffold.scaffold_existing_repo(Path("~/git/existing-app"), "Improve app", "existing-app")

    assert (existing / ".genesis" / "config.toml").is_file()
    assert not (work / "~").exists()


def test_scaffold_external_dev_repo_expands_tilde(
    fake_home: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    work = tmp_path / "cwd"
    work.mkdir()
    monkeypatch.chdir(work)

    scaffold.scaffold_external_dev_repo(
        Path("~/git/dev-hub"), ["org/repo-a"], "Manage fleet", "dev-hub"
    )

    assert (fake_home / "git" / "dev-hub" / ".genesis" / "config.toml").is_file()
    assert not (work / "~").exists()


def test_publish_to_github_expands_tilde(
    fake_home: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    scaffold.scaffold_new_repo(Path("~/git/MaKlaude"), "Build MaKlaude", "MaKlaude")
    expected_repo = fake_home / "git" / "MaKlaude"

    seen_cwds: list[Path] = []

    def fake_run_gh(args: list[str], cwd: Path | None = None) -> str:
        if cwd is not None:
            seen_cwds.append(cwd)
        if args[:2] == ["workflow", "list"]:
            return '[{"id": 1, "name": "wf", "state": "active"}]'
        if args[:2] == ["issue", "create"]:
            return "https://github.com/Sayfan-AI/MaKlaude/issues/1"
        return ""

    monkeypatch.setattr(github, "_run_gh", fake_run_gh)
    monkeypatch.setattr(github, "push_to_github", lambda repo_path, url: seen_cwds.append(repo_path))

    work = tmp_path / "cwd"
    work.mkdir()
    monkeypatch.chdir(work)

    url = github.publish_to_github(
        Path("~/git/MaKlaude"), "MaKlaude", "Build MaKlaude", org="Sayfan-AI", private=True
    )

    assert url == "https://github.com/Sayfan-AI/MaKlaude"
    assert seen_cwds
    assert all(p == expected_repo for p in seen_cwds)
    assert not (work / "~").exists()
