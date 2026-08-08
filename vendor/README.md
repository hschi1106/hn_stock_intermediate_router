# Vendor files

These files were downloaded on 2026-08-09 directly from Hua Nan Securities and Python.org. Keep the original archives so the installation can be reproduced without relying on an unofficial mirror.

| File | Purpose | SHA-256 |
| --- | --- | --- |
| `huanan-api-official.zip` | Hua Nan public API package, manuals, samples, and report template | `201F3BD389EA27B57FA95020B1C1F72B8491B49088A46ACC24B7ADB0B2BA5A58` |
| `huanan-ezhifa-api-components-2024.zip` | Current eZhifa API component/document package linked by the broker | `BC207830BAC7571CAA3597B12E1F1AAC5B679FC1CBE33168D7AB2E53448D6ED3` |
| `python-3.10.11-x86.exe` | Official CPython 3.10.11 32-bit Windows installer; Authenticode signature valid for the Python Software Foundation | `BD115A575E86E61CEA9136C5A2C47E090BA484DC2DEE8B51A34111BB094266D5` |

Official sources:

- Hua Nan API page: <https://www.entrust.com.tw/entrust/tradingPlatform/inner.do?category_id=4>
- Hua Nan PC/eZhifa page: <https://www.entrust.com.tw/entrust/tradingPlatform/inner.do?category_id=2>
- Python 3.10.11 release: <https://www.python.org/downloads/release/python-31011/>

The two extracted directories are retained for convenient access to the vendor manuals and C# samples. The router uses the trade API only; quote API samples are reference material.

The 142 MB e指發 installer is intentionally not stored in Git. `scripts/setup.ps1` downloads it from the official Hua Nan site to `%TEMP%`, verifies the `SYSJUST CO., LTD.` signature, runs it, and removes the temporary file.
