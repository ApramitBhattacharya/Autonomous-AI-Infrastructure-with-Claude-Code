# Chapter 9 - Evaluation and Chaos Engineering - Kaos Monkey

Frozen snapshots of the two repositories as they stood at the end of this chapter. They
are plain files with no `.git`, so you can read exactly the code the chapter describes
without checking out tags yourself.

| Directory | Repository | Pinned at |
|-----------|------------|-----------|
| `genesis/` | [`Sayfan-AI/genesis`](https://github.com/Sayfan-AI/genesis) - the bootstrapper that scaffolds autonomous dev systems | `v0.5` |
| `MaKlaude/` | [`Sayfan-AI/MaKlaude`](https://github.com/Sayfan-AI/MaKlaude) - the dev system genesis bootstraps, for autonomous Kubernetes operations | `v0.6` |

**End state:** Evaluation and chaos: the replay harness, action-correctness scoring, and Kaos Monkey at both levels.

## What you need

Only if you want to *run* the code. Reading it needs nothing installed.

| Tool | Version | Needed for |
|------|---------|-----------|
| [Claude Code](https://docs.claude.com/en/docs/claude-code) | 2.1 | Running the agents. Both repos are driven through it |
| Anthropic API key | - | `ANTHROPIC_API_KEY` - powers the Claude sessions in GitHub Actions and `genesis serve` |
| Python (`python3`) | 3.12 or later, with [`uv`](https://docs.astral.sh/uv/) | `genesis/` and `.genesis/scripts/activate.sh` |
| `git` | any current | `genesis/` - scaffolding commits, publishing, and cloning dev repos |
| [`gh` CLI](https://cli.github.com) | any current | `genesis/` - repo creation, issues, workflow control. Needs `gh auth login` |
| A GitHub App | - | `genesis/` - the identity a dev system acts as. Permissions are listed in `genesis/README.md` |
| `openssl` and `curl` | any current | `.genesis/scripts/` - `activate.sh` mints the App JWT and checks App installation with them, and `log.sh` pushes hook logs with `curl` |
| Go | 1.24 | `MaKlaude/` - building and testing the dev system |
| Docker | any current | `MaKlaude/` - the container runtime under KinD |
| [KinD](https://kind.sigs.k8s.io) | `kindest/node:v1.31.2` | `MaKlaude/` - the local Kubernetes cluster its end-to-end tests run against |

Those are the versions this chapter was written and tested against. Later versions will
usually work, and the pins are what you fall back to when something behaves oddly.

### Also for this chapter

**Chaos Mesh**, installed into the KinD cluster. Use MaKlaude's own installer rather than a manual `helm install`, so you get the pinned chart version the chapter was written against:

```bash
(cd MaKlaude && task chaos:install)
```

The chaos suites skip themselves when their kubeconfig is unset, so the rest of the end-to-end tests run fine without it.

## Running it

Each snapshot carries its own README with the commands for that tree:

```bash
cat genesis/README.md
cat MaKlaude/README.md
```

A quick check that your toolchain is in order. A few genesis tests ask git what the
repo tracks, so run them on a copy that's a git repository, which also keeps the
snapshot clean:

```bash
(cp -R genesis /tmp/genesis && cd /tmp/genesis && git init -q && git add -A && uv run --frozen pytest -q)
(cd MaKlaude && go test ./...)
```

## Notes

- The nested `.github/workflows/` directories never run. GitHub Actions only executes
  workflows at a repository's own root, not inside a vendored copy.
- No credentials are vendored. The snapshots carry tracked files only, and both source
  repos gitignore their App private keys, tokens and `.env` files.
- To refresh a snapshot, see `scripts/refresh-chapter.sh` and the root `README.md`.
