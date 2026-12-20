# Paradox Lab — Team Workflow

Consistent branching, commit, and review workflow for all team members.

## Branch Naming

Format: `<area>/<task>`, where `<area>` is one of:

- `backend/`
- `solver/`
- `frontend/`
- `ml/`
- `docs/`

Examples: `solver/bfs`, `backend/generator-theft`, `frontend/report`, `ml/train`.

## Commit Messages

Format: `<area>: <what changed>` in the present tense, kept small.

Examples:
- `solver: add BFS using Queue`
- `ml: add feature extraction`
- `frontend: add report screen`

## Per-Task Steps

```bash
git checkout main
git pull origin main
git checkout -b <area>/<task>

# work and commit after each working step
git add <your folder>/
git commit -m "<area>: <what changed>"

git fetch origin && git merge origin/main   # sync before opening the PR
git push -u origin <area>/<task>
```

Open a PR into `main`, have another teammate review and merge it, and delete the branch. Then run `git checkout main && git pull origin main` before starting the next task.

## Team Rules

- Each person edits only their own folder (`backend/`, `solver/`, `frontend/`, or `ml/`). `shared/` and `docs/contract.md` change only after notifying the team.
- One task per branch and one PR per task. Merge frequently.
- Commit under your own account. Nobody commits as someone else.
- Never commit `.env`, `venv/`, `node_modules/`, `.db` files, or unshared model files (e.g. `.joblib`).
- Run tests (`pytest`, `python -m unittest`, `npm run build`) before every PR.
- Each PR description states what changed, how it was tested, and who should review it.
