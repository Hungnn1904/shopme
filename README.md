# 🛍️ ShopMe — Microservices E-Commerce System

Hệ thống e-commerce theo kiến trúc **Microservices** với **AI tư vấn sản phẩm**.

---

## 🏗️ Kiến trúc tổng thể

```
Browser
  │
  ▼
Nginx Gateway :80          ← single entry point
  │
  ├── /auth /users        → user-service    :8000  (Django + MySQL)
  ├── /cart               → cart-service    :8001  (Django + Redis)
  ├── /orders             → order-service   :8002  (Django + PostgreSQL)
  ├── /payment            → payment-service :8003  (Django + PostgreSQL)
  ├── /shipping           → shipping-service:8004  (Django + PostgreSQL)
  │
  ├── /laptops            → laptop-service  :8010  (Django + PostgreSQL)
  ├── /mobiles            → mobile-service  :8011
  ├── /tablets            → tablet-service  :8012
  ├── /clothes            → clothes-service :8013
  ├── /shoes              → shoes-service   :8014
  ├── /books              → book-service    :8015
  ├── /foods              → food-service    :8016
  ├── /beauty             → beauty-service  :8017
  ├── /furniture          → furniture-service:8018
  ├── /sports             → sport-service   :8019
  │
  ├── /recommend          → ai-service      :8006  (FastAPI + MongoDB)
  ├── /chatbot            →      ↑
  ├── /behavior           →      ↑
  │
  ├── /                   → frontend-shop   :3000  (Nginx static)
  └── /admin              → frontend-admin  :3001  (Nginx static)
```

---

## ⚡ Khởi chạy nhanh

### Yêu cầu
- Docker Desktop đã cài và đang chạy
- Docker Compose v2+
- RAM: tối thiểu 8GB
- (Tùy chọn) Ollama để dùng AI chatbot thật

### 1. Clone / copy project
```bash
cd shopme
```

### 2. Chạy toàn bộ hệ thống
```bash
docker compose up --build
```
Lần đầu build mất ~5-10 phút (tải images + pip install).

### 3. Truy cập
| URL | Mô tả |
|-----|-------|
| http://localhost | 🏪 Cửa hàng (customer) |
| http://localhost:3000 | 🏪 Cửa hàng (direct) |
| http://localhost:3001 | 🔧 Admin dashboard |
| http://localhost:8000 | user-service API |
| http://localhost:8006 | AI service API |
| http://localhost:8006/docs | AI service Swagger UI |

### 4. Tài khoản mặc định (tự động seed)
| Username | Password | Role |
|----------|----------|------|
| admin | admin123 | Admin |
| staff1 | staff123 | Staff |
| customer1 | cust123 | Customer |

---

## 🤖 Cài Ollama (AI chatbot thật — miễn phí)

Ollama chạy local, không cần API key, hoàn toàn miễn phí.

```bash
# macOS / Linux
curl -fsSL https://ollama.ai/install.sh | sh

# Pull model (chọn 1)
ollama pull llama3        # 4.7GB — chất lượng tốt nhất
ollama pull mistral       # 4.1GB — nhanh hơn
ollama pull llama3:8b     # 4.7GB

# Chạy Ollama server
ollama serve
```

Sau đó `docker compose up` — AI service tự phát hiện Ollama.

> Nếu không cài Ollama, chatbot vẫn hoạt động với rule-based fallback.

---

## 🔌 API Reference

### Auth
```
POST /auth/register    body: {username, email, password, role}
POST /auth/login       body: {username, password}  → {access, refresh, user}
POST /auth/verify      body: {token}  → {valid, user}
POST /auth/refresh     body: {refresh}  → {access}
```

### Products (pattern chung cho tất cả 10 service)
```
GET    /laptops/           → danh sách (query: q, brand, min_price, max_price)
GET    /laptops/{id}/      → chi tiết
POST   /laptops/           → tạo mới (admin)
PUT    /laptops/{id}/      → cập nhật
DELETE /laptops/{id}/      → xóa
GET    /laptops/featured/  → sản phẩm nổi bật

# Tương tự: /mobiles/ /tablets/ /clothes/ /shoes/ /books/ /foods/ /beauty/ /furniture/ /sports/
```

### Cart
```
GET    /cart/?user_id=1          → giỏ hàng
POST   /cart/add                 body: {user_id, product_id, service, name, price, quantity, image_emoji}
PUT    /cart/item/{item_key}     body: {user_id, quantity}
DELETE /cart/item/{item_key}?user_id=1
DELETE /cart/clear?user_id=1
```

