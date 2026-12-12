# Chapter 8 - Observability - Watching the Watchers

Frozen snapshots of the two repositories as they stood at the end of this chapter. They
are plain files with no `.git`, so you can read exactly the code the chapter describes
without checking out tags yourself.

| Directory | Repository | Pinned at |
|-----------|------------|-----------|
| `genesis/` | [`Sayfan-AI/genesis`](https://github.com/Sayfan-AI/genesis) - the bootstrapper that scaffolds autonomous dev systems | `v0.4` |
| `MaKlaude/` | [`Sayfan-AI/MaKlaude`](https://github.com/Sayfan-AI/MaKlaude) - the dev system genesis bootstraps, for autonomous Kubernetes operations | `v0.5` |

**End state:** Observability: hooks to Loki, the activity dashboard, session cost and the continuation ladder.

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

- A free **Grafana Cloud** account, for Loki and the dashboards built on it. The chapter uses the free tier throughout:
  - `GENESIS_LOKI_URL`, `GENESIS_LOKI_USER` and `GENESIS_LOKI_TOKEN` (a `glc_...` Loki access-policy token with `logs:write`) push hook logs from `.genesis/scripts/log.sh`.
  - `GRAFANA_URL` and `GRAFANA_TOKEN` (a `glsa_...` Grafana service-account token with the Editor role, separate from `GENESIS_LOKI_TOKEN`) authenticate `genesis/scripts/upload-dashboard.sh`.
- Optional `GENESIS_COST_CEILING` (a USD limit such as `5`) caps cumulative session spend across a local `genesis serve` continuation chain.

Put these in `~/.config/genesis/.env` (or export them in your shell). Nothing here is committed.

## Running it

Each snapshot carries its own README with the commands for that tree:

```bash
cat genesis/README.md
cat MaKlaude/README.md
```

To run the local control plane (`genesis serve`) from inside a clone of a managed dev repo:

```bash
uv run --project /path/to/ch-08/genesis --frozen genesis serve
```

(Or install the CLI once with `(cd genesis && uv tool install .)` and run `genesis serve` directly.)

A quick check that your toolchain is in order (`MaKlaude/test/devsystem/gitignore_test.go` calls `git check-ignore`, so running on a `/tmp` copy initialized with `git init -q` keeps the snapshot clean and works even on a ZIP download with no `.git`):

```bash
(cd genesis && uv run --frozen pytest -q)
(cp -R MaKlaude /tmp/MaKlaude && cd /tmp/MaKlaude && git init -q && go test ./...)
```

## Notes

- The nested `.github/workflows/` directories never run. GitHub Actions only executes
  workflows at a repository's own root, not inside a vendored copy.
- No credentials are vendored. The snapshots carry tracked files only, and both source
  repos gitignore their App private keys, tokens and `.env` files.
- To refresh a snapshot, see `scripts/refresh-chapter.sh` and the root `README.md`.
