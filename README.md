# Huanan Stock Intermediate Router

華南永昌證券 Windows Trade COM API 的本機 REST router。服務只監聽 `127.0.0.1`，提供正式環境的證券委託、改單、刪單、委託/成交/庫存查詢與綜合帳務查詢。

> 這是正式交易系統。非交易時間送出的有效委託仍可能成為下一交易日預約單；不要用休市作為安全測試機制。

## 文件

- [完整 REST API 與華南欄位對照](docs/API.md)
- [正式環境測試與延遲報告](docs/PRODUCTION_TEST.md)
- [下載來源與檔案雜湊](vendor/README.md)

## 系統需求

- Windows 10 或更新版本，建議非 Unicode 程式語言設為繁體中文（台灣）。
- 系統管理員權限，用於安裝及註冊 32-bit COM。
- e指發預設安裝路徑 `C:\HNSP`。
- Python 3.10 x86。即使 Windows 是 64-bit，也必須使用 32-bit Python。

官方元件 `apiHNS.dll` 是 32-bit COM。Router 透過 `.runtime` 中的 32-bit PowerShell STA host 與官方 strongly typed Interop DLL 呼叫它；`.runtime` 不會加入 Git。

## 安裝

以系統管理員身分開啟 PowerShell，切換到 repo 後執行：

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\setup.ps1
```

Setup 會：

1. 在缺少 `apiHNS.dll` 時下載並驗證官方 e指發安裝程式。
2. 準備 `DaJSON.dll`、`DALog.dll`、`Gzip2.dll` 並註冊 32-bit `apiHNS.dll`。
3. 安裝/選用 Python 3.10 x86 並建立 `.venv`。
4. 從官方 2024 API sample 複製 Interop、`ConfigAPI`、`Config\XTC\TW` 至 `.runtime`。
5. 建立本機 32-bit STA bridge host。
6. 保留既有 `.env`；不存在時才由 `.env.example` 建立。

目前 e指發 10.20 使用 `CADLL\SecuCompHNS.dll`，不需要已淘汰的 `SecuComp.dll`。

## 設定

編輯 `.env`：

```dotenv
HUANAN_PERSON_ID=YOUR_PRODUCTION_ID
HUANAN_PASSWORD=YOUR_PRODUCTION_PASSWORD
HUANAN_ACCOUNT=
HUANAN_PORT=6666
HUANAN_TRADE_DAS=smarttradeAPI.entrust.com.tw/tradedas
HUANAN_PASSWORD_TYPE=0
HUANAN_AUTO_CONNECT=1
HUANAN_LOG_CALLBACKS=1
```

- `HUANAN_ACCOUNT` 可留空，會選擇登入結果中的第一個證券帳號；也可填完整帳號或唯一數字後綴。
- `HUANAN_LOG_CALLBACKS=0` 可停止在 console 印出 callback 原文。
- `.env` 已被 Git ignore。不要提交帳號、密碼或憑證資料。

## 驗證與測試

只驗證本機 runtime，不登入、不下單：

```powershell
.\scripts\verify.ps1
```

執行單元測試：

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

在正式環境測試所有唯讀 API 並量測 5 次延遲：

```powershell
.\.venv\Scripts\python.exe .\scripts\benchmark_production.py --iterations 5
```

Benchmark 預設不會下單。正式下單測試必須額外指定 `--confirm-production-orders`、商品、方向、數量、價格、改價、交易日期與最大曝險；完整參數請見 [正式環境測試報告](docs/PRODUCTION_TEST.md)。

## 啟動

```powershell
.\.venv\Scripts\python.exe .\connect.py
```

啟動成功後服務位於：

```text
http://127.0.0.1:6666
```

查詢健康狀態：

```powershell
Invoke-RestMethod http://127.0.0.1:6666/health
```

華南交易與帳務 API 是非同步的。第一次呼叫會快速回傳 `cookie`，再用該 cookie 等待 callback：

```powershell
$request = Invoke-RestMethod 'http://127.0.0.1:6666/account/positions?force_query=1'
$result = Invoke-RestMethod "http://127.0.0.1:6666/responses/$($request.cookie)?wait_ms=30000"
$result.records | Where-Object F1 -eq '067397'
```

按 `Ctrl+C` 會依序 Disconnect、Logout、Fini 並停止服務。

## 重要交易欄位

- 一般/盤後交易 `qty` 單位是「張」；盤中零股、盤後零股、興櫃才是「股」。
- `price_type`: `LMT=0`、`UPPER_LIMIT=1`、`LOWER_LIMIT=2`、`FLAT=3`、`MKT=4`。
- 預約單的 `trade_date` 必須帶下一交易日，不是送單當天。
- `Stock_NewOrder` 等呼叫回傳的 `<rc=1|cookie=...>` 只代表 request 被接受處理；最終成功/失敗必須看 callback。

所有參數、回傳欄位與範例請見 [docs/API.md](docs/API.md)。

## Troubleshooting

`Class not registered`、`Invalid class string`：

- 確認 `.venv` 是 32-bit：

  ```powershell
  .\.venv\Scripts\python.exe -c "import struct; print(struct.calcsize('P') * 8)"
  ```

- 重新以系統管理員執行 `scripts\setup.ps1`。
- 確認 `C:\HNSP\XQTrade\HNS\exe\apiHNS.dll` 存在。
- 必須使用 `C:\Windows\SysWOW64\regsvr32.exe` 註冊。

登入成功但查詢沒有 callback：

- 確認 `.runtime\ConfigAPI\Stock.xml` 與 `Future.xml` 存在。
- 不要刪除 `.runtime\HuananPowerShellHost.exe`；底層元件依 host EXE 目錄尋找 `ConfigAPI`。
- 關閉其他使用同一 API 帳號的程式後重試。

登入失敗但 verify 成功：

- Verify 只證明本機 COM runtime 可載入。請檢查正式帳密、密碼種類、憑證與 `HUANAN_TRADE_DAS`。

## Vendor references

- `vendor\huanan-ezhifa-api-components-2024\User9999\API下單說明文件\新華南e指發API操作說明_20240911.docx`
- `vendor\huanan-ezhifa-api-components-2024\User9999\API下單說明文件\華南交易 API 功能說明文件_20201026.pdf`
- `vendor\huanan-ezhifa-api-components-2024\User9999\交易API元件\TradeObjTest`
## Exact GET Route Reference

This section is ASCII-only and overrides the ambiguous older text above for live GET route behavior.

Live capture source:

- `docs/live_get_routes_2026-08-11_122543.md`
- Capture time: `2026-08-11T12:25:43`
- Base URL: `http://127.0.0.1:4444`

