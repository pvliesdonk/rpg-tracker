---
type: Reference
title: Semantic search with embeddings beside SQLite
description: How markdown-vault-mcp pairs FTS5 with vectors, what sqlite-vec and float32 BLOBs offer, how Ollama serves embeddings, how multilingual models compare for short Dutch and English texts on a CPU, what a remote API receives, how RRF merges rankings, and which models find a bugbear for "the session with the goblin".
subject_version: "markdown-vault-mcp 6489ba4 (read and run); sqlite-vec 0.1.9; Ollama 0.40.25; sentence-transformers 6.3.0, torch 2.16.0+cpu; fastembed 0.10.0 (read); the named models' cards and the MTEB leaderboard as of 21-22 December 2026; python:3.15-slim at the Dockerfile's digest (Python 3.15.3, SQLite 3.46.1); Cormack et al. 2009"
valid_for: "sqlite-vec 0.1.x; markdown-vault-mcp 8.x; Ollama 0.40.x; sentence-transformers 6.x; model cards, leaderboard and vendor pages as of December 2026 (re-read on review)"
generated:
  by: process:researching-references
  at: 2026-12-22T08:27:15+01:00
stale_after: 2027-06-22T00:00:00+00:00
verified:
  - by: process:researching-references
    at: 2026-12-22T08:27:15+01:00
