# ML Pipeline — ShopMe AI Service

## Cấu trúc

```
ml_pipeline/
├── generate_behavior_csv.py   ← Bài A: sinh 500 users × 8 events
├── build_neo4j_graph.py       ← Bài B: build KB_Graph vào Neo4j
├── outputs/                   ← Model metrics, plots
│   ├── model_metrics.csv
│   ├── model_comparison.png
│   └── model_selection_report.md
└── evidence/                  ← Bằng chứng Neo4j (auto-generated)
    ├── neo4j_preview_20_rows.csv
    ├── neo4j_graph_stats.json
    └── neo4j_sample_queries.txt
```

## Quy trình chạy

### Bước 1 — Khởi động toàn bộ hệ thống
```bash
docker compose up -d --build
```

### Bước 2 — Sinh behavior CSV
```bash
python ai-service/ml_pipeline/generate_behavior_csv.py
# Output: ai-service/data/behavior_events_500_users.csv
# 500 users × 8 events = 4000 rows
```

### Bước 3 — Build KB_Graph vào Neo4j local
```bash
python ai-service/ml_pipeline/build_neo4j_graph.py \
    --input ai-service/data/behavior_events_500_users.csv \
    --uri bolt://localhost:7687 \
    --user neo4j \
    --password shopme123
```

### Bước 4 — Kiểm tra
```bash
# Health check
curl http://localhost:8006/health
# → graph_rag_ready: true

# Chat qua Graph RAG
curl -X POST http://localhost:8006/chat-graph \
  -H "Content-Type: application/json" \
  -d '{"message": "laptop gaming tốt nhất", "user_id": "1"}'

# Neo4j Browser: http://localhost:7474
# Login: neo4j / shopme123
```

## KB_Graph Schema

### Nodes
| Label       | Properties                                    |
|-------------|-----------------------------------------------|
| User        | user_id, segment                              |
| Product     | product_id, name, category, price, service    |
| Interaction | interaction_id, timestamp, behavior_step      |
| Category    | name                                          |
| ActionType  | name                                          |

### Relationships
| Relationship                          | Meaning                        |
|---------------------------------------|--------------------------------|
| (User)-[:PERFORMED]->(Interaction)    | User thực hiện interaction     |
| (Interaction)-[:ON_PRODUCT]->(Product)| Interaction về sản phẩm nào   |
| (Interaction)-[:HAS_ACTION]->(Action) | Loại hành vi                   |
| (Product)-[:IN_CATEGORY]->(Category)  | Sản phẩm thuộc danh mục        |
| (User)-[:INTERACTED]->(Product)       | Shortcut: tổng hợp tương tác   |
| (Interaction)-[:NEXT]->(Interaction)  | Chuỗi hành vi theo thứ tự      |
| (Product)-[:SIMILAR]->(Product)       | Sản phẩm tương tự              |
