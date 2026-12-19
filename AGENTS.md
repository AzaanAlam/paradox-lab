# Paradox Lab
Detective game: generator -> validator -> DSA solver -> ML ranker -> React UI.
Stack: Python/FastAPI/Pydantic/SQLAlchemy, solver in pure Python, React+TS+Vite+Tailwind.

## Rules
- Source of truth for data shapes: docs/contract.md and shared/fixtures/*.json. Never invent field names.
- Public API responses must NEVER contain solution data.
- Only edit files in the folder I name in the task. Do not change shared/ or docs/ without asking.
- Do not add dependencies without asking.
- Write pytest tests for every function. Run them before saying you're done.
- Core data structures (stack, queue, hash table, graph) are hand-written, not imported.
- Keep code simple and commented; I must be able to explain it.