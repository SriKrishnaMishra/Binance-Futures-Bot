# Binance Futures Order Bot

A CLI-based trading bot for Binance USDT-M Futures. Supports Market, Limit, Stop-Limit, OCO-like protection (TP+SL), TWAP, and Grid orders with robust validation and structured logging.

## Setup

- Python 3.9+
- Create `.env` from template and fill keys

```bash
pip install -r requirements.txt
copy .env.example .env   # on Windows
# edit .env with your API keys
```

## Quick test

```bash
python src/binance_client.py --test
```

## Usage

- Market: `python src/market_orders.py BTCUSDT BUY 0.001`
- Limit: `python src/limit_orders.py BTCUSDT BUY 0.001 --price 50000`
- Stop-Limit: `python src/advanced/stop_limit.py BTCUSDT BUY 0.001 --stop 70000 --limit 70100`
- OCO-like: `python src/advanced/oco.py BTCUSDT SELL 0.001 --tp 80000 --sl 60000`
- TWAP: `python src/advanced/twap.py BTCUSDT BUY 0.01 --duration 300 --intervals 5`
- Grid: `python src/advanced/grid_orders.py BTCUSDT --lower 60000 --upper 70000 --grids 5 --investment 100`

Set `--live` on CLIs to switch from testnet.

## Logging

Logs are written to `bot.log` with timestamps and levels. Keep this file out of Git by default.

## Tests

```bash
python run_tests.py
# or
python -m pytest -q
```

## Notes

- Ensure symbols are uppercase like `BTCUSDT`.
- Start on testnet and use small quantities.
- See `src/config.py` for defaults like leverage.

---

## How the bot works

- **Core files**
  - `src/config.py` loads `.env` and selects Testnet/Mainnet endpoints.
  - `src/binance_client.py` signs and sends REST requests to USDT‑M Futures.
  - `src/validator.py` validates symbol/side/quantity/price/intervals.
  - `src/logger.py` writes structured logs to `bot.log` and console.

- **CLIs**
  - Market: `src/market_orders.py`
  - Limit: `src/limit_orders.py`
  - Advanced: `src/advanced/{stop_limit.py, oco.py, twap.py, grid_orders.py}`

Each CLI validates inputs, optionally sets leverage, calls the client, and logs results.

## Running commands correctly

Python needs to treat `src` as a package. Prefer running modules with `-m` from the project root:

```bash
# Connectivity test
python -m src.binance_client --test

# Market order
python -m src.market_orders BTCUSDT BUY 0.001

# Limit order
python -m src.limit_orders BTCUSDT BUY 0.001 --price 50000

# Advanced
python -m src.advanced.stop_limit BTCUSDT BUY 0.001 --stop 70000 --limit 70100
python -m src.advanced.oco BTCUSDT SELL 0.001 --tp 80000 --sl 60000
python -m src.advanced.twap BTCUSDT BUY 0.01 --duration 300 --intervals 5
python -m src.advanced.grid_orders BTCUSDT --lower 60000 --upper 70000 --grids 5 --investment 100
```

Alternative (PowerShell): temporarily set `PYTHONPATH` so direct paths also work:

```powershell
$env:PYTHONPATH = (Get-Location).Path
python src\advanced\oco.py BTCUSDT SELL 0.001 --tp 80000 --sl 60000
```

## Environment and API keys

Use USDT‑M Futures Testnet keys from https://testnet.binancefuture.com.

`.env` example (no quotes, no trailing spaces):

```env
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
USE_TESTNET=True
DEFAULT_LEVERAGE=1
LOG_LEVEL=INFO
```

Quick sanity check (PowerShell) to confirm keys are loaded:

```powershell
python -c "from src.config import Config; print('Key len:', len(Config.API_KEY), 'Secret len:', len(Config.API_SECRET)); print('Key head:', (Config.API_KEY or '')[:4] + '***')"
```

If either length is 0, `.env` isn’t being read or the variables are empty/malformed.

## Logs

All actions are logged to `bot.log`. Tail in PowerShell:

```powershell
Get-Content .\bot.log -Wait
```

## Troubleshooting

- **API-key format invalid** (on signed requests like orders)
  - Ensure you’re using Futures Testnet keys, not Spot.
  - Remove quotes and extra spaces in `.env`.
  - Regenerate keys on Testnet if unsure.

- **ModuleNotFoundError: src**
  - Run with `python -m src.module` from project root, or set `PYTHONPATH` as shown above.

- **Timestamp error**
  - Ensure your system clock is correct; large drift can cause signature errors.

- **Insufficient balance**
  - Request Testnet funds and reduce order size.

## Tests

```bash
python run_tests.py
# or
python -m pytest -q
```

## Submission (optional)

- Zip (exclude `.env`, `.git/`, `__pycache__/`):

```bash
zip -r yourname_binance_bot.zip . -x "*.git*" "*.pyc" "__pycache__/*" ".env" "*.log"
```

---

If you hit an error, check `bot.log` and paste the traceback in your issue/message.
