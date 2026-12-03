#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TRADE CENTER — СИГНАЛЬНЫЙ БОТ
Поддержка: @TradeCenterXXX
Зависимости: flask requests pandas numpy matplotlib python-dotenv
"""

import os
import sys
import json
import time
import signal
import logging
import threading
import random
from datetime import datetime, timedelta, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np
import pandas as pd
import requests
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from flask import Flask, jsonify, request

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ==================== КОНФИГ ====================
signal.signal(signal.SIGTERM, lambda s, f: sys.exit(0))
signal.signal(signal.SIGINT, lambda s, f: sys.exit(0))

app = Flask(__name__)

TURSO_URL = os.environ.get('TURSO_URL', '')
TURSO_TOKEN = os.environ.get('TURSO_TOKEN', '')
TOKEN = os.environ.get('TOKEN', '')
ADMIN_IDS = [int(x) for x in os.environ.get('ADMIN_IDS', '').split(',') if x.strip().isdigit()]
SUPPORT_USERNAME = os.environ.get('SUPPORT_USERNAME', '@TradeCenterXXX')
RENDER_URL = os.environ.get('RENDER_URL', '')
PORT = int(os.environ.get('PORT', 8080))

if not TOKEN or not TURSO_TOKEN:
    print('FATAL: TOKEN и TURSO_TOKEN обязательны в переменных окружения')
    sys.exit(1)

SCAN_INTERVAL = 60
MIN_VOLUME_24H = 50_000
MIN_RR = 2.5
MIN_RISK_PCT = 3.0
MAX_RISK_PCT = 10.0
MIN_CONFIDENCE = 70
MIN_VOLUME_SURGE = 1.5
MIN_CANDLE_IMPULSE = 0.15
SIGNAL_TTL_HOURS = 12
FREE_SIGNALS_PER_DAY = 3

NIGHT_START_HOUR = 23
NIGHT_END_HOUR = 5
NIGHT_MSG_COOLDOWN = 3600

FUNDING_MAX = 0.08
BB_SQUEEZE_PCT = 0.2
VOLUME_SPIKE = 2.5
POC_PROXIMITY = 0.005
FIB_PROXIMITY = 0.008

MSK_TZ = timezone(timedelta(hours=3))
CHART_DIR = '/tmp/tc_charts'
os.makedirs(CHART_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[logging.StreamHandler(), logging.FileHandler('/tmp/bot.log', mode='a')]
)
logger = logging.getLogger(__name__)


def msk_now():
    return datetime.now(MSK_TZ)


# ==================== HTTP SESSION ====================
class SessionPool:
    def __init__(self, size=15):
        self.pool = []
        self.lock = threading.Lock()
        for _ in range(size):
            s = requests.Session()
            s.headers.update({'User-Agent': 'Mozilla/5.0 TradeCenterBot/1.0'})
            self.pool.append(s)

    def get(self):
        with self.lock:
            if self.pool:
                return self.pool.pop()
        return requests.Session()

    def put(self, s):
        with self.lock:
            if len(self.pool) < 15:
                self.pool.append(s)
            else:
                s.close()


session_pool = SessionPool()


# ==================== TURSO DB ====================
class TursoDB:
    def __init__(self, url, token):
        self.url = url.rstrip('/')
        self.s = requests.Session()
        self.s.headers.update({
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json',
        })

    def _arg(self, v):
        if v is None:
            return {'type': 'null'}
        if isinstance(v, bool):
            return {'type': 'integer', 'value': '1' if v else '0'}
        if isinstance(v, int):
            return {'type': 'integer', 'value': str(v)}
        if isinstance(v, float):
            return {'type': 'float', 'value': str(v)}
        return {'type': 'text', 'value': str(v)}

    def execute(self, sql, params=None, retries=2):
        for attempt in range(retries + 1):
            try:
                stmt = {'sql': sql}
                if params:
                    stmt['args'] = [self._arg(p) for p in params]
                r = self.s.post(
                    f'{self.url}/v2/pipeline',
                    json={'requests': [{'type': 'execute', 'stmt': stmt}]},
                    timeout=15,
                )
                if r.status_code != 200:
                    if attempt < retries:
                        time.sleep(1)
                        continue
                    logger.error(f'Turso HTTP {r.status_code}: {r.text[:200]}')
                    return []
                data = r.json()
                results = data.get('results', [])
                if not results:
                    return []
                res = results[0]
                if res.get('type') == 'error':
                    logger.error(f'Turso SQL: {res.get("error", {}).get("message")}')
                    return []
                rd = res.get('response', {}).get('result', {})
                cols = [c.get('name', '') if isinstance(c, dict) else str(c)
                        for c in rd.get('cols', [])]
                rows = rd.get('rows', [])
                return [self._row(cols, r) for r in rows]
            except Exception as e:
                if attempt < retries:
                    time.sleep(1)
                    continue
                logger.error(f'Turso ex: {e}')
        return []

    @staticmethod
    def _parse(v):
        if v is None:
            return None
        if isinstance(v, dict):
            return TursoDB._parse(v.get('value'))
        if isinstance(v, list):
            return [TursoDB._parse(x) for x in v]
        if isinstance(v, str):
            try:
                if v.lstrip('-').isdigit():
                    return int(v)
                f = float(v)
                return int(f) if '.' not in v and f.is_integer() else f
            except ValueError:
                return v
        return v

    def _row(self, cols, vals):
        d = {}
        for i, c in enumerate(cols):
            if i < len(vals):
                d[c] = self._parse(vals[i])
        return d


db = TursoDB(TURSO_URL, TURSO_TOKEN)


def db_one(sql, params=None):
    r = db.execute(sql, params)
    return r[0] if r else None


def db_all(sql, params=None):
    return db.execute(sql, params) or []


def db_run(sql, params=None):
    db.execute(sql, params)


def init_db():
    for sql in [
        """CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY, username TEXT, first_name TEXT,
            premium_until TEXT, free_today INTEGER DEFAULT 0, last_date TEXT,
            auto_signals INTEGER DEFAULT 1, joined_at TEXT, last_activity TEXT,
            risk_multiplier REAL DEFAULT 1.0)""",
        """CREATE TABLE IF NOT EXISTS active_signals (
            id INTEGER PRIMARY KEY AUTOINCREMENT, symbol TEXT, direction TEXT,
            entry REAL, stop_loss REAL, tp1 REAL, tp2 REAL, tp3 REAL,
            created_at TEXT, expires_at TEXT, strategy TEXT, confidence REAL,
            leverage INTEGER, is_active INTEGER DEFAULT 1, closed_at TEXT,
            result TEXT, close_price REAL, pnl_pct REAL)""",
        """CREATE TABLE IF NOT EXISTS signal_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT, symbol TEXT, direction TEXT,
            entry REAL, stop_loss REAL, tp1 REAL, tp2 REAL, tp3 REAL,
            result TEXT, pnl_pct REAL, created_at TEXT, closed_at TEXT,
            strategy TEXT, confidence REAL)""",
        """CREATE TABLE IF NOT EXISTS cooldowns (
            symbol TEXT, direction TEXT, last_time REAL,
            PRIMARY KEY (symbol, direction))""",
        """CREATE TABLE IF NOT EXISTS sent_signals (
            user_id INTEGER, signal_id INTEGER, sent_at TEXT)""",
        """CREATE TABLE IF NOT EXISTS news_blackout (
            event_time TEXT PRIMARY KEY, impact TEXT, currency TEXT, title TEXT)""",
    ]:
        db_run(sql)
    logger.info('DB initialized')


init_db()


# ==================== ИНДИКАТОРЫ ====================
def ema(s, p):
    return s.ewm(span=p, adjust=False).mean()


def rma(s, p):
    return s.ewm(alpha=1.0 / p, adjust=False).mean()


def rsi(closes, period=14):
    delta = closes.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    ag = rma(gain, period)
    al = rma(loss, period)
    rs = ag / al.replace(0, np.nan)
    return (100 - 100 / (1 + rs)).fillna(50)


def atr(high, low, close, period=14):
    pc = close.shift(1)
    tr = pd.concat([high - low, (high - pc).abs(), (low - pc).abs()], axis=1).max(axis=1)
    return rma(tr, period)


def macd(closes, fast=12, slow=26, sig=9):
    ef = ema(closes, fast)
    es = ema(closes, slow)
    line = ef - es
    signal_line = ema(line, sig)
    return line, signal_line, line - signal_line


def bollinger(closes, period=20, mult=2.0):
    sma = closes.rolling(period).mean()
    std = closes.rolling(period).std()
    upper = sma + mult * std
    lower = sma - mult * std
    bw = (upper - lower) / sma * 100
    return upper, sma, lower, bw


def volume_surge(volumes, lookback=20):
    avg = volumes.rolling(lookback).mean()
    return volumes / avg.replace(0, np.nan)


def detect_trend(closes):
    if len(closes) < 50:
        return 'НЕЙТРАЛЬНО'
    ef = ema(closes, 20).iloc[-1]
    es = ema(closes, 50).iloc[-1]
    p = closes.iloc[-1]
    if p > ef > es:
        return 'БЫЧИЙ'
    if p < ef < es:
        return 'МЕДВЕЖИЙ'
    return 'НЕЙТРАЛЬНО'


# ==================== BINANCE ====================
BINANCE = 'https://fapi.binance.com'


def klines_to_df(klines):
    if not klines:
        return pd.DataFrame()
    return pd.DataFrame([{
        'timestamp': k['timestamp'], 'open': k['open'], 'high': k['high'],
        'low': k['low'], 'close': k['close'], 'volume': k['volume'],
    } for k in klines])


def fetch_klines(symbol, interval, limit=100):
    try:
        s = session_pool.get()
        try:
            r = s.get(f'{BINANCE}/fapi/v1/klines',
                      params={'symbol': symbol, 'interval': interval, 'limit': limit},
                      timeout=8)
            if r.status_code == 200:
                return [{
                    'timestamp': k[0], 'open': float(k[1]), 'high': float(k[2]),
                    'low': float(k[3]), 'close': float(k[4]), 'volume': float(k[5]),
                } for k in r.json()]
        finally:
            session_pool.put(s)
    except Exception as e:
        logger.error(f'klines {symbol} {interval}: {e}')
    return []


def fetch_price(symbol):
    try:
        s = session_pool.get()
        try:
            r = s.get(f'{BINANCE}/fapi/v1/ticker/price', params={'symbol': symbol}, timeout=5)
            if r.status_code == 200:
                return float(r.json()['price'])
        finally:
            session_pool.put(s)
    except Exception as e:
        logger.error(f'price {symbol}: {e}')
    return 0.0


def fetch_24h(symbol):
    try:
        s = session_pool.get()
        try:
            r = s.get(f'{BINANCE}/fapi/v1/ticker/24hr', params={'symbol': symbol}, timeout=5)
            if r.status_code == 200:
                d = r.json()
                return {'volume': float(d.get('quoteVolume', 0)),
                        'change': float(d.get('priceChangePercent', 0))}
        finally:
            session_pool.put(s)
    except Exception as e:
        logger.error(f'24h {symbol}: {e}')
    return {'volume': 0, 'change': 0}


def fetch_funding(symbol):
    try:
        s = session_pool.get()
        try:
            r = s.get(f'{BINANCE}/fapi/v1/premiumIndex', params={'symbol': symbol}, timeout=5)
            if r.status_code == 200:
                return float(r.json().get('lastFundingRate', 0)) * 100
        finally:
            session_pool.put(s)
    except Exception as e:
        logger.error(f'funding {symbol}: {e}')
    return None


# ==================== ФИЛЬТРЫ ====================
def check_funding(symbol, direction, confidence, reasons):
    fr = fetch_funding(symbol)
    if fr is None:
        return confidence
    if direction == 'LONG' and fr > FUNDING_MAX:
        return -1
    if direction == 'SHORT' and fr < -FUNDING_MAX:
        return -1
    if direction == 'LONG' and fr > 0.05:
        confidence -= 5
    if direction == 'SHORT' and fr < -0.05:
        confidence -= 5
    return confidence


def check_bollinger(df, direction, confidence, reasons):
    if len(df) < 30:
        return confidence
    closes = df['close']
    upper, mid, lower, bw = bollinger(closes)
    if pd.isna(bw.iloc[-1]):
        return confidence
    price = closes.iloc[-1]
    bw_series = bw.dropna()
    if len(bw_series) < 20:
        return confidence
    pct = (bw_series < bw.iloc[-1]).mean()
    if pct < BB_SQUEEZE_PCT:
        if direction == 'LONG' and price > upper.iloc[-1]:
            return confidence + 8
        if direction == 'SHORT' and price < lower.iloc[-1]:
            return confidence + 8
    if direction == 'LONG' and price > upper.iloc[-1] * 1.02:
        return confidence - 10
    if direction == 'SHORT' and price < lower.iloc[-1] * 0.98:
        return confidence - 10
    return confidence


def calc_poc(df, bins=50):
    if len(df) < 20:
        return None
    prices = df['close'].values
    vols = df['volume'].values
    hist, edges = np.histogram(prices, bins=bins, weights=vols)
    if hist.sum() == 0:
        return None
    idx = int(np.argmax(hist))
    return float((edges[idx] + edges[idx + 1]) / 2)


def check_liquidity(df, entry, sl, tp1, direction, confidence, reasons):
    poc = calc_poc(df)
    if poc is None:
        return confidence
    if direction == 'LONG' and sl < poc < entry:
        confidence += 6
    elif direction == 'SHORT' and entry < poc < sl:
        confidence += 6
    if abs(tp1 - poc) / max(poc, 1e-9) < POC_PROXIMITY:
        confidence += 5
    return confidence


def check_volume_extreme(df, confidence, reasons):
    if len(df) < 25:
        return confidence
    vols = df['volume']
    avg = vols.iloc[-21:-1].mean()
    cur = vols.iloc[-1]
    if avg <= 0:
        return confidence
    ratio = cur / avg
    if ratio >= VOLUME_SPIKE:
        return confidence + 10
    if ratio >= 1.8:
        return confidence + 5
    if ratio < 0.6:
        return confidence - 8
    return confidence


def check_fibonacci(df, entry, direction, confidence, reasons):
    if len(df) < 40:
        return confidence
    look = 40
    high = df['high'].iloc[-look:].max()
    low = df['low'].iloc[-look:].min()
    diff = high - low
    if diff <= 0:
        return confidence
    if direction == 'LONG':
        for lvl in (high - diff * 0.618, high - diff * 0.5):
            if abs(entry - lvl) / max(entry, 1e-9) < FIB_PROXIMITY:
                return confidence + 7
    else:
        for lvl in (low + diff * 0.618, low + diff * 0.5):
            if abs(entry - lvl) / max(entry, 1e-9) < FIB_PROXIMITY:
                return confidence + 7
    return confidence


def check_elliott(df, direction, confidence, reasons):
    if len(df) < 50:
        return confidence
    closes = df['close'].iloc[-50:].values
    mid = len(closes) // 2
    first = closes[mid] - closes[0]
    if abs(first) < 1e-9:
        return confidence
    third = closes[-1] - closes[mid]
    if first > 0 and 0.3 * abs(first) < abs(third) < 0.8 * abs(first) and third < 0:
        if direction == 'LONG':
            return confidence + 6
    if first < 0 and 0.3 * abs(first) < abs(third) < 0.8 * abs(first) and third > 0:
        if direction == 'SHORT':
            return confidence + 6
    return confidence


def is_news_blackout():
    try:
        now = msk_now()
        ws = (now - timedelta(minutes=10)).isoformat()
        we = (now + timedelta(minutes=30)).isoformat()
        row = db_one('SELECT 1 FROM news_blackout WHERE event_time BETWEEN ? AND ? AND impact=? LIMIT 1',
                     (ws, we, 'high'))
        return row is not None
    except Exception:
        return False


# ==================== SIGNAL ENGINE ====================
class SignalEngine:
    def analyze(self, symbol, k5, k15, k1h, k4h, price):
        try:
            df5 = klines_to_df(k5)
            df15 = klines_to_df(k15)
            df1h = klines_to_df(k1h)
            df4h = klines_to_df(k4h)

            if df5.empty or df15.empty or df1h.empty:
                return None

            if is_news_blackout():
                logger.info(f'{symbol}: news blackout')
                return None

            regime = (detect_trend(df4h['close'])
                      if not df4h.empty and len(df4h) >= 50 else 'НЕЙТРАЛЬНО')

            candidates = []
            b = self._breakout(df5, price, '5m')
            if b:
                candidates.append(b)
            bo = self._bounce(df15, price, '15m')
            if bo:
                candidates.append(bo)
            tr = self._trend_pullback(df1h, df4h, price, '1h')
            if tr:
                candidates.append(tr)

            if not candidates:
                return None

            best = max(candidates, key=lambda x: x['confidence'])

            if best['rr_ratio'] < MIN_RR:
                return None

            reasons = best['reasons']
            conf = best['confidence']

            conf = check_funding(symbol, best['direction'], conf, reasons)
            if conf < 0:
                logger.info(f'{symbol}: funding против')
                return None

            conf = check_bollinger(df15, best['direction'], conf, reasons)
            conf = check_liquidity(df15, best['entry'], best['stop_loss'],
                                   best['take_profit1'], best['direction'], conf, reasons)
            conf = check_volume_extreme(df15, conf, reasons)

            if best['strategy'] == 'trend':
                conf = check_fibonacci(df15, best['entry'], best['direction'], conf, reasons)
                conf = check_elliott(df15, best['direction'], conf, reasons)

            if regime == 'БЫЧИЙ' and best['direction'] == 'LONG':
                conf += 5
            elif regime == 'МЕДВЕЖИЙ' and best['direction'] == 'SHORT':
                conf += 5

            best['confidence'] = max(30, min(95, conf))
            if best['confidence'] < MIN_CONFIDENCE:
                return None

            best['symbol'] = symbol
            best['regime'] = regime
            best['leverage'] = self._leverage(best['risk_pct'], best['confidence'])
            best['estimated_time'] = self._est_time(best['strategy'], best['risk_pct'])
            best['_df'] = df15
            best['_tf'] = '15m'

            logger.info(
                f'✅ {symbol} {best["direction"]} {best["strategy"]} | '
                f'conf {best["confidence"]:.0f}% R:R 1:{best["rr_ratio"]:.1f}'
            )
            return best
        except Exception as e:
            logger.error(f'analyze {symbol}: {e}', exc_info=True)
            return None

    def _breakout(self, df, price, tf):
        if len(df) < 40:
            return None
        closes, highs, lows = df['close'], df['high'], df['low']
        opens, vols = df['open'], df['volume']
        vol = volume_surge(vols).iloc[-1]
        if pd.isna(vol) or vol < MIN_VOLUME_SURGE:
            return None
        body = abs(closes.iloc[-1] - opens.iloc[-1]) / opens.iloc[-1] * 100
        if body < MIN_CANDLE_IMPULSE:
            return None
        lb = min(30, len(df) - 2)
        res = highs.iloc[-lb:-1].max()
        sup = lows.iloc[-lb:-1].min()
        d = None
        if closes.iloc[-1] > res and opens.iloc[-1] < res:
            d = 'LONG'
        elif closes.iloc[-1] < sup and opens.iloc[-1] > sup:
            d = 'SHORT'
        if not d:
            return None
        r = rsi(closes).iloc[-1]
        if d == 'LONG' and r > 72:
            return None
        if d == 'SHORT' and r < 28:
            return None
        atr_v = atr(highs, lows, closes).iloc[-1]
        if pd.isna(atr_v):
            return None
        sl, tp1, tp2, tp3 = self._levels(price, d, atr_v, 'breakout')
        risk = abs(price - sl) / price * 100
        if risk > MAX_RISK_PCT or risk < MIN_RISK_PCT:
            return None
        reward = abs(tp3 - price) / price * 100
        rr = reward / risk if risk > 0 else 0
        conf = self._confidence(vol, r, d, rr, body)
        if conf < MIN_CONFIDENCE:
            return None
        return {
            'direction': d, 'entry': round(price, 8),
            'stop_loss': round(sl, 8), 'take_profit1': round(tp1, 8),
            'take_profit2': round(tp2, 8), 'take_profit3': round(tp3, 8),
            'risk_pct': round(risk, 2), 'reward_pct': round(reward, 2),
            'rr_ratio': round(rr, 1), 'confidence': round(conf, 0),
            'strategy': 'breakout', 'timeframe': tf, 'rsi': round(r, 1),
            'reasons': [f'Пробой + объём x{vol:.1f}'],
        }

    def _bounce(self, df, price, tf):
        if len(df) < 40:
            return None
        closes, highs, lows = df['close'], df['high'], df['low']
        opens, vols = df['open'], df['volume']
        lb = min(40, len(df) - 3)
        res = highs.iloc[-lb:-2].max()
        sup = lows.iloc[-lb:-2].min()
        cc, co = closes.iloc[-1], opens.iloc[-1]
        d = None
        if (cc - sup) / sup * 100 < 2.0 and cc > co:
            d = 'LONG'
        elif (res - cc) / cc * 100 < 2.0 and cc < co:
            d = 'SHORT'
        if not d:
            return None
        body = abs(cc - co) / co * 100
        if body < 0.10:
            return None
        r = rsi(closes).iloc[-1]
        if d == 'LONG' and r > 55:
            return None
        if d == 'SHORT' and r < 45:
            return None
        atr_v = atr(highs, lows, closes).iloc[-1]
        if pd.isna(atr_v):
            return None
        sl = sup * 0.995 if d == 'LONG' else res * 1.005
        tp1, tp2, tp3 = self._tps(price, d, sl, 'bounce')
        risk = abs(price - sl) / price * 100
        if risk > MAX_RISK_PCT or risk < MIN_RISK_PCT:
            return None
        reward = abs(tp3 - price) / price * 100
        rr = reward / risk if risk > 0 else 0
        vol = volume_surge(vols).iloc[-1]
        if pd.isna(vol):
            vol = 1.0
        conf = self._confidence(vol, r, d, rr, body)
        if conf < MIN_CONFIDENCE:
            return None
        return {
            'direction': d, 'entry': round(price, 8),
            'stop_loss': round(sl, 8), 'take_profit1': round(tp1, 8),
            'take_profit2': round(tp2, 8), 'take_profit3': round(tp3, 8),
            'risk_pct': round(risk, 2), 'reward_pct': round(reward, 2),
            'rr_ratio': round(rr, 1), 'confidence': round(conf, 0),
            'strategy': 'bounce', 'timeframe': tf, 'rsi': round(r, 1),
            'reasons': [f'Отбой от уровня, RSI {r:.0f}'],
        }

    def _trend_pullback(self, df1h, df4h, price, tf):
        if len(df1h) < 50:
            return None
        closes = df1h['close']
        highs, lows = df1h['high'], df1h['low']
        vols = df1h['volume']
        t1 = detect_trend(closes)
        t4 = (detect_trend(df4h['close'])
              if not df4h.empty and len(df4h) >= 50 else 'НЕЙТРАЛЬНО')
        if t1 == 'НЕЙТРАЛЬНО':
            return None
        if t4 != 'НЕЙТРАЛЬНО' and t1 != t4:
            return None
        e20 = ema(closes, 20).iloc[-1]
        cc = closes.iloc[-1]
        d = None
        if t1 == 'БЫЧИЙ':
            dist = (cc - e20) / e20 * 100
            if -0.5 < dist < 2.5:
                d = 'LONG'
        elif t1 == 'МЕДВЕЖИЙ':
            dist = (e20 - cc) / cc * 100
            if -0.5 < dist < 2.5:
                d = 'SHORT'
        if not d:
            return None
        r = rsi(closes).iloc[-1]
        if d == 'LONG' and not (32 <= r <= 55):
            return None
        if d == 'SHORT' and not (45 <= r <= 68):
            return None
        _, _, hist = macd(closes)
        if d == 'LONG' and hist.iloc[-1] < -0.0001:
            return None
        if d == 'SHORT' and hist.iloc[-1] > 0.0001:
            return None
        e50 = ema(closes, 50).iloc[-1]
        if d == 'LONG':
            sl = min(e50, lows.iloc[-3:].min()) * 0.995
        else:
            sl = max(e50, highs.iloc[-3:].max()) * 1.005
        tp1, tp2, tp3 = self._tps(price, d, sl, 'trend')
        risk = abs(price - sl) / price * 100
        if risk > MAX_RISK_PCT or risk < MIN_RISK_PCT:
            return None
        reward = abs(tp3 - price) / price * 100
        rr = reward / risk if risk > 0 else 0
        vol = volume_surge(vols).iloc[-1]
        if pd.isna(vol):
            vol = 1.0
        conf = self._confidence(vol, r, d, rr, 0.2)
        if t4 != 'НЕЙТРАЛЬНО':
            conf += 8
        if conf < MIN_CONFIDENCE:
            return None
        return {
            'direction': d, 'entry': round(price, 8),
            'stop_loss': round(sl, 8), 'take_profit1': round(tp1, 8),
            'take_profit2': round(tp2, 8), 'take_profit3': round(tp3, 8),
            'risk_pct': round(risk, 2), 'reward_pct': round(reward, 2),
            'rr_ratio': round(rr, 1), 'confidence': round(conf, 0),
            'strategy': 'trend', 'timeframe': tf, 'rsi': round(r, 1),
            'reasons': [f'Тренд {t1}, откат к EMA20'],
        }

    def _levels(self, price, d, atr_v, strategy):
        atr_stop = atr_v * 2.5
        min_d = price * MIN_RISK_PCT / 100
        max_d = price * MAX_RISK_PCT / 100
        sl_d = max(min_d, min(max_d, atr_stop))
        sl = price - sl_d if d == 'LONG' else price + sl_d
        tp1, tp2, tp3 = self._tps(price, d, sl, strategy)
        return sl, tp1, tp2, tp3

    def _tps(self, price, d, sl, strategy):
        risk = abs(price - sl)
        mults = {
            'breakout': [2.0, 3.5, 5.0],
            'bounce': [2.5, 4.0, 5.5],
            'trend': [3.0, 5.0, 7.0],
        }.get(strategy, [2.5, 4.0, 5.5])
        if d == 'LONG':
            return (price + risk * mults[0], price + risk * mults[1],
                    price + risk * mults[2])
        return (price - risk * mults[0], price - risk * mults[1],
                price - risk * mults[2])

    def _confidence(self, vol, r, d, rr, body):
        s = 0
        s += min(1.0, vol / 3.0) * 30
        if d == 'LONG':
            rs = 1.0 if 30 <= r <= 45 else (0.7 if 45 < r <= 60 else 0.2)
        else:
            rs = 1.0 if 55 <= r <= 70 else (0.7 if 40 <= r < 55 else 0.2)
        s += rs * 25
        s += min(1.0, rr / 5.0) * 25
        s += min(1.0, body / 0.5) * 20
        return min(95, max(30, s))

    def _leverage(self, risk, conf):
        max_safe = int(80 / max(risk, 1))
        base = 15 if conf >= 85 else (12 if conf >= 75 else 10)
        return max(5, min(base, max_safe, 25))

    def _est_time(self, strategy, risk):
        base = {'breakout': 180, 'bounce': 240, 'trend': 480}.get(strategy, 240)
        if risk > 6:
            base *= 0.7
        elif risk < 4:
            base *= 1.3
        if base < 60:
            return f'{int(base)} мин'
        if base < 1440:
            return f'{int(base // 60)}ч'
        return f'{int(base // 1440)}д'


engine = SignalEngine()


# ==================== CHART ====================
class ChartGenerator:
    BG = '#131722'
    GRID = '#2a2e39'
    TXT = '#d1d4dc'
    UP = '#0ecb81'
    DOWN = '#f6465d'
    ENTRY = '#f0b90b'
    SL = '#f6465d'
    TP = '#0ecb81'

    def generate(self, symbol, klines, entry, sl, tp1, tp2, tp3,
                 direction, confidence, timeframe='15m', max_candles=80):
        try:
            if not klines or len(klines) < 20:
                return None
            df = klines_to_df(klines[-max_candles:])
            if df.empty:
                return None

            fig = plt.figure(figsize=(12, 7), facecolor=self.BG)
            ax = fig.add_axes([0.06, 0.28, 0.90, 0.64])
            ax.set_facecolor(self.BG)
            axv = fig.add_axes([0.06, 0.06, 0.90, 0.16])
            axv.set_facecolor(self.BG)

            for i, (_, row) in enumerate(df.iterrows()):
                color = self.UP if row['close'] >= row['open'] else self.DOWN
                ax.plot([i, i], [row['low'], row['high']], color=color, linewidth=0.8)
                bb = min(row['open'], row['close'])
                bh = abs(row['close'] - row['open']) or (row['high'] - row['low']) * 0.01
                ax.add_patch(Rectangle((i - 0.3, bb), 0.6, bh,
                                       facecolor=color, edgecolor=color, linewidth=0.5))

            ax.set_xlim(-1, len(df))

            levels = [
                (entry, self.ENTRY, f'ENTRY {self._fmt(entry)}', '--'),
                (sl, self.SL, f'SL {self._fmt(sl)}', ':'),
                (tp1, self.TP, f'TP1 {self._fmt(tp1)}', '-'),
                (tp2, self.TP, f'TP2 {self._fmt(tp2)}', '-'),
                (tp3, self.TP, f'TP3 {self._fmt(tp3)}', '-'),
            ]
            for price, color, label, style in levels:
                ax.axhline(price, color=color, linestyle=style, linewidth=1.1, alpha=0.85)
                ax.text(len(df) * 0.99, price, label, color=color, fontsize=8,
                        fontweight='bold', va='center', ha='right',
                        bbox=dict(boxstyle='round,pad=0.2', facecolor=self.BG,
                                  edgecolor=color, alpha=0.8))

            ax.axhspan(min(entry, sl), max(entry, sl), alpha=0.08, color=self.SL)
            ax.axhspan(min(entry, tp3), max(entry, tp3), alpha=0.06, color=self.TP)

            for i in range(len(df)):
                c = self.UP if df.iloc[i]['close'] >= df.iloc[i]['open'] else self.DOWN
                axv.bar(i, df.iloc[i]['volume'], color=c, width=0.6, alpha=0.6)
            axv.set_xlim(-1, len(df))

            step = max(1, len(df) // 6)
            ticks = list(range(0, len(df), step))
            labels = [pd.to_datetime(df.iloc[i]['timestamp'], unit='ms').strftime('%H:%M')
                      for i in ticks]
            ax.set_xticks(ticks)
            ax.set_xticklabels(labels, fontsize=8, color=self.TXT)
            axv.set_xticks([])

            for a in (ax, axv):
                a.tick_params(colors=self.TXT, labelsize=8)
                a.grid(True, alpha=0.15, color=self.GRID)
                for sp in a.spines.values():
                    sp.set_color(self.GRID)

            ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: self._fmt(x)))
            de = '🟢 LONG' if direction == 'LONG' else '🔴 SHORT'
            ax.set_title(f'{symbol} | {timeframe} | {de}', color=self.TXT,
                         fontsize=12, fontweight='bold')

            risk = abs(entry - sl) / entry * 100
            tp3p = abs(tp3 - entry) / entry * 100
            rr = tp3p / risk if risk > 0 else 0
            info = (f'Entry {self._fmt(entry)} | SL {self._fmt(sl)} (-{risk:.1f}%) | '
                    f'TP1 {self._fmt(tp1)} | TP2 {self._fmt(tp2)} | '
                    f'TP3 {self._fmt(tp3)} (+{tp3p:.1f}%) | R:R 1:{rr:.1f}')
            fig.text(0.5, 0.02, info, ha='center', va='bottom', color=self.TXT,
                     fontsize=8, fontfamily='monospace',
                     bbox=dict(boxstyle='round,pad=0.4', facecolor='#1e222d',
                               edgecolor=self.GRID))

            fn = f'{symbol}_{direction}_{int(time.time())}.png'
            path = os.path.join(CHART_DIR, fn)
            fig.savefig(path, dpi=140, facecolor=self.BG,
                        bbox_inches='tight', pad_inches=0.1)
            plt.close(fig)
            if os.path.getsize(path) > 10 * 1024 * 1024:
                os.remove(path)
                return None
            return path
        except Exception as e:
            logger.error(f'chart {symbol}: {e}', exc_info=True)
            return None

    @staticmethod
    def _fmt(p):
        if p >= 1000:
            return f'{p:,.0f}'
        if p >= 1:
            return f'{p:.2f}'
        if p >= 0.01:
            return f'{p:.4f}'
        if p >= 0.0001:
            return f'{p:.6f}'
        return f'{p:.8f}'


chart_gen = ChartGenerator()


# ==================== TELEGRAM ====================
def tg_send(chat_id, text, kb=None):
    try:
        data = {'chat_id': chat_id, 'text': text[:4000],
                'parse_mode': 'HTML', 'disable_web_page_preview': True}
        if kb:
            data['reply_markup'] = json.dumps(kb)
        s = session_pool.get()
        try:
            return s.post(f'https://api.telegram.org/bot{TOKEN}/sendMessage',
                          json=data, timeout=8)
        finally:
            session_pool.put(s)
    except Exception as e:
        logger.error(f'tg_send {chat_id}: {e}')
        return None


def tg_photo(chat_id, path, caption, kb=None):
    try:
        if not os.path.exists(path):
            return False
        with open(path, 'rb') as f:
            files = {'photo': f}
            data = {'chat_id': chat_id, 'parse_mode': 'HTML',
                    'caption': caption[:1024]}
            if kb:
                data['reply_markup'] = json.dumps(kb)
            r = requests.post(f'https://api.telegram.org/bot{TOKEN}/sendPhoto',
                              files=files, data=data, timeout=30)
            if r.status_code == 200 and r.json().get('ok'):
                return True
            logger.error(f'tg_photo: {r.status_code} {r.text[:200]}')
    except Exception as e:
        logger.error(f'tg_photo: {e}')
    return False


def signal_caption(sig, premium=False):
    d = '📈 ЛОНГ' if sig['direction'] == 'LONG' else '📉 ШОРТ'
    badge = '💎 ПРЕМИУМ' if premium else '🆓 БЕСПЛАТНО'
    sname = {'breakout': 'ПРОБОЙ', 'bounce': 'ОТБОЙ',
             'trend': 'ТРЕНД'}.get(sig['strategy'], '')
    e = sig['entry']
    tp1p = abs(sig['take_profit1'] - e) / e * 100
    tp2p = abs(sig['take_profit2'] - e) / e * 100
    tp3p = abs(sig['take_profit3'] - e) / e * 100
    reasons = ' | '.join(sig.get('reasons', [])[:4])
    t = f"🎯 <b>#{sig['symbol']}</b> {d} {sname}\n"
    t += f"{badge} | Плечо {sig['leverage']}x\n"
    t += f"⏱ Время: <b>{sig['estimated_time']}</b>\n\n"
    t += f"📍 Вход: <code>{ChartGenerator._fmt(e)}</code>\n"
    t += f"🛑 Стоп: <code>{ChartGenerator._fmt(sig['stop_loss'])}</code> (-{sig['risk_pct']:.1f}%)\n\n"
    t += f"<b>🎯 ЦЕЛИ:</b>\n"
    t += f"├ TP1: <code>{ChartGenerator._fmt(sig['take_profit1'])}</code> (+{tp1p:.1f}%) — 40%\n"
    t += f"├ TP2: <code>{ChartGenerator._fmt(sig['take_profit2'])}</code> (+{tp2p:.1f}%) — 35%\n"
    t += f"└ TP3: <code>{ChartGenerator._fmt(sig['take_profit3'])}</code> (+{tp3p:.1f}%) — 25%\n\n"
    t += f"💰 R:R 1:{sig['rr_ratio']} | Точность {sig['confidence']:.0f}%\n\n"
    t += f"📊 {reasons}\n\n"
    t += f"<b>⚠️ 40% TP1 → 35% TP2 → 25% TP3</b>"
    return t


def signal_kb(sig):
    tv = f'BINANCE:{sig["symbol"]}USDT'
    return {'inline_keyboard': [[
        {'text': '📊 TradingView',
         'url': f'https://www.tradingview.com/chart/?symbol={tv}&interval=15'}
    ]]}


def deliver_signal(chat_id, sig, premium=False):
    try:
        path = chart_gen.generate(
            symbol=sig['symbol'], klines=sig.get('_klines', []),
            entry=sig['entry'], sl=sig['stop_loss'],
            tp1=sig['take_profit1'], tp2=sig['take_profit2'],
            tp3=sig['take_profit3'],
            direction=sig['direction'], confidence=sig['confidence'],
            timeframe=sig.get('_tf', '15m'),
        )
        if not path:
            return False
        ok = tg_photo(chat_id, path, signal_caption(sig, premium), signal_kb(sig))
        try:
            os.remove(path)
        except Exception:
            pass
        return ok
    except Exception as e:
        logger.error(f'deliver {sig["symbol"]}: {e}')
        return False


# ==================== USER MGMT ====================
def ensure_user(uid, username='', first_name=''):
    u = db_one('SELECT user_id FROM users WHERE user_id=?', (uid,))
    if not u:
        now = msk_now().isoformat()
        today = msk_now().strftime('%Y-%m-%d')
        db_run('INSERT OR IGNORE INTO users '
               '(user_id, username, first_name, auto_signals, joined_at, last_activity, free_today, last_date) '
               'VALUES (?, ?, ?, 1, ?, ?, 0, ?)',
               (uid, username or '', first_name or '', now, now, today))


def is_premium(uid):
    u = db_one('SELECT premium_until FROM users WHERE user_id=?', (uid,))
    if not u or not u.get('premium_until'):
        return False
    return str(u['premium_until']) > msk_now().isoformat()


def free_used_today(uid):
    today = msk_now().strftime('%Y-%m-%d')
    u = db_one('SELECT free_today, last_date FROM users WHERE user_id=?', (uid,))
    if not u or str(u.get('last_date', '')) != today:
        return 0
    return int(u.get('free_today', 0))


def can_receive(uid):
    if is_premium(uid):
        return True
    return free_used_today(uid) < FREE_SIGNALS_PER_DAY


def use_signal(uid):
    today = msk_now().strftime('%Y-%m-%d')
    u = db_one('SELECT free_today, last_date FROM users WHERE user_id=?', (uid,))
    if not u or str(u.get('last_date', '')) != today:
        db_run('UPDATE users SET free_today=1, last_date=? WHERE user_id=?', (today, uid))
    else:
        db_run('UPDATE users SET free_today=free_today+1, last_date=? WHERE user_id=?',
               (today, uid))


# ==================== NIGHT MODE ====================
def is_night_msk():
    h = msk_now().hour
    if NIGHT_START_HOUR > NIGHT_END_HOUR:
        return h >= NIGHT_START_HOUR or h < NIGHT_END_HOUR
    return NIGHT_START_HOUR <= h < NIGHT_END_HOUR


_night_msg_sent = {}
_night_msg_lock = threading.Lock()


def notify_premium_available(uid):
    now_ts = time.time()
    with _night_msg_lock:
        last = _night_msg_sent.get(uid, 0)
        if now_ts - last < NIGHT_MSG_COOLDOWN:
            return
        _night_msg_sent[uid] = now_ts

    try:
        tg_send(
            uid,
            "🌙 <b>НОЧНОЙ РЕЖИМ</b>\n\n"
            "С 23:00 до 05:00 МСК бесплатные сигналы не отправляются.\n\n"
            "💎 <b>С премиумом сигналы приходят 24/7</b> — без ограничений "
            "и в любое время суток.\n\n"
            f"Подключить: {SUPPORT_USERNAME}",
            {'inline_keyboard': [[
                {'text': '💎 ПОДКЛЮЧИТЬ ПРЕМИУМ',
                 'url': f'https://t.me/{SUPPORT_USERNAME.replace("@", "")}'}
            ]]}
        )
    except Exception as e:
        logger.error(f'night notify {uid}: {e}')


# ==================== SIGNAL LIFECYCLE ====================
def save_signal(sig):
    now = msk_now().isoformat()
    expires = (msk_now() + timedelta(hours=SIGNAL_TTL_HOURS)).isoformat()
    db_run('INSERT INTO active_signals '
           '(symbol, direction, entry, stop_loss, tp1, tp2, tp3, '
           'created_at, expires_at, strategy, confidence, leverage, is_active) '
           'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)',
           (sig['symbol'], sig['direction'], sig['entry'], sig['stop_loss'],
            sig['take_profit1'], sig['take_profit2'], sig['take_profit3'],
            now, expires, sig['strategy'], sig['confidence'], sig['leverage']))
    r = db_one('SELECT id FROM active_signals WHERE symbol=? AND is_active=1 '
               'ORDER BY id DESC LIMIT 1', (sig['symbol'],))
    return r['id'] if r else None


def check_cooldown(symbol, direction):
    r = db_one('SELECT last_time FROM cooldowns WHERE symbol=? AND direction=?',
               (symbol, direction))
    if r and r.get('last_time'):
        return time.time() - float(r['last_time']) > 900
    return True


def set_cooldown(symbol, direction):
    db_run('INSERT OR REPLACE INTO cooldowns (symbol, direction, last_time) '
           'VALUES (?, ?, ?)', (symbol, direction, time.time()))


def close_signals_by_klines():
    active = db_all('SELECT * FROM active_signals WHERE is_active=1')
    if not active:
        return
    for s in active:
        try:
            symbol = s['symbol']
            tf = '15m'
            created = pd.to_datetime(s['created_at'])
            now = pd.Timestamp(msk_now())
            minutes = int((now - created).total_seconds() / 60)
            if minutes < 1:
                continue
            limit = min(500, minutes // 15 + 5)
            kl = fetch_klines(symbol + 'USDT', tf, limit)
            if not kl:
                continue

            created_ms = int(created.timestamp() * 1000)
            relevant = [k for k in kl if k['timestamp'] >= created_ms]
            if not relevant:
                continue

            d = s['direction']
            sl = float(s['stop_loss'])
            tp1, tp2, tp3 = float(s['tp1']), float(s['tp2']), float(s['tp3'])
            entry = float(s['entry'])

            hit_tp1 = hit_tp2 = hit_tp3 = hit_sl = False
            for k in relevant:
                if d == 'LONG':
                    if not hit_tp1 and k['high'] >= tp1:
                        hit_tp1 = True
                    if not hit_tp2 and k['high'] >= tp2:
                        hit_tp2 = True
                    if not hit_tp3 and k['high'] >= tp3:
                        hit_tp3 = True
                    if not hit_sl and k['low'] <= sl:
                        hit_sl = True
                else:
                    if not hit_tp1 and k['low'] <= tp1:
                        hit_tp1 = True
                    if not hit_tp2 and k['low'] <= tp2:
                        hit_tp2 = True
                    if not hit_tp3 and k['low'] <= tp3:
                        hit_tp3 = True
                    if not hit_sl and k['high'] >= sl:
                        hit_sl = True

            expired = msk_now().isoformat() > s['expires_at']

            result = None
            close_price = None
            pnl = 0.0

            if hit_sl:
                result = 'sl'
                close_price = sl
                pnl = -abs(entry - sl) / entry * 100
            elif hit_tp3:
                result = 'tp3'
                close_price = tp3
                pnl = (abs(tp1 - entry) / entry * 100 * 0.4 +
                       abs(tp2 - entry) / entry * 100 * 0.35 +
                       abs(tp3 - entry) / entry * 100 * 0.25)
            elif hit_tp2:
                result = 'tp2'
                close_price = tp2
                pnl = (abs(tp1 - entry) / entry * 100 * 0.4 +
                       abs(tp2 - entry) / entry * 100 * 0.35)
            elif hit_tp1:
                result = 'tp1'
                close_price = tp1
                pnl = abs(tp1 - entry) / entry * 100 * 0.4
            elif expired:
                result = 'expired'
                close_price = fetch_price(symbol + 'USDT') or entry
                pnl = ((close_price - entry) / entry * 100 if d == 'LONG'
                       else (entry - close_price) / entry * 100)

            if result:
                now_iso = msk_now().isoformat()
                db_run('UPDATE active_signals SET is_active=0, closed_at=?, '
                       'result=?, close_price=?, pnl_pct=? WHERE id=?',
                       (now_iso, result, close_price, pnl, s['id']))
                db_run('INSERT INTO signal_history '
                       '(symbol, direction, entry, stop_loss, tp1, tp2, tp3, '
                       'result, pnl_pct, created_at, closed_at, strategy, confidence) '
                       'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                       (symbol, d, entry, sl, tp1, tp2, tp3, result, pnl,
                        s['created_at'], now_iso, s['strategy'], s['confidence']))
                logger.info(f'#{symbol} закрыт: {result} PnL {pnl:+.1f}%')
                _notify_close(symbol, d, result, pnl)
        except Exception as e:
            logger.error(f'close {s.get("symbol")}: {e}')


def _notify_close(symbol, direction, result, pnl):
    emoji = '🟢' if 'tp' in result else ('🔴' if result == 'sl' else '⚪')
    text_map = {'tp1': 'TP1 ✅', 'tp2': 'TP2 ✅', 'tp3': 'TP3 ✅',
                'sl': 'СТОП ❌', 'expired': 'ИСТЁК ⏰'}
    msg = (f"{emoji} <b>СИГНАЛ ЗАКРЫТ</b>\n\n"
           f"📊 #{symbol} {direction}\n"
           f"Результат: <b>{text_map.get(result, result)}</b>\n"
           f"PnL: <b>{pnl:+.1f}%</b>")
    users = db_all(
        'SELECT DISTINCT user_id FROM sent_signals WHERE signal_id IN '
        '(SELECT id FROM active_signals WHERE symbol=? AND is_active=0 '
        'ORDER BY id DESC LIMIT 1)', (symbol,))
    for u in users:
        try:
            tg_send(int(u['user_id']), msg)
        except Exception:
            pass


# ==================== BROADCAST ====================
def broadcast(sig):
    signal_id = save_signal(sig)
    if not signal_id:
        logger.error(f'Не сохранён сигнал {sig["symbol"]}')
        return
    set_cooldown(sig['symbol'], sig['direction'])

    path = chart_gen.generate(
        symbol=sig['symbol'], klines=sig.get('_klines', []),
        entry=sig['entry'], sl=sig['stop_loss'],
        tp1=sig['take_profit1'], tp2=sig['take_profit2'],
        tp3=sig['take_profit3'],
        direction=sig['direction'], confidence=sig['confidence'],
        timeframe=sig.get('_tf', '15m'),
    )
    if not path:
        logger.error('График не создан, рассылка отменена')
        return

    users = db_all('SELECT user_id FROM users WHERE auto_signals=1')
    sent = 0
    night_skip = 0
    night = is_night_msk()

    for u in users:
        try:
            uid = int(u['user_id'])
            prem = is_premium(uid)

            if not prem and night:
                night_skip += 1
                notify_premium_available(uid)
                continue

            if not can_receive(uid):
                continue

            if tg_photo(uid, path, signal_caption(sig, prem), signal_kb(sig)):
                db_run('INSERT INTO sent_signals (user_id, signal_id, sent_at) '
                       'VALUES (?, ?, ?)',
                       (uid, signal_id, msk_now().isoformat()))
                if not prem:
                    use_signal(uid)
                sent += 1
            time.sleep(0.05)
        except Exception as e:
            logger.error(f'broadcast {u.get("user_id")}: {e}')

    try:
        os.remove(path)
    except Exception:
        pass
    logger.info(f'📤 #{sig["symbol"]}: отправлено {sent}/{len(users)} '
                f'(ночь-пропуск: {night_skip})')


# ==================== SCANNER ====================
class Scanner:
    def __init__(self, symbols, workers=5):
        self.symbols = symbols
        self.workers = workers
        self.last = 0

    def scan_once(self):
        if time.time() - self.last < SCAN_INTERVAL:
            return
        logger.info(f'🔍 Скан {len(self.symbols)} монет')
        found = []
        with ThreadPoolExecutor(max_workers=self.workers) as ex:
            futs = {ex.submit(self._one, s): s for s in self.symbols}
            for f in as_completed(futs):
                try:
                    r = f.result()
                    if r:
                        found.append(r)
                except Exception as e:
                    logger.error(f'scan worker: {e}')
        for sig in found:
            try:
                broadcast(sig)
            except Exception as e:
                logger.error(f'broadcast: {e}')
        self.last = time.time()

    def _one(self, symbol):
        d24 = fetch_24h(symbol)
        if d24['volume'] < MIN_VOLUME_24H:
            return None
        price = fetch_price(symbol)
        if price <= 0:
            return None
        k5 = fetch_klines(symbol, '5m', 100)
        k15 = fetch_klines(symbol, '15m', 80)
        k1h = fetch_klines(symbol, '1h', 60)
        k4h = fetch_klines(symbol, '4h', 50)
        if not k5 or not k15:
            return None
        sig = engine.analyze(symbol, k5, k15, k1h, k4h, price)
        if sig:
            sig['_klines'] = k15
        return sig


# ==================== COMMANDS ====================
def main_menu():
    return {'keyboard': [
        [{'text': '🚀 СИГНАЛ'}, {'text': '📊 СИГНАЛЫ'}],
        [{'text': '📈 СТАТИСТИКА'}, {'text': '💎 ПРЕМИУМ'}],
        [{'text': '❓ ПОМОЩЬ'}],
    ], 'resize_keyboard': True}


def cmd_start(chat_id, first_name=''):
    used = free_used_today(chat_id)
    limit = '∞' if is_premium(chat_id) else str(FREE_SIGNALS_PER_DAY)
    tg_send(chat_id,
            f"🦊 <b>TRADE CENTER</b>\n\n"
            f"Привет, <b>{first_name or 'трейдер'}</b>!\n\n"
            f"🎯 Точность: {MIN_CONFIDENCE}%+\n"
            f"⚡ Плечо: 5–25x\n"
            f"📊 Лимит: {used}/{limit}\n"
            f"🌙 Ночью (23:00–05:00) бесплатные не получают\n\n"
            f"<b>Нажми СИГНАЛ для входа!</b>\n"
            f"💬 {SUPPORT_USERNAME}",
            main_menu())


def cmd_signal(chat_id):
    prem = is_premium(chat_id)

    if not prem and is_night_msk():
        tg_send(
            chat_id,
            "🌙 <b>НОЧНОЙ РЕЖИМ</b>\n\n"
            "С 23:00 до 05:00 МСК бесплатные сигналы недоступны.\n\n"
            "💎 <b>Премиум получает сигналы 24/7</b> — без ограничений.\n\n"
            f"Подключить: {SUPPORT_USERNAME}",
            {'inline_keyboard': [[
                {'text': '💎 ПОДКЛЮЧИТЬ',
                 'url': f'https://t.me/{SUPPORT_USERNAME.replace("@", "")}'}
            ]]}
        )
        return

    if not can_receive(chat_id):
        tg_send(chat_id,
                f"⚠️ Лимит исчерпан ({free_used_today(chat_id)}/{FREE_SIGNALS_PER_DAY})\n"
                f"💎 Премиум: {SUPPORT_USERNAME}", main_menu())
        return

    tg_send(chat_id, '🔍 Ищу сигнал...')
    sample = random.sample(scanner.symbols, min(15, len(scanner.symbols)))
    for sym in sample:
        sig = scanner._one(sym)
        if sig:
            if deliver_signal(chat_id, sig, prem):
                if not prem:
                    use_signal(chat_id)
                save_signal(sig)
                set_cooldown(sig['symbol'], sig['direction'])
                return
    tg_send(chat_id, '❌ Нет сигналов. Попробуй через минуту.', main_menu())


def cmd_active(chat_id):
    rows = db_all('SELECT * FROM active_signals WHERE is_active=1 '
                  'ORDER BY created_at DESC LIMIT 10')
    if not rows:
        tg_send(chat_id, '📊 Нет активных сигналов', main_menu())
        return
    msg = f'<b>📊 АКТИВНЫЕ ({len(rows)})</b>\n\n'
    for s in rows:
        p = fetch_price(s['symbol'] + 'USDT') or s['entry']
        d = s['direction']
        pnl = ((p - s['entry']) / s['entry'] * 100 if d == 'LONG'
               else (s['entry'] - p) / s['entry'] * 100)
        e = '🟢' if pnl > 0.5 else ('🔴' if pnl < -0.5 else '⚪')
        msg += f"{e} <b>#{s['symbol']}</b> {d} | PnL {pnl:+.1f}%\n"
        msg += f"  Вход {ChartGenerator._fmt(s['entry'])} → {ChartGenerator._fmt(p)}\n\n"
    tg_send(chat_id, msg[:4000], main_menu())


def cmd_stats(chat_id):
    rows = db_all('SELECT result FROM signal_history WHERE created_at > ?',
                  ((msk_now() - timedelta(days=30)).isoformat(),))
    wins = sum(1 for r in rows if 'tp' in (r.get('result') or ''))
    losses = sum(1 for r in rows if r.get('result') == 'sl')
    total = wins + losses
    wr = wins / total * 100 if total else 0
    tg_send(chat_id,
            f"📈 <b>СТАТИСТИКА (30 дней)</b>\n\n"
            f"🏆 Побед: {wins} | ❌ Поражений: {losses}\n"
            f"📊 Win Rate: {wr:.1f}%\n"
            f"🎯 Сегодня: {free_used_today(chat_id)}/"
            f"{'∞' if is_premium(chat_id) else FREE_SIGNALS_PER_DAY}",
            main_menu())


def cmd_premium(chat_id):
    if is_premium(chat_id):
        u = db_one('SELECT premium_until FROM users WHERE user_id=?', (chat_id,))
        tg_send(chat_id,
                f"💎 <b>ПРЕМИУМ АКТИВЕН</b>\nДо: {str(u['premium_until'])[:10]}",
                main_menu())
    else:
        tg_send(chat_id,
                f"💎 <b>ПРЕМИУМ</b>\n\n"
                f"✅ Безлимитные сигналы\n"
                f"✅ Сигналы 24/7 (включая ночь)\n"
                f"✅ Плечо до 25x\n\n"
                f"Подключить: {SUPPORT_USERNAME}",
                {'inline_keyboard': [[
                    {'text': '💎 ПОДКЛЮЧИТЬ',
                     'url': f'https://t.me/{SUPPORT_USERNAME.replace("@", "")}'}
                ]]})


def cmd_help(chat_id):
    tg_send(chat_id,
            f"<b>❓ ПОМОЩЬ</b>\n\n"
            f"🎯 Точность: {MIN_CONFIDENCE}%+\n"
            f"⚡ Плечо: 5–25x\n"
            f"🛑 Стоп: {MIN_RISK_PCT}-{MAX_RISK_PCT}%\n"
            f"📊 R:R: 1:{MIN_RR}+\n"
            f"🌙 Ночью (23:00–05:00) бесплатные сигналы не приходят\n\n"
            f"🚀 СИГНАЛ — получить сигнал\n"
            f"📊 СИГНАЛЫ — активные\n"
            f"📈 СТАТИСТИКА — результаты\n"
            f"💎 ПРЕМИУМ — безлимит 24/7\n\n"
            f"💬 {SUPPORT_USERNAME}",
            main_menu())


def cmd_admin(chat_id):
    users = db_one('SELECT COUNT(*) as c FROM users')
    active = db_one('SELECT COUNT(*) as c FROM active_signals WHERE is_active=1')
    wins = db_one("SELECT COUNT(*) as c FROM signal_history WHERE result LIKE 'tp%'")
    losses = db_one("SELECT COUNT(*) as c FROM signal_history WHERE result='sl'")
    tg_send(chat_id,
            f"🔧 <b>АДМИН</b>\n\n"
            f"👥 Пользователей: {users['c'] if users else 0}\n"
            f"📡 Активных: {active['c'] if active else 0}\n"
            f"🏆 W/L: {wins['c'] if wins else 0}/{losses['c'] if losses else 0}\n"
            f"📊 Монет: {len(scanner.symbols)}\n\n"
            f"/give ID DAYS — выдать премиум",
            main_menu())


# ==================== WEBHOOK ====================
def process_update(update):
    try:
        if 'message' in update:
            m = update['message']
            cid = m['chat']['id']
            txt = m.get('text', '')
            u = m.get('from', {})
            ensure_user(cid, u.get('username', ''), u.get('first_name', ''))
            db_run('UPDATE users SET last_activity=?, username=?, first_name=? '
                   'WHERE user_id=?',
                   (msk_now().isoformat(), u.get('username', ''),
                    u.get('first_name', ''), cid))
            if txt.startswith('/start'):
                cmd_start(cid, u.get('first_name', ''))
            elif txt == '🚀 СИГНАЛ':
                cmd_signal(cid)
            elif txt == '📊 СИГНАЛЫ':
                cmd_active(cid)
            elif txt == '📈 СТАТИСТИКА':
                cmd_stats(cid)
            elif txt == '💎 ПРЕМИУМ':
                cmd_premium(cid)
            elif txt == '❓ ПОМОЩЬ':
                cmd_help(cid)
            elif txt == '/admin' and cid in ADMIN_IDS:
                cmd_admin(cid)
            elif txt.startswith('/give ') and cid in ADMIN_IDS:
                parts = txt.split()
                if len(parts) >= 3:
                    try:
                        uid = int(parts[1])
                        days = min(365, max(1, int(parts[2])))
                        until = (msk_now() + timedelta(days=days)).isoformat()
                        db_run('UPDATE users SET premium_until=? WHERE user_id=?',
                               (until, uid))
                        tg_send(cid, f'✅ Премиум {days}д → {uid}')
                        tg_send(uid, f'🎉 Премиум на {days} дней!')
                    except ValueError:
                        tg_send(cid, 'Формат: /give 123456 30')
    except Exception as e:
        logger.error(f'update: {e}', exc_info=True)


update_pool = ThreadPoolExecutor(max_workers=10)


@app.route(f'/webhook/{TOKEN}', methods=['POST'])
def webhook():
    d = request.get_json()
    if d:
        update_pool.submit(process_update, d)
    return jsonify({'ok': True})


@app.route('/')
def health():
    return jsonify({'status': 'ok', 'symbols': len(scanner.symbols)})


@app.route('/ping')
def ping():
    return 'pong'


def set_webhook():
    if not RENDER_URL:
        return False
    url = f'{RENDER_URL}/webhook/{TOKEN}'
    requests.get(f'https://api.telegram.org/bot{TOKEN}/deleteWebhook')
    time.sleep(1)
    r = requests.post(f'https://api.telegram.org/bot{TOKEN}/setWebhook',
                      json={'url': url, 'drop_pending_updates': True})
    return r.status_code == 200 and r.json().get('ok')


# ==================== SYMBOLS ====================
SYMBOLS = [
    'BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'SOLUSDT', 'XRPUSDT',
    'DOGEUSDT', 'ADAUSDT', 'AVAXUSDT', 'LINKUSDT', 'DOTUSDT',
    'LTCUSDT', 'TRXUSDT', 'TONUSDT', 'MATICUSDT', 'UNIUSDT',
    'ATOMUSDT', 'ETCUSDT', 'XLMUSDT', 'BCHUSDT', 'NEARUSDT',
    'APTUSDT', 'SUIUSDT', 'INJUSDT', 'ARBUSDT', 'OPUSDT',
    'FILUSDT', 'ICPUSDT', 'ALGOUSDT', 'VETUSDT', 'HBARUSDT',
    'AAVEUSDT', 'MKRUSDT', 'LDOUSDT', 'CRVUSDT', 'SNXUSDT',
    'COMPUSDT', 'SUSHIUSDT', 'YFIUSDT', '1INCHUSDT', 'ENJUSDT',
    'SEIUSDT', 'TIAUSDT', 'STXUSDT', 'IMXUSDT', 'RUNEUSDT',
    'DYDXUSDT', 'ENSUSDT', 'GRTUSDT', 'SANDUSDT', 'MANAUSDT',
    'AXSUSDT', 'GALAUSDT', 'APEUSDT', 'CHZUSDT', 'ZILUSDT',
    'KAVAUSDT', 'MASKUSDT', 'ROSEUSDT', 'BANDUSDT', 'COTIUSDT',
    'ANKRUSDT', 'STORJUSDT', 'LPTUSDT', 'NKNUSDT', 'QTUMUSDT',
    'NEOUSDT', 'ONTUSDT', 'IOTAUSDT', 'EOSUSDT', 'WAVESUSDT',
    'PEPEUSDT', 'WIFUSDT', 'BONKUSDT', 'FLOKIUSDT', 'SHIBUSDT',
    'MEMEUSDT', 'BOMEUSDT', 'WLDUSDT', 'ENAUSDT', 'JUPUSDT',
    'ONDOUSDT', 'TAOUSDT', 'FETUSDT', 'RENDERUSDT', 'AGIXUSDT',
    'OCEANUSDT', 'PYTHUSDT', 'JTOUSDT', 'STRKUSDT', 'WUSDT',
    'NOTUSDT', 'CATIUSDT', 'POPCATUSDT', 'MEWUSDT', 'TURBOUSDT',
    'AEVOUSDT', 'ETHFIUSDT', 'REZUSDT', 'BBUSDT', 'SAGAUSDT',
    'OMUSDT', 'PRIMEUSDT', 'IOUSDT', 'ZROUSDT', 'ZKUSDT',
    'LISTAUSDT', 'ORDIUSDT', 'SATSUSDT', '1000PEPEUSDT',
    '1000BONKUSDT', 'ZRXUSDT', 'BATUSDT', 'KNCUSDT', 'BALUSDT',
    'SKLUSDT', 'ILVUSDT', 'RPLUSDT', 'UMAUSDT', 'DENTUSDT',
    'CKBUSDT', 'LRCUSDT', 'AGLDUSDT', 'CTSIUSDT', 'OXTUSDT',
]

scanner = Scanner(SYMBOLS, workers=5)


# ==================== BACKGROUND ====================
def scanner_loop():
    logger.info('🚀 Сканер запущен')
    while True:
        try:
            close_signals_by_klines()
            scanner.scan_once()
            time.sleep(5)
        except Exception as e:
            logger.error(f'scanner_loop: {e}')
            time.sleep(10)


def ping_loop():
    if not RENDER_URL:
        return
    while True:
        try:
            session_pool.get().get(f'{RENDER_URL}/ping', timeout=5)
        except Exception:
            pass
        time.sleep(300)


# ==================== MAIN ====================
if __name__ == '__main__':
    logger.info('=' * 60)
    logger.info('TRADE CENTER')
    logger.info(f'Поддержка: {SUPPORT_USERNAME}')
    logger.info(f'Символов: {len(SYMBOLS)} | Мин. R:R 1:{MIN_RR} | Conf {MIN_CONFIDENCE}%+')
    logger.info(f'Ночной режим: {NIGHT_START_HOUR}:00–{NIGHT_END_HOUR}:00 МСК (не-премиум)')
    logger.info(f'Фильтры: funding<{FUNDING_MAX}%, BB squeeze, POC, Fib, Elliott, volume spike')
    logger.info('=' * 60)

    if RENDER_URL:
        ok = set_webhook()
        logger.info(f'Webhook: {"OK" if ok else "FAIL"}')

    threading.Thread(target=scanner_loop, daemon=True, name='scanner').start()
    threading.Thread(target=ping_loop, daemon=True, name='ping').start()

    app.run(host='0.0.0.0', port=PORT, debug=False, threaded=True)