status: stable
sources:
  - id: mvm-embeddings
    title: 'markdown-vault-mcp, docs/use/embeddings.md at 6489ba4'
    resource: https://github.com/pvliesdonk/markdown-vault-mcp/blob/6489ba4/docs/use/embeddings.md
    accessed: 2026-12-22
  - id: mvm-stores
    title: 'markdown-vault-mcp, docs/use/embedding-stores.md'
    resource: https://github.com/pvliesdonk/markdown-vault-mcp/blob/6489ba4/docs/use/embedding-stores.md
    accessed: 2026-12-22
  - id: mvm-state
    title: 'markdown-vault-mcp, docs/use/embedding-state.md'
    resource: https://github.com/pvliesdonk/markdown-vault-mcp/blob/6489ba4/docs/use/embedding-state.md
    accessed: 2026-12-22
  - id: mvm-src
    title: 'markdown-vault-mcp source at 6489ba4; claims name the file'
    resource: https://github.com/pvliesdonk/markdown-vault-mcp/tree/6489ba4/src/markdown_vault_mcp
    accessed: 2026-12-22
  - id: vec-docs
    title: 'sqlite-vec site/ and ARCHITECTURE.md at 04d28bd; claims name the file'
    resource: https://github.com/asg017/sqlite-vec/tree/04d28bd/site
    accessed: 2026-12-22
  - id: vec-readme
    title: 'sqlite-vec README at 04d28bd'
    resource: https://github.com/asg017/sqlite-vec/blob/04d28bd/README.md
    accessed: 2026-12-22
  - id: vec-src-019
    title: 'sqlite-vec.c at tag v0.1.9'
    resource: https://github.com/asg017/sqlite-vec/blob/v0.1.9/sqlite-vec.c
    accessed: 2026-12-22
  - id: vec-releases
    title: 'sqlite-vec GitHub releases'
    resource: https://github.com/asg017/sqlite-vec/releases
    accessed: 2026-12-22
  - id: vec-pypi
    title: 'PyPI JSON, sqlite-vec'
    resource: https://pypi.org/pypi/sqlite-vec/json
    accessed: 2026-12-22
  - id: vss-readme
    title: 'sqlite-vss README'
    resource: https://github.com/asg017/sqlite-vss/blob/main/README.md
    accessed: 2026-12-22
  - id: py-sqlite3
    title: 'Python 3.15 sqlite3, Connection.enable_load_extension'
    resource: https://docs.python.org/3.15/library/sqlite3.html#sqlite3.Connection.enable_load_extension
    accessed: 2026-12-22
  - id: sqlite-loadext
    title: 'SQLite C interface, "Enable Or Disable Extension Loading"'
    resource: https://www.sqlite.org/c3ref/enable_load_extension.html
    accessed: 2026-12-22
  - id: fastembed-pypi
    title: 'PyPI JSON, fastembed 0.10.0'
    resource: https://pypi.org/pypi/fastembed/json
    accessed: 2026-12-22
  - id: onnxruntime-pypi
    title: 'PyPI JSON, onnxruntime 1.32.0'
    resource: https://pypi.org/pypi/onnxruntime/json
    accessed: 2026-12-22
  - id: st-pypi
    title: 'PyPI JSON, sentence-transformers 6.3.0'
    resource: https://pypi.org/pypi/sentence-transformers/json
    accessed: 2026-12-22
  - id: card-e5-small
    title: 'Model card, intfloat/multilingual-e5-small'
    resource: https://huggingface.co/intfloat/multilingual-e5-small
    accessed: 2026-12-22
  - id: card-minilm
    title: 'Model card, paraphrase-multilingual-MiniLM-L12-v2'
    resource: https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
    accessed: 2026-12-22
  - id: card-bge-m3
    title: 'Model card, BAAI/bge-m3'
    resource: https://huggingface.co/BAAI/bge-m3
    accessed: 2026-12-22
  - id: card-bge-small
    title: 'Model card, BAAI/bge-small-en-v1.5'
    resource: https://huggingface.co/BAAI/bge-small-en-v1.5
    accessed: 2026-12-22
  - id: rrf
    title: 'Cormack, Clarke and Büttcher, "Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods", SIGIR 2009'
    resource: https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf
    accessed: 2026-12-22
  - id: openai-data
    title: 'OpenAI, "Data controls in the OpenAI platform"'
    resource: https://developers.openai.com/api/docs/guides/your-data
    accessed: 2026-12-22
  - id: openai-embeddings
    title: 'OpenAI, "Vector embeddings"'
    resource: https://developers.openai.com/api/docs/guides/embeddings
    accessed: 2026-12-22
  - id: ollama-docs
    title: 'Ollama docs/ at tag v0.40.25 (8a71c43); claims name the file'
    resource: https://github.com/ollama/ollama/tree/v0.40.25/docs
    accessed: 2026-12-22
  - id: ollama-releases
    title: 'Ollama release v0.40.25'
    resource: https://github.com/ollama/ollama/releases/tag/v0.40.25
    accessed: 2026-12-22
  - id: ollama-library
    title: 'Ollama library: embedding search and each model''s tags page'
    resource: https://ollama.com/search?c=embedding
    accessed: 2026-12-22
  - id: card-qwen3
    title: 'Model card, Qwen/Qwen3-Embedding-0.6B (97b0c61)'
    resource: https://huggingface.co/Qwen/Qwen3-Embedding-0.6B
    accessed: 2026-12-22
  - id: qwen3-paper
    title: 'Qwen3 Embedding paper, arXiv 2506.05176'
    resource: https://arxiv.org/abs/2506.05176
    accessed: 2026-12-22
  - id: qwen3-report
    title: 'Qwen3 Technical Report, arXiv 2505.09388'
    resource: https://arxiv.org/abs/2505.09388
    accessed: 2026-12-22
  - id: card-gemma
    title: 'EmbeddingGemma model card'
    resource: https://gemma.ai/models/embeddinggemma/model-card-v1/
    accessed: 2026-12-22
  - id: card-gemma-2
    title: 'EmbeddingGemma 2 model card (20 November 2026)'
    resource: https://gemma.ai/models/embeddinggemma/model-card-v2/
    accessed: 2026-12-22
  - id: card-arctic
    title: 'Model card, Snowflake/snowflake-arctic-embed-l-v2.0'
    resource: https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0
    accessed: 2026-12-22
  - id: card-harrier
    title: 'Model card, microsoft/harrier-oss-v1-0.6b'
    resource: https://huggingface.co/microsoft/harrier-oss-v1-0.6b
    accessed: 2026-12-22
  - id: mteb-lb
    title: 'MTEB leaderboard backend, /v1/benchmarks and its /scores; space last modified 21 December 2026'
    resource: https://mteb-leaderboard-backend.hf.space/v1/benchmarks?include_hidden=true
    accessed: 2026-12-22
---

# Semantic search with embeddings beside SQLite

