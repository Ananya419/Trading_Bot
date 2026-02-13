# 🤖 Binance Futures Testnet Trading Bot

A structured Python CLI application for placing **Market**, **Limit**, and **Stop-Limit** orders on the Binance Futures Testnet (USDT-M).

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)
![License](https://img.shields.io/badge/License-MIT-green)

---

## ✨ Features

- **Market Orders** — Execute immediately at current market price
- **Limit Orders** — Place orders at a specified price (GTC by default)
- **Stop-Limit Orders** *(bonus)* — Trigger limit orders when a stop price is reached
- **Beautiful CLI** — Styled output with Rich tables, panels, and colored text
- **Structured Logging** — Rotating file logs + console output
- **Input Validation** — Clear error messages for all parameters
- **Error Handling** — Graceful handling of API errors, network failures, and invalid input

---

## 📁 Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package initialization
│   ├── client.py            # Binance API client (HMAC signing, HTTP requests)
│   ├── orders.py            # Order placement logic (market, limit, stop-limit)
│   ├── validators.py        # Input validation with clear error messages
│   └── logging_config.py    # Rotating file + console logging setup
├── cli.py                   # CLI entry point (Click + Rich)
├── logs/                    # Generated log files (auto-created)
│   └── trading_bot.log
├── .env.example             # Template for API credentials
├── requirements.txt         # Python dependencies
└── README.md                # This file
```

---

## 🚀 Setup

### 1. Prerequisites

- Python 3.8 or higher
- A Binance Futures Testnet account

### 2. Clone the Repository

```bash
git clone https://github.com/yourusername/trading_bot.git
cd trading_bot
```

### 3. Create a Virtual Environment (recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure API Credentials

1. Register at [Binance Futures Testnet](https://testnet.binancefuture.com)
2. Generate your API key and secret
3. Create a `.env` file from the template:

```bash
copy .env.example .env
```

4. Edit `.env` and fill in your credentials:

```
BINANCE_TESTNET_API_KEY=your_actual_api_key
BINANCE_TESTNET_API_SECRET=your_actual_api_secret
```

---

## 📖 Usage

### View Help

```bash
python cli.py --help
python cli.py order --help
```

### Place a Market Order

```bash
python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Place a Limit Order

```bash
python cli.py order --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 50000
```

### Place a Stop-Limit Order (Bonus Feature)

```bash
python cli.py order --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 --price 80000 --stop-price 81000
```

### Example Output

```
📋 Order Request Summary
┌────────────┬──────────┐
│ Parameter  │ Value    │
├────────────┼──────────┤
│ Symbol     │ BTCUSDT  │
│ Side       │ BUY      │
│ Order Type │ MARKET   │
│ Quantity   │ 0.001    │
└────────────┴──────────┘

✅ Order Response
┌──────────────┬──────────────┐
│ Field        │ Value        │
├──────────────┼──────────────┤
│ orderId      │ 123456789    │
│ symbol       │ BTCUSDT      │
│ side         │ BUY          │
│ type         │ MARKET       │
│ status       │ FILLED       │
│ quantity     │ 0.001        │
│ executedQty  │ 0.001        │
│ avgPrice     │ 97350.50     │
└──────────────┴──────────────┘

╭─── 🎉 Success ───╮
│ Order placed successfully!            │
│ Order ID: 123456789 | Status: FILLED  │
╰───────────────────╯
```

---

## 📝 Logging

All API requests, responses, and errors are logged to `logs/trading_bot.log`.

- **File logging**: DEBUG level and above (detailed, includes timestamps and source)
- **Console logging**: INFO level and above (concise)
- **Log rotation**: 5 MB per file, 3 backup files

Log format:
```
2026-02-13 19:00:00 | INFO     | trading_bot.client.place_order:152 | Placing order: symbol=BTCUSDT, side=BUY, type=MARKET, qty=0.001, price=None, stopPrice=None
2026-02-13 19:00:01 | INFO     | trading_bot.client.place_order:162 | Order placed successfully: orderId=123456789, status=FILLED
```

---

## ⚙️ Assumptions

1. **Demo Trading only**: This bot is configured exclusively for the Binance Futures Demo Trading (`https://demo-fapi.binance.com`). Do **not** use production credentials.
2. **USDT-M pairs**: Only USDT-margined futures pairs are supported (symbols ending in `USDT`).
3. **Time sync**: The bot automatically synchronizes with the Binance server clock to prevent timestamp errors.
4. **GTC default**: Limit and Stop-Limit orders default to Good-Til-Cancelled (GTC) time-in-force.
5. **No position management**: This bot places individual orders; it does not manage open positions or implement trading strategies.
6. **Direct REST API**: Uses direct HTTP calls with HMAC-SHA256 signing instead of the `python-binance` library for transparency and educational value.

---

## 🧪 Error Handling

The bot handles the following error scenarios:

| Error Type | Handling |
|---|---|
| Missing API credentials | Clear setup instructions displayed |
| Invalid symbol format | Validation error with example |
| Invalid quantity/price | Validation error with constraints |
| Missing required price | Context-specific error message |
| Binance API error | Error code and message displayed |
| Network timeout | Logged and user-friendly message |
| Unexpected errors | Full traceback logged to file |

---

## 📄 License

MIT License — feel free to use and modify.
