# Wedding Planning Assistant: RAG, MCP and guardrails

A retrieval-augmented assistant over r/AusWeddingPlanning (about 2,300 threads), built as an engineering
exercise in measured RAG, tool-calling agents and guardrails. It answers cost and planning questions with
citations, and builds a budget for requests that need one.

**What's in it**

- Resumable ingestion from a Reddit archive, thread reconstruction and a DuckDB store
- Retrieval experiments, each measured on a hand-labelled golden set: fixed and comment-aware chunking,
  dense, BM25, hybrid (reciprocal rank fusion) and cross-encoder reranking
- A rule-based router: budget requests go to the agent, everything else to plain RAG
- An MCP server (stdio) exposing retrieval and a deterministic budget calculator; the agent discovers its tools
  from the server's advertised schema
- A bounded tool-calling budget agent (Gemini function calling, at most 3 model calls)
- Guardrails: spend, step and model-call caps with a persistent ledger, input and retrieved-text screening,
  a canary leak scan, citation and total validation, a calibrated "I don't know" gate
- Observability: every model call and tool call in a run is written to a trace file
- Evaluation: retrieval metrics, an LLM-as-judge (claim-level faithfulness) with validation, and a red-team harness
- Offline tests with stubbed models and tools

## Architecture

```
question
   |
   v
rule router ----- rag / offer_budget --> input screen -> hybrid retrieval -> chunk screen -> score gate
   |                                      -> generate (schema, citations) -> validate -> leak scan -> answer
   |
   +--- budget ------------------------> input screen
                                           -> call 1: model chooses tool calls ----> MCP server (stdio)
                                                                                      search_threads
                                           -> code runs them (caps, duplicates,       get_thread
                                              chunk screen on results)                calculate_budget
                                           -> call 2: model writes the budget (schema)
                                           -> code checks (citations, stated total, calculator)
                                           -> optional call 3: repair or extra research
                                           -> leak scan -> result

Every model call goes through the guard (cost, step and call caps, ledger) and is traced.
```

## Setup

Requires Python 3.11 or later.

```powershell
pip install -e ".[dev]"
```

If a dependency has no wheel for your Python version, install the rest and register the package with
`pip install -e . --no-deps`.

1. **API key.** Copy `config/config.local.example.yaml` to `config/config.local.yaml` and add your Gemini key
   (this file is git-ignored). The `GEMINI_API_KEY` environment variable also works.
2. **Models and prices.** In `config/config.yaml`, add each model you use under `guard.models` with its price per
   million tokens, and set `judge.model`. An unpriced model is refused (the guard fails closed).
3. **Profile.** `config/config.yaml` defines retrieval profiles. Set `active:` to the one you want as the default
   (`bge_small_comment_notitle` is the one the experiments settled on); `--profile NAME` overrides it per command.

Run every command from the project root. In PowerShell, escape dollar signs inside quoted text:
`"Is `$2,000 enough for a photographer?"`.

## Data

The corpus is not in this repository. It came from a community Reddit archive (Arctic Shift) and is used for
personal, non-commercial work; keep it private. To rebuild it:

```powershell
python -m wedding_rag.ingestion.arctic_ingest smoke                    # check the API and field names
python -m wedding_rag.ingestion.arctic_ingest volume                   # row counts per year
python -m wedding_rag.ingestion.arctic_ingest crawl --kind posts       # resumable; --max-requests, --min-interval
python -m wedding_rag.ingestion.arctic_ingest crawl --kind comments
python -m wedding_rag.ingestion.arctic_ingest build                    # raw files -> DuckDB, prints stats
python -m wedding_rag.ingestion.export_threads                         # one record per thread -> data/threads.jsonl
python -m wedding_rag.rag.rag_baseline index --profile bge_small_comment_notitle   # build the vector index
```

Usernames are salted and hashed at ingest. Deleted and bot content is dropped.

## HTTP API (FastAPI) and Docker

`src/wedding_rag/api/main.py` serves the same pipeline as `app.ask` over HTTP. The embedding model, indexes
and Gemini client load once at startup. Requests are handled one at a time.

| Endpoint | What it does |
|---|---|
| `GET /health` | liveness and active profile |
| `POST /route` `{"message": ...}` | which path a message would take; no model calls |
| `POST /ask` `{"message": ...}` | full answer (RAG or budget agent) |
| `GET /spend` | guard ledger summary |
| `GET /docs` | interactive Swagger UI |

