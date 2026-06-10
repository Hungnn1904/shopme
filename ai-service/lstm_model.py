"""
Nguyễn Nhật Hưng
"""
import os
import csv
import json
import math
import random
import pickle
from collections import defaultdict
from pathlib import Path

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader

# ── Config ────────────────────────────────────────────────────────────────────
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
SEQ_LEN = 10          # look-back window
EMBED_DIM = 32
HIDDEN_DIM = 64
EPOCHS = 20
BATCH_SIZE = 64
LR = 1e-3
MODEL_PATH = Path(__file__).parent / "lstm_weights.pt"
VOCAB_PATH = Path(__file__).parent / "lstm_vocab.json"
CSV_PATH = Path(__file__).parent / "user_behaviors.csv"

# Action weights (higher = more signal)
ACTION_WEIGHT = {"view": 1.0, "click": 2.0, "add_to_cart": 3.0, "purchase": 5.0}


# ── Dataset ───────────────────────────────────────────────────────────────────
class BehaviorDataset(Dataset):
    def __init__(self, sequences: list[list[int]]):
        self.X, self.Y = [], []
        for seq in sequences:
            for i in range(len(seq) - 1):
                start = max(0, i - SEQ_LEN + 1)
                window = seq[start : i + 1]
                # Pad left with 0 if needed
                padded = [0] * (SEQ_LEN - len(window)) + window
                self.X.append(padded)
                self.Y.append(seq[i + 1])
        self.X = torch.tensor(self.X, dtype=torch.long)
        self.Y = torch.tensor(self.Y, dtype=torch.long)

    def __len__(self):
        return len(self.X)

    def __getitem__(self, idx):
        return self.X[idx], self.Y[idx]


# ── Model ─────────────────────────────────────────────────────────────────────
class LSTMRecommender(nn.Module):
    def __init__(self, vocab_size: int, embed_dim: int = EMBED_DIM,
                 hidden_dim: int = HIDDEN_DIM):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size + 1, embed_dim, padding_idx=0)
        self.lstm = nn.LSTM(embed_dim, hidden_dim, batch_first=True,
                            num_layers=2, dropout=0.3)
        self.dropout = nn.Dropout(0.3)
        self.fc = nn.Linear(hidden_dim, vocab_size + 1)

    def forward(self, x):
        emb = self.embedding(x)              # (B, SEQ_LEN, embed_dim)
        out, _ = self.lstm(emb)              # (B, SEQ_LEN, hidden_dim)
        out = self.dropout(out[:, -1, :])    # last timestep
        return self.fc(out)                  # (B, vocab_size+1)


# ── Training ──────────────────────────────────────────────────────────────────
def train():
    print("📊 Loading behavior CSV...")
    if not CSV_PATH.exists():
        print(f"⚠️  CSV not found at {CSV_PATH}, skipping LSTM training")
        return

    # Build vocab: product_id → int
    user_sequences: dict[str, list[str]] = defaultdict(list)
    with open(CSV_PATH, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            uid = row["user_id"]
            pid = row["product_id"]
            # Repeat product in sequence based on action weight (heavier = more signal)
            w = int(ACTION_WEIGHT.get(row["action"], 1.0))
            user_sequences[uid].extend([pid] * w)

    all_products = sorted({p for seq in user_sequences.values() for p in seq})
    vocab = {p: i + 1 for i, p in enumerate(all_products)}   # 0 = padding
    vocab_size = len(vocab)
    print(f"   Vocab size: {vocab_size} products, {len(user_sequences)} users")

    # Save vocab
    with open(VOCAB_PATH, "w") as f:
        json.dump(vocab, f)

    # Encode sequences
    sequences = []
    for uid, seq in user_sequences.items():
        encoded = [vocab[p] for p in seq if p in vocab]
        if len(encoded) >= 2:
            sequences.append(encoded)

    dataset = BehaviorDataset(sequences)
    if len(dataset) == 0:
        print("⚠️  No training samples, skipping")
        return

    loader = DataLoader(dataset, batch_size=BATCH_SIZE, shuffle=True)

    model = LSTMRecommender(vocab_size).to(DEVICE)
    criterion = nn.CrossEntropyLoss(ignore_index=0)
    optimizer = optim.Adam(model.parameters(), lr=LR)
    scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=5, gamma=0.5)

    print(f"🚀 Training LSTM on {len(dataset)} samples for {EPOCHS} epochs...")
    model.train()
    for epoch in range(1, EPOCHS + 1):
        total_loss = 0
        for X, Y in loader:
            X, Y = X.to(DEVICE), Y.to(DEVICE)
            optimizer.zero_grad()
            logits = model(X)
            loss = criterion(logits, Y)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            total_loss += loss.item()
        scheduler.step()
        avg = total_loss / len(loader)
        if epoch % 5 == 0 or epoch == 1:
            print(f"   Epoch {epoch:02d}/{EPOCHS}  loss={avg:.4f}")

    torch.save(model.state_dict(), MODEL_PATH)
    print(f"✅ LSTM model saved → {MODEL_PATH}")
    return model, vocab


# ── Inference helper ──────────────────────────────────────────────────────────
class LSTMInference:
    def __init__(self):
        self.model: LSTMRecommender | None = None
        self.vocab: dict[str, int] = {}
        self.id2product: dict[int, str] = {}

    def load(self):
        if not MODEL_PATH.exists() or not VOCAB_PATH.exists():
            print("⚠️  LSTM weights not found — run train() first")
            return False
        with open(VOCAB_PATH) as f:
            self.vocab = json.load(f)
        self.id2product = {v: k for k, v in self.vocab.items()}
        vocab_size = len(self.vocab)
        self.model = LSTMRecommender(vocab_size).to(DEVICE)
        self.model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
        self.model.eval()
        print(f"✅ LSTM loaded ({vocab_size} products)")
        return True

    def predict(self, recent_products: list[str], top_k: int = 10) -> list[tuple[str, float]]:
        """Given recent product IDs, return top_k predicted next products with scores."""
        if self.model is None or not recent_products:
            return []
        encoded = [self.vocab[p] for p in recent_products if p in self.vocab]
        if not encoded:
            return []
        # Build sequence tensor
        padded = [0] * max(0, SEQ_LEN - len(encoded)) + encoded[-SEQ_LEN:]
        x = torch.tensor([padded], dtype=torch.long).to(DEVICE)
        with torch.no_grad():
            logits = self.model(x)           # (1, vocab_size+1)
            probs = torch.softmax(logits[0], dim=0).cpu().numpy()
        # Get top_k (skip index 0 = padding)
        top_ids = probs[1:].argsort()[::-1][:top_k]
        results = []
        for idx in top_ids:
            product_id = self.id2product.get(idx + 1)
            if product_id:
                results.append((product_id, float(probs[idx + 1])))
        return results


if __name__ == "__main__":
    train()
