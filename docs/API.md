# REST API reference

Base URL：`http://127.0.0.1:6666`

Router 沒有 HTTP authentication，且只綁定 loopback。不要改成 `0.0.0.0` 或直接暴露到網路。

## 非同步模型

華南交易/查詢函式通常先回傳：

```text
<rc=1|cookie=4>
```

這只代表 request 已交給 COM 元件，不代表委託或查詢最終成功。Router 會把 `cookie` 解析成 JSON 欄位；用以下 route 等待 callback：

```http
GET /responses/{cookie}?wait_ms=30000
```

- 找到 callback：HTTP `200`。
- 等待時間內尚未收到：HTTP `202`，`status=pending`。
- `wait_ms` 範圍為 `0`–`60000`。

Callback JSON：

```json
{
  "event_id": 102,
  "event": "trade_query",
  "metadata": {"rc": "1", "cookie": "4", "count": "1"},
  "records": [{"F0": "0", "F1": "067397", "F2": "268000"}],
  "response": "<raw vendor response>",
  "time": "2026-08-09T..."
}
```

事件代碼：

| Event ID | 意義 |
| --- | --- |
| `1` | 連線狀態 |
| `10` | 商品檔更新 |
| `100` | 主動回報 |
| `101` | 新單/改單/刪單結果 |
| `102` | 委託、成交、庫存查詢結果 |
| `103` | `MIX_QueryData` 帳務查詢結果 |

## Routes

| Method | Route | Vendor call |
| --- | --- | --- |
| `GET` | `/health` | 本機狀態，不呼叫券商 |
| `GET` | `/responses/{cookie}` | 本機 callback cache/wait |
| `GET` | `/account/orders` | `Stock_QueryOrder` |
| `GET` | `/account/trades` | `Stock_QueryMatch` |
| `GET` | `/account/positions` | `Stock_QueryPosition` |
| `POST` | `/account/query-data` | `MIX_QueryData` |
| `POST` | `/orders/create` | `Stock_NewOrder` |
| `POST` | `/orders/modify` | `Stock_ModifyOrder` |
| `POST` | `/orders/cancel` | `Stock_CancelOrder` |

## `GET /health`

回傳登入、連線、選用帳號、記憶體內訂單數與最近 10 筆 callback。帳號密碼不會回傳。

## 查詢委託、成交、庫存

三個 route 都接受：

| Query | Default | 說明 |
| --- | --- | --- |
| `force_query` | `0` | `0` 使用 user cache；`1` 強制向後端查詢 |
| `account_id` | 登入時選用帳號 | 通常不需指定 |

```powershell
Invoke-RestMethod 'http://127.0.0.1:6666/account/orders?force_query=1'
Invoke-RestMethod 'http://127.0.0.1:6666/account/trades?force_query=1'
Invoke-RestMethod 'http://127.0.0.1:6666/account/positions?force_query=1'
```

### 庫存欄位

`Stock_QueryPosition` callback 的主要欄位：

| Field | 意義 |
| --- | --- |
| `F0` | 交易類型 |
| `F1` | 商品代號 |
| `F2` | 集保昨日庫存 |
| `F3` | 集保今日庫存 |
| `F4` / `F5` | 今日買進委託 / 成交 |
| `F6` / `F7` | 今日賣出委託 / 成交 |
| `F9` / `F10` | 融資昨日 / 今日庫存 |
| `F16` / `F17` | 融券昨日 / 今日庫存 |
| `F23` / `F24` | 零股昨日 / 今日庫存 |

## `POST /account/query-data`

```json
{"api": "eRTQuota", "params": "P0=067397"}
```

官方文件列出的 API：

| API | Params example | 說明 |
| --- | --- | --- |
| `eQuota` | `P0=067397` | 資券配額（舊名稱） |
| `eRTQuota` | `P0=067397` | 即時資券配額 |
| `eRtPosition` | `P0=0` | 庫存明細 |
| `eUnGains` | `p0=1&p1=1&p2=` | 昨日庫存未實現損益彙總 |

## `POST /orders/create`

這會送出真實委託。

```json
{
  "action": "BUY",
  "symbol": "YOUR_SYMBOL",
  "qty": 1,
  "price": "YOUR_LIMIT_PRICE",
  "price_type": "LMT",
  "time_in_force": "ROD",
  "trade_type": "INTRADAY_ODD_LOT",
  "order_type": "CASH",
  "trade_date": 20260810
}
```

### Create fields

