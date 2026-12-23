# Paradox Lab

> *Every clue tells a story. Not every story is true.*

A detective game that generates its own mysteries, with a built-in AI and Data Structures & Algorithms lab. You read the case, study the evidence and accuse a suspect. A logic solver and a machine learning model examine the same case, and they don't always agree.

Built by Azaan Alam, Muzammil Naqvi and M. Ibad.

## How it works

1. Choose a mystery (theft, missing person or murder) and a difficulty.
2. The generator creates a case with a hidden culprit.
3. The validator accepts it only if the logic solver finds exactly one possible culprit.
4. You investigate, build your theory on the evidence board and accuse.
5. The AI Lab shows how the solver and the ML model judged the same suspects.

| Difficulty | Suspects | Clues |
| :--- | :---: | :---: |
| Easy | 3–4 | 6–8 |
| Medium | 5 | 10–12 |
| Hard | 6–8 | 14–17 |

## The logic solver

The solver checks each suspect against the clues using four rules: evidence exclusion, required presence, timeline overlap and alibi conflict. A suspect who survives every clue is a candidate.

| Search | Data structure | Order of exploration |
| :--- | :--- | :--- |
| DFS with backtracking | Stack | One suspect's clue chain at a time |
| BFS | Linked queue | All suspects, level by level |
| Greedy best-first | Min-heap | Most promising suspect first |
| A* (ML-guided) | Min-heap | Progress plus estimated suspicion |

All four reach the same verdict; they differ in the order and number of states explored. The A* heuristic is not strictly admissible, so we don't claim optimality.

We also wrote our own hash table (clue lookup and rule caching), search tree (trace view), doubly linked list (What-If undo/redo) and case graph.

## The ML suspect ranker

Logistic regression (scikit-learn) ranks suspects using nine features such as motive, opportunity, access and alibi reliability. It never reads the answer and never calls the solver.

It is trained on 315 generated cases (1,616 suspect rows), with all suspects of a case kept on the same side of the train/test split.

| Metric | Held-out result |
| :--- | :---: |
| Real culprit ranked first | 77% |
| Accuracy | 0.89 |
| Precision | 0.63 |
| Recall | 0.97 |
| F1 | 0.77 |

Most suspects are innocent, so accuracy alone flatters the model. The top-ranked figure is the most useful one. These are synthetic cases, not real crimes.

**ML estimates, logic proves.** Some suspects are decoys that look guilty until a verified clue clears them.

## Run it

You need Python 3.10+ and Node.js 18+. Start from the repo root.

```bash
# Backend
pip install -r backend/requirements.txt
python ml/train.py          # once after cloning
cd backend
python -m uvicorn app.main:app --port 8000 --reload
```

```bash
# Frontend, in a second terminal
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. In the workspace, keys 1–7 switch between Case File, Suspects, Clues, Timeline, Board, AI Lab and Metrics.

On Windows PowerShell, use `npm.cmd` if `npm` is blocked.

## Tests

Train the model first, then run from the repo root:

```bash
cd backend && python -m pytest tests -q && cd ..
python -m pytest ml solver -q
```

## Project layout

| Folder | Contents |
| :--- | :--- |
| `backend/` | FastAPI service, generator, validator |
| `solver/` | Data structures, rules, search algorithms, graph |
| `ml/` | Dataset, features, training, ranking |
| `frontend/` | React, TypeScript, Vite, Tailwind, React Flow, Recharts |
| `shared/`, `docs/` | Example case JSON and notes |

## Limitations and next steps

- Cases are held in memory and are lost when the server restarts.
- Some rules depend on keywords in clue text.
- Some AI Lab endpoints can reveal the answer before an accusation.
- Next: hosting, saved games, more mystery types and server-side locking of the AI Lab.
