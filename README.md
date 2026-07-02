# Binance Futures Testnet Trading Bot

A command-line trading bot for the Binance USDⓈ-M Futures **Testnet**. It places
MARKET and LIMIT orders, validates input before anything hits the network, and
prints clean, readable output. Built as a small, focused CLI rather than a
framework — easy to read, easy to extend.

> Runs against the Binance Futures **Testnet** only. No real funds are involved.

## Demo

![Demo](docs/demo.gif)

<!-- Replace docs/demo.gif with a recording of `doctor` and an `order` run. -->

## Features

- Place **MARKET** and **LIMIT** orders on Binance Futures Testnet
- Input validation up front (symbol, side, type, quantity, price) with clear errors
- `doctor` command to verify credentials and connectivity before trading
- Structured REQUEST / RESPONSE logs with execution time, written to console and file
- Rich terminal output — panels, tables, and colour-coded success/error states
- Secrets loaded from `.env`; nothing sensitive is ever logged

## Architecture

The bot is layered so each piece has one job and can be tested in isolation:

```
CLI (Typer + Rich)
   │  parses args, renders output
   ▼
Validation  ──►  Order Service  ──►  Binance Client
   │                  │                    │
 rejects bad     builds the API      thin wrapper around
 input early     call, logs, times   python-binance
```

- **CLI** never talks to Binance directly — it only orchestrates and renders.
- **Order Service** holds the business logic and owns the request/response logging.
- **Binance Client** is a thin wrapper so the SDK stays in one place and errors
  are translated into the bot's own exception types.

## Project Structure

```
trading-bot/
├── bot/
│   ├── client.py       # Wrapper around python-binance (ping, server time, client)
│   ├── config.py       # Loads and validates settings from .env
│   ├── exceptions.py   # Exception hierarchy (BotError and friends)
│   ├── logger.py       # Shared logging config (console + file)
│   ├── models.py       # OrderRequest / OrderResponse (pydantic)
│   ├── orders.py       # Order placement + REQUEST/RESPONSE logging
│   └── validators.py   # Order validation rules
├── logs/               # Rotating log output (trading_bot.log)
├── cli.py              # Typer entry point (doctor, order)
├── requirements.txt
└── README.md
```

## Installation

Requires Python 3.11+.

```bash
git clone <your-repo-url>
cd trading-bot

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

## Configuration (.env)

Create a `.env` file in the project root with your Testnet API credentials
(generate them at <https://testnet.binancefuture.com>):

```env
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
```

Both variables are required. The bot fails fast with a clear message if either
is missing, and neither value is ever written to the logs.

## Usage

```bash
python cli.py --help
```

### Doctor command

Checks that config loads and the Testnet is reachable. Run this first.

```bash
python cli.py doctor
```

### Market order example

```bash
python cli.py order \
  --symbol BTCUSDT \
  --side BUY \
  --order-type MARKET \
  --quantity 0.01
```

### Limit order example

```bash
python cli.py order \
  --symbol BTCUSDT \
  --side SELL \
  --order-type LIMIT \
  --quantity 0.01 \
  --price 65000
```

## Sample Output

```
┌─────────────────────────────────────────────┐
│                 Place Order                  │
│            Binance Futures Testnet           │
└─────────────────────────────────────────────┘

  Order Request
  Field       Value
  Symbol      BTCUSDT
  Side        BUY
  Type        LIMIT
  Quantity    0.01
  Price       65000.0

  ✓ Order placed successfully

  Order Summary
  Field                Value
  Order ID             987654321
  Status               NEW
  Executed Quantity    0.0
  Average Price        —
```

## Logging

Every order is logged to the console and to `logs/trading_bot.log` in a
production-style REQUEST / RESPONSE format, with execution time:

```
2026-07-03 03:16:57 | INFO | bot.orders |
REQUEST
-------
Symbol   : BTCUSDT
Side     : BUY
Type     : LIMIT
Quantity : 0.01
Price    : 65000.0
2026-07-03 03:16:57 | INFO | bot.orders |
RESPONSE
--------
Order ID       : 987654321
Status         : FILLED
Executed Qty   : 0.01
Average Price  : 64990.5
Execution Time : 142 ms
```

Failures log the order context, elapsed time, and the underlying API error —
enough to triage without opening the code. API keys and secrets are never logged.

## Design Decisions

- **Thin client wrapper.** All Binance SDK calls live in `client.py`, so swapping
  or mocking the SDK touches one file.
- **Validate before the network.** Bad input is rejected locally with specific
  messages, saving a round trip and giving faster feedback.
- **One exception hierarchy.** Everything derives from `BotError`, so the CLI has
  a single `except` and consistent exit codes.
- **Presentation kept out of logic.** Rich is confined to the CLI layer; the
  service and client stay plain and testable.
- **Simple over clever.** No plugin system or config framework — the scope is a
  focused CLI, and the code reflects that.

## Future Improvements

- Additional order types (stop-limit, take-profit)
- Cancel and query-order commands
- Account balance / open-positions view
- Config flag to target live Futures vs. Testnet
- Test suite around validators, order service, and response parsing

## Requirements

- Python 3.11+
- A Binance Futures **Testnet** account and API keys
- Dependencies: `python-binance`, `typer`, `rich`, `pydantic`, `python-dotenv`
  (see `requirements.txt`)

## License

MIT
