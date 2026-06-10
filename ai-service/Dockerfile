FROM python:3.11-slim

WORKDIR /app

# System deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install PyTorch CPU-only first (much smaller, ~200MB vs ~800MB GPU)
RUN pip install --no-cache-dir \
    torch==2.3.0+cpu \
    --extra-index-url https://download.pytorch.org/whl/cpu

# Install remaining dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Pre-build FAISS index at image build time (fast, no GPU needed)
RUN python -c "from vector_store import get_vector_store; get_vector_store()" || true

# Train LSTM if CSV exists (optional — runs at build time)
RUN python -c "\
from pathlib import Path;\
csv=Path('user_behaviors.csv');\
weights=Path('lstm_weights.pt');\
((__import__('lstm_model').train()) if csv.exists() and not weights.exists() else print('LSTM: skipping'))\
" || true

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8006", "--timeout-keep-alive", "120"]