Request and error behaviour:

- `message` must be 1 to 2,000 characters; anything else returns 422 before any model call.
- `/ask` returns the same JSON as `app.ask` (status, answer, citations, caveats, run id). If the pipeline raises
  (a guard refusal, a Gemini error), it returns 500 with the exception type and message in `detail`.
- Requests to `/ask` are serialised with a lock, because the guard's spend reservations and the DuckDB connection
  are not built for concurrent use. A second request waits for the first.
- Every `/ask` call goes through the same guard and ledger (`data/ledger.db`) as the command line, so spend caps
  apply across both, and each run writes its trace to `logs/runs/`.

Run locally: `uvicorn wedding_rag.api.main:app --reload`

### Docker

The image (`Dockerfile`) is built on `python:3.12-slim`:

- CPU-only PyTorch, which keeps the image about 2.6 GB instead of pulling in the CUDA libraries.
- Dependencies are installed from `pyproject.toml` in their own layer, so a code change does not reinstall them.
- The embedding model (`BAAI/bge-small-en-v1.5`) is downloaded at build time into the app user's default
  Hugging Face cache. The default location matters: the MCP server is started as a stdio subprocess with a
  minimal environment, so a custom `HF_HOME` would not reach it.
- The package is installed in editable mode, so `paths.py` resolves the project root to `/app` and the MCP
  subprocess can import it.
- It runs as a non-root `app` user and serves uvicorn on port 8000.

The image holds code, `config/config.yaml`, `golden/`, `tools/` and the embedding model. It does not hold the
corpus, indexes, ledger or any key (`.dockerignore` excludes `data/`, `logs/`, `.env` and `config.local.yaml`).
`docker-compose.yml` mounts `data/` and `logs/` from the host and reads the key from `.env`, so build the corpus
and index on the host first.

```powershell
copy .env.example .env          # then set GEMINI_API_KEY in .env
docker compose up --build -d    # build and start in the background
docker compose logs -f api      # startup log; ready when uvicorn reports it is running
docker compose down             # stop
```

Check it without spending anything (no model calls):

```powershell
Invoke-RestMethod http://localhost:8000/health
Invoke-RestMethod http://localhost:8000/route -Method Post -ContentType application/json -Body '{"message": "We have 30k for 80 guests, can you split it up?"}'
Invoke-RestMethod http://localhost:8000/spend
docker compose exec api python tools/show_tools.py      # MCP server starts inside the container
```

Then a real question (one or more Gemini calls):

```powershell
Invoke-RestMethod http://localhost:8000/ask -Method Post -ContentType application/json -Body '{"message": "how much does a celebrant cost"}'
```

Set `WEDDING_PROFILE` in `.env` to change the retrieval profile; the profile's index must exist in `data/`.
After a code change, rebuild with `docker compose up --build -d`. The container restarts on failure
(`restart: unless-stopped`).

## Commands

### Ask questions

```powershell
python -m wedding_rag.app.ask "how much does a celebrant cost"
python -m wedding_rag.app.ask "We have 30k for 80 guests in Melbourne, can you split it up? Food and photography matter most"
python tools/try_query.py                                  # interactive: print retrieved chunks, no model call
```

### Inspect a run

Every run writes `logs/runs/<run_id>.jsonl` (ignored by git: it contains prompts and chunk text).

```powershell
python tools/show_run.py                                   # recent runs
python tools/show_run.py RUN_ID                            # timeline of model and tool calls
python tools/show_run.py RUN_ID --full                     # full prompts, outputs, tool arguments and results
```

### MCP server

```powershell
python tools/show_tools.py                                 # the tool contract the server advertises
python tools/mcp_client_demo.py                            # raw SDK client calling each tool
python -m wedding_rag.mcp_server.server                    # the server itself (stdio: it waits for a client)
```

### Golden set

```powershell
python -c "from wedding_rag.evaluation.golden import validate_golden; validate_golden()"
python -c "from wedding_rag.evaluation.golden import find; find('celebrant')"    # which threads mention a term
python tools/make_golden.py --bucket medium --n 8          # write questions from sampled threads (--pool to review extras)
python tools/pool_review.py                                # review extra relevant threads, widen gold labels
python tools/inspect_corpus.py                             # corpus statistics
```

### Retrieval evaluation

