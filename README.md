# Binance Futures Testnet Trading Bot

A small Python CLI app for placing USDT-M futures orders on Binance Futures Testnet.
It supports `MARKET` and `LIMIT` orders on both sides, validates input before sending
anything to the exchange, and writes useful request/response logs to disk.

## What’s included

- `MARKET` and `LIMIT` order support
- `BUY` and `SELL` sides
- CLI validation with clear error messages
- separate API/client, order, validation, and CLI layers
- file-based logging for requests, responses, and failures
- sample log files for one market order and one limit order
- a `run.txt` file with ready-to-run commands

## Project layout

```text
trading_bot/
  bot/
    __init__.py
    client.py
    exceptions.py
    logging_config.py
    orders.py
    validators.py
  logs/
    sample_market_order.log
    sample_limit_order.log
  cli.py
  run.txt
  .env.example
  requirements.txt
  README.md
```

## Requirements

- Python 3.x
- Binance Futures Testnet account
- Binance Futures Testnet API credentials

Testnet base URL used by the app:

```text
https://testnet.binancefuture.com
```

## Setup

1. Create a virtual environment.
2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Set your Binance testnet credentials.

PowerShell:

```powershell
$env:BINANCE_API_KEY="your_testnet_api_key"
$env:BINANCE_API_SECRET="your_testnet_api_secret"
```

Or copy `.env.example` and fill in the values for your own workflow.

## Run examples

All commands below are meant to be run from the `trading_bot` folder.

### Dry run, no exchange call

```powershell
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --dry-run
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 90000 --dry-run
```

### Live testnet MARKET order

```powershell
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --log-file logs/market_run.log
```

### Live testnet LIMIT order

```powershell
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 90000 --log-file logs/limit_run.log
```

## CLI options

- `--symbol` required, for example `BTCUSDT`
- `--side` required, `BUY` or `SELL`
- `--type` required, `MARKET` or `LIMIT`
- `--quantity` required, numeric value greater than zero
- `--price` required for `LIMIT` orders
- `--api-key` optional override for `BINANCE_API_KEY`
- `--api-secret` optional override for `BINANCE_API_SECRET`
- `--base-url` optional override for the Binance endpoint
- `--recv-window` optional Binance request window
- `--timeout` optional HTTP timeout in seconds
- `--log-file` optional path for the log file
- `--dry-run` validates and simulates the request without calling Binance

## Output

Each run prints:

- an order request summary
- response details such as `orderId`, `status`, `executedQty`, and `avgPrice`
- a clear success or failure message

## Logging

Logs are written to the path passed in `--log-file`, or to `logs/trading_bot.log` by default.
The log file records:

- outgoing request payloads
- raw API responses
- handled exceptions and stack traces

Included samples:

- [logs/sample_market_order.log](logs/sample_market_order.log)
- [logs/sample_limit_order.log](logs/sample_limit_order.log)

## Notes and assumptions

- Quantity and price precision checks are intentionally lightweight. Binance still enforces
  symbol-specific filters such as step size and tick size.
- `avgPrice` may be returned differently depending on order type and execution state.
- Live test runs require valid Binance Futures Testnet credentials. If the key is missing or
  invalid, Binance will return an authentication error before the order is placed.

## Verification

The project was smoke-tested with these commands:

```powershell
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --dry-run
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 90000 --dry-run
```

Both commands completed successfully in dry-run mode.