Semantic search embeds each text as a vector and answers a query with the
texts whose vectors lie nearest its own. This page records how the owner's
markdown-vault-mcp does it beside FTS5, what sqlite-vec and plain BLOB columns
offer for keeping and scanning vectors in SQLite, how an embedding endpoint
(Ollama or an OpenAI-compatible API) is called, what markdown-vault-mcp does
when that endpoint is absent, down or swapped, how multilingual models
compare on short Dutch and English texts, what a remote API receives, and how Reciprocal Rank Fusion merges rankings. It
closes with the owner's example: a search for "the session with the goblin"
when the entry says "bugbear". Full-text search itself is in [text search
that ignores case and accents](sqlite-text-search.md).

## Scope

- Covers: markdown-vault-mcp's providers, stores, identity check, hybrid
  merge and behaviour without a working endpoint; sqlite-vec 0.1.9; loading an extension from Python's `sqlite3`;
  brute force over float32 BLOBs; Ollama's embedding API; Qwen3-Embedding
  and other multilingual models with their MTEB scores; OpenAI's data
  controls; RRF.
- Does not cover: ANN indexes in use, retrieval quality beyond 20 invented
  texts, sparse or multi-vector retrieval, re-ranking models, hardware sizing (speeds
  are recorded as observed on one desktop CPU).
- Depended on by: no code yet. Informs research issue #390 and a later
  search feature; the domain model lists search results among the facts
  worked out from titles, summaries and texts
  ([domain model](../../superpowers/specs/2026-12-19-domain-model.md), section 3).
- The scripts named in the markers are in the working notes on issue #390,
  not in this repository.

## Claims

### markdown-vault-mcp (commit 6489ba4, release 8.0.0 plus 95 commits)

- Providers: Ollama (default `nomic-embed-text`), FastEmbed in-process
  (default `bge-small-en-v1.5`, English by its card), `openai` and Voyage;
  remote ones receive "Document content (titles, headings, body text)".
  [source: mvm-embeddings] [source: card-bge-small]
- Ollama is called at `{OLLAMA_HOST}/v1`, OpenAI's shape, with only `model`
  and `input` (`/api/embed` with `options.num_gpu: 0` under
  `OLLAMA_CPU_ONLY`), and `/api/show` gives the context length. [source:
  mvm-src] (`providers.py` `OllamaProvider`) Its documentation runs Ollama
  as a separate process, reached from a vault server in Docker at
  `host.docker.internal`. [source: mvm-embeddings] (Ollama)
- The `openai` provider "is a generic client": any service serving `POST
  /v1/embeddings` in OpenAI's shape works through `OPENAI_BASE_URL` (with
  the API path prefix, `/v1`) and `OPENAI_EMBEDDING_MODEL`. "Each request carries
  only `model` and `input`. The server never sends `dimensions` or
  `user`"; items are put back in order by `index`; a model it has no
  context table for gets a 1,500-character chunk cap. [source:
  mvm-embeddings] (OpenAI-compatible endpoints)
- With no provider set it picks one: OpenAI if `OPENAI_API_KEY` is set,
  then Ollama "if `OLLAMA_HOST` is reachable", then FastEmbed if installed,
  so a key exported for another tool switches the provider. Each request
  has a budget, `MARKDOWN_VAULT_MCP_EMBED_TIMEOUT_S` (30 s). [source:
  mvm-embeddings] (Auto-detection; Slow or CPU-only backends)
- Only the Voyage provider embeds queries differently from documents; every
  other provider's `embed_query` is `embed`, so no query instruction or
  prefix reaches Ollama or FastEmbed. [source: mvm-src] (`providers.py`)
- A note is chunked at its headings while a chunk exceeds `min(1500,
  round(context × 2.8))` characters, each embedded as it is by default.
  [source: mvm-src] (`scanner.py`, `embed_text.py`)
- The default store is its own SQLite file beside the keyword index:
  `chunks(id, path, ordinal, folder, vector BLOB, metadata TEXT)` holds one
  little-endian float32 BLOB per vector, each write one `BEGIN IMMEDIATE`
  database transaction. The alternatives are `numpy` and `postgres`
  (pgvector). [source: mvm-src] (`stores/sqlite_vectors.py`) [source:
  mvm-stores]