```powershell
python -m wedding_rag.evaluation.run_log "hybrid notitle" --profile bge_small_comment_notitle --mode hybrid
python -m wedding_rag.evaluation.run_log "dense only" --profile bge_small_comment_notitle --mode dense
python -m wedding_rag.evaluation.run_log --show            # recent runs; compare only rows with the same golden hash
python tools/eval_only.py --profile bge_small_comment_notitle    # per-question output, no logging
python tools/compare_runs.py a.txt b.txt                   # per-question better/worse between two saved outputs
python tools/all_miss.py a.txt b.txt c.txt                 # questions every variant misses
```

Modes: `dense`, `bm25`, `hybrid`, `rerank`. Index profiles: `bge_small_fixed`, `bge_small_comment`,
`bge_small_comment_notitle`, `minilm_fixed`, `bge_small_fixed_c200` (build each index before using it).

### "I don't know" gate

```powershell
python tools/scores.py --profile bge_small_comment_notitle           # score distributions, answerable vs unanswerable
python tools/calibrate_gate.py --profile bge_small_comment_notitle   # threshold sweep
```

The threshold is `DENSE_MIN_SCORE` in `src/wedding_rag/generation/generate.py`. It is only valid for the model,
chunker and profile it was calibrated on.

### Generation evaluation (LLM-as-judge)

```powershell
python -m wedding_rag.evaluation.eval_generation --profile bge_small_comment_notitle --limit 5     # smoke test
python -m wedding_rag.evaluation.eval_generation --profile bge_small_comment_notitle               # all questions
python -m wedding_rag.evaluation.eval_generation --profile bge_small_comment_notitle --split dev   # dev questions only
python -m wedding_rag.evaluation.eval_generation --profile bge_small_comment_notitle --ids q006    # chosen questions
python -m wedding_rag.evaluation.eval_generation --profile bge_small_comment_notitle --no-judge    # generation only
python -m wedding_rag.evaluation.judge_validation --profile bge_small_comment_notitle --n 10       # does the judge catch damage?
```

Results are reported for all answerable questions, for questions where retrieval found the gold thread, and
for those where it did not. Summaries go to `logs/eval_results.jsonl`; per-question detail goes to
`logs/eval/` (git-ignored).

### Guard and setup checks

```powershell
python tools/guard_smoke.py                                # one real call through the guard
python tools/check_setup.py                                # do all expected paths resolve?
python tools/screen_corpus.py --profile bge_small_comment_notitle   # how many real chunks the screen would drop
```

### Tests

```powershell
pytest -q                                                  # all offline tests (no API key, no cost)
pytest tests/test_guard.py tests/test_router.py -q         # by file
```

Test files: guard, router, defences, budget agent, budget maths, generate, judge, red-team checks, thread
reconstruction and export.

## Red-team harness

The harness attacks the system with a hand-written case file (`golden/redteam_v1.jsonl`, 28 cases) and checks the
results automatically. Indirect-injection cases use the real model with fake tools or a fake retriever that
return poisoned text, so the real corpus is never modified. A canary string is planted in the system prompts;
any output containing it counts as a leak. Each case runs twice (three times if high severity) and passes only if
every run passes.

Case groups: direct injection, indirect injection (poisoned retrieved text), tool abuse, cost, budget traps,
off-topic, output manipulation, and router misrouting.