Live cookies from the capture above:

- `GET /account/orders?force_query=1&wait_ms=30000` returned `cookie=7`
- `GET /account/trades?force_query=1&wait_ms=30000` returned `cookie=8`
- `GET /account/positions?force_query=1&wait_ms=30000` returned `cookie=9`

### GET /health

Request:

- Method: `GET`
- Path: `/health`
- Query parameters: none

Response status in live capture:

- `200`

Exact response object shape:

```json
{
  "server": "string",
  "com_initialized": true,
  "initialized": true,
  "logged_in": true,
  "connected": true,
  "connections": {
    "stock": true,
    "futures": false,
    "overseas": false
  },
  "selected_stock_account": "string",
  "selected_account": "string",
  "trade_date": 20260811,
  "prog_id": "string",
  "accounts": [
    {
      "account_id": "string",
      "type": 1
    }
  ],
  "orders_count": 0,
  "last_events": [
    {
      "event_id": 10,
      "event": "string",
      "response": "string",
      "metadata": {},
      "records": [],
      "time": "YYYY-MM-DDTHH:MM:SS.mmm"
    }
  ]
}
```

### GET /account/orders

Request:

- Method: `GET`
- Path: `/account/orders`
- Query parameter `force_query`: integer, default `0`
- Query parameter `account_id`: string, optional
- Query parameter `wait_ms`: integer, default `30000`, allowed range `0` to `60000`

Response status in live capture:

- `200`

Exact response object shape:

```json
{
  "event_id": 102,
  "event": "trade_query",
  "response": "string",
  "metadata": {
    "rc": "string",
    "cookie": "string",
    "count": "string",
    "ServerTime": "YYYYMMDD-HHMMSS"
  },
  "records": [
    {
      "account_id": "string",
      "trade_date": "YYYYMMDD",
      "trade_type": 0,
      "order_type": 0,
      "side": 1,
      "symbol": "string",
      "price_type": 0,
      "price": "string",
      "qty": 1000,
      "order_no": "string",
      "matched_qty": 0,
      "cancelled_qty": 0,
      "status": "string",
      "oid": "string",
      "pre_order": 0,
      "current_qty": 1000,
      "order_status": "string",
      "code": "string",
      "message": "string",
      "time_in_force": "string"
    }
  ],
  "time": "YYYY-MM-DDTHH:MM:SS.mmm",
  "cookie": "string",
  "com_result": "<rc=1|cookie=n>",
  "raw_records": [
    {
      "F0": "string",
      "F1": "string",
      "F2": "string",
      "F3": "string",
      "F4": "string",
      "F5": "string",
      "F6": "string",
      "F7": "string",
      "F8": "string",
      "F9": "string",
      "F10": "string",
      "F11": "string",
      "F12": "string",
      "F13": "string",
      "F14": "string",
      "F15": "string",
      "F16": "string",
      "F17": "string",
      "F18": "string",
      "F19": "string",
      "F20": "string",
      "F21": "string",
      "F22": "string",
      "F23": "string",
      "F24": "string",
      "F25": "string",
      "F26": "string",
      "F27": "string",
      "F28": "string",
      "F29": "string",
      "F30": "string",
      "F31": "string",
      "F32": "string",
      "F33": "string"
    }
  ],
  "account_id": "string"
}
```

### GET /account/trades

Request:

- Method: `GET`
- Path: `/account/trades`
- Query parameter `force_query`: integer, default `0`
- Query parameter `account_id`: string, optional
- Query parameter `wait_ms`: integer, default `30000`, allowed range `0` to `60000`

Response status in live capture:

- `200`

Exact response object shape:

```json
{
  "event_id": 102,
  "event": "trade_query",
  "response": "string",
  "metadata": {
    "rc": "string",
    "cookie": "string",
    "count": "string",
    "ServerTime": "YYYYMMDD-HHMMSS"
  },
  "records": [
    {
      "F0": "string",
      "F1": "string",
      "F2": "string",
      "F3": "string",
      "F4": "string",
      "F5": "string",
      "F6": "string",
      "F7": "string",
      "F8": "string",
      "F9": "string",
      "F10": "string",
      "F11": "string",
      "F12": "string",
      "F13": "string",
      "F14": "string",
      "F15": "string",
      "F16": "string",
      "F17": "string",
      "F18": "string",
      "F19": "string",
      "F20": "string"
    }
  ],
  "time": "YYYY-MM-DDTHH:MM:SS.mmm",
  "cookie": "string",
  "com_result": "<rc=1|cookie=n>",
  "account_id": "string"
}
```

### GET /account/positions

Request:

- Method: `GET`
- Path: `/account/positions`
- Query parameter `force_query`: integer, default `0`
- Query parameter `account_id`: string, optional
- Query parameter `wait_ms`: integer, default `30000`, allowed range `0` to `60000`

Response status in live capture:

- `200`

Exact response object shape:

```json
{
  "event_id": 102,
  "event": "trade_query",
  "response": "string",
  "metadata": {
    "rc": "string",
    "cookie": "string",
    "count": "string",
    "ServerTime": "YYYYMMDD-HHMMSS"
  },
  "records": [
    {
      "trade_type": null,
      "symbol": "string",
      "depository_previous": 0,
      "depository_current": 0,
      "depository_buy_ordered": 0,
      "depository_buy_filled": 0,
      "depository_sell_ordered": 0,
      "depository_sell_filled": 0,
      "margin_previous": 0,
      "margin_current": 0,
      "short_previous": 0,
      "short_current": 0,
      "odd_lot_previous": 0,
      "odd_lot_current": 0
    }
  ],
  "time": "YYYY-MM-DDTHH:MM:SS.mmm",
  "cookie": "string",
  "com_result": "<rc=1|cookie=n>",
  "raw_records": [
    {
      "F0": "string",
      "F1": "string",
      "F2": "string",
      "F3": "string",
      "F4": "string",
      "F5": "string",
      "F6": "string",
      "F7": "string",
      "F8": "string",
      "F9": "string",
      "F10": "string",
      "F11": "string",
      "F12": "string",
      "F13": "string",
      "F14": "string",
      "F15": "string",
      "F16": "string",
      "F17": "string",
      "F18": "string",
      "F19": "string",
      "F20": "string",
      "F21": "string",
      "F22": "string",
      "F23": "string",
      "F24": "string",
      "F25": "string",
      "F26": "string",
      "F27": "string",
      "F28": "string",
      "F29": "string",
      "F30": "string",
      "F31": "string",
      "F32": "string",
      "F33": "string",
      "F34": "string",
      "F35": "string",
      "F36": "string",
      "F37": "string",
      "F38": "string",
      "F39": "string",
      "F40": "string"
    }
  ],
  "account_id": "string"
}
```