- No file in the repository names sqlite-vec, sqlite-vss, `vec0` or
  `load_extension`. [observed: `grep -rniE
  'sqlite-vec|sqlite_vec\b|sqlite-vss|\bvec0\b|load_extension'` over the
  clone at 6489ba4, its own `sqlite_vectors` excluded: no hits]
- Search is "a full linear scan and sort regardless of limit"; at 22,764
  sections of 1,024 dimensions the SQLite store answered 95 in 100
  searches within 140 to 159 ms.
  [source: mvm-src] (`managers/search.py`, `stores/_resident.py`) [source:
  mvm-stores]
- Hybrid mode merges BM25 and vector rankings by RRF with `_RRF_K = 60` per
  `(path, heading)`, from at least 50 keyword and 1,000 vector candidates.
  [source: mvm-src] (`managers/search.py`)

### markdown-vault-mcp when the endpoint is absent, down or swapped

- Vectors live apart from the keyword index; losing them "never loses a
  note", and a copy takes "about `4 × chunks × dimensions` bytes". [source:
  mvm-state] The store opens on first use, because "a provider that is down
  must not stop a vault from being built". [source: mvm-src]
  (`managers/_vector_slot.py`)
- Each document's rows carry its `content_hash` as a token; a pass embeds
  "only the chunks whose input the store holds no vector for", a document
  whose request fails keeps its old rows and is retried on the next pass,
  and a failed shared request is retried per document. [source: mvm-src]
  (`indexing/embedding_reconciler.py`) [source: mvm-embeddings]
- Each store records an identity (provider, model, variant, text format,
  dimension); a mismatch rebuilds the store into a fresh generation, and a
  damaged store is renamed `.corrupt-<time>` and rebuilt. The base URL is
  not in the identity, so another vendor under the same model name "goes
  undetected: vectors from two different models end up in one index".
  [source: mvm-src] (`stores/_identity.py`, `managers/_vector_slot.py`)
  [source: mvm-embeddings] Switching provider, model, dimensions or the text
  sent embeds every note again. [source: mvm-state]
- The default search mode, `auto`, is hybrid when a provider is configured
  and keyword when none is; an explicit mode "is honoured verbatim,
  including when it cannot be served". [source: mvm-src]
  (`managers/search.py` `_resolve_mode`, `_vectors_available`)

