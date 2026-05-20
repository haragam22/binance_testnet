# 🤖 Binance Futures Testnet Trading Bot

A clean Python CLI app to place **Market**, **Limit**, and **Stop-Limit** orders on Binance Futures Testnet (USDT-M). Built with `python-binance`, structured logging, and full input validation.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance client wrapper (testnet)
│   ├── orders.py          # Order placement logic
│   ├── validators.py      # CLI input validation
│   └── logging_config.py  # File + console logging setup
├── cli.py                 # Entry point (argparse)
├── logs/                  # Auto-created; log files land here
├── .env.example           # Copy to .env and fill in your keys
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Get Testnet API Credentials

1. Go to [testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in with GitHub
3. Click **"Generate HMAC_SHA256 Key"** in the API Key section
4. Copy your `API Key` and `Secret Key`

### 2. Clone & Install

```bash
git clone https://github.com/YOUR_USERNAME/trading-bot.git
cd trading-bot

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### 3. Configure API Keys

```bash
cp .env.example .env
# Open .env and paste your testnet API key and secret
```

---

## Usage

```
python cli.py --symbol <SYMBOL> --side <BUY|SELL> --order-type <MARKET|LIMIT|STOP_LIMIT>
              --quantity <QTY> [--price <PRICE>] [--stop-price <STOP_PRICE>]
```

### Examples

**Market Order** — buy 0.01 BTC at current market price:
```bash
python cli.py --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.01
```

**Limit Order** — sell 0.01 BTC when price reaches 50,000:
```bash
python cli.py --symbol BTCUSDT --side SELL --order-type LIMIT --quantity 0.01 --price 50000
```

**Stop-Limit Order** — buy 0.01 BTC: triggers at 61,000, limit order placed at 62,000:
```bash
python cli.py --symbol BTCUSDT --side BUY --order-type STOP_LIMIT \
  --quantity 0.01 --price 62000 --stop-price 61000
```

### Sample Output

```
────────────────────────────────────────────────────
  ORDER REQUEST SUMMARY
────────────────────────────────────────────────────
  Symbol        : BTCUSDT
  Side          : BUY
  Order Type    : MARKET
  Quantity      : 0.01
────────────────────────────────────────────────────

────────────────────────────────────────────────────
  ORDER RESPONSE
────────────────────────────────────────────────────
  orderId       : 3278654321
  symbol        : BTCUSDT
  status        : FILLED
  side          : BUY
  type          : MARKET
  origQty       : 0.01000000
  executedQty   : 0.01000000
  avgPrice      : 67423.10
────────────────────────────────────────────────────

  ✅  Order placed successfully!  orderId = 3278654321
```

---

## Logging

Every run creates a timestamped log file in `logs/`:

```
logs/trading_bot_20250520_143022.log
```

- **File log** — DEBUG level: full API request params + raw responses
- **Console log** — INFO level: human-readable status messages

---

## Assumptions

- Targets **USDT-M Futures Testnet** only (`https://testnet.binancefuture.com`)
- All orders use `timeInForce=GTC` (Good Till Cancelled) for Limit and Stop-Limit
- Stop-Limit uses Binance Futures type `STOP` (not `STOP_MARKET`)
- Quantity precision depends on the symbol's contract spec; for BTCUSDT use ≥ 0.001

---

## Order Type Reference

| Order Type  | Required flags                            | Binance Futures type |
|-------------|-------------------------------------------|----------------------|
| MARKET      | `--symbol --side --quantity`              | `MARKET`             |
| LIMIT       | + `--price`                               | `LIMIT`              |
| STOP_LIMIT  | + `--price` (limit) `--stop-price` (trigger) | `STOP`            |
