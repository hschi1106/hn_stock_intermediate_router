# Huanan Stock Intermediate Router

Local REST router for the 華南永昌證券 Windows trade COM API. It exposes stock order, cancel, modify, order/trade/position query, and generic account-query calls over `http://127.0.0.1:6666`.

This sends real production trading calls. Review every request carefully before submitting it.

## What is included

The repository now contains all publicly downloadable installation material needed by this router:

- The setup script downloads the official e指發 installer when installation is required; the 142 MB installer is not stored in Git.
- `vendor/huanan-ezhifa-api-components-2024.zip`: current API components, manuals, and C# sample.
- `vendor/huanan-api-official.zip`: official general API package from the API page.
- `vendor/python-3.10.11-x86.exe`: official 32-bit Python installer.
- Extracted vendor manuals and samples under `vendor/huanan-*`.
- `scripts/setup.ps1`: installs and registers the local runtime.
- `scripts/verify.ps1`: verifies x86 Python and COM without logging in or sending an order.

Hashes and original download links are recorded in [vendor/README.md](vendor/README.md).

## Supported machine

- Windows 10 or newer, Traditional Chinese edition/locale.
- Administrator access for COM registration.
- The default e指發 install path: `C:\HNSP`.
- Python 3.10 x86 (32-bit), even on 64-bit Windows.

The vendor C# trade sample targets x86 and `apiHNS.dll` is a 32-bit COM server. A 64-bit Python process cannot load it. The bundled x86 Python can coexist with an existing 64-bit Python installation.

## Automatic setup

Open PowerShell as Administrator in this repository and run:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\setup.ps1
```

The script performs these actions:

1. Downloads and verifies the official e指發 installer if `apiHNS.dll` is not already installed, then removes the temporary download. Keep the installer's default `C:\HNSP` path.
2. Copies `DaJSON.dll`, `DALog.dll`, and `Gzip2.dll` into `C:\HNSP\XQTrade\HNS\exe` as directed by the vendor manual.
3. Copies the legacy `SecuComp.dll` beside this router only when the installed e指發 version provides it. Current e指發 10.20 does not require or include this file.
4. Registers `apiHNS.dll` with the 32-bit `SysWOW64\regsvr32.exe`.
5. Installs bundled Python 3.10.11 x86 if needed.
6. Creates `.venv`, installs `pywin32` and `python-dotenv`, and creates `.env` only if it does not exist.

The e指發 installer is interactive. The script never enters credentials, logs in, or sends an order.

Verify the local runtime:

```powershell
.\scripts\verify.ps1
```

Expected result:

```text
Python architecture: 32-bit
Hua Nan TradeApp COM: available
Setup verification passed. No login or order was sent.
```

## Manual setup

Use this if the automatic script cannot be run.

1. Download e指發 from the official [Hua Nan PC trading page](https://www.entrust.com.tw/entrust/tradingPlatform/inner.do?category_id=2) and install to `C:\HNSP`.
2. In an Administrator PowerShell:

```powershell
Copy-Item C:\HNSP\DaJSON.dll C:\HNSP\XQTrade\HNS\exe\ -Force
Copy-Item C:\HNSP\DALog.dll C:\HNSP\XQTrade\HNS\exe\ -Force
Copy-Item C:\HNSP\Gzip2.dll C:\HNSP\XQTrade\HNS\exe\ -Force
$secuComp = Get-ChildItem C:\HNSP\XQTrade\HNS\exe -Filter SecuComp.dll -File -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1
if ($secuComp) { Copy-Item $secuComp.FullName .\ -Force }
& "$env:windir\SysWOW64\regsvr32.exe" C:\HNSP\XQTrade\HNS\exe\apiHNS.dll
```

3. Run `vendor\python-3.10.11-x86.exe`, choose the 32-bit installation, then create the environment explicitly with x86 Python:

```powershell
py -3.10-32 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

4. Verify architecture:

```powershell
.\.venv\Scripts\python.exe -c "import struct; print(struct.calcsize('P') * 8)"
```

It must print `32`.

## Configure the router

Edit `.env`:

```dotenv
HUANAN_PERSON_ID=YOUR_PRODUCTION_ID
HUANAN_PASSWORD=YOUR_PRODUCTION_PASSWORD
HUANAN_ACCOUNT=
HUANAN_PORT=6666
HUANAN_TRADE_DAS=smarttradeAPI.entrust.com.tw/tradedas
HUANAN_PASSWORD_TYPE=0
HUANAN_AUTO_CONNECT=1
HUANAN_PROG_ID=
```

- `HUANAN_ACCOUNT` is optional. If blank, the first stock account returned by login is used.
- `HUANAN_PROG_ID` is optional. The router includes the vendor `TradeAppClass` CLSID `{CA21A016-FA04-41C5-AD06-536BF37D85AE}` as its first fallback.
- `.env` is ignored by Git. Never commit account IDs, passwords, or other private account data.

The production trading host is `smarttradeAPI.entrust.com.tw/tradedas`.

## Start and use

