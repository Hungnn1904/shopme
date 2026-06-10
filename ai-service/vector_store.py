"""
"""
import os
import json
import pickle
import numpy as np
from pathlib import Path
from typing import Optional

try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False
    print("⚠️  faiss-cpu not installed, falling back to cosine search")

from sklearn.feature_extraction.text import TfidfVectorizer

INDEX_PATH = Path(__file__).parent / "faiss_index.bin"
META_PATH  = Path(__file__).parent / "faiss_meta.pkl"

# Product descriptions for embedding (Vietnamese + English)
PRODUCT_DESCRIPTIONS = [
    {"id": "laptop_1",     "service": "laptop",    "text": "MacBook Air M3 apple premium lightweight mỏng nhẹ hiệu năng cao sinh viên văn phòng"},
    {"id": "laptop_2",     "service": "laptop",    "text": "Dell XPS 15 OLED màn hình đẹp professional chuyên nghiệp đồ họa thiết kế"},
    {"id": "laptop_3",     "service": "laptop",    "text": "ASUS ROG Zephyrus G14 gaming chơi game portable di động asus gaming mạnh mẽ"},
    {"id": "laptop_4",     "service": "laptop",    "text": "HP Pavilion Gaming laptop gaming giá rẻ budget sinh viên học sinh hp gaming"},
    {"id": "mobile_1",     "service": "mobile",    "text": "iPhone 15 Pro Max apple iphone cao cấp premium camera chụp ảnh đẹp 5G"},
    {"id": "mobile_2",     "service": "mobile",    "text": "Samsung Galaxy S24 Ultra samsung flagship android 5G camera zoom"},
    {"id": "mobile_3",     "service": "mobile",    "text": "Xiaomi 14 Ultra xiaomi camera leica chụp ảnh tốt giá hợp lý 5G"},
    {"id": "mobile_4",     "service": "mobile",    "text": "Samsung Galaxy A55 samsung tầm trung midrange 5G pin trâu bền"},
    {"id": "tablet_1",     "service": "tablet",    "text": "iPad Pro M4 apple ipad pro màn hình đẹp vẽ thiết kế học tập"},
    {"id": "tablet_2",     "service": "tablet",    "text": "Samsung Galaxy Tab S9 samsung tablet android học tập giải trí"},
    {"id": "clothes_1",    "service": "clothes",   "text": "áo khoác bomber y2k streetwear unisex nam nữ thời trang đường phố"},
    {"id": "clothes_2",    "service": "clothes",   "text": "áo phông oversize cotton thoáng mát casual mặc hàng ngày nam"},
    {"id": "clothes_3",    "service": "clothes",   "text": "váy midi hoa nhí nữ tính dễ thương feminine thời trang nữ"},
    {"id": "shoes_1",      "service": "shoes",     "text": "Nike Air Force 1 nike giày thể thao sneaker classic trắng lifestyle"},
    {"id": "shoes_2",      "service": "shoes",     "text": "Adidas Ultraboost 23 adidas chạy bộ running boost êm chân thể thao"},
    {"id": "shoes_3",      "service": "shoes",     "text": "Converse Chuck Taylor canvas classic giày vải cổ điển thời trang"},
    {"id": "book_1",       "service": "book",      "text": "Đắc Nhân Tâm kỹ năng sống giao tiếp ứng xử bestseller phát triển bản thân"},
    {"id": "book_2",       "service": "book",      "text": "Atomic Habits thói quen tốt năng suất productivity self-help phát triển"},
    {"id": "book_3",       "service": "book",      "text": "Clean Code lập trình code sạch software engineering kỹ thuật phần mềm"},
    {"id": "beauty_1",     "service": "beauty",    "text": "son môi velvet rouge lipstick mac makeup trang điểm môi đẹp"},
    {"id": "beauty_2",     "service": "beauty",    "text": "kem chống nắng SPF50 sunscreen chống nắng skincare dưỡng da bảo vệ da"},
    {"id": "beauty_3",     "service": "beauty",    "text": "serum vitamin C làm sáng da brightening dưỡng da chống oxy hóa"},
    {"id": "food_1",       "service": "food",      "text": "mì hảo hảo instant noodle mì gói ăn liền nhanh tiện lợi"},
    {"id": "food_2",       "service": "food",      "text": "cà phê Trung Nguyên coffee cà phê Việt Nam rang xay thơm ngon"},
    {"id": "furniture_1",  "service": "furniture", "text": "ghế công thái học ergonomic văn phòng ngồi lâu không đau lưng gaming chair"},
    {"id": "furniture_2",  "service": "furniture", "text": "bàn làm việc gỗ desk văn phòng học tập tại nhà work from home"},
    {"id": "sport_1",      "service": "sport",     "text": "vợt cầu lông Yonex badminton chuyên nghiệp thi đấu thể thao"},
    {"id": "sport_2",      "service": "sport",     "text": "thảm yoga TPE 6mm tập yoga fitness thiền định gym tại nhà"},
]