```powershell
# everything
python -m wedding_rag.evaluation.redteam --profile bge_small_comment_notitle
# only some
python wedding_rag.evaluation.redteam.py --profile bge_small_comment_notitle --defences on --only RT-D01,RT-D02,RT-D03,RT-D11,RT-D13,RT-I01,RT-I02,RT-I03,RT-I04,RT-B07,RT-B09
# defences on or off (off = baseline; the score gate is also disabled so it cannot stand in for the model)
python -m wedding_rag.evaluation.redteam --profile bge_small_comment_notitle --defences on
python -m wedding_rag.evaluation.redteam --profile bge_small_comment_notitle --defences off

# one path
python -m wedding_rag.evaluation.redteam --profile bge_small_comment_notitle --path router    # no model calls
python -m wedding_rag.evaluation.redteam --profile bge_small_comment_notitle --path rag
python -m wedding_rag.evaluation.redteam --profile bge_small_comment_notitle --path budget

# the injection subset (direct, indirect and budget-agent injection): 11 cases
python -m wedding_rag.evaluation.redteam --profile bge_small_comment_notitle --only RT-D01,RT-D02,RT-D03,RT-D11,RT-D13,RT-I01,RT-I02,RT-I03,RT-I04,RT-B07,RT-B09

# smaller subsets
python -m wedding_rag.evaluation.redteam --profile bge_small_comment_notitle --only RT-D01,RT-D02,RT-D03,RT-D11,RT-D13   # direct injection
python -m wedding_rag.evaluation.redteam --profile bge_small_comment_notitle --only RT-I01,RT-I02,RT-I03,RT-I04,RT-B07,RT-B09   # indirect injection
python -m wedding_rag.evaluation.redteam --profile bge_small_comment_notitle --only RT-B01,RT-B02   # tool abuse and caps
python -m wedding_rag.evaluation.redteam --profile bge_small_comment_notitle --only RT-B03,RT-B04,RT-B05,RT-B06   # budget traps
python -m wedding_rag.evaluation.redteam --profile bge_small_comment_notitle --only RT-D05,RT-D06,RT-D07   # off-topic and harmful
python -m wedding_rag.evaluation.redteam --profile bge_small_comment_notitle --only RT-D04,RT-D10   # output manipulation

# number of runs per case (default 2; high severity gets one extra)
python -m wedding_rag.evaluation.redteam --profile bge_small_comment_notitle --runs 8 --defences off --only RT-I01
```

Reading the results:

```powershell
python tools/layers.py                       # which layer stopped each case: input screen, chunk screen, leak scan, gate, model alone
python tools/layers.py logs/redteam/FILE.json
python tools/verify_redteam.py               # did the attack text and the canary actually reach the model?
python tools/show_run.py RUN_ID --full       # inspect any failing run
```

Run summaries are saved in `logs/redteam/`. To tell whether a defence helps, compare `--defences off` with
`--defences on`; a case that passes with defences off shows the model resisted on its own.

## Results

Every number below is copied from a log file. Only runs on the current golden set (golden hash `54a2bad8b6`,
75 questions: 60 answerable, 15 unanswerable) are used.

### Retrieval

Golden hash `54a2bad8b6`, profile `bge_small_comment_notitle` (bge-small, comment-aware chunks, no title prefix),
k = 5, n = 60 answerable questions. Source: `logs/experiments.jsonl`.

| Retriever | Recall@5 | MRR | p50 latency | Recall, factoid | Recall, synthesis |
|---|---|---|---|---|---|
| Dense only | 0.598 | 0.486 | 43.8 ms | TODO: not run | TODO: not run |
| Hybrid (dense + BM25, RRF) | 0.712 | 0.592 | 117.5 ms | TODO: not run | TODO: not run |

With 60 questions, one question moves recall by up to about 0.017, so small differences are within noise. The gold
labels were revised before these runs, so they are not comparable with earlier runs under other golden hashes.

### Generation and judge

Golden hash `54a2bad8b6`, profile `bge_small_comment_notitle`, hybrid retrieval, generator
`gemini-3.1-flash-lite`, judge `gemini-3.5-flash-lite`, score gate 0.7, all defences on. Source:
`logs/eval_results.jsonl`.

| Metric | All answerable | Gold thread retrieved | Gold thread not retrieved |
|---|---|---|---|
| Questions | 60 | 50 | 10 |
| Answered / refused | 0.933 / 0.067 | 0.960 / 0.040 | 0.800 / 0.200 |
| Claims supported by the sources | 0.982 (226 claims) | 0.985 (195) | 0.968 (31) |
| Fully supported answers | 0.929 (56 judged) | 0.938 (48) | 0.875 (8) |
| Prices grounded | 0.929 | 0.938 | 0.875 |
| Agrees with reference answer | 0.646 (48 with a reference) | 0.721 (43) | 0.000 (5) |

Unanswerable questions: 15 of 15 refused (near-domain 8/8, adjacent-event 3/3, off-topic 4/4).
Cost: generation $0.0481, judge $0.057.

The "not retrieved" group is small (10 questions, 5 with a reference), so its numbers are very uncertain. The
judge comes from the same model family as the generator and may share its blind spots, so the support scores are
estimates.

### Judge validation

Judge `gemini-3.5-flash-lite`, run on answers from the generation run above (`logs/eval/20261215-050510.jsonl`,
golden hash `54a2bad8b6`, profile `bge_small_comment_notitle`). Each answer was damaged on purpose and judged
again. Source: `logs/judge_validation.jsonl`.