Start the router with its x86 environment:

```powershell
.\.venv\Scripts\python.exe .\connect.py
```

The startup sequence initializes COM, creates `TradeApp`, calls `Init`, logs in, selects the stock account, connects, and then listens only on:

```text
http://127.0.0.1:6666
```

Check status:

```powershell
Invoke-RestMethod http://127.0.0.1:6666/health
```

`Ctrl+C` disconnects, logs out, calls `Fini`, and uninitializes COM.

## REST routes

| Route | Vendor COM call |
| --- | --- |
| `POST /orders/create` | `Stock_NewOrder` |
| `POST /orders/cancel` | `Stock_CancelOrder` |
| `POST /orders/modify` | `Stock_ModifyOrder` |
| `GET /account/orders` | `Stock_QueryOrder` |
| `GET /account/trades` | `Stock_QueryMatch` |
| `GET /account/positions` | `Stock_QueryPosition` |
| `POST /account/query-data` | `MIX_QueryData` |
| `GET /health` | Local router/COM state |

Create an order:

```powershell
$body = @{
    action = 'Buy'
    symbol = '2330'
    qty = 1000
    price = 500
    price_type = 'LMT'
    time_in_force = 'ROD'
    trade_type = 'REGULAR'
    order_type = 'CASH'
} | ConvertTo-Json

Invoke-RestMethod http://127.0.0.1:6666/orders/create `
    -Method Post -ContentType 'application/json' -Body $body
```

Cancel an order created by this router:

```powershell
Invoke-RestMethod http://127.0.0.1:6666/orders/cancel `
    -Method Post -ContentType 'application/json' `
    -Body '{"order_id":"hn_20260809_0001"}'
```

Modify price:

```powershell
Invoke-RestMethod http://127.0.0.1:6666/orders/modify `
    -Method Post -ContentType 'application/json' `
    -Body '{"order_id":"hn_20260809_0001","price":495,"price_type":"LMT"}'
```

Query account data:

```powershell
Invoke-RestMethod 'http://127.0.0.1:6666/account/orders?force_query=1'
Invoke-RestMethod 'http://127.0.0.1:6666/account/trades?force_query=1'
Invoke-RestMethod 'http://127.0.0.1:6666/account/positions?force_query=1'
```

## Request field mapping

`/orders/create` accepts friendly fields and raw Hua Nan fields. A supplied raw field takes precedence.

| REST field | COM field | Default |
| --- | --- | --- |
| `action`: `Buy` / `Sell` | `BS`: `1` / `2` | `Buy` |
| `symbol` | `sStockID` | required |
| `qty` | `lQty` | required |
| `price` | `sPrice` | `0` |
| `price_type`: `LMT` / `MKT` | `PT`: `0` / `1` | `LMT`, or `MKT` for blank/zero price |
| `time_in_force`: `ROD` / `FOK` / `IOC` | `Cond`: `0` / `1` / `2` | `ROD` |
| `trade_type` | `TT` | `0` |
| `order_kind` | `OT` | `0` |
| `order_type`: `CASH` | `PayType` | `0` |

Callbacks from `OnDataResponse` are logged, retained in `/health`, and used to update the in-memory `orders` dictionary when the response contains `OID` or `OrderNo`.

## Troubleshooting

`Class not registered`, `Invalid class string`, or COM cannot be created:

- Confirm `.venv` prints `32`, not `64`.
- Run `scripts\setup.ps1` as Administrator again.
- Confirm `C:\HNSP\XQTrade\HNS\exe\apiHNS.dll` exists.
- Register it with `C:\Windows\SysWOW64\regsvr32.exe`, not the 64-bit `System32` tool.

`The specified module could not be found`:

- Confirm `DaJSON.dll`, `DALog.dll`, and `Gzip2.dll` are in the API `exe` directory.
- On an older e指發 release that supplies `SecuComp.dll`, copy it beside `connect.py`. Current e指發 10.20 does not ship this legacy file.
- Reinstall e指發 to the default path and run setup again.

Garbled text or e指發 startup problems:

- Set Windows system locale for non-Unicode programs to Chinese (Traditional, Taiwan), reboot, and reinstall. Hua Nan’s official FAQ states e指發 supports Traditional Chinese Windows.

Login fails while COM verification passes:

- COM is installed correctly; check the production ID, password, account, and `HUANAN_TRADE_DAS` value.

Connection succeeds but callbacks stop:

- Keep the router in the foreground and do not replace the single-threaded server with worker threads. COM events and API calls must stay in the same apartment while Windows messages are pumped.

## Vendor reference locations

- Current operation guide: `vendor\huanan-ezhifa-api-components-2024\User9999\API下單說明文件\新華南e指發API操作說明_20240911.docx`
- Trade API reference: `vendor\huanan-ezhifa-api-components-2024\User9999\API下單說明文件\華南交易 API 功能說明文件_20201026.pdf`
- Official C# sample: `vendor\huanan-ezhifa-api-components-2024\User9999\交易API元件\TradeObjTest`
