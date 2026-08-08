# Huanan Securities Intermediate Router Spec

參考 repository：

```text
https://github.com/rbt4168/kgi_futures_intermediate_router
```

請參考該 repo 的設計與複雜度，使用華南永昌證券提供的 API，實作一個類似的證券交易 REST router。

不要過度設計。

## Environment

```text
OS: Windows
Python: 3.10
```

使用：

```text
pywin32
FastAPI 或 Python 內建 HTTP server
python-dotenv
```

如果華南 API 的 COM 元件要求 32-bit Python，則使用 Python 3.10 x86。

---

# Goal

將華南永昌證券的 Windows COM API 包成 localhost REST API。

架構：

```text
Trading System
      │
      │ HTTP / JSON
      ▼
Python REST Server
      │
      │ pywin32 COM
      ▼
Huanan Securities API
```

上層交易系統不需要知道華南 COM API 的細節。

---

# Project Structure

保持簡單，接近參考 repo。

例如：

```text
huanan_stock_intermediate_router/
├── README.md
├── requirements.txt
├── .env.example
└── connect.py
```

如果 `connect.py` 太大，可以再拆成：

```text
connect.py
huanan.py
```

不要建立複雜的 package hierarchy。

不要建立 tests。

不要加入 database。

---

# Configuration

使用 `.env`：

```dotenv
HUANAN_PERSON_ID=
HUANAN_PASSWORD=
HUANAN_ACCOUNT=
HUANAN_PORT=6666
```

登入資訊不得 hardcode。

---

# Startup

啟動：

```bash
python connect.py
```

Server 預設：

```text
http://127.0.0.1:6666
```

啟動後：

1. 初始化 COM
2. 建立華南 TradeApp
3. 註冊 `OnDataResponse`
4. 登入
5. 設定證券帳號
6. 啟動 REST server

程式持續執行直到使用者 `Ctrl+C`。

結束時正確 logout / Fini。

---

# Required Routes

第一版直接把華南文件中所有證券交易相關 API 接完。

```text
GET  /health

POST /orders/create
POST /orders/cancel
POST /orders/modify

GET  /account/orders
GET  /account/trades
GET  /account/positions

POST /account/query-data
```

對應華南 API：

```text
POST /orders/create
    -> Stock_NewOrder

POST /orders/cancel
    -> Stock_CancelOrder

POST /orders/modify
    -> Stock_ModifyOrder

GET /account/orders
    -> Stock_QueryOrder

GET /account/trades
    -> Stock_QueryMatch

GET /account/positions
    -> Stock_QueryPosition

POST /account/query-data
    -> MIX_QueryData
```

`GET /health` 負責回報：

```text
server status
COM initialization status
login status
connection status
selected stock account
```

---

# MIX_QueryData

華南文件中其他帳務查詢透過：

```text
MIX_QueryData(...)
```

處理。

因此提供：

```http
POST /account/query-data
```

Request：

```json
{
  "api": "...",
  "params": "..."
}
```

Router 直接呼叫官方：

```python
trade_app.MIX_QueryData(account_id, api, params)
```

並把結果整理成 JSON 回傳。

不要自行限制華南支援的 query type。

只要官方文件/API 支援，就讓 REST client 可以透過這個 endpoint 使用。

---

# Implementation Requirement

不要分階段只完成部分 route。

第一個可用版本就必須完成：

```text
COM initialization
login
account selection
OnDataResponse callback

Stock_NewOrder
Stock_CancelOrder
Stock_ModifyOrder
Stock_QueryOrder
Stock_QueryMatch
Stock_QueryPosition
MIX_QueryData

REST server
clean shutdown
```

所有 route 都必須實際連到華南 COM API。

不要建立假的 placeholder endpoint。

---

# Supported Stock Orders

`POST /orders/create` 不要只 hardcode 一種委託。

根據華南官方文件，把 `Stock_NewOrder` 支援的證券交易參數完整 expose。

REST API 使用可讀名稱，例如：

```json
{
  "action": "Buy",
  "symbol": "2330",
  "qty": 1000,
  "price": 1180,
  "price_type": "LMT",
  "time_in_force": "ROD",
  "trade_type": "REGULAR",
  "order_type": "CASH"
}
```

Router 內部負責轉換成華南：

```text
TT
OT
BS
PT
PayType
Cond
...
```

所有 mapping 必須從華南 API 文件取得。

禁止猜 enum value。

華南文件支援什麼，就盡可能完整接出來，包括：

```text
現股
融資
融券
當沖

整股
零股
盤後

限價
市價

ROD
IOC
FOK
```

實際支援範圍以官方文件為準。

---

# Order State

維持簡單。

直接在 `connect.py` 裡使用：

```python
orders = {}
```

保存每筆由 router 送出的 order。

至少保存：

```text
router order_id

OID
OrderNo
TradeDate

TT
OT
BS
symbol
qty
price
PT
PayType
Cond

current_qty
matched_qty

status
```

目的是讓：

```http
POST /orders/cancel
```

只需要：

```json
{
  "order_id": "hn_001"
}
```

Router 自己找出 `Stock_CancelOrder(...)` 所需的全部參數。

同理：

```http
POST /orders/modify
```

只需要：

```json
{
  "order_id": "hn_001",
  "price": 1175
}
```

或：

```json
{
  "order_id": "hn_001",
  "qty": 500
}
```

不要讓 caller 傳一大堆華南-specific parameters。

---

# Callback

完整接：

```text
OnDataResponse
```

至少處理官方文件中與：

```text
connection
order response
order report
cancel report
modify report
trade report
query result
account query result
```

相關的 EventID / OP code。

Callback 收到後：

```text
parse response
    ↓
print/log
    ↓
update orders dict
```

不需要額外建立 event framework。

---

# Project Structure

保持跟參考 repo 一樣簡單：

```text
huanan_stock_intermediate_router/
├── connect.py
├── README.md
├── requirements.txt
└── .env.example
```

如果真的有必要，最多拆成：

```text
connect.py
huanan.py
```

不要再增加 package hierarchy。

不要 tests。

不要 database。

不要 ORM。

不要 Redis。

不要 message broker。

不要 WebSocket。

不要 generic broker framework。

---

# Environment

固定：

```text
Windows
Python 3.10
```

使用：

```text
pywin32
python-dotenv
```

HTTP server 優先參考：

```text
kgi_futures_intermediate_router
```

的實作方式。

如果參考 repo 使用 Python builtin `HTTPServer` 就直接沿用相似設計，不需要為了這個專案導入 FastAPI。

如果華南 COM 元件只能由 32-bit process 載入：

```text
Python 3.10 x86
```

---

# Definition of Done

以下全部必須能用才算完成：

```text
python connect.py
    ↓
華南 COM 成功初始化
    ↓
成功登入
    ↓
取得證券帳號
    ↓
callback 正常工作
```

REST：

```text
GET  /health                    ✓

POST /orders/create             ✓
POST /orders/cancel             ✓
POST /orders/modify             ✓

GET  /account/orders            ✓
GET  /account/trades            ✓
GET  /account/positions         ✓

POST /account/query-data        ✓
```

並且：

```text
create -> Stock_NewOrder
cancel -> Stock_CancelOrder
modify -> Stock_ModifyOrder

orders -> Stock_QueryOrder
trades -> Stock_QueryMatch
positions -> Stock_QueryPosition

query-data -> MIX_QueryData
```

全部都是真正呼叫華南 COM API，不是 mock。

整體程式碼與架構盡量維持：

```text
kgi_futures_intermediate_router
```

同等複雜度。

**Keep it simple.**