| REST field | Required | Vendor field | Values / unit |
| --- | --- | --- | --- |
| `action` | yes | `nBS` | `BUY=1`, `SELL=2` |
| `symbol` | yes | `sStockID` | 商品代號 |
| `qty` | yes | `lQty` | 大於 0；單位依 `trade_type` |
| `trade_date` | no | `lTradeDate` | 預約單必須指定下一交易日 |
| `trade_type` | no | `nTT` | 見下表，預設 `REGULAR` |
| `order_type` | no | `nOT` | 預設 `CASH` |
| `price_type` | no | `nPT` | 預設 `LMT` |
| `price` | 限價必填 | `sPrice` | `LMT` 必須大於 0；`MKT` 自動傳 `0` |
| `time_in_force` | no | `sCond` | `ROD` / `FOK` / `IOC` |
| `broker` | 興櫃選填 | `sBroker` | 推薦券商 |
| `pay_type` | 興櫃選填 | `nPayType` | `BALANCE=0`, `TRADE_BY_TRADE=1` |

### Trade types and quantity units

| `trade_type` | `nTT` | `qty` unit |
| --- | --- | --- |
| `REGULAR` | `0` | 張 |
| `AFTER_HOURS_ODD_LOT` | `1` | 股 |
| `AFTER_HOURS` | `2` | 張 |
| `EMERGING` | `5` | 股 |
| `INTRADAY_ODD_LOT` | `7` | 股 |

### Order types

| `order_type` | `nOT` |
| --- | --- |
| `CASH` | `0` |
| `MARGIN` | `1` |
| `SHORT` | `2` |
| `DAY_TRADE_MARGIN` | `9` |
| `DAY_TRADE_SELL_FIRST` | `16` |
| `BORROWED_SELL` | `17` |
| `BORROWED_SELL_UNRESTRICTED` | `18` |

### Price types

| `price_type` | `nPT` |
| --- | --- |
| `LMT` | `0` |
| `UPPER_LIMIT` | `1` |
| `LOWER_LIMIT` | `2` |
| `FLAT` | `3` |
| `MKT` | `4` |

Create 回傳本機 `order_id`、broker `cookie` 與送單快照。最終結果由 event `101` 更新至 router 的 in-memory order：

| Callback field | 意義 |
| --- | --- |
| `F0` | `1` 預約單、`0` 盤中單 |
| `F1` | 交易日期 |
| `F2` | 委託書號 `OrderNo` |
| `F3` | 委託編號 `OID` |
| `F5` | 有效狀態 |
| `F6` / `F7` | 錯誤碼 / 訊息 |

## `POST /orders/modify`

修改此 router 建立且已收到 `OID`/`OrderNo` 的訂單：

```json
{"order_id": "hn_20260810_0001", "price": "NEW_PRICE", "price_type": "LMT"}
```

可選欄位：`new_qty`、`price`、`price_type`、`time_in_force`。預約單與零股的數量語意和盤中一般單不同，修改前應先用委託查詢確認 `QCurrent`、`QMatch`、`PreOrder`。

若訂單不是由目前 router process 建立，可直接提供完整 broker 欄位：`OID`、`OrderNo`、`symbol`、`qty`、`QCurrent`、`QMatch`、`PreOrder`、`TradeDate`、`TT`、`OT`、`BS`、`Cond`。

## `POST /orders/cancel`

```json
{"order_id": "hn_20260810_0001", "cancel_qty": 0}
```

`cancel_qty=0` 依官方文件表示整筆刪單。刪單 callback 成功後仍應呼叫 `/account/orders?force_query=1`，確認有效數量與委託狀態。

## Query wait behavior

The query endpoints now wait for the broker callback by default and return the callback JSON directly.

- `GET /account/orders?force_query=1&wait_ms=30000`
- `GET /account/trades?force_query=1&wait_ms=30000`
- `GET /account/positions?force_query=1&wait_ms=30000`
- `POST /account/query-data` with `{"api":"eRTQuota","params":"P0=067397","wait_ms":30000}`

The response still includes the broker `cookie`, and `GET /responses/{cookie}` remains available for compatibility or follow-up polling.

Example normalized `GET /account/positions` response:

```json
{
  "event_id": 102,
  "records": [
    {
      "trade_type": null,
      "symbol": "067397",
      "depository_previous": 268000,
      "depository_current": 268000
    }
  ],
  "raw_records": [
    {
      "F1": "067397",
      "F2": "268000",
      "F3": "268000"
    }
  ]
}
```

## Errors

Router validation error：

```json
{"error": "qty must be greater than zero"}
```

常見 HTTP status：

| Status | Meaning |
| --- | --- |
| `400` | JSON 或欄位不合法 |
| `404` | Route 或本機 `order_id` 不存在 |
| `409` | 尚未收到可供改/刪單的 `OID`/`OrderNo` |
| `500` | COM、登入、連線或未預期錯誤 |

華南一般回傳中的 `rc=1` 表示 request 成功受理，`rc=0` 表示失敗；`err`、`msg` 與 callback 的錯誤欄位才是最終診斷依據。
