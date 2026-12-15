FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app
RUN useradd --create-home app

# CPU-only torch first: the default wheel pulls in ~2 GB of CUDA libraries.
RUN pip install torch --index-url https://download.pytorch.org/whl/cpu

# Dependencies only (read from pyproject.toml), so code edits don't reinstall them.
COPY pyproject.toml .
RUN python -c "import tomllib; print('\n'.join(tomllib.load(open('pyproject.toml','rb'))['project']['dependencies']))" > /tmp/req.txt \
 && pip install -r /tmp/req.txt

# Bake the embedding model into the app user's default HF cache (~/.cache/huggingface).
# The default location matters: the MCP server subprocess gets a minimal environment
# (HOME and PATH, not custom variables like HF_HOME).
USER app
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('BAAI/bge-small-en-v1.5')"
USER root

COPY src ./src
COPY config/config.yaml ./config/config.yaml
COPY golden ./golden
COPY tools ./tools
# Editable install: the package finds the project root from its own file location
# (src/wedding_rag/paths.py), and the MCP server subprocess must be able to import it.
RUN pip install --no-deps -e . \
 && mkdir -p data logs \
 && chown -R app:app /app
USER app

EXPOSE 8000
CMD ["uvicorn", "wedding_rag.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
