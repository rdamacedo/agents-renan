#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

VENV_DIR=".venv"
DEFAULT_MODEL="gemma4"
CHAINLIT_PORT="${CHAINLIT_PORT:-8000}"

# ── 0. Kill previous Chainlit if running ───────────────────
if pgrep -f "chainlit run" > /dev/null 2>&1; then
    echo "♻️  Stopping previous Chainlit…"
    pkill -f "chainlit run" 2>/dev/null || true
    sleep 1
fi
# Also free the port if something else grabbed it
if lsof -ti :"$CHAINLIT_PORT" > /dev/null 2>&1; then
    echo "♻️  Freeing port $CHAINLIT_PORT…"
    kill $(lsof -ti :"$CHAINLIT_PORT") 2>/dev/null || true
    sleep 1
fi

# ── 1. Ollama ──────────────────────────────────────────────
export OLLAMA_MAX_LOADED_MODELS=1  # prevent model swap penalties on limited RAM

if ! pgrep -x "ollama" > /dev/null 2>&1 && ! curl -sf http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "⏳ Starting Ollama…"
    ollama serve &
    sleep 3
else
    echo "✅ Ollama is running"
fi

# Pull default model if not present
if ! ollama list | grep -q "${DEFAULT_MODEL%%:*}"; then
    echo "⏳ Pulling $DEFAULT_MODEL (first run only)…"
    ollama pull "$DEFAULT_MODEL"
else
    echo "✅ Model $DEFAULT_MODEL available"
fi

# ── 2. Python venv ─────────────────────────────────────────
if [ ! -d "$VENV_DIR" ]; then
    echo "⏳ Creating Python venv…"
    python3.11 -m venv "$VENV_DIR"
fi
source "$VENV_DIR/bin/activate"

# Install / update deps
pip install -q -r requirements.txt

# ── 3. Environment (.env) ─────────────────────────────────
if [ -f .env ]; then
    set -a; source .env; set +a
    echo "✅ Loaded .env"
fi

# ── 4. Pre-warm default model ──────────────────────────────
echo "⏳ Pre-warming $DEFAULT_MODEL (KV cache + keep_alive=30m)…"
curl -sf http://localhost:11434/api/generate \
  -d "{\"model\":\"$DEFAULT_MODEL\",\"prompt\":\"hi\",\"stream\":false,\"options\":{\"num_ctx\":8192,\"num_predict\":1},\"keep_alive\":\"30m\"}" \
  > /dev/null 2>&1 || echo "  ⚠️  Pre-warm failed (model may need pulling)"
echo "✅ Model warm and ready"

# ── 5. Launch Chainlit ─────────────────────────────────────
echo ""
echo "🚀 Starting Ikigai Agent — http://localhost:$CHAINLIT_PORT"
echo ""
chainlit run src/app.py --port "$CHAINLIT_PORT"