### Orders
```
GET  /orders/?user_id=1     → danh sách đơn
POST /orders/               body: {user_id, customer_name, address, phone, payment_method, items:[]}
GET  /orders/{id}/          → chi tiết đơn
PUT  /orders/{id}/status    body: {status}   → pending|confirmed|paid|shipping|delivered
```

### Payment
```
POST /payment/pay            body: {order_id, amount, method}
GET  /payment/status/{order_id}
POST /payment/refund/{order_id}
```

### Shipping
```
POST /shipping/create         body: {order_id, address, phone}
GET  /shipping/status/{order_id}
PUT  /shipping/{id}/update    body: {status}
```

### AI Service
```
GET  /recommend?user_id=1&limit=8&category=laptop
     → {results: [{id, service, name, price, emoji, score, reason}]}

POST /chatbot
     body: {message:"laptop giá rẻ", user_id:"1", history:[]}
     → {reply:"...", suggested_products:[...]}

POST /behavior
     body: {user_id, product_id, service, action}  action: view|click|add_to_cart|purchase

GET  /recommend/similar?product_id=laptop_1&limit=6
     → {similar:[...]}

GET  /docs    → Swagger UI
```

---

## 🗄️ Databases

| DB | Engine | Port | Dùng cho |
|----|--------|------|---------|
| db-mysql | MySQL 8 | 3306 | user-service |
| db-postgres-products | PostgreSQL 15 | 5433 | 10 product services |
| db-postgres-core | PostgreSQL 15 | 5432 | order, payment, shipping |
| db-redis | Redis 7 | 6379 | cart-service |
| db-mongo | MongoDB 7 | 27017 | ai-service (behavior logs) |

---

## 📁 Cấu trúc thư mục

```
shopme/
├── docker-compose.yml
├── gateway/
│   └── nginx.conf
├── init-scripts/
│   ├── init-product-dbs.sql
│   └── init-core-dbs.sql
├── user-service/          Django + MySQL
├── cart-service/          Django + Redis
├── order-service/         Django + PostgreSQL
├── payment-service/       Django + PostgreSQL
├── shipping-service/      Django + PostgreSQL
├── ai-service/            FastAPI + MongoDB
│   ├── main.py
│   ├── recommendation/
│   │   └── engine.py      Hybrid: LSTM + Collab + Knowledge Graph
│   ├── chatbot/
│   │   └── advisor.py     RAG + Ollama
│   └── routers/
├── product-services/
│   ├── laptop-service/
│   ├── mobile-service/
│   ├── tablet-service/
│   ├── clothes-service/
│   ├── shoes-service/
│   ├── book-service/
│   ├── food-service/
│   ├── beauty-service/
│   ├── furniture-service/
│   └── sport-service/
├── frontend-shop/         Static HTML (customer)
└── frontend-admin/        Static HTML (admin)
```

---

## 🔄 Luồng mua hàng (End-to-End)

```
1. Customer đăng nhập       POST /auth/login         → JWT token
2. Xem sản phẩm             GET  /laptops/           → product list
3. AI gợi ý                 GET  /recommend          → ai-service
4. Log hành vi              POST /behavior           → ai-service
5. Thêm vào giỏ             POST /cart/add           → cart-service (Redis)
6. Tạo đơn hàng             POST /orders/            → order-service
                               ↓ tự động gọi
7. Thanh toán               POST /payment/pay        → payment-service
8. Tạo vận đơn              POST /shipping/create    → shipping-service
9. Customer chat AI         POST /chatbot            → ai-service → Ollama
```

---

## 🛠️ Lệnh hữu ích

```bash
# Khởi động
docker compose up -d

# Xem logs
docker compose logs -f ai-service
docker compose logs -f user-service

# Restart 1 service
docker compose restart ai-service

# Dừng hệ thống
docker compose down

# Xóa toàn bộ (kể cả data)
docker compose down -v

# Seed lại data
docker compose exec laptop-service python manage.py seed_products
docker compose exec user-service python manage.py seed_data

# Truy cập DB
docker compose exec db-mysql mysql -u shopme -pshopme123 shopme_users
docker compose exec db-postgres-core psql -U shopme -d shopme_orders
docker compose exec db-redis redis-cli
```

---

## 📄 Môn học: Kiến trúc và Thiết kế Phần mềm (SoAD)
**GVHD:** Trần Đình Quế  
**Deadline v01:** 27/04/2026
