import MetaTrader5 as mt5
import pandas as pd
import time
import smtplib
from email.mime.text import MIMEText

# ------------------ SETTINGS ------------------
SYMBOL = "XAUUSDm"        # Change to your broker symbol
LOT = 0.01
EMA_FAST = 5
EMA_SLOW = 20
RSI_PERIOD = 14
RSI_OVERBOUGHT = 60
RSI_OVERSOLD = 40
SL_POINTS = 1000           # ~1.0 USD
TP_POINTS = 2000          # ~1.5 USD
TICK_VOLUME_THRESHOLD = 1 # Minimum tick volume to trade
CHECK_EVERY_SEC = 60

# Email notification settings
EMAIL_FROM = "godwinekele19@gmail.com"
EMAIL_TO = "godwinekele19@gmail.com"
EMAIL_APP_PASSWORD = "qiyrowmyjqulmiqy"
# ------------------------------------------------

# Initialize MT5
if not mt5.initialize():
    print("MT5 initialization failed")
    mt5.shutdown()
    exit()

print(f"Connected to account #{mt5.account_info().login}")


# ------------------ FUNCTIONS ------------------
def send_email(subject, body):
    msg = MIMEText(body)
    msg['From'] = EMAIL_FROM
    msg['To'] = EMAIL_TO
    msg['Subject'] = subject
    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
        server.login(EMAIL_FROM, EMAIL_APP_PASSWORD)
        server.send_message(msg)

# Send startup notification
send_email("XAUUSD Scalper Started", f"The scalper bot has started on account #{mt5.account_info().login}")


def get_data(symbol, timeframe=mt5.TIMEFRAME_M1, n=100):
    rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, n)
    df = pd.DataFrame(rates)
    df['close'] = df['close']
    df['volume'] = df['tick_volume']
    df['ema_fast'] = df['close'].ewm(span=EMA_FAST, adjust=False).mean()
    df['ema_slow'] = df['close'].ewm(span=EMA_SLOW, adjust=False).mean()
    delta = df['close'].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(RSI_PERIOD).mean()
    avg_loss = loss.rolling(RSI_PERIOD).mean()
    rs = avg_gain / avg_loss
    df['rsi'] = 100 - (100 / (1 + rs))
    return df

def trade_signal(df):
    last = df.iloc[-1]
    prev = df.iloc[-2]
    buy_signal = prev['ema_fast'] < prev['ema_slow'] and last['ema_fast'] > last['ema_slow']
    sell_signal = prev['ema_fast'] > prev['ema_slow'] and last['ema_fast'] < last['ema_slow']
    if buy_signal and last['rsi'] < RSI_OVERBOUGHT and last['volume'] >= TICK_VOLUME_THRESHOLD:
        return "BUY"
    elif sell_signal and last['rsi'] > RSI_OVERSOLD and last['volume'] >= TICK_VOLUME_THRESHOLD:
        return "SELL"
    return None

def place_order(signal):
    tick = mt5.symbol_info_tick(SYMBOL)
    price = tick.ask if signal == "BUY" else tick.bid
    sl = price - SL_POINTS/1000 if signal == "BUY" else price + SL_POINTS/1000
    tp = price + TP_POINTS/1000 if signal == "BUY" else price - TP_POINTS/1000
    order_type = mt5.ORDER_TYPE_BUY if signal == "BUY" else mt5.ORDER_TYPE_SELL

    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": SYMBOL,
        "volume": LOT,
        "type": order_type,
        "price": price,
        "sl": sl,
        "tp": tp,
        "deviation": 20,
        "magic": 777001,
        "comment": f"{SYMBOL} demo scalper",
        "type_filling": mt5.ORDER_FILLING_FOK,
    }
    result = mt5.order_send(request)
    print(result)
    send_email(f"{SYMBOL} {signal} executed", f"Order details:\n{result}")

# ------------------ MAIN LOOP ------------------
while True:
    df = get_data(SYMBOL)
    signal = trade_signal(df)
    if signal:
        place_order(signal)
    time.sleep(CHECK_EVERY_SEC)
