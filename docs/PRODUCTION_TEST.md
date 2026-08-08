# Production test report

- 測試日期：2026-08-09（Asia/Taipei）
- 環境：華南正式主機 `smarttradeAPI.entrust.com.tw/tradedas`
- 樣本：每個唯讀 API 5 次
延遲定義：

- `request`：localhost REST request 至收到 broker cookie。
- `callback`：從送出 REST request 至 `/responses/{cookie}` 收到完整 callback。

## Result

- 正式登入：通過。
- 證券連線：通過。
- 所有唯讀 REST/API：通過，callback `rc=1`。
- `067397` 庫存：`F2=268000`、`F3=268000`。
- Create/modify/cancel HTTP validation：通過，沒有呼叫 broker 下單。
- 真實 create/modify/cancel 成功路徑：等待使用者指定可承擔的真實測試委託，尚未執行。

## Latency

單位：ms。

| API | request median | request p95 | callback median | callback p95 |
| --- | ---: | ---: | ---: | ---: |
| Startup (單次) | 3385.234 | — | — | — |
| `GET /health` | 0.918 | 15.743 | — | — |
| `GET /account/orders` | 15.310 | 19.682 | 186.336 | 234.687 |
| `GET /account/trades` | 3.148 | 16.322 | 77.995 | 78.681 |
| `GET /account/positions` | 16.125 | 17.765 | 77.593 | 78.869 |
| `MIX eQuota` | 1.462 | 18.192 | 16.936 | 62.983 |
| `MIX eRTQuota` | 1.779 | 16.037 | 63.766 | 93.172 |
| `MIX eRtPosition` | 16.048 | 16.456 | 77.975 | 93.570 |
| `MIX eUnGains` | 1.556 | 16.262 | 63.655 | 93.948 |

`POST /orders/create`、`modify`、`cancel` 的安全 validation path 各測 1 次，延遲分別為 `1.311 ms`、`9.124 ms`、`0.761 ms`；預期回傳 400/404，確認請求在呼叫 broker 前即被阻擋。

這是單一機器、單一時段的觀測值，不是 SLA。網路、broker 負載、交易時段及 callback 資料量都會影響結果。

## Repeat the read-only benchmark

```powershell
.\.venv\Scripts\python.exe .\scripts\benchmark_production.py --iterations 5
```

## Production order benchmark

非交易時間仍可能接受預約單。只有在明確指定真實測試單與最大曝險後才可執行：

```powershell
.\.venv\Scripts\python.exe .\scripts\benchmark_production.py `
  --iterations 1 `
  --confirm-production-orders `
  --symbol YOUR_SYMBOL `
  --side BUY `
  --qty 1 `
  --price YOUR_LIMIT_PRICE `
  --modify-price YOUR_NEW_LIMIT_PRICE `
  --trade-date NEXT_TRADING_DATE `
  --trade-type 7 `
  --max-notional YOUR_MAX_NOTIONAL
```

Script 會檢查 `price × qty × 單位乘數` 不超過 `--max-notional`。流程為 create → 等待 event 101 → modify → 等待 event 101 → cancel → 等待 event 101 → 強制委託查詢。`finally` 會在改單測試失敗時仍嘗試刪單；任何刪單失敗都必須人工登入官方系統確認並處理。