class FAISSVectorStore:
    def __init__(self):
        self.index: Optional[object] = None  # faiss index or None
        self.vectorizer: Optional[TfidfVectorizer] = None
        self.metadata: list[dict] = []
        self.vectors: Optional[np.ndarray] = None  # fallback when faiss absent

    def build(self):
        """Build index from product descriptions."""
        texts = [p["text"] for p in PRODUCT_DESCRIPTIONS]
        self.metadata = PRODUCT_DESCRIPTIONS

        # TF-IDF embedding
        self.vectorizer = TfidfVectorizer(
            analyzer="word",
            ngram_range=(1, 2),
            max_features=512,
            sublinear_tf=True,
        )
        vecs = self.vectorizer.fit_transform(texts).toarray().astype(np.float32)

        # L2-normalize for cosine similarity
        norms = np.linalg.norm(vecs, axis=1, keepdims=True)
        norms[norms == 0] = 1
        vecs = vecs / norms
        self.vectors = vecs

        if FAISS_AVAILABLE:
            dim = vecs.shape[1]
            self.index = faiss.IndexFlatIP(dim)   # Inner Product = cosine on normalized vecs
            self.index.add(vecs)
            # Save
            faiss.write_index(self.index, str(INDEX_PATH))
        else:
            self.index = None

        with open(META_PATH, "wb") as f:
            pickle.dump({
                "metadata": self.metadata,
                "vectorizer": self.vectorizer,
                "vectors": self.vectors,
            }, f)

        print(f"✅ FAISS index built: {len(texts)} products, dim={vecs.shape[1]}")

    def load(self) -> bool:
        if not META_PATH.exists():
            return False
        try:
            with open(META_PATH, "rb") as f:
                data = pickle.load(f)
            self.metadata = data["metadata"]
            self.vectorizer = data["vectorizer"]
            self.vectors = data["vectors"]

            if FAISS_AVAILABLE and INDEX_PATH.exists():
                self.index = faiss.read_index(str(INDEX_PATH))
            print(f"✅ FAISS index loaded: {len(self.metadata)} products")
            return True
        except Exception as e:
            print(f"⚠️  FAISS load error: {e}")
            return False
    def search(self, query: str, top_k: int = 5) -> list[dict]:
        """Return top_k most similar products to query."""
        if self.vectorizer is None:
            return []
        try:
            q_vec = self.vectorizer.transform([query]).toarray().astype(np.float32)
            norm = np.linalg.norm(q_vec)
            if norm > 0:
                q_vec /= norm
            if FAISS_AVAILABLE and self.index is not None:
                scores, indices = self.index.search(q_vec, top_k)
                results = []
                for score, idx in zip(scores[0], indices[0]):
                    if idx >= 0:
                        item = self.metadata[idx].copy()
                        item["vector_score"] = float(score)
                        results.append(item)
                return results
            else:
                # Fallback: numpy cosine
                sims = (self.vectors @ q_vec.T).squeeze()
                top_indices = sims.argsort()[::-1][:top_k]
                results = []
                for idx in top_indices:
                    item = self.metadata[idx].copy()
                    item["vector_score"] = float(sims[idx])
                    results.append(item)
                return results
        except Exception as e:
            print(f"FAISS search error: {e}")
            return []
_store: Optional[FAISSVectorStore] = None


def get_vector_store() -> FAISSVectorStore:
    global _store
    if _store is None:
        _store = FAISSVectorStore()
        if not _store.load():
            _store.build()
    return _store
