# Binance Futures Testnet Trading Bot

A CLI trading bot for Binance Futures Testnet that supports market and limit orders.

## Setup

1. Install dependencies with uv:
```bash
uv sync
```

2. Get your API keys from [Binance Futures Testnet](https://testnet.binancefuture.com/)

3. Add your keys to `.env`:
```
API_KEY=your_api_key_here
API_SECRET=your_api_secret_here
```

## Usage

### Direct Command Mode

```bash
# Market order
uv run python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

# Limit order
uv run python cli.py order --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 50000
```

### Interactive Menu

```bash
uv run python cli.py menu
```

This opens an interactive menu where you can:
- Place orders with confirmation
- View account info
- Exit

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py       # BinanceClient: auth, signing, HTTP calls
│   ├── orders.py       # Order placement and formatting
│   ├── validators.py   # Input validation
│   └── logger.py       # File + console logging
├── cli.py              # Typer CLI entry point
├── .env                # API keys (gitignored)
├── .env.example
├── pyproject.toml
└── logs/
    └── trading.log     # Auto-created
```

## Supported Order Types

| Type | Required Params |
|------|-----------------|
| MARKET | symbol, side, quantity |
| LIMIT | symbol, side, quantity, price |

## Logs

All requests and responses are logged to `logs/trading.log` with timestamps.