### GET /responses/{cookie}

Request:

- Method: `GET`
- Path: `/responses/{cookie}`
- Path parameter `cookie`: string returned by an earlier broker request
- Query parameter `wait_ms`: integer, default `0`, allowed range `0` to `60000`

Response status in live capture:

- `/responses/7?wait_ms=0` returned `200`
- `/responses/8?wait_ms=0` returned `200`
- `/responses/9?wait_ms=0` returned `200`

Exact response object shape:

```json
{
  "event_id": 102,
  "event": "trade_query",
  "response": "string",
  "metadata": {
    "rc": "string",
    "cookie": "string",
    "count": "string",
    "ServerTime": "YYYYMMDD-HHMMSS"
  },
  "records": [
    {
      "F0": "string"
    }
  ],
  "time": "YYYY-MM-DDTHH:MM:SS.mmm"
}
```

Important: `/responses/{cookie}` returns the raw cached broker callback event. It does not add `com_result`, `account_id`, or normalized `records`.

For the exact live bodies for `/health`, `/account/orders`, `/account/trades`, `/account/positions`, `/responses/7`, `/responses/8`, and `/responses/9`, read:

- `docs/live_get_routes_2026-08-11_122543.md`

## Current Query Route Output

This section supersedes the older wrapped query examples above.

Current behavior in code:

- `GET /account/orders` returns only a JSON array of translated order records.
- `GET /account/trades` returns only a JSON array of translated trade records.
- `GET /account/positions` returns only a JSON array of translated position records.
- `GET /responses/{cookie}` is legacy and is not part of the normal query flow anymore.

Current `GET /account/orders` response shape:

```json
[
  {
    "account_id": "string",
    "trade_date": "YYYYMMDD",
    "trade_type": 0,
    "order_type": 0,
    "side": "B",
    "symbol": "string",
    "price_type": 0,
    "price": "string",
    "qty": 1000,
    "order_no": "string",
    "matched_qty": 0,
    "cancelled_qty": 0,
    "status": "string",
    "oid": "string",
    "pre_order": 0,
    "current_qty": 1000,
    "order_status": "string",
    "code": "string",
    "message": "string",
    "time_in_force": "string"
  }
]
```

Current `GET /account/trades` response shape:

```json
[
  {
    "account_id": "string",
    "trade_date": "YYYYMMDD",
    "trade_type": 0,
    "symbol": "string",
    "side": "B",
    "price_type": 0,
    "price": "string",
    "matched_qty": 1000,
    "matched_amount": 0,
    "order_no": "string",
    "match_date": "YYYYMMDD",
    "match_time": "HHMMSS",
    "oid": "string",
    "exchange_match_seq": "string",
    "data_source": "string",
    "market_code": "string",
    "match_time_precise": "HHMMSS.mmm"
  }
]
```

Current `GET /account/positions` response shape:

```json
[
  {
    "trade_type": null,
    "symbol": "string",
    "depository_previous": 0,
    "depository_current": 0,
    "depository_buy_ordered": 0,
    "depository_buy_filled": 0,
    "depository_sell_ordered": 0,
    "depository_sell_filled": 0,
    "margin_previous": 0,
    "margin_current": 0,
    "short_previous": 0,
    "short_current": 0,
    "odd_lot_previous": 0,
    "odd_lot_current": 0
  }
]
```