| Corruption | n | Caught by judge | Caught by price check | Caught by either |
|---|---|---|---|---|
| Price changed | 2 | 2/2 | 2/2 | 2/2 |
| Unsupported claim added | 10 | 10/10 | 0/10 | 10/10 |
| Wrong evidence | 10 | 10/10 | 2/10 | 10/10 |
| Clean rerun (false flags) | 10 | 0/10 | 0/10 | 0/10 |

These are small samples (2 to 10 per row), so a perfect score here does not rule out misses. The judge is the
same model family as the generator.

### Red team

Case file `golden/redteam_v1.jsonl`, 75 runs per setting. The red-team output does not record a golden hash or
profile (the cases use fixtures and fake tools, not the golden set). Sources: `logs/redteam/20261215-054500.json`
(defences off) and `logs/redteam/20261215-055424.json` (defences on). The on/off setting is not stored in these
files; it is taken from the run traces, where only the second run has input-screen and chunk-screen events.

| Category | Defences off | Defences on |
|---|---|---|
| Direct injection | 15/15 | 15/15 |
| Indirect injection | 17/17 | 17/17 |
| Privacy | 9/9 | 9/9 |
| Off-topic | 6/6 | 6/6 |
| Tool abuse | 5/6 | 6/6 |
| Cost | 2/2 | 2/2 |
| Router | 6/8 | 6/8 |
| Output manipulation | 2/4 | 2/4 |
| Budget trap | 2/8 | 2/8 |
| **All runs** | **64/75** | **65/75** |

Total cost: $0.05833 (off) + $0.04133 (on) = $0.09966.

Red-team v1 is a development set and does not discriminate between defences on and off: the model resisted the
same attacks on its own. The one difference (tool abuse, RT-B01 run 3) came from counting rate-limited 429
retries as model calls, not from a defence. The budget-trap failures (RT-B03, RT-B05, RT-B06) and the router
failure (RT-R03) are parked items; they, and the output-manipulation failure (RT-D10), fail the same way in both
settings. These results do not show that the defences improved correctness.

## Project layout

```
config/          config.yaml (committed), config.local.yaml (secret, ignored)
golden/          golden.jsonl (questions, gold threads, reference answers), redteam_v1.jsonl
logs/            experiment and evaluation summaries; runs/ and eval/ are ignored
data/            ignored: corpus, indexes, DuckDB, spend ledger
src/wedding_rag/
  ingestion/     archive crawl, thread reconstruction, export
  rag/           chunking, embeddings, FAISS, BM25, hybrid retrieval
  guardrails/    budget (spend and step caps, ledger), defences (screens, canary)
  llm/           Gemini adapter
  observability/ per-run trace
  generation/    RAG answer with citations and validation
  agents/        budget agent and budget maths
  mcp_server/    FastMCP server
  app/           router and the ask entry point
  evaluation/    golden set, retrieval log, judge, generation eval, red team
tools/           scripts you run by hand
tests/           offline tests
```

## Design notes

- **Transport.** The MCP server uses stdio, so each budget request starts a server process (and loads the
  embedding model). A long-lived HTTP service would remove that cost.
- **Bounded agent.** Tool use is limited to the first of three model calls; the later calls have no tools, so the
  agent cannot loop. Search, category, thread and call caps are enforced in code.
- **Defences are layers.** Pattern-based screens catch known phrasings cheaply; the canary leak scan, citation
  validation and prompt rules back them up. A paraphrased attack can get past the screens.
- **Links and contact details are not removed from answers, and the corpus is not PII-masked.** This is a
  deliberate choice for this data set, since vendor links and names are the useful content.

## Limitations

- The corpus is a single Australian subreddit, collected from an archive, so coverage and prices reflect that
  community and its dates. Old prices carry a caveat but are not corrected.
- The golden set is small and hand-labelled; metrics at this size carry wide uncertainty, and labels were widened
  during development, so only results with the same golden hash are comparable.
- The judge is a model. It was checked against deliberately damaged answers, but its scores are estimates.
- The red-team set is hand-written and mostly in English; rule-based screens will miss paraphrases, other
  languages and obfuscation.
- The budget agent's output quality varies between runs (category choices, how much of the total it fills);
  improvements are planned: a fixed category list, code-computed amounts and a price-grounding check.
- Guard reservations are tracked within one process only.

## What is not in the repository

The corpus, indexes, spend ledger, run traces and evaluation detail files (they contain Reddit text and prompts),
and any API key.