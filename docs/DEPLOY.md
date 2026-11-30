# Deploy (owner only)

## Streamlit Community Cloud (live demo)

Sign in at share.streamlit.io with GitHub -> Create app -> repo `0xSnow-1/Occlusion`,
branch `main`, main file `src/ui/app.py`, Python 3.12 -> Advanced settings -> Secrets
(TOML): `CEREBRAS_API_KEY`, `CEREBRAS_MODEL_ID` (for example `gpt-oss-120b`),
`CEREBRAS_BASE_URL` (default `https://api.cerebras.ai/v1`). Add
`LANGSMITH_TRACING="true"`, `LANGSMITH_API_KEY`, and `LANGSMITH_PROJECT` to enable
tracking. Then deploy. Dependencies install from `requirements.txt` at repo root,
which now lists `langchain-openai` and no longer lists `boto3` or `langchain-aws`.

To recover the existing app after the provider switch, open the app settings,
replace the old `AWS_BEARER_TOKEN_BEDROCK`, `BEDROCK_MODEL_ID`, and `BEDROCK_REGION`
secrets with the Cerebras values above, and reboot the app. Then open the public URL
and ask "How am I supposed to brush my teeth properly?". The answer must include
`[SRC:...]` citations and no error banner. If the URL still redirects to login,
check that the app is public, not private.

The Qdrant index is vendored at `data/qdrant_storage/` (force-added, 133 points,
1.0 MB). Re-vendor after any corpus change with
`uv run python scripts/run_ingest.py` then `git add -f data/qdrant_storage`.
The parser's provenance allowlist and `.dockerignore` both exclude
`data/raw/_archive/`, so rejected sources cannot enter the index.

## Optional container/Spaces hosting (not currently deployed)

- `Dockerfile` builds a Streamlit image (port 7860) for container hosts, e.g. a
  Hugging Face Spaces Docker-SDK app. It bakes the index at build time
  (`uv run python scripts/run_ingest.py`), so a live-HTML re-fetch can make the
  baked size differ from the vendored index (measured 133 points on 2026-10-24;
  vendored index is 133 points).
- `spaces/zerogpu/` holds the frontmatter and requirements for an alternate
  Gradio-based Hugging Face ZeroGPU Space (`src/ui/gradio_app.py`), assembled at
  push time. Neither Spaces config has a published URL.