Observed with a provider that raises `ConnectionError` while "down", three
notes [observed: `mvm_outage.py`, markdown-vault-mcp at 6489ba4 with numpy
2.5.5 in `python:3.15-slim` at the Dockerfile's digest]:

- Endpoint down: keyword search answered; the default search and
  `mode=semantic` raised the provider's `ConnectionError`. The same after a
  restart with the endpoint down, where the keyword index still built.
- A note added while down entered the keyword index and keyword search
  found it; its vectors were skipped (`reindex_inline_embed_failed_docs
  ... action=vectors_kept_retry_on_build`) and `build_embeddings` returned
  0. Once the endpoint was back, hybrid search returned that note from the
  keyword channel alone until `build_embeddings` embedded its one chunk.
- A restart under another model name, or the same name with 48 dimensions
  instead of 32, rebuilt the store at the first semantic search
  (`vector_store_rebuild_started reason=StoreIncompatibleError`, then
  `reason=dimension`) and embedded all three notes before answering.
- With no provider the default search was keyword, and `mode=semantic`
  raised "Semantic search is not enabled on this server; search with
  mode='keyword' instead."

### sqlite-vec

- sqlite-vss "is not in active development"; its author moved to
  sqlite-vec. [source: vss-readme] sqlite-vec "is a pre-v1"; the latest
  stable release is 0.1.9 (31 March 2026), and 0.1.10 alphas (to 18 May
  2026) add ANN indexes. [source: vec-readme] [source:
  vec-releases] [source: vec-pypi] Its default branch has had no commit since
  18 May 2026. [observed: `gh api repos/asg017/sqlite-vec/commits/main`]
- Stable sqlite-vec is "(currently) brute-force only": that guide last
  edited in July 2024, and 0.1.9's source has no DiskANN code. [source:
  vec-docs] (`guides/binary-quant.md`) [observed: the guide's git log; `git show
  v0.1.9:sqlite-vec.c | grep -ci diskann` gives 0]
- Vectors go in `vec0` virtual tables, queried `WHERE e MATCH :q AND k =
  10` (L2 unless `distance_metric=cosine`), or in ordinary BLOB columns
  scored with `vec_distance_cosine`; `vec0` packs 1,024 vectors per chunk
  and allocates each chunk whole. [source: vec-docs] (`features/knn.md`,
  `ARCHITECTURE.md`) [source: vec-src-019]
- The wheel installs on Python 3.15 and loads between
  `enable_load_extension(True)` and `(False)` [source: vec-docs]
  (`using/python.md`), a method only a Python built with
  `--enable-loadable-sqlite-extensions` has [source: py-sqlite3]; SQLite
  advises keeping the SQL function `load_extension()` off "to prevent SQL
  injections". [source: sqlite-loadext]
- In the image `SELECT load_extension(...)` is "not authorized" before
  enabling and after disabling again; a wrong-length vector fails with
  "Dimension mismatch"; a connection without the extension gets "no such
  module: vec0" but reads the shadow tables. [observed: `vec_load.py`, in `python:3.15-slim` at the Dockerfile's digest (Python 3.15.3, SQLite 3.46.1)]

### Observed: brute force over float32 vectors

Random unit vectors, top 10 by cosine, median of seven runs in ms, the three
methods agreeing every time. "Read" is `SELECT` plus `np.frombuffer`;
"score" is `matrix @ q` on the matrix in memory. [observed:
`vector_bench.py`, numpy 2.5.5, sqlite-vec 0.1.9, in `python:3.15-slim` at the Dockerfile's digest (Python 3.15.3, SQLite 3.46.1), i7-11700K]

| Dims | Rows | BLOB table file | `vec0` file | numpy read | numpy score | `vec0` KNN | `vec_distance_cosine` |
|---|---|---|---|---|---|---|---|
| 384 | 10,000 | 20.5 MB | 16.0 MB | 21.3 | 6.0 | 10.2 | 12.7 |
| 384 | 50,000 | 102.7 MB | 78.3 MB | 115.5 | 6.5 | 46.4 | 62.9 |
| 1,024 | 10,000 | 46.1 MB | 42.3 MB | 22.8 | 4.6 | 24.6 | 23.6 |
| 1,024 | 50,000 | 230.5 MB | 206.9 MB | 193.2 | 9.3 | 111.4 | 126.9 |

- A float32 vector takes 4 bytes per dimension; the BLOB table grew by about
  2,050 bytes a row at 384 dimensions and 4,610 at 1,024. A 20-row `vec0`
  table already took 1.61 MB at 384 dimensions and 4.24 MB at 1,024, one
  preallocated chunk.

### Ollama as the embedding service

- Ollama is a server of its own; the latest release is 0.40.25 (19 December
  2026), and its amd64 image is 5.11 GB. [source: ollama-releases]
  [observed: `docker images`]
- `POST /api/embed` takes `model` and `input`, a string or an array of
  strings (one request embeds a batch), plus `truncate` ("truncates the end of each
  input to fit within context length", default `true`, an error when
  `false`), `options`, `keep_alive` (default `5m`) and `dimensions`. It
  "returns L2‑normalized (unit‑length) vectors". [source: ollama-docs]
  (`api.md`, `capabilities/embeddings.mdx`)
- `/v1/embeddings` accepts `model`, `input` (strings), `encoding format` and
  `dimensions`, but not `user` or token arrays. [source: ollama-docs]
  (`api/openai-compatibility.mdx`)
- With under 24 GiB of VRAM the default context is 4k tokens; a model stays
  loaded for 5 minutes (`OLLAMA_KEEP_ALIVE`); on a CPU up to 3 models are
  loaded at once (`OLLAMA_MAX_LOADED_MODELS`), and each processes 1 request
  at a time unless `OLLAMA_NUM_PARALLEL` says otherwise. [source:
  ollama-docs] (`context-length.mdx`, `faq.mdx`)
- With `dimensions: 256` Qwen3-Embedding-0.6B returned a unit vector equal to
  the renormalised first 256 values of its 1,024; `/v1/embeddings` honoured
  `dimensions` too; 50,000 words were truncated silently, and with
  `truncate: false` refused with HTTP 400 "the input length exceeds the
  context length"; `keep_alive: 0` unloaded the model. [observed:
  `ollama_api_checks.py`, Ollama 0.40.25 in a throwaway `ollama/ollama:0.40.25` container on an Intel i7-11700K without a GPU, 22 December 2026]
- Loaded, `/api/ps` gave Qwen3-Embedding 0.6B 1.24 GB and 4B 3.46 GB,
  EmbeddingGemma 0.69 GB, EmbeddingGemma 2 0.53 GB, bge-m3 and arctic-embed2
  1.24 GB. [observed: `ollama_goblin.py`, same container]

### Qwen3-Embedding

- Apache-2.0; 0.6B (28 layers), 4B and 8B; 32K context; up to 1,024, 2,560
  and 4,096 dimensions, with "user-defined output dimensions ranging from 32
  to 1024" for 0.6B (MRL); "over 100 languages". [source: card-qwen3]
- It is "Instruction Aware": a query is written `Instruct:
  {task}\nQuery:{query}`, a document without one; instructions "typically
  yields an improvement of 1% to 5%", and in multilingual use the card
  advises writing them in English. [source: card-qwen3] The paper puts
  instruction and query in one input, leaves the document as it is, and
  takes the last layer's state at `[EOS]` as the embedding. [source:
  qwen3-paper]
- Ollama's library has `qwen3-embedding` at 0.6b (639 MB, Q8_0, 32K context),
  4b (2.5 GB) and 8b (4.7 GB). [source: ollama-library]
- Through Ollama (Q8_0, `Query:{q}`) and sentence-transformers 6.3.0 (bf16,
  `Query: {q}`) the better bugbear text's rank differed by at most one
  place in each run below, and either bugbear text's by at most two.
  [observed: `ollama_goblin.py` and `st_instruct.py`]

### Candidate models

From the MTEB leaderboard's backend on 22 December 2026 (space last modified
21 December): the Retrieval mean of MTEB(nld, v1), the Dutch benchmark, and of
MTEB(Multilingual, v2), × 100, ordered by the Dutch score; "—" is no score. The site's menu
shows the Dutch benchmark but not the multilingual one, which the API
still serves as v2, v2.1 and v2.2 (v2.2 scores higher throughout).
[source: mteb-lb] [observed: `mteb_pick.py` over the `/scores` JSON]
Sizes and tags are from Ollama's library [source: ollama-library].

| Model | Params | Dims | Tokens | Licence | Dutch retr. | MMTEB retr. | Ollama |
|---|---|---|---|---|---|---|---|
| Qwen3-Embedding-8B | 7.6 B | 4,096 | 32,768 | Apache-2.0 | 66.82 | 70.88 | `:8b` 4.7 GB |
| Qwen3-Embedding-4B | 4.0 B | 2,560 | 32,768 | Apache-2.0 | 65.13 | 69.60 | `:4b` 2.5 GB |
| snowflake-arctic-embed-l-v2.0 | 0.57 B | 1,024 | 8,192 | Apache-2.0 | 62.70 | 58.36 | `snowflake-arctic-embed2` 1.2 GB |
| embeddinggemma-300m | 0.31 B | 768 | 2,048 | Gemma | 61.70 | 62.49 | `embeddinggemma:300m` 622 MB |
| bge-m3 | 0.57 B | 1,024 | 8,192 | MIT | 60.05 | 54.59 | `bge-m3` 1.2 GB |
| harrier-oss-v1-0.6b | 0.60 B | 1,024 | 32,768 | MIT | 59.20 | 70.75 | community upload only |
| granite-embedding-311m-multilingual-r2 | 0.31 B | 768 | 8,192 | Apache-2.0 | 58.66 | 65.21 | not found |
| Qwen3-Embedding-0.6B | 0.60 B | 1,024 | 32,768 | Apache-2.0 | 54.95 | 64.65 | `qwen3-embedding:0.6b` 639 MB |
| granite-embedding-278m-multilingual | 0.28 B | 768 | 512 | Apache-2.0 | 52.42 | 52.20 | `granite-embedding:278m` 563 MB |
| mxbai-embed-large-v1 | 0.34 B | 1,024 | 512 | Apache-2.0 | 38.71 | 40.30 | 670 MB |
| EmbeddingGemma 2 (text part) | 0.27 B | 768 | 8,192 | Apache-2.0 | — | 60.60 | `embeddinggemma-2:270m` 304–378 MB |
| nomic-embed-text-v2-moe | 0.48 B | 768 | 512 | Apache-2.0 | — | 57.21 | 958 MB |

- harrier-oss-v1 (March 2026) is 78% zero-shot on the multilingual
  benchmark (the share of its tasks whose training data the model did not
  see), the other models in the table 96 to 100%, nomic-embed-text-v2-moe
  unknown. [source: mteb-lb] jina-embeddings-v5-text-small
  scores 64.88 and 63.12 but is CC-BY-NC-4.0. [source: mteb-lb]
- Languages: the card metadata of harrier, arctic-embed-l-v2.0,
  nomic-embed-text-v2-moe, granite-278m, multilingual-e5-small and MiniLM
  names Dutch (`nl`); Qwen3 ("over 100 languages"), EmbeddingGemma ("100+")
  and bge-m3 ("more than 100 working languages") do not name it, nor do the
  Qwen3 papers' texts; mxbai-embed-large is English. [source: card-harrier]
  [source: card-qwen3] [source: card-gemma] [source: card-bge-m3] [source:
  card-minilm] [source: card-e5-small] [source: qwen3-paper] [source:
  qwen3-report] [observed: `grep -ci dutch` over both papers' arXiv HTML]
- harrier-oss-v1 takes the same query form as Qwen3, `Instruct:
  {task}\nQuery: {query}`, with no instruction on documents. [source:
  card-harrier]
- EmbeddingGemma: query prompt `task: search result | query: `, document
  prompt `title: none | text: `; MRL to 512, 256 or 128; QAT tags of 239 MB
  (q4_0) score 60.62 against 61.15 on the multilingual mean. [source:
  card-gemma] EmbeddingGemma 2 (October 2026) is multimodal, 740M in all
  with a 270M text part, 8K context, the same prompts, Apache-2.0. [source:
  card-gemma-2] arctic-embed-l-v2.0 puts `query: ` before queries only and
  its MRL is 256 dimensions. [source: card-arctic]

### Observed: "the session with the goblin"

Twenty invented texts (twelve English, eight Dutch), two about a bugbear,
one about kobolds, which a reader may count as a right answer; none says
"goblin". The better bugbear text's rank out of 20, then the kobold text's
("—" not recorded), and the time per text sent one at a time. Rows marked
ST ran in sentence-transformers 6.3.0 in the image, the rest in Ollama 0.40.25 in a throwaway `ollama/ollama:0.40.25` container on an Intel i7-11700K without a GPU, 22 December 2026. Instructions:
"web" is the Qwen card's `Given a web search query, retrieve relevant
passages that answer the query`; "game" is `Given a question about what
happened in a tabletop roleplaying game, retrieve the notes that describe
that event`. [observed: `goblin.py`, `goblin2.py`, `ollama_goblin.py`,
`st_instruct.py`]

| Model, query form | the session with the goblin | de sessie met de goblin | where did we fight the goblin | ms per text |
|---|---|---|---|---|
| multilingual-e5-small, ST, `query: ` | 5 / — | 12 / — | 1 / — | 15 |
| paraphrase-multilingual-MiniLM-L12-v2, ST | 7 / — | 6 / — | 4 / 3 | 18 to 19 |
| bge-m3 (bugbear ranks the same in ST) | 5 / 3 | 7 / 2 | 2 / 1 | 41 (ST 84) |
| Qwen3-0.6B, no instruction | 3 / 7 | 4 / 8 | 2 / 4 | 66 |
| Qwen3-0.6B, web | 4 / 2 | 6 / 1 | 3 / 1 | 76 |
| Qwen3-0.6B, game | 4 / 2 | 4 / 1 | 3 / 1 | 73 |
| Qwen3-4B, web | 3 / 2 | 6 / 1 | 2 / 1 | 276 |
| Qwen3-4B, game | 2 / 1 | 2 / 1 | 2 / 1 | 291 |
| harrier-oss-v1-0.6b, ST, no instruction | 4 / 5 | 12 / 1 | 2 / 1 | 156 (bf16) |
| embeddinggemma 300m, with its prompts | 1 / 3 | 2 / 1 | 1 / 2 | 25 |
| embeddinggemma 300m, no prompts | 2 / 3 | 9 / 1 | 2 / 1 | 24 |
| EmbeddingGemma 2 270m, with its prompts | 2 / 1 | 8 / 1 | 2 / 1 | 41 |
| snowflake-arctic-embed2, `query: ` | 2 / 1 | 8 / 1 | 2 / 1 | 49 |

- Qwen3-0.6B put the inn bill ("Paid the innkeeper of the Gilded Goose")
  first for "the session with the goblin" with and without either
  instruction; an instruction moved the kobold text up (from 7 to 2) and the
  bugbear texts down by one place.
- "how much did the inn cost" put the English inn text first in every row.
- Embedding 20 texts in one request took 466 ms (EmbeddingGemma) to 1,376 ms
  (Qwen3-0.6B) and 5,418 ms (Qwen3-4B) in Ollama.
- FTS5 (`unicode61 remove_diacritics 2`) matches no text for `goblin`.
- Twenty texts and one run show behaviour, not quality.

### Embedding in the server's own process

- fastembed 0.10.0, markdown-vault-mcp's in-process provider, needs
  `onnxruntime>=1.24.2`, whose 1.32.0 wheels stop at cp314, so `pip install
  fastembed==0.10.0` fails in the image ("from versions: none"). [source:
  fastembed-pypi] [source: onnxruntime-pypi] [observed: in the image]
  torch 2.16.0+cpu and sentence-transformers 6.3.0 do install there (1.5 GB
  of `site-packages`). [source: st-pypi] [observed: `goblin.sh`]

### Remote embedding APIs

- Every embedded text leaves the server. OpenAI does not train on API data
  unless one opts in; abuse-monitoring logs "may contain certain customer
  content" for up to 30 days, `/v1/embeddings` included; Zero Data
  Retention needs OpenAI's approval. [source: openai-data]
  `text-embedding-3-small` returns 1,536 dimensions by default. [source:
  openai-embeddings]

### Reciprocal Rank Fusion

- RRF sums `1 / (k + r(d))` over rankings; "k = 60 was fixed during a pilot
  investigation" and was "near-optimal, but ... not critical" (MAP 0.2145 at
  60, 0.2072 at 0). It uses ranks only, so BM25 and cosine merge without
  comparing scores. [source: rrf] (§1, Table 1)
- The paper's rankings cover every document; markdown-vault-mcp scores only
  the rows a channel returned, so when FTS5 finds nothing the merge is the
  vector ranking. [source: rrf] [source: mvm-src] (`managers/search.py`)

### What a vector is to storage

- A vector derives from the text, the model and the exact input format
  (prefix, instruction, title); a Qwen3 instruction is on the query side
  only, EmbeddingGemma's prompts on both sides, so altering a document
  prompt re-embeds every text and altering a query instruction does not.
  [source: mvm-src] (`embed_text.py`) [source: card-qwen3] [source:
  card-gemma]
- At the speeds above, re-embedding 10,000 texts one at a time takes about
  4 minutes with EmbeddingGemma and 11 to 13 with Qwen3-0.6B on that CPU,
  arithmetic on the observations.

## Where this project departs from the subject

Nothing yet: no code here embeds or searches.

## Not covered

- Speeds on a GPU or other hardware; Ollama's `OLLAMA_NUM_PARALLEL` above 1.
- markdown-vault-mcp against a real endpoint going down (observed with an
  in-process provider that raises).
- Whether harrier or granite-embedding-311m-multilingual-r2 run in Ollama
  (not found in Ollama's official library; [unverified]). Pulling and
  running each in Ollama would settle it.
- nomic-embed-text-v2-moe, Qwen3-Embedding-8B and jina-embeddings-v5 in the
  test above.
- Retrieval quality on real entries; rewriting a query such as "the
  session with ..." before embedding it.
- sqlite-vec's ANN alphas; whether `vec0` shadow tables survive the online
  backup API (likely, as they are ordinary tables, but [unverified]). A
  query on a backup-API copy of a database with a `vec0` table would
  settle it.
- Voyage's and other vendors' data-retention terms.
