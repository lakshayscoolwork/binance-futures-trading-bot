# Binance Futures Trading Bot

A small command-line bot that places MARKET and LIMIT orders on the Binance USDⓈ-M
Futures **Demo Trading** environment. I built it for an internship assignment, so
the goal was clean, readable code rather than a large feature set.

It validates your input, sends the order through the Binance SDK, prints a tidy
summary, and logs every request and response so you can see exactly what happened.

> ⚠️ This talks to Binance **Demo Trading** only. No real money is involved.

## Demo

![Demo](docs/demo.gif)

<!-- Recording of `doctor` followed by a market and limit order. -->

## Features

- Place **MARKET** and **LIMIT** orders from the terminal
- Input is validated *before* anything is sent to Binance
- A `doctor` command to check your keys and connection before trading
- REQUEST / RESPONSE logs with the execution time of each order
- Readable terminal output using [Rich](https://github.com/Textualize/rich) (panels, tables, colours)
- Keys are read from a `.env` file and never printed to the console or logs

## Architecture

I kept the project layered so each module has one job:

- The **CLI** (`cli.py`) handles everything the user sees — parsing arguments and
  printing output. It doesn't know anything about Binance.
- **Validation** checks the order locally and rejects bad input early.
- The **OrderService** holds the actual order logic: build the API call, time it,
  and log the request and response.
- The **BinanceClient** is a thin wrapper and the only place that touches the SDK.

The nice thing about this split is that if the SDK changes, I only edit one file,
and I can test the service without hitting the network.

```mermaid
flowchart TD
    User([User]) --> CLI["CLI (Typer + Rich)"]
    CLI --> Validation["Validation"]
    Validation --> Service["OrderService"]
    Service --> Client["BinanceClient (SDK wrapper)"]
    Client --> API["Binance Demo Trading API"]
```

## Project Structure

```
trading-bot/
├── bot/
│   ├── client.py       # Wrapper around python-binance (ping, server time, client)
│   ├── config.py       # Loads and checks the .env variables
│   ├── exceptions.py   # Small exception hierarchy (BotError and friends)
│   ├── logger.py       # Logging setup (console + file)
│   ├── models.py       # OrderRequest / OrderResponse (pydantic)
│   ├── orders.py       # Order logic + REQUEST/RESPONSE logging
│   └── validators.py   # Order validation rules
├── tests/
│   └── test_validators.py
├── logs/               # trading_bot.log is written here
├── cli.py              # Entry point (doctor, order)
├── requirements.txt
└── README.md
```

## Installation

You'll need Python 3.11 or newer.

```bash
git clone <your-repo-url>
cd trading-bot

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

## Configuration (.env)

The bot reads your Binance Demo Trading API keys from a `.env` file in the project
root. There's a `.env.example` you can copy:

```bash
cp .env.example .env
```

```env
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
```

You can create keys at <https://testnet.binancefuture.com>.

I used environment variables instead of a config file or CLI flags so the secrets
stay out of the code and out of my shell history. If either key is missing, the
bot stops with a clear message instead of failing halfway through a request.

## Usage

```bash
python cli.py --help
```

### Doctor Command

Run this first. It confirms the config loads and that the Demo Trading API is
reachable, so you're not debugging connection problems in the middle of an order.

```bash
python cli.py doctor
```

### Market Order Example

```bash
python cli.py order \
  --symbol BTCUSDT \
  --side BUY \
  --order-type MARKET \
  --quantity 0.01
```

### Limit Order Example

A LIMIT order also needs a `--price`:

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

Every order is written to the console and to `logs/trading_bot.log` as a REQUEST
and RESPONSE block, including how long the call took:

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

If an order fails, the log records the symbol, side, type, elapsed time, and the
underlying error — enough to figure out what went wrong without reading the code.

I kept the format human-readable because I'm the one reading it during a demo. A
real service feeding a log system would probably switch to one JSON object per
line, but for a single-user CLI this is easier to scan.

## Design Decisions

A few choices worth explaining:

| Decision | Why |
| --- | --- |
| **Validate before calling the API** | Bad input (empty symbol, missing price on a LIMIT order) is caught locally, so I save a round trip and give faster feedback. |
| **One `BinanceClient` wrapper** | All SDK calls live in a single file, so mocking it in tests or swapping the SDK only touches one place. |
| **Keys in `.env`** | Secrets stay out of the source code and out of shell history, and the config fails fast if a key is missing. |
| **Rich for output** | I wanted the tables and status messages to be readable without hand-formatting strings, and Rich handles that with very little code. |
| **One exception type (`BotError`)** | Every error inherits from it, so the CLI has a single `except` and a consistent exit code. |

## Known Limitations

- Prices and quantities use `float` for simplicity. `Decimal` would be the better
  choice for real trading to avoid floating-point rounding.
- Only MARKET and LIMIT orders are supported.
- Built and tested against Binance **Demo Trading**, not live trading.
- No retry logic — a failed request is reported, not retried.

## Future Improvements

- More order types (stop-limit, take-profit)
- Commands to cancel or query existing orders
- A view for account balance and open positions
- Wider test coverage (order service and client, not just validators)

## Requirements

- Python 3.11+
- A Binance Futures **Demo Trading** account and API keys
- Dependencies (see `requirements.txt`): `python-binance`, `typer`, `rich`,
  `pydantic`, `python-dotenv`, and `pytest` for tests

## License

MIT — see [LICENSE](LICENSE).
