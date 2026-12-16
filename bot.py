#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TRADE CENTER — АЛГОРИТМИЧЕСКИЙ ТРЕЙДИНГ
Поддержка: @TradeCenterXXX

ВЕРСИЯ: v16.3
- FIX: bootstrap 5m+15m для 60 монет, 1h+4h для major (параллельно 3 воркера)
- FIX: BOOTSTRAP_SLEEP = 0.5, WS_BOOTSTRAP_LIMIT = 60
- FIX: SCAN_WORKERS = 2, SCAN_TIMEOUT_SEC = 240
- FIX: MAX_WEIGHT = 1200, SAFE_MARGIN = 300, PRE_ACQUIRE_WEIGHT = 700
- FIX: RESPONSE_PAUSE_THRESHOLD = 900, RESPONSE_PAUSE_SEC = 60
- FIX: _one без pre-check weight (weight не застревает)
- FIX: get_klines_with_fallback('1h') только для MAJOR
- FIX: scan_once сброс застрявшего weight
- FIX: clear_all_caches НЕ сбрасывает тикеры
- FIX: cmd_scan_now проверяет is_globally_blocked
- FIX: cmd_test_strategy показывает k5/k15/k1h/k4h длины
"""

import os
import sys
import json
import time
import signal
import logging
import threading
import traceback
import re
import websocket
from collections import deque, OrderedDict
from datetime import datetime, timedelta, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed, wait
from logging.handlers import RotatingFileHandler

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
_stop_event = threading.Event()


def _graceful_shutdown(signum, frame):
    logging.getLogger(__name__).info(f'Получен сигнал {signum} — graceful shutdown')
    _stop_event.set()


signal.signal(signal.SIGTERM, _graceful_shutdown)
signal.signal(signal.SIGINT, _graceful_shutdown)

app = Flask(__name__)

TURSO_URL = os.environ.get('TURSO_URL', '').replace('libsql://', 'https://').rstrip('/')
TURSO_TOKEN = os.environ.get('TURSO_TOKEN', '')
TOKEN = os.environ.get('TOKEN', '')
BOT_USERNAME = os.environ.get('BOT_USERNAME', '')
ADMIN_IDS = [int(x) for x in os.environ.get('ADMIN_IDS', '').split(',') if x.strip().isdigit()]
SUPPORT_USERNAME = os.environ.get('SUPPORT_USERNAME', '@TradeCenterXXX')
RENDER_URL = os.environ.get('RENDER_URL', '').rstrip('/')
PORT = int(os.environ.get('PORT') or 8080)

if RENDER_URL and not RENDER_URL.startswith(('http://', 'https://')):
    RENDER_URL = 'https://' + RENDER_URL

if not TOKEN or not TURSO_TOKEN:
    print('FATAL: TOKEN и TURSO_TOKEN обязательны')
    sys.exit(1)
if not RENDER_URL:
    print('WARN: RENDER_URL не задан — вебхук не будет установлен')

MIN_RR = 1.8
MAX_ACCOUNT_RISK_PCT = 15.0
FREE_SIGNALS_PER_DAY = 3
REFERRAL_BONUS_DAYS = 1

NIGHT_START_HOUR = 23
NIGHT_END_HOUR = 5
NIGHT_MSG_COOLDOWN = 3600
NIGHT_MSG_MAX_USERS = 5000

BB_SQUEEZE_PCT = 0.2
VOLUME_SPIKE = 2.5
POC_PROXIMITY = 0.005
FIB_PROXIMITY = 0.008
ADX_CHOP_THRESHOLD = 20
ER_CHOP_THRESHOLD = 0.25
BB_BW_PCTILE_MIN = 0.15
PRICE_DRIFT_MAX = 0.02
MIN_DEPTH_USD = 50_000
CORRELATION_LOCK_HOURS = 1
SHORT_COOLDOWN_SEC = 300
PENDING_TTL_MIN = 60

FUNDING_CACHE_TTL = 900
DEPTH_CACHE_TTL = 900
OI_CACHE_TTL = 600
TICKERS_CACHE_TTL = 900
DEPTH_LIMIT = 50

USER_SIGNAL_COOLDOWN_SEC = 30
CLOSE_CHECK_INTERVAL = 60
PARTIAL_TP_CHECK_INTERVAL = 30
SENT_SIGNALS_TTL_DAYS = 30
SIGNAL_TTL_HOURS = 8

WS_CHUNK_SIZE = 100
WS_RECONNECT_MAX_DELAY = 60
WS_BOOTSTRAP_LIMIT = 20
WS_BOOTSTRAP_COOLDOWN = 300
BOOTSTRAP_SLEEP = 0.5

SCAN_TIMEOUT_SEC = 240
SCAN_WORKERS = 2
MAX_SIGNALS_PER_SCAN = 3

NEWS_WINDOW_BEFORE_MIN = 5
NEWS_WINDOW_AFTER_MIN = 5
NEWS_CURRENCIES = ('USD', 'USDT')

LIQ_CACHE_TTL = 300
LIQ_MAX_EVENTS = 1000
LIQ_WS_ENABLED = os.environ.get('LIQ_WS_ENABLED', '0') == '1'

ANALYZE_DEBUG = os.environ.get('ANALYZE_DEBUG', '1') == '1'
_analyze_reject_stats = {}
_analyze_reject_lock = threading.Lock()
_analyze_reject_last_reset = time.time()

_near_signals = deque(maxlen=200)
_near_signals_lock = threading.Lock()


def _reject(reason, symbol=''):
    if not ANALYZE_DEBUG:
        return
    key = re.sub(r'\d+\.?\d*', '*', str(reason))
    with _analyze_reject_lock:
        _analyze_reject_stats[key] = _analyze_reject_stats.get(key, 0) + 1
    log_error('analyze_debug', f'{symbol}: {reason}')


def _reset_reject_stats_if_needed():
    global _analyze_reject_last_reset
    now = time.time()
    if now - _analyze_reject_last_reset > 3600:
        with _analyze_reject_lock:
            _analyze_reject_stats.clear()
        _analyze_reject_last_reset = now


MSK_TZ = timezone(timedelta(hours=3))
CHART_DIR = '/tmp/tc_charts'
os.makedirs(CHART_DIR, exist_ok=True)

error_log = deque(maxlen=200)
scan_stats = {'total': 0, 'passed_volume': 0, 'passed_analyze': 0,
              'signals': 0, 'ts': 0}
_scan_stats_lock = threading.Lock()
_error_log_lock = threading.Lock()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.StreamHandler(),
        RotatingFileHandler('/tmp/bot.log', maxBytes=10 * 1024 * 1024,
                            backupCount=3, encoding='utf-8'),
    ]
)
logger = logging.getLogger(__name__)


def msk_now():
    return datetime.now(MSK_TZ)


def log_error(source, msg):
    with _error_log_lock:
        error_log.append({
            'ts': msk_now().strftime('%H:%M:%S'),
            'source': source,
            'msg': str(msg)[:200],
        })
    logger.error(f'[{source}] {msg}')
  # ==================== ПРОФИЛИ МОНЕТ ====================
MEME_SYMBOLS = {
    'DOGEUSDT', 'SHIBUSDT', 'PEPEUSDT', 'WIFUSDT', 'BONKUSDT',
    'FLOKIUSDT', 'POPCATUSDT', 'MEWUSDT', 'BOMEUSDT', 'MEMEUSDT',
    'TURBOUSDT', 'NOTUSDT', 'CATIUSDT', 'SATSUSDT', 'ORDIUSDT',
    'WUSDT', 'IOUSDT', 'REZUSDT', 'BBUSDT', 'SAGAUSDT',
    'AEVOUSDT', 'ETHFIUSDT', 'LISTAUSDT', 'ZROUSDT', 'ZKUSDT',
    'NEIROUSDT', 'PNUTUSDT', 'ACTUSDT', 'GOATUSDT', 'MOODENGUSDT',
    'MUBARAKUSDT', 'TSTUSDT', 'BROCCOLIUSDT', 'BANUSDT', 'CHILLUSDT',
    '1000PEPEUSDT', '1000SHIBUSDT', '1000BONKUSDT', '1000FLOKIUSDT',
    '1000SATSUSDT', '1000RATSUSDT', '1000XUSDT', '1000CATUSDT',
    '1000CHEEMSUSDT', '1000WHYUSDT',
}

MEME_PATTERNS = (
    'DOGE', 'SHIB', 'PEPE', 'WIF', 'BONK', 'FLOKI', 'MEME',
    'CAT', 'DOG', 'FROG', 'MOON', 'BABY', 'ELON', 'TURBO',
    'NEIRO', 'PNUT', 'GOAT', 'MOODENG', 'CHILL', 'BRETT',
    'MUBARAK', 'BROCCOLI', 'CHEEMS', 'WHY', 'RATS', 'BAN',
    'TST', 'ACT', 'IOUSDT', 'SAGA', 'BBUSDT', 'REZ',
)

MAJOR_SYMBOLS = {'BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'SOLUSDT', 'XRPUSDT'}

PROFILE_ALT = {
    'min_volume_24h': 500_000,
    'min_risk_pct': 2.5,
    'max_risk_pct': 10.0,
    'min_rr': 1.8,
    'min_volume_surge': 1.8,
    'min_candle_impulse': 0.20,
    'min_confidence': 70,
    'tp_mults': {'breakout': [1.5, 2.5, 3.5],
                 'bounce': [1.5, 2.5, 3.5],
                 'trend': [2.0, 3.0, 4.0],
                 'pump_dump': [1.2, 2.0, 3.0],
                 'range_trade': [1.5, 2.5, 3.5],
                 'vwap_reversion': [1.2, 2.0, 3.0],
                 'liquidity_sweep': [1.5, 2.5, 3.5]},
    'atr_mult': 2.0,
    'offset_atr': 0.15,
    'ttl_hours': 8,
    'funding_max': 0.08,
    'leverage_max': 15,
}

PROFILE_MAJOR = {
    'min_volume_24h': 1_000_000,
    'min_risk_pct': 1.5,
    'max_risk_pct': 6.0,
    'min_rr': 2.0,
    'min_volume_surge': 1.5,
    'min_candle_impulse': 0.10,
    'min_confidence': 65,
    'tp_mults': {'breakout': [1.5, 2.5, 3.5],
                 'bounce': [1.5, 2.5, 3.5],
                 'trend': [2.0, 3.0, 4.0],
                 'pump_dump': [1.2, 2.0, 3.0],
                 'range_trade': [1.5, 2.5, 3.5],
                 'vwap_reversion': [1.2, 2.0, 3.0],
                 'liquidity_sweep': [1.5, 2.5, 3.5]},
    'atr_mult': 2.0,
    'offset_atr': 0.15,
    'ttl_hours': 10,
    'funding_max': 0.05,
    'leverage_max': 20,
}

PROFILE_MEME = {
    'min_volume_24h': 1_000_000,
    'min_risk_pct': 4.0,
    'max_risk_pct': 18.0,
    'min_rr': 1.5,
    'min_volume_surge': 2.5,
    'min_candle_impulse': 0.80,
    'min_confidence': 65,
    'tp_mults': {'meme_momentum': [1.2, 2.0, 3.0],
                 'pump_dump': [1.2, 2.0, 3.0]},
    'atr_mult': 1.8,
    'offset_atr': 0.10,
    'ttl_hours': 6,
    'funding_max': 0.15,
    'leverage_max': 10,
}

PROFILE_SCALP = {
    'min_volume_24h': 300_000,
    'min_risk_pct': 0.5,
    'max_risk_pct': 3.0,
    'min_rr': 1.5,
    'min_volume_surge': 1.3,
    'min_candle_impulse': 0.10,
    'min_confidence': 60,
    'tp_mults': {'breakout': [1.2, 2.0, 3.0],
                 'bounce': [1.2, 2.0, 3.0],
                 'trend': [1.5, 2.5, 3.5],
                 'pump_dump': [1.2, 2.0, 3.0],
                 'range_trade': [1.3, 2.0, 3.0],
                 'vwap_reversion': [1.2, 2.0, 3.0],
                 'liquidity_sweep': [1.3, 2.0, 3.0],
                 'meme_momentum': [1.2, 2.0, 3.0]},
    'atr_mult': 1.6,
    'offset_atr': 0.10,
    'ttl_hours': 2,
    'funding_max': 0.10,
    'leverage_max': 25,
}


def is_meme_symbol(symbol):
    if symbol in MEME_SYMBOLS:
        return True
    upper = symbol.upper()
    return any(p in upper for p in MEME_PATTERNS)


# ==== settings helpers (override на лету) ====
def get_setting(key, default=None):
    try:
        row = db_one("SELECT value FROM settings WHERE key=?", (key,))
        if row and row.get('value') is not None:
            return row['value']
    except Exception:
        pass
    return default


def set_setting(key, value):
    try:
        db_run("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
               (key, str(value)))
        return True
    except Exception as e:
        log_error('set_setting', e)
        return False


def _strategy_enabled(name):
    return str(get_setting(f'strategy_{name}', '1')) != '0'


def _symbol_enabled(symbol):
    return str(get_setting(f'symbol_{symbol}', '1')) != '0'


def _override_profile(base):
    p = dict(base)
    for key, cast in (('override_min_confidence', int),
                      ('override_ttl_hours', int),
                      ('override_min_volume_24h', int)):
        v = get_setting(key)
        if v is not None:
            try:
                p[key.replace('override_', '')] = cast(v)
            except (ValueError, TypeError):
                pass
    rr = get_setting('override_min_rr')
    if rr is not None:
        try:
            p['min_rr'] = float(rr)
        except (ValueError, TypeError):
            pass
    return p


def get_coin_profile(symbol, regime=None):
    if is_meme_symbol(symbol):
        base = PROFILE_MEME
    elif symbol in MAJOR_SYMBOLS:
        base = PROFILE_SCALP if regime in ('ranging', 'unknown') else PROFILE_MAJOR
    else:
        base = PROFILE_SCALP if regime in ('ranging', 'unknown') else PROFILE_ALT
    return _override_profile(base)


def get_profile_name(symbol, regime=None):
    if is_meme_symbol(symbol):
        return 'meme'
    if symbol in MAJOR_SYMBOLS:
        return 'scalp' if regime in ('ranging', 'unknown') else 'major'
    return 'scalp' if regime in ('ranging', 'unknown') else 'alt'


# ==================== ВРЕМЯ / РЕЖИМ ====================
def get_time_quality():
    h = msk_now().hour
    if 10 <= h < 16:
        return 'good'
    if 16 <= h < 22:
        return 'volatile'
    return 'low'


def get_scan_interval():
    h = msk_now().hour
    if 10 <= h < 22:
        return 300
    return 1800


def market_regime(df1h, df4h, df15=None):
    """v16.3: fallback на 15m если 1h пуст."""
    df = df1h if (df1h is not None and not df1h.empty and len(df1h) >= 50) else df15
    if df is None or df.empty or len(df) < 50:
        return 'unknown'
    t1 = detect_trend(df['close'])
    try:
        a = adx(df['high'], df['low'], df['close']).iloc[-1]
    except Exception:
        a = 0
    if pd.isna(a):
        a = 0
    if a > 25 and t1 != 'НЕЙТРАЛЬНО':
        return 'trending'
    if a < 20:
        return 'ranging'
    return 'mixed'


# ==================== RATE LIMITER (v16.4) ====================
class BinanceRateLimiter:
    MAX_WEIGHT = 1200
    SAFE_MARGIN = 300
    HARD_WEIGHT_PCT = 0.60
    PRE_ACQUIRE_WEIGHT = 700
    TICKERS_PRE_ACQUIRE_WEIGHT = 950
    MIN_INTERVAL_BASE = 2.0
    MIN_INTERVAL_HIGH = 3.0
    MAX_WAIT_SEC = 120
    BACKOFF_BASE = 2.0
    RESPONSE_PAUSE_THRESHOLD = 900
    RESPONSE_PAUSE_SEC = 60

    def __init__(self):
        self._weight = 0
        self._weight_ts = 0
        self._lock = threading.Lock()
        self._blocked_until = 0
        self._block_reason = ''
        self._last_request_ts = 0
        self._ban_logged = False
        self._consecutive_429 = 0
        self._last_429_ts = 0

    def _restore_ban(self):
        try:
            row = db_one("SELECT value FROM settings WHERE key='ban_until'")
            if row and row.get('value'):
                until = float(row['value'])
                if until > time.time():
                    with self._lock:
                        self._blocked_until = until
                        self._block_reason = '418 IP BAN (restored from DB)'
                        self._ban_logged = False
                    left = int(until - time.time())
                    logger.warning(f'⚠️ Восстановлен бан из БД: ещё {left}с')
                else:
                    db_run("DELETE FROM settings WHERE key='ban_until'")
                    logger.info('Бан из БД истёк — очищен')
        except Exception as e:
            log_error('restore_ban', e)

    def _save_ban(self):
        try:
            db_run(
                "INSERT OR REPLACE INTO settings (key, value) VALUES ('ban_until', ?)",
                (str(self._blocked_until),))
        except Exception as e:
            log_error('save_ban', e)

    def _effective_interval(self):
        if self._weight >= self.MAX_WEIGHT * self.HARD_WEIGHT_PCT:
            return self.MIN_INTERVAL_HIGH * 1.5
        if self._weight >= self.MAX_WEIGHT * 0.5:
            return self.MIN_INTERVAL_HIGH
        return self.MIN_INTERVAL_BASE

    def acquire(self, weight=1):
        while not _stop_event.is_set():
            now = time.time()
            with self._lock:
                # v16.4: СНАЧАЛА сброс по времени — иначе weight застревает навсегда
                if now - self._weight_ts >= 60:
                    self._weight = 0
                    self._weight_ts = now
                    self._consecutive_429 = 0
                if self._weight > self.PRE_ACQUIRE_WEIGHT:
                    wait_sec = 60 - (now - self._weight_ts) + 2
                    if wait_sec > 0:
                        self._blocked_until = max(self._blocked_until, now + wait_sec)
                        self._block_reason = f'pre-acquire weight {self._weight}/{self.MAX_WEIGHT}'
                        log_error('RATE_LIMIT',
                                  f'pre-acquire weight {self._weight}/{self.MAX_WEIGHT} — пауза {wait_sec:.0f}с')
                        _stop_event.wait(min(wait_sec, 5))
                        continue
                since_last = now - self._last_request_ts
                interval = self._effective_interval()
            if since_last < interval:
                _stop_event.wait(interval - since_last)
                continue
            with self._lock:
                now = time.time()
                if now < self._blocked_until:
                    left = self._blocked_until - now
                    if left > self.MAX_WAIT_SEC:
                        if not self._ban_logged:
                            logger.warning(f'RateLimiter: бан ещё {int(left)}с — False')
                            self._ban_logged = True
                        return False
                    _stop_event.wait(min(left, 5))
                    continue
                if now - self._weight_ts >= 60:
                    self._weight = 0
                    self._weight_ts = now
                    self._consecutive_429 = 0
                if self._weight + weight <= self.MAX_WEIGHT - self.SAFE_MARGIN:
                    self._weight += weight
                    self._last_request_ts = now
                    return True
                wait_sec = 60 - (now - self._weight_ts) + 1
            _stop_event.wait(min(wait_sec, 10))
        return False

    def on_response(self, headers):
        used = headers.get('X-MBX-USED-WEIGHT-1M')
        if used:
            try:
                w = int(used)
                with self._lock:
                    if self._blocked_until > time.time():
                        return
                    if w > self.RESPONSE_PAUSE_THRESHOLD:
                        self._blocked_until = time.time() + self.RESPONSE_PAUSE_SEC
                        self._block_reason = f'response weight {w}/{self.MAX_WEIGHT}'
                        self._ban_logged = True
                        log_error('RATE_LIMIT',
                                  f'response weight {w}/{self.MAX_WEIGHT} — пауза {self.RESPONSE_PAUSE_SEC}с')
                        return
                    self._weight = w
                    self._weight_ts = time.time()
            except ValueError:
                pass
        with self._lock:
            if self._consecutive_429 > 0:
                self._consecutive_429 = 0

    def on_418(self, retry_after):
        with self._lock:
            self._blocked_until = time.time() + retry_after
            self._block_reason = f'418 IP BAN, Retry-After={retry_after}s'
            self._ban_logged = False
        self._save_ban()
        log_error('RATE_LIMIT', self._block_reason)
        logger.critical(f'🚫 418 IP BAN! Запросы остановлены на {retry_after}с')

    def on_429(self, retry_after):
        now = time.time()
        with self._lock:
            if now - self._last_429_ts < 60:
                self._consecutive_429 += 1
            else:
                self._consecutive_429 = 1
            self._last_429_ts = now
            backoff = min(retry_after * (self.BACKOFF_BASE ** (self._consecutive_429 - 1)),
                          3600)
            self._blocked_until = max(self._blocked_until, now + backoff)
            self._ban_logged = False
        self._save_ban()
        log_error('RATE_LIMIT', f'429, пауза {backoff:.0f}с (серия {self._consecutive_429})')

    def is_globally_blocked(self):
        with self._lock:
            if self._blocked_until and time.time() >= self._blocked_until:
                self._blocked_until = 0
                self._block_reason = ''
                self._ban_logged = False
                try:
                    db_run("DELETE FROM settings WHERE key='ban_until'")
                except Exception:
                    pass
                logger.info('✅ Пауза истекла — запросы возобновлены')
            return time.time() < self._blocked_until

    def status(self):
        with self._lock:
            return {
                'weight': self._weight,
                'max_weight': self.MAX_WEIGHT,
                'blocked_until': self._blocked_until,
                'blocked_sec_left': max(0, int(self._blocked_until - time.time())),
                'block_reason': self._block_reason,
                'min_interval': round(self._effective_interval(), 2),
                'global_pause_sec_left': max(0, int(self._blocked_until - time.time())),
                'consecutive_429': self._consecutive_429,
            }


rate_limiter = BinanceRateLimiter()


# ==================== HTTP SESSION ====================
class SessionPool:
    def __init__(self, size=10):
        self.pool = []
        self.lock = threading.Lock()
        self.max_size = size
        for _ in range(size):
            self.pool.append(self._new())

    @staticmethod
    def _new():
        s = requests.Session()
        s.headers.update({'User-Agent': 'TradeCenterBot/1.0'})
        return s

    def get(self):
        with self.lock:
            if self.pool:
                return self.pool.pop()
        return self._new()

    def put(self, s):
        with self.lock:
            if len(self.pool) < self.max_size:
                self.pool.append(s)
            else:
                try:
                    s.close()
                except Exception:
                    pass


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
        if isinstance(v, (int, np.integer)):
            return {'type': 'integer', 'value': str(int(v))}
        if isinstance(v, (float, np.floating)):
            f = float(v)
            if f != f or f == float('inf') or f == float('-inf'):
                return {'type': 'null'}
            return {'type': 'float', 'value': f}
        return {'type': 'text', 'value': str(v)}

    def execute(self, sql, params=None, retries=None, ignore_errors=None):
        if retries is None:
            retries = 0 if sql.strip().upper().startswith(('INSERT', 'UPDATE', 'DELETE')) else 2
        ignore_errors = tuple(ignore_errors or ())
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
                        time.sleep(2 ** attempt)
                        continue
                    log_error('Turso', f'HTTP {r.status_code}: {r.text[:150]}')
                    return []
                data = r.json()
                results = data.get('results', [])
                if not results:
                    return []
                res = results[0]
                if res.get('type') == 'error':
                    err = res.get('error', {})
                    msg = err.get('message', '') if isinstance(err, dict) else str(err)
                    if any(s in msg for s in ignore_errors):
                        return []
                    log_error('TursoSQL', msg)
                    return []
                resp = res.get('response', {}).get('result', {})
                stmt_upper = sql.strip().upper()
                is_select = (stmt_upper.startswith(('SELECT', 'WITH', 'PRAGMA', 'EXPLAIN'))
                             or ' RETURNING ' in stmt_upper)
                if not is_select and ('rows_affected' in resp or 'affected_row_count' in resp):
                    n = resp.get('affected_row_count', resp.get('rows_affected', 0))
                    return [{'rows_affected': int(n)}]
                cols = [c.get('name', '') if isinstance(c, dict) else str(c)
                        for c in (resp.get('cols') or [])]
                rows = resp.get('rows') or []
                if not cols and rows and isinstance(rows[0], list):
                    cols = [f'col_{i}' for i in range(len(rows[0]))]
                return [self._row(cols, r) for r in rows]
            except Exception as e:
                if attempt < retries:
                    time.sleep(2 ** attempt)
                    continue
                log_error('Turso', str(e))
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
            if i >= len(vals):
                continue
            key = (c or f'col_{i}').strip()
            kl = key.lower()
            if kl.startswith('count('):
                key = 'c'
            elif kl.startswith(('sum(', 'avg(', 'min(', 'max(')):
                key = kl.split('(')[0]
            d[key] = self._parse(vals[i])
        return d


db = TursoDB(TURSO_URL, TURSO_TOKEN)


def db_one(sql, params=None, ignore_errors=None):
    r = db.execute(sql, params, ignore_errors=ignore_errors)
    return r[0] if r else None


def db_all(sql, params=None, ignore_errors=None):
    return db.execute(sql, params, ignore_errors=ignore_errors) or []


def db_run(sql, params=None, ignore_errors=None):
    r = db.execute(sql, params, ignore_errors=ignore_errors)
    if r and 'rows_affected' in r[0]:
        return r[0]['rows_affected']
    return None


def _count(row, *keys):
    if not row:
        return 0
    for k in keys:
        v = row.get(k)
        if v is not None:
            try:
                return int(v)
            except (ValueError, TypeError):
                pass
    for k, v in row.items():
        if k and k.lower().startswith(('count(', 'c')):
            try:
                return int(v)
            except (ValueError, TypeError):
                pass
    return 0


# ==================== ДИНАМИЧЕСКИЙ СПИСОК МОНЕТ ====================
DEFAULT_SYMBOLS = [
    'BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'SOLUSDT', 'XRPUSDT',
    'DOGEUSDT', 'ADAUSDT', 'AVAXUSDT', 'LINKUSDT', 'DOTUSDT',
    'LTCUSDT', 'TRXUSDT', 'TONUSDT', 'UNIUSDT',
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
    'NEOUSDT', 'ONTUSDT', 'IOTAUSDT', 'EOSUSDT',
    'PEPEUSDT', 'WIFUSDT', 'BONKUSDT', 'FLOKIUSDT', 'SHIBUSDT',
    'MEMEUSDT', 'BOMEUSDT', 'WLDUSDT', 'ENAUSDT', 'JUPUSDT',
    'ONDOUSDT', 'TAOUSDT', 'FETUSDT', 'RENDERUSDT',
    'PYTHUSDT', 'JTOUSDT', 'STRKUSDT', 'WUSDT',
    'NOTUSDT', 'CATIUSDT', 'POPCATUSDT', 'MEWUSDT', 'TURBOUSDT',
    'AEVOUSDT', 'ETHFIUSDT', 'REZUSDT', 'BBUSDT', 'SAGAUSDT',
    'OMUSDT', 'PRIMEUSDT', 'IOUSDT', 'ZROUSDT', 'ZKUSDT',
    'LISTAUSDT', 'ORDIUSDT', 'SATSUSDT',
    'ZRXUSDT', 'BATUSDT', 'KNCUSDT', 'BALUSDT',
    'SKLUSDT', 'ILVUSDT', 'RPLUSDT', 'UMAUSDT', 'DENTUSDT',
    'CKBUSDT', 'LRCUSDT', 'AGLDUSDT', 'CTSIUSDT', 'OXTUSDT',
]

_symbols_cache = {'data': None, 'ts': 0}
_symbols_cache_lock = threading.Lock()
SYMBOLS_CACHE_TTL = 60


def get_symbols():
    now = time.time()
    with _symbols_cache_lock:
        if _symbols_cache['data'] is not None and now - _symbols_cache['ts'] < SYMBOLS_CACHE_TTL:
            return _symbols_cache['data']
    try:
        row = db_one("SELECT value FROM settings WHERE key='symbols'")
        if row and row.get('value'):
            syms = [s.strip() for s in str(row['value']).split(',') if s.strip()]
            with _symbols_cache_lock:
                _symbols_cache['data'] = syms
                _symbols_cache['ts'] = now
            return syms
    except Exception:
        pass
    return DEFAULT_SYMBOLS


def set_symbols(symbols):
    try:
        db_run("INSERT OR REPLACE INTO settings (key, value) VALUES ('symbols', ?)",
               (','.join(symbols),))
        with _symbols_cache_lock:
            _symbols_cache['data'] = list(symbols)
            _symbols_cache['ts'] = time.time()
        return True
    except Exception as e:
        log_error('set_symbols', e)
        return False


def invalidate_symbols_cache():
    with _symbols_cache_lock:
        _symbols_cache['data'] = None
        _symbols_cache['ts'] = 0


# ==================== DB INIT ====================
def init_db():
    for sql in [
        """CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY, username TEXT, username_lower TEXT,
            first_name TEXT, premium_until TEXT, free_today INTEGER DEFAULT 0,
            last_date TEXT, auto_signals INTEGER DEFAULT 1, joined_at TEXT,
            last_activity TEXT, risk_multiplier REAL DEFAULT 1.0,
            premium_notified INTEGER DEFAULT 0, referred_by INTEGER DEFAULT 0)""",
        """CREATE TABLE IF NOT EXISTS active_signals (
            id INTEGER PRIMARY KEY AUTOINCREMENT, symbol TEXT, direction TEXT,
            entry REAL, stop_loss REAL, tp1 REAL, tp2 REAL, tp3 REAL,
            created_at TEXT, expires_at TEXT, strategy TEXT, confidence REAL,
            leverage INTEGER, is_active INTEGER DEFAULT 1, closed_at TEXT,
            result TEXT, close_price REAL, pnl_pct REAL,
            hit_tp1 INTEGER DEFAULT 0, hit_tp2 INTEGER DEFAULT 0,
            hit_tp3 INTEGER DEFAULT 0, hit_sl INTEGER DEFAULT 0,
            last_notified_tp INTEGER DEFAULT 0, entry_was_be INTEGER DEFAULT 0)""",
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
        """CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY, value TEXT)""",
        """CREATE TABLE IF NOT EXISTS pending_signals (
            id INTEGER PRIMARY KEY AUTOINCREMENT, symbol TEXT, direction TEXT,
            entry REAL, stop_loss REAL, tp1 REAL, tp2 REAL, tp3 REAL,
            strategy TEXT, confidence REAL, leverage INTEGER, risk_pct REAL,
            reward_pct REAL, rr_ratio REAL, reasons TEXT,
            created_at TEXT, expires_at TEXT, is_active INTEGER DEFAULT 1)""",
    ]:
        db_run(sql, ignore_errors=('already exists',))

    for col, ddl in [
        ('premium_notified', 'ALTER TABLE users ADD COLUMN premium_notified INTEGER DEFAULT 0'),
        ('referred_by', 'ALTER TABLE users ADD COLUMN referred_by INTEGER DEFAULT 0'),
        ('username_lower', 'ALTER TABLE users ADD COLUMN username_lower TEXT'),
        ('hit_tp1', 'ALTER TABLE active_signals ADD COLUMN hit_tp1 INTEGER DEFAULT 0'),
        ('hit_tp2', 'ALTER TABLE active_signals ADD COLUMN hit_tp2 INTEGER DEFAULT 0'),
        ('hit_tp3', 'ALTER TABLE active_signals ADD COLUMN hit_tp3 INTEGER DEFAULT 0'),
        ('hit_sl', 'ALTER TABLE active_signals ADD COLUMN hit_sl INTEGER DEFAULT 0'),
        ('last_notified_tp', 'ALTER TABLE active_signals ADD COLUMN last_notified_tp INTEGER DEFAULT 0'),
        ('entry_was_be', 'ALTER TABLE active_signals ADD COLUMN entry_was_be INTEGER DEFAULT 0'),
    ]:
        db_run(ddl, ignore_errors=('duplicate column name', 'already exists'))

    for idx_sql in [
        'CREATE INDEX IF NOT EXISTS idx_active_is_active ON active_signals(is_active)',
        'CREATE INDEX IF NOT EXISTS idx_active_symbol ON active_signals(symbol, is_active)',
        'CREATE INDEX IF NOT EXISTS idx_history_created ON signal_history(created_at)',
        'CREATE INDEX IF NOT EXISTS idx_sent_signal ON sent_signals(signal_id)',
        'CREATE INDEX IF NOT EXISTS idx_sent_user ON sent_signals(user_id)',
        'CREATE INDEX IF NOT EXISTS idx_sent_at ON sent_signals(sent_at)',
        'CREATE INDEX IF NOT EXISTS idx_users_uname ON users(username_lower)',
        'CREATE INDEX IF NOT EXISTS idx_users_prem ON users(premium_until)',
        'CREATE INDEX IF NOT EXISTS idx_pending_active ON pending_signals(is_active, expires_at)',
    ]:
        db_run(idx_sql, ignore_errors=('already exists',))

    try:
        row = db_one("SELECT value FROM settings WHERE key='symbols'")
        if not row:
            db_run("INSERT OR REPLACE INTO settings (key, value) VALUES ('symbols', ?)",
                   (','.join(DEFAULT_SYMBOLS),))
    except Exception as e:
        log_error('init_db', e)

    try:
        row = db_one("SELECT value FROM settings WHERE key='symbols'")
        if row and row.get('value'):
            syms = [s.strip() for s in str(row['value']).split(',') if s.strip()]
            added = 0
            for m in MEME_SYMBOLS:
                if m not in syms:
                    syms.append(m)
                    added += 1
            if added:
                db_run("INSERT OR REPLACE INTO settings (key, value) VALUES ('symbols', ?)",
                       (','.join(syms),))
                logger.info(f'init_db: добавлено {added} мемов')
    except Exception as e:
        log_error('init_db_memes', e)

    try:
        db_run(
            "UPDATE users SET username_lower = LOWER(REPLACE(username, '@', '')) "
            "WHERE username IS NOT NULL AND username != '' "
            "AND (username_lower IS NULL OR username_lower = '')",
            ignore_errors=('no such column', 'duplicate column')
        )
    except Exception as e:
        log_error('init_db_backfill', e)

    try:
        db_run("DELETE FROM news_blackout WHERE "
               "event_time IS NULL OR event_time = '' "
               "OR currency IS NULL OR currency = ''")
    except Exception as e:
        log_error('init_db_news', e)

    logger.info('DB initialized')


# ==================== КЭШ ПРЕМИУМ ====================
_premium_cache = OrderedDict()
_premium_cache_lock = threading.Lock()
_premium_cache_ttl = 300
_premium_cache_max = 20000
_premium_lock = threading.Lock()


def is_premium(uid):
    now = time.time()
    with _premium_cache_lock:
        if uid in _premium_cache:
            val, ts = _premium_cache[uid]
            if now - ts < _premium_cache_ttl:
                _premium_cache.move_to_end(uid)
                return val
    u = db_one('SELECT premium_until FROM users WHERE user_id=?', (uid,))
    if not u or not u.get('premium_until'):
        result = False
    else:
        pu = str(u['premium_until'])
        if pu == 'notified' or not pu[:4].isdigit():
            result = False
        else:
            try:
                result = datetime.fromisoformat(pu) > msk_now()
            except Exception:
                result = pu > msk_now().isoformat()
    with _premium_cache_lock:
        _premium_cache[uid] = (result, now)
        _premium_cache.move_to_end(uid)
        while len(_premium_cache) > _premium_cache_max:
            _premium_cache.popitem(last=False)
    return result


def invalidate_premium_cache(uid=None):
    with _premium_cache_lock:
        if uid is None:
            _premium_cache.clear()
        else:
            _premium_cache.pop(uid, None)


def get_effective_premium_until(uid):
    pu = db_one('SELECT premium_until FROM users WHERE user_id=?', (uid,))
    now = msk_now()
    if pu and pu.get('premium_until') and str(pu['premium_until'])[:4].isdigit():
        try:
            return max(now, datetime.fromisoformat(str(pu['premium_until'])))
        except Exception:
            return now
    return now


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


def adx(high, low, close, period=14):
    up = high.diff()
    down = -low.diff()
    plus_dm = np.where((up > down) & (up > 0), up, 0.0)
    minus_dm = np.where((down > up) & (down > 0), down, 0.0)
    tr = pd.concat([high - low, (high - close.shift(1)).abs(),
                    (low - close.shift(1)).abs()], axis=1).max(axis=1)
    atr_v = rma(tr, period)
    plus_di = 100 * rma(pd.Series(plus_dm, index=high.index), period) / atr_v.replace(0, np.nan)
    minus_di = 100 * rma(pd.Series(minus_dm, index=high.index), period) / atr_v.replace(0, np.nan)
    dx = (abs(plus_di - minus_di) / (plus_di + minus_di).replace(0, np.nan)) * 100
    return rma(dx.fillna(0), period)


def efficiency_ratio(df, lookback=20):
    if len(df) < lookback + 1:
        return 0.5
    closes = df['close'].values[-lookback - 1:]
    direction = abs(closes[-1] - closes[0])
    volatility = np.sum(np.abs(np.diff(closes)))
    if volatility <= 0:
        return 0.5
    return float(direction / volatility)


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


def cvd_series(df):
    if 'taker_buy' not in df.columns or 'volume' not in df.columns:
        return None
    buy = df['taker_buy'].astype(float)
    total = df['volume'].astype(float)
    sell = total - buy
    delta = buy - sell
    return delta.cumsum()


def cvd_direction(df, direction, lookback=10):
    cvd = cvd_series(df)
    if cvd is None or len(cvd) < lookback + 1:
        return 'neutral'
    recent = cvd.iloc[-lookback:]
    if direction == 'LONG':
        if recent.iloc[-1] > recent.iloc[0]:
            return 'aligned'
        if recent.iloc[-1] < recent.iloc[0]:
            return 'against'
    else:
        if recent.iloc[-1] < recent.iloc[0]:
            return 'aligned'
        if recent.iloc[-1] > recent.iloc[0]:
            return 'against'
    return 'neutral'


def cvd_magnitude(df, lookback=10):
    cvd = cvd_series(df)
    if cvd is None or len(cvd) < lookback + 1:
        return 0.0
    try:
        total_vol = float(df['volume'].iloc[-lookback:].sum())
        if total_vol <= 0:
            return 0.0
        delta = abs(float(cvd.iloc[-1]) - float(cvd.iloc[-lookback]))
        return min(1.0, delta / (total_vol * 0.5))
    except Exception:
        return 0.0
      # ==================== VOLUME PROFILE ====================
def volume_profile(df, bins=50, value_area_pct=0.70):
    if len(df) < 20:
        return None
    typical = ((df['high'] + df['low'] + df['close']) / 3).values
    vols = df['volume'].values
    rng = float(df['high'].max() - df['low'].min())
    if rng <= 0:
        return None
    bins = int(min(bins, max(10, len(df) // 2)))
    hist, edges = np.histogram(typical, bins=bins, weights=vols)
    if hist.sum() == 0:
        return None
    total_vol = hist.sum()
    poc_idx = int(np.argmax(hist))
    poc = float((edges[poc_idx] + edges[poc_idx + 1]) / 2)
    va_vol = hist[poc_idx]
    left = poc_idx - 1
    right = poc_idx + 1
    while va_vol / total_vol < value_area_pct and (left >= 0 or right < len(hist)):
        left_vol = hist[left] if left >= 0 else 0
        right_vol = hist[right] if right < len(hist) else 0
        if left_vol >= right_vol and left >= 0:
            va_vol += left_vol
            left -= 1
        elif right < len(hist):
            va_vol += right_vol
            right += 1
        else:
            break
    val_idx = left + 1
    vah_idx = right - 1
    val = float(edges[val_idx])
    vah = float(edges[vah_idx + 1])
    avg_hist = hist.mean()
    hvn_threshold = avg_hist * 1.5
    hvns = []
    for i in range(1, len(hist) - 1):
        if hist[i] > hist[i-1] and hist[i] > hist[i+1] and hist[i] >= hvn_threshold:
            hvns.append(float((edges[i] + edges[i+1]) / 2))
    lvn_threshold = avg_hist * 0.5
    lvns = []
    for i in range(1, len(hist) - 1):
        if hist[i] < hist[i-1] and hist[i] < hist[i+1] and hist[i] <= lvn_threshold:
            lvns.append(float((edges[i] + edges[i+1]) / 2))
    return {
        'poc': poc, 'vah': vah, 'val': val,
        'hvn': hvns[-5:], 'lvn': lvns[-5:],
    }


def calc_poc(df, bins=50):
    vp = volume_profile(df, bins=bins)
    return vp['poc'] if vp else None


# ==================== STRUCTURE SL ====================
def structure_sl(df, direction, entry, atr_v, lookback=10):
    if len(df) < lookback + 2 or atr_v <= 0:
        return None
    highs = df['high'].values[-lookback:]
    lows = df['low'].values[-lookback:]
    if direction == 'LONG':
        swing = float(np.min(lows))
        sl = swing - 0.1 * atr_v
        if entry - sl > 2.5 * atr_v:
            return None
    else:
        swing = float(np.max(highs))
        sl = swing + 0.1 * atr_v
        if sl - entry > 2.5 * atr_v:
            return None
    return sl


# ==================== CONFLUENCE SCOR ====================
def compute_confluence(df5, df15, df1h, df4h, direction, entry, sl,
                        tp1, funding, oi_change, depth_usd, symbol):
    axes = {}

    trend_ok = 0
    trend_total = 0
    for df in (df5, df15, df1h, df4h):
        if df is not None and not df.empty and len(df) >= 50:
            t = detect_trend(df['close'])
            trend_total += 1
            if (direction == 'LONG' and t == 'БЫЧИЙ') or \
               (direction == 'SHORT' and t == 'МЕДВЕЖИЙ'):
                trend_ok += 1
    axes['trend'] = (trend_ok / trend_total) if trend_total else 0.5

    cvd_ok = 0
    cvd_total = 0
    for df in (df5, df15, df1h):
        if df is not None and not df.empty and len(df) >= 15:
            cvd_total += 1
            if cvd_direction(df, direction, lookback=10) == 'aligned':
                cvd_ok += 1
    axes['cvd'] = (cvd_ok / cvd_total) if cvd_total else 0.5

    structure_score = 0.5
    try:
        vp = volume_profile(df15) if df15 is not None and not df15.empty else None
        if vp:
            near = 0
            for lvl in [vp['poc'], vp['vah'], vp['val']] + vp['hvn']:
                if abs(entry - lvl) / max(entry, 1e-9) < 0.01:
                    near += 1
            structure_score = min(1.0, 0.3 + near * 0.2)
    except Exception:
        pass
    axes['structure'] = structure_score

    mom = 0.5
    try:
        if df15 is not None and len(df15) >= 30:
            closes = df15['close']
            r = float(rsi(closes).iloc[-1])
            _, _, hist = macd(closes)
            hist_now = float(hist.iloc[-1])
            hist_prev = float(hist.iloc[-2]) if len(hist) >= 2 else hist_now
            score = 0.5
            if direction == 'LONG':
                if 40 <= r <= 65:
                    score += 0.2
                if hist_now > hist_prev:
                    score += 0.2
                if r > 75:
                    score -= 0.3
            else:
                if 35 <= r <= 60:
                    score += 0.2
                if hist_now < hist_prev:
                    score += 0.2
                if r < 25:
                    score -= 0.3
            mom = max(0.0, min(1.0, score))
    except Exception:
        pass
    axes['momentum'] = mom

    liq = 0.5
    if depth_usd and depth_usd >= MIN_DEPTH_USD * 5:
        liq = 1.0
    elif depth_usd and depth_usd >= MIN_DEPTH_USD:
        liq = 0.7
    elif depth_usd and depth_usd > 0:
        liq = 0.3
    axes['liquidity'] = liq

    fo = 0.5
    try:
        if funding is not None:
            if direction == 'LONG':
                if funding < -0.03:
                    fo += 0.25
                elif funding > 0.05:
                    fo -= 0.3
            else:
                if funding > 0.03:
                    fo += 0.25
                elif funding < -0.05:
                    fo -= 0.3
        if oi_change is not None and oi_change > 1.0:
            fo += 0.2
        fo = max(0.0, min(1.0, fo))
    except Exception:
        pass
    axes['funding_oi'] = fo

    weights = {
        'trend': 0.25, 'cvd': 0.20, 'structure': 0.20,
        'momentum': 0.15, 'liquidity': 0.10, 'funding_oi': 0.10,
    }
    total = sum(axes[k] * weights[k] for k in weights)
    axes['total'] = round(total, 3)
    return axes


# ==================== LIQUIDATION HEATMAP ====================
_liq_events = deque(maxlen=LIQ_MAX_EVENTS)
_liq_lock = threading.Lock()
_liq_symbols = {}


class LiquidationStreamManager:
    WS_URL = 'wss://fstream.binance.com/ws/!forceOrder@arr'

    def __init__(self):
        self._ws = None
        self._stop_flag = threading.Event()
        self._running = False

    def start(self):
        if not LIQ_WS_ENABLED:
            logger.info('LiquidationWS: отключён (LIQ_WS_ENABLED=0)')
            return
        self._running = True
        self._stop_flag.clear()
        t = threading.Thread(target=self._run, daemon=True, name='liq_ws')
        t.start()
        logger.info('LiquidationWS: запущен')

    def _run(self):
        delay = 1
        while not _stop_event.is_set() and not self._stop_flag.is_set():
            try:
                def on_message(ws, message):
                    self._on_message(message)

                def on_error(ws, error):
                    if not _stop_event.is_set() and not self._stop_flag.is_set():
                        log_error('LiquidationWS', error)

                def on_close(ws, code, msg):
                    logger.warning(f'LiquidationWS: закрыт {code} {msg}')

                def on_open(ws):
                    nonlocal delay
                    delay = 1
                    logger.info('LiquidationWS: соединение открыто')

                ws_app = websocket.WebSocketApp(
                    self.WS_URL,
                    on_message=on_message,
                    on_error=on_error,
                    on_close=on_close,
                    on_open=on_open,
                )
                self._ws = ws_app
                ws_app.run_forever(ping_interval=30, ping_timeout=10)
            except Exception as e:
                log_error('LiquidationWS', f'run: {e}')
            if _stop_event.is_set() or self._stop_flag.is_set():
                break
            _stop_event.wait(delay)
            delay = min(delay * 2, WS_RECONNECT_MAX_DELAY)

    def _on_message(self, message):
        try:
            data = json.loads(message)
            o = data.get('o', {})
            sym = o.get('s', '')
            side = o.get('S', '')
            qty = float(o.get('q', 0))
            price = float(o.get('ap', 0)) or float(o.get('p', 0))
            if not sym or not side or qty <= 0:
                return
            usd = qty * price
            now_ts = time.time()
            with _liq_lock:
                _liq_events.append({
                    'ts': now_ts, 'symbol': sym, 'side': side,
                    'qty': qty, 'price': price, 'usd': usd,
                })
                rec = _liq_symbols.get(sym)
                if not rec or now_ts - rec['ts'] > LIQ_CACHE_TTL:
                    rec = {'long_usd': 0.0, 'short_usd': 0.0, 'count': 0, 'ts': now_ts}
                if side == 'SELL':
                    rec['long_usd'] += usd
                else:
                    rec['short_usd'] += usd
                rec['count'] += 1
                rec['ts'] = now_ts
                _liq_symbols[sym] = rec
        except Exception as e:
            log_error('LiquidationWS', f'message: {e}')

    def stop(self):
        self._running = False
        self._stop_flag.set()
        if self._ws:
            try:
                self._ws.close()
            except Exception:
                pass


liq_ws = LiquidationStreamManager()


def get_liquidation_stats(symbol):
    now_ts = time.time()
    with _liq_lock:
        rec = _liq_symbols.get(symbol)
        if not rec or now_ts - rec['ts'] > LIQ_CACHE_TTL:
            return None
        long_usd = rec['long_usd']
        short_usd = rec['short_usd']
        total = long_usd + short_usd
        if total <= 0:
            return None
        return {
            'long_usd': long_usd, 'short_usd': short_usd,
            'total_usd': total, 'count': rec['count'],
            'long_pct': long_usd / total * 100,
            'short_pct': short_usd / total * 100,
        }


def check_liquidation(symbol, direction, confidence, reasons):
    stats = get_liquidation_stats(symbol)
    if not stats:
        return confidence
    total = stats['total_usd']
    if total < 10_000:
        return confidence
    long_pct = stats['long_pct']
    short_pct = stats['short_pct']
    if direction == 'LONG':
        if short_pct > 70:
            return confidence + 8
        if long_pct > 70:
            return confidence - 5
    else:
        if long_pct > 70:
            return confidence + 8
        if short_pct > 70:
            return confidence - 5
    return confidence


# ==================== ORDER BLOCKS / FVG ====================
def find_order_blocks(df, direction, lookback=50):
    if len(df) < lookback + 5:
        return []
    closes = df['close'].values
    opens = df['open'].values
    highs = df['high'].values
    lows = df['low'].values
    blocks = []
    for i in range(len(df) - lookback, len(df) - 5):
        try:
            if direction == 'LONG':
                if closes[i] < opens[i]:
                    next_3_up = all(closes[i + k] > opens[i + k] for k in range(1, 4))
                    if next_3_up:
                        blocks.append({
                            'low': lows[i], 'high': highs[i],
                            'mid': (lows[i] + highs[i]) / 2, 'idx': i,
                        })
            else:
                if closes[i] > opens[i]:
                    next_3_down = all(closes[i + k] < opens[i + k] for k in range(1, 4))
                    if next_3_down:
                        blocks.append({
                            'low': lows[i], 'high': highs[i],
                            'mid': (lows[i] + highs[i]) / 2, 'idx': i,
                        })
        except Exception:
            continue
    return blocks[-5:]


def find_fvg(df, direction, lookback=30):
    if len(df) < lookback + 5:
        return []
    highs = df['high'].values
    lows = df['low'].values
    fvgs = []
    start = max(2, len(df) - lookback)
    for i in range(start, len(df)):
        try:
            if direction == 'LONG':
                if highs[i - 2] < lows[i]:
                    fvgs.append({
                        'low': highs[i - 2], 'high': lows[i],
                        'mid': (highs[i - 2] + lows[i]) / 2,
                    })
            else:
                if lows[i - 2] > highs[i]:
                    fvgs.append({
                        'low': highs[i], 'high': lows[i - 2],
                        'mid': (highs[i] + lows[i - 2]) / 2,
                    })
        except Exception:
            continue
    return fvgs[-5:]
  # ==================== BINANCE REST ====================
BINANCE = 'https://fapi.binance.com'

_tickers_24h_cache = {'data': {}, 'ts': 0}
_tickers_lock = threading.Lock()
_tickers_fetch_lock = threading.Lock()


def fetch_all_tickers_24h():
    now = time.time()
    with _tickers_lock:
        if now - _tickers_24h_cache['ts'] < TICKERS_CACHE_TTL and _tickers_24h_cache['data']:
            return _tickers_24h_cache['data']
    if rate_limiter.is_globally_blocked():
        with _tickers_lock:
            return dict(_tickers_24h_cache['data'])
    rl = rate_limiter.status()
    if rl['weight'] > rate_limiter.TICKERS_PRE_ACQUIRE_WEIGHT:
        with _tickers_lock:
            return dict(_tickers_24h_cache['data'])
    with _tickers_fetch_lock:
        now = time.time()
        with _tickers_lock:
            if now - _tickers_24h_cache['ts'] < TICKERS_CACHE_TTL and _tickers_24h_cache['data']:
                return _tickers_24h_cache['data']
        if not rate_limiter.acquire(weight=40):
            with _tickers_lock:
                return dict(_tickers_24h_cache['data'])
        try:
            s = session_pool.get()
            try:
                r = s.get(f'{BINANCE}/fapi/v1/ticker/24hr', timeout=10)
                rate_limiter.on_response(r.headers)
                if r.status_code == 200:
                    data = {}
                    for d in r.json():
                        data[d['symbol']] = {
                            'volume': float(d.get('quoteVolume', 0)),
                            'change': float(d.get('priceChangePercent', 0)),
                            'price': float(d.get('lastPrice', 0)),
                        }
                    if data:
                        with _tickers_lock:
                            _tickers_24h_cache['data'] = data
                            _tickers_24h_cache['ts'] = time.time()
                        logger.info(f'Binance24h: загружено {len(data)} тикеров')
                    return data
            finally:
                session_pool.put(s)
        except Exception as e:
            log_error('Binance24h', e)
    with _tickers_lock:
        return dict(_tickers_24h_cache['data'])


def fetch_24h(symbol):
    data = fetch_all_tickers_24h()
    return data.get(symbol, {'volume': 0, 'change': 0, 'price': 0})


def fetch_price(symbol):
    data = fetch_all_tickers_24h()
    if symbol in data and data[symbol].get('price', 0) > 0:
        return float(data[symbol]['price'])
    if not data:
        return 0.0
    return fetch_price_fresh(symbol)


def fetch_price_fresh(symbol):
    if rate_limiter.is_globally_blocked():
        return 0.0
    rl = rate_limiter.status()
    if rl['weight'] > rate_limiter.PRE_ACQUIRE_WEIGHT:
        return 0.0
    if not rate_limiter.acquire(weight=1):
        return 0.0
    try:
        s = session_pool.get()
        try:
            r = s.get(f'{BINANCE}/fapi/v1/ticker/price', params={'symbol': symbol}, timeout=5)
            rate_limiter.on_response(r.headers)
            if r.status_code == 200:
                return float(r.json()['price'])
            if r.status_code == 418:
                rate_limiter.on_418(int(r.headers.get('Retry-After', 60)))
        finally:
            session_pool.put(s)
    except Exception as e:
        log_error('Binance', f'price_fresh {symbol}: {e}')
    return 0.0


def fetch_klines(symbol, interval, limit=100):
    if rate_limiter.is_globally_blocked():
        return []
    rl = rate_limiter.status()
    if rl['weight'] > rate_limiter.PRE_ACQUIRE_WEIGHT:
        return []
    if not rate_limiter.acquire(weight=2):
        return []
    try:
        s = session_pool.get()
        try:
            r = s.get(f'{BINANCE}/fapi/v1/klines',
                      params={'symbol': symbol, 'interval': interval, 'limit': limit},
                      timeout=10)
            rate_limiter.on_response(r.headers)
            if r.status_code == 200:
                return [{
                    'timestamp': k[0], 'open': float(k[1]), 'high': float(k[2]),
                    'low': float(k[3]), 'close': float(k[4]), 'volume': float(k[5]),
                    'taker_buy_volume': float(k[9]) if len(k) > 9 else float(k[5]) * 0.5,
                } for k in r.json()]
            if r.status_code == 418:
                rate_limiter.on_418(int(r.headers.get('Retry-After', 60)))
                return []
            if r.status_code == 429:
                rate_limiter.on_429(int(r.headers.get('Retry-After', 60)))
                return []
        finally:
            session_pool.put(s)
    except Exception as e:
        log_error('Binance', f'klines {symbol}: {e}')
    return []


_funding_cache = {}
_funding_cache_lock = threading.Lock()


def fetch_funding(symbol):
    now = time.time()
    with _funding_cache_lock:
        if symbol in _funding_cache:
            val, ts = _funding_cache[symbol]
            if now - ts < FUNDING_CACHE_TTL:
                return val
    if rate_limiter.is_globally_blocked():
        return None
    rl = rate_limiter.status()
    if rl['weight'] > rate_limiter.PRE_ACQUIRE_WEIGHT:
        return None
    if not rate_limiter.acquire(weight=1):
        return None
    try:
        s = session_pool.get()
        try:
            r = s.get(f'{BINANCE}/fapi/v1/premiumIndex', params={'symbol': symbol}, timeout=5)
            rate_limiter.on_response(r.headers)
            if r.status_code == 200:
                val = float(r.json().get('lastFundingRate', 0)) * 100
                with _funding_cache_lock:
                    _funding_cache[symbol] = (val, now)
                return val
            with _funding_cache_lock:
                _funding_cache[symbol] = (None, now)
        finally:
            session_pool.put(s)
    except Exception as e:
        log_error('Binance', f'funding {symbol}: {e}')
        with _funding_cache_lock:
            _funding_cache[symbol] = (None, now)
    return None


_depth_cache = {}
_depth_cache_lock = threading.Lock()


def fetch_depth(symbol):
    now = time.time()
    with _depth_cache_lock:
        if symbol in _depth_cache:
            val, ts = _depth_cache[symbol]
            if now - ts < DEPTH_CACHE_TTL:
                return val
    if rate_limiter.is_globally_blocked():
        return 0.0
    rl = rate_limiter.status()
    if rl['weight'] > rate_limiter.PRE_ACQUIRE_WEIGHT:
        return 0.0
    if not rate_limiter.acquire(weight=2):
        return 0.0
    try:
        s = session_pool.get()
        try:
            r = s.get(f'{BINANCE}/fapi/v1/depth',
                      params={'symbol': symbol, 'limit': DEPTH_LIMIT}, timeout=5)
            rate_limiter.on_response(r.headers)
            if r.status_code == 200:
                data = r.json()
                total = 0.0
                for bid in data.get('bids', []):
                    total += float(bid[0]) * float(bid[1])
                for ask in data.get('asks', []):
                    total += float(ask[0]) * float(ask[1])
                with _depth_cache_lock:
                    _depth_cache[symbol] = (total, now)
                return total
        finally:
            session_pool.put(s)
    except Exception as e:
        log_error('Binance', f'depth {symbol}: {e}')
    return 0.0


_oi_cache = {}
_oi_cache_lock = threading.Lock()


def fetch_oi_change(symbol):
    now = time.time()
    with _oi_cache_lock:
        if symbol in _oi_cache:
            val, ts = _oi_cache[symbol]
            if now - ts < OI_CACHE_TTL:
                return val
    if rate_limiter.is_globally_blocked():
        return None
    rl = rate_limiter.status()
    if rl['weight'] > rate_limiter.PRE_ACQUIRE_WEIGHT:
        return None
    if not rate_limiter.acquire(weight=1):
        return None
    try:
        s = session_pool.get()
        try:
            r = s.get(f'{BINANCE}/futures/data/openInterestHist',
                      params={'symbol': symbol, 'period': '5m', 'limit': 12},
                      timeout=5)
            rate_limiter.on_response(r.headers)
            if r.status_code == 200:
                data = r.json()
                if len(data) >= 2:
                    first = float(data[0].get('sumOpenInterest', 0))
                    last = float(data[-1].get('sumOpenInterest', 0))
                    if first > 0:
                        change_pct = (last - first) / first * 100
                        with _oi_cache_lock:
                            _oi_cache[symbol] = (change_pct, now)
                        return change_pct
            with _oi_cache_lock:
                _oi_cache[symbol] = (None, now)
        finally:
            session_pool.put(s)
    except Exception as e:
        log_error('Binance', f'oi {symbol}: {e}')
        with _oi_cache_lock:
            _oi_cache[symbol] = (None, now)
    return None


def clear_all_caches():
    with _funding_cache_lock:
        _funding_cache.clear()
    with _depth_cache_lock:
        _depth_cache.clear()
    with _oi_cache_lock:
        _oi_cache.clear()
    invalidate_premium_cache()
    invalidate_symbols_cache()
    # v16.3: тикеры не сбрасываем — TTL=15м, повторная загрузка жрёт weight=40
    logger.info('Кэши (кроме тикеров) очищены')

# ==================== WEBSOCKET KLINE MANAGER (v16.4) ====================
class KlineStreamManager:
    WS_BASE = 'wss://fstream.binance.com/market/stream'

    def __init__(self):
        self._cache = {}
        self._lock = threading.Lock()
        self._ws_list = []
        self._threads = []
        self._symbols = []
        self._intervals = ['5m', '15m', '1h', '4h']
        self._bootstrap_lock = threading.Lock()
        self._bootstrap_ts = {}
        self._running = False
        self._stop_flag = threading.Event()

    def start(self, symbols):
        self._symbols = list(symbols)
        self._running = True
        self._stop_flag.clear()
        self._threads = []
        self._ws_list = []
        all_streams = self._build_streams()
        chunks = [all_streams[i:i + WS_CHUNK_SIZE]
                  for i in range(0, len(all_streams), WS_CHUNK_SIZE)]
        logger.info(f'KlineWS: {len(all_streams)} стримов в {len(chunks)} соединениях')
        for idx, chunk in enumerate(chunks):
            t = threading.Thread(
                target=self._run_chunk,
                args=(idx, chunk),
                daemon=True,
                name=f'kline_ws_{idx}',
            )
            self._threads.append(t)
            t.start()

    def _build_streams(self):
        streams = []
        for sym in self._symbols:
            lower = sym.lower()
            for interval in self._intervals:
                streams.append(f'{lower}@kline_{interval}')
        return streams

    def _run_chunk(self, chunk_idx, streams):
        url = f'{self.WS_BASE}?streams=' + '/'.join(streams)
        delay = 1
        first_connect = True
        while not _stop_event.is_set() and not self._stop_flag.is_set():
            try:
                logger.info(f'KlineWS[{chunk_idx}]: подключение ({len(streams)} стримов, delay={delay}s)')

                def on_message(ws, message, _cidx=chunk_idx):
                    self._on_message(message)

                def on_error(ws, error, _cidx=chunk_idx):
                    if not _stop_event.is_set() and not self._stop_flag.is_set():
                        log_error('KlineWS', f'[{_cidx}] {error}')

                def on_close(ws, code, msg, _cidx=chunk_idx):
                    logger.warning(f'KlineWS[{_cidx}] закрыт: {code} {msg}')

                def on_open(ws, _cidx=chunk_idx):
                    nonlocal delay
                    delay = 1
                    logger.info(f'KlineWS[{_cidx}]: соединение открыто')

                ws_app = websocket.WebSocketApp(
                    url,
                    on_message=on_message,
                    on_error=on_error,
                    on_close=on_close,
                    on_open=on_open,
                )
                self._ws_list.append(ws_app)
                if not first_connect:
                    self._bootstrap_after_reconnect(streams)
                ws_app.run_forever(ping_interval=30, ping_timeout=10)
                try:
                    self._ws_list.remove(ws_app)
                except ValueError:
                    pass
            except Exception as e:
                log_error('KlineWS', f'[{chunk_idx}] run_forever: {e}')
            if _stop_event.is_set() or self._stop_flag.is_set():
                break
            first_connect = False
            logger.warning(f'KlineWS[{chunk_idx}]: переподключение через {delay}s')
            _stop_event.wait(delay)
            delay = min(delay * 2, WS_RECONNECT_MAX_DELAY)

    def _bootstrap_after_reconnect(self, streams):
        if rate_limiter.is_globally_blocked():
            logger.warning('KlineWS: пропускаю reconnect-bootstrap (активен бан)')
            return
        syms = set()
        for st in streams:
            if '@kline_15m' in st:
                syms.add(st.split('@kline_')[0].upper())
        if not syms:
            return
        now = time.time()
        todo = [s for s in syms
                if now - self._bootstrap_ts.get(s, 0) > WS_BOOTSTRAP_COOLDOWN]
        if not todo:
            logger.info('KlineWS: reconnect-bootstrap пропущен (cooldown)')
            return
        logger.info(f'KlineWS: reconnect-bootstrap 5m/15m для {len(todo)} символов')
        for sym in todo:
            if _stop_event.is_set() or self._stop_flag.is_set():
                return
            if rate_limiter.is_globally_blocked():
                logger.warning('KlineWS: прерываю bootstrap (активен бан)')
                return
            kl5 = fetch_klines(sym, '5m', limit=WS_BOOTSTRAP_LIMIT)
            if kl5:
                with self._lock:
                    self._cache[(sym, '5m')] = kl5[-200:]
            kl15 = fetch_klines(sym, '15m', limit=WS_BOOTSTRAP_LIMIT)
            if kl15:
                with self._lock:
                    self._cache[(sym, '15m')] = kl15[-200:]
                self._bootstrap_ts[sym] = time.time()
            if sym in MAJOR_SYMBOLS:
                kl1h = fetch_klines(sym, '1h', limit=WS_BOOTSTRAP_LIMIT)
                if kl1h:
                    with self._lock:
                        self._cache[(sym, '1h')] = kl1h[-200:]
                kl4h = fetch_klines(sym, '4h', limit=WS_BOOTSTRAP_LIMIT)
                if kl4h:
                    with self._lock:
                        self._cache[(sym, '4h')] = kl4h[-200:]
            _stop_event.wait(BOOTSTRAP_SLEEP)

    def _on_message(self, message):
        try:
            data = json.loads(message)
            payload = data.get('data', data)
            if payload.get('e') != 'kline':
                return
            k = payload['k']
            sym = payload['s']
            interval = k['i']
            kline = {
                'timestamp': k['t'],
                'open': float(k['o']),
                'high': float(k['h']),
                'low': float(k['l']),
                'close': float(k['c']),
                'volume': float(k['v']),
                'taker_buy_volume': float(k.get('V', 0)) * float(k['c']) if k.get('V') else float(k['v']) * 0.5,
            }
            with self._lock:
                key = (sym, interval)
                arr = self._cache.get(key, [])
                if arr and arr[-1]['timestamp'] == kline['timestamp']:
                    arr[-1] = kline
                else:
                    arr.append(kline)
                    if len(arr) > 200:
                        arr = arr[-200:]
                self._cache[key] = arr
        except Exception as e:
            log_error('KlineWS', f'message: {e}')

    def get_klines(self, symbol, interval, limit=100):
        with self._lock:
            arr = self._cache.get((symbol, interval), [])
            return list(arr[-limit:]) if arr else []

    def get_klines_with_fallback(self, symbol, interval, limit=150):
        kl = self.get_klines(symbol, interval, limit)
        if kl and len(kl) >= 30:
            return kl
        if rate_limiter.is_globally_blocked():
            return kl
        fetched = fetch_klines(symbol, interval, limit=limit)
        if fetched:
            with self._lock:
                self._cache[(symbol, interval)] = fetched[-200:]
            return fetched[-limit:]
        return kl

    def bootstrap(self, symbols, intervals=None):
        """
        v16.4: 5m+15m для 60 монет, 1h+4h для major. 1 воркер (последовательно)
        чтобы не превышать лимит Binance 1200/мин.
        """
        with self._bootstrap_lock:
            symbols = list(symbols)[:WS_BOOTSTRAP_LIMIT]
            logger.info(f'KlineWS bootstrap (5m+15m all, 1h+4h major): {len(symbols)} монет')

            def _load_one(sym):
    if _stop_event.is_set() or self._stop_flag.is_set():
        return False
    if rate_limiter.is_globally_blocked():
        return False
    # v16.5: ретрай 5m если fetch_klines вернул [] (weight блокирован)
    for attempt in range(5):
        if rate_limiter.is_globally_blocked():
            _stop_event.wait(30)
            continue
        kl5 = fetch_klines(sym, '5m', limit=WS_BOOTSTRAP_LIMIT)
        if kl5:
            with self._lock:
                self._cache[(sym, '5m')] = kl5[-200:]
            break
        _stop_event.wait(15)
    # v16.5: ретрай 15m
    for attempt in range(5):
        if rate_limiter.is_globally_blocked():
            _stop_event.wait(30)
            continue
        kl15 = fetch_klines(sym, '15m', limit=WS_BOOTSTRAP_LIMIT)
        if kl15:
            with self._lock:
                self._cache[(sym, '15m')] = kl15[-200:]
            self._bootstrap_ts[sym] = time.time()
            break
        _stop_event.wait(15)
    if sym in MAJOR_SYMBOLS:
        for attempt in range(3):
            if rate_limiter.is_globally_blocked():
                _stop_event.wait(30)
                continue
            kl1h = fetch_klines(sym, '1h', limit=WS_BOOTSTRAP_LIMIT)
            if kl1h:
                with self._lock:
                    self._cache[(sym, '1h')] = kl1h[-200:]
                break
            _stop_event.wait(15)
        for attempt in range(3):
            if rate_limiter.is_globally_blocked():
                _stop_event.wait(30)
                continue
            kl4h = fetch_klines(sym, '4h', limit=WS_BOOTSTRAP_LIMIT)
            if kl4h:
                with self._lock:
                    self._cache[(sym, '4h')] = kl4h[-200:]
                break
            _stop_event.wait(15)
    return True

            done = 0
            ex = ThreadPoolExecutor(max_workers=1)
            try:
                futs = [ex.submit(_load_one, s) for s in symbols]
                for f in as_completed(futs):
                    if _stop_event.is_set() or self._stop_flag.is_set():
                        break
                    try:
                        if f.result(timeout=60):
                            done += 1
                    except Exception:
                        pass
            finally:
                ex.shutdown(wait=False, cancel_futures=True)
            logger.info(f'KlineWS bootstrap: 5m+15m для {done} монет (+1h/4h major)')

    def stop(self):
        self._running = False
        self._stop_flag.set()
        for ws in list(self._ws_list):
            try:
                ws.close()
            except Exception:
                pass


kline_ws = KlineStreamManager()


# ==================== КОРРЕЛЯЦИЯ ====================
CORRELATION_GROUPS = {
    'BTC': ['BTCUSDT'],
    'ETH': ['ETHUSDT'],
    'L1': ['SOLUSDT', 'AVAXUSDT', 'NEARUSDT', 'APTUSDT', 'SUIUSDT',
           'TONUSDT', 'ADAUSDT', 'DOTUSDT', 'ATOMUSDT', 'SEIUSDT', 'TIAUSDT'],
    'L2': ['ARBUSDT', 'OPUSDT', 'IMXUSDT', 'STRKUSDT', 'ZKUSDT'],
    'MEME': ['DOGEUSDT', 'SHIBUSDT', 'PEPEUSDT', 'WIFUSDT', 'BONKUSDT',
             'FLOKIUSDT', 'POPCATUSDT', 'MEWUSDT', 'BOMEUSDT'],
    'DEFI': ['UNIUSDT', 'AAVEUSDT', 'MKRUSDT', 'LDOUSDT', 'CRVUSDT',
             'SNXUSDT', 'COMPUSDT', 'SUSHIUSDT', 'YFIUSDT', '1INCHUSDT'],
}


def get_correlation_group(symbol):
    for name, syms in CORRELATION_GROUPS.items():
        if symbol in syms:
            return name
    return None


_broadcast_lock = threading.Lock()


def _check_correlation_unlocked(symbol, direction):
    if not _broadcast_lock.locked():
        raise RuntimeError('_check_correlation_unlocked must be called under _broadcast_lock')
    group = get_correlation_group(symbol)
    if not group:
        return True
    since = (msk_now() - timedelta(hours=CORRELATION_LOCK_HOURS)).isoformat()
    rows = db_all(
        "SELECT symbol, direction FROM active_signals WHERE is_active=1 AND created_at > ?",
        (since,)
    )
    for r in rows:
        if not isinstance(r, dict) or 'rows_affected' in r:
            continue
        if r.get('symbol') == symbol:
            continue
        if get_correlation_group(r.get('symbol')) == group and r.get('direction') == direction:
            return False
    return True


def check_correlation(symbol, direction):
    with _broadcast_lock:
        return _check_correlation_unlocked(symbol, direction)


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
                 direction, confidence, timeframe='15m', max_candles=50):
        fig = None
        try:
            if not klines or len(klines) < 20:
                return None
            df = klines_to_df(klines[-max_candles:])
            if df.empty:
                return None

            fig = plt.figure(figsize=(13, 7), facecolor=self.BG)
            ax = fig.add_axes([0.075, 0.24, 0.84, 0.68])
            ax.set_facecolor(self.BG)
            axv = fig.add_axes([0.075, 0.05, 0.84, 0.14])
            axv.set_facecolor(self.BG)

            lows_min = df['low'].min()
            highs_max = df['high'].max()
            y_lo = min(lows_min, sl, tp1, tp2, tp3)
            y_hi = max(highs_max, sl, tp1, tp2, tp3)
            if y_hi <= y_lo:
                y_lo = y_lo * 0.99
                y_hi = y_hi * 1.01
            pad = (y_hi - y_lo) * 0.08
            ax.set_ylim(y_lo - pad, y_hi + pad)
            ax.set_xlim(-1, len(df) + 6)

            y_range = y_hi - y_lo
            min_body = y_range * 0.012

            for i, (_, row) in enumerate(df.iterrows()):
                is_up = row['close'] >= row['open']
                color = self.UP if is_up else self.DOWN
                ax.plot([i, i], [row['low'], row['high']],
                        color=color, linewidth=1.0, solid_capstyle='round',
                        zorder=3)
                bb = min(row['open'], row['close'])
                bh = abs(row['close'] - row['open'])
                if bh < min_body:
                    bh = min_body
                ax.add_patch(Rectangle((i - 0.38, bb), 0.76, bh,
                                       facecolor=color, edgecolor=color,
                                       linewidth=0.5, zorder=3))

            levels = [
                (entry, self.ENTRY, f'ENTRY {self._fmt(entry)}', '--', 1.5),
                (sl, self.SL, f'SL {self._fmt(sl)}', ':', 1.3),
                (tp1, self.TP, f'TP1 {self._fmt(tp1)}', '-', 1.1),
                (tp2, self.TP, f'TP2 {self._fmt(tp2)}', '-', 1.1),
                (tp3, self.TP, f'TP3 {self._fmt(tp3)}', '-', 1.1),
            ]
            for price, color, label, style, lw in levels:
                ax.plot([0, len(df) + 1.5], [price, price],
                        color=color, linestyle=style, linewidth=lw,
                        alpha=0.8, zorder=1)
                ax.text(len(df) + 2.0, price, label,
                        color=color, fontsize=9, fontweight='bold',
                        va='center', ha='left', zorder=5,
                        bbox=dict(boxstyle='round,pad=0.3',
                                  facecolor='#1e222d', edgecolor=color,
                                  alpha=0.95, linewidth=1.0))

            ax.axhspan(min(entry, sl), max(entry, sl),
                       alpha=0.12, color=self.SL, zorder=0)
            ax.axhspan(min(entry, tp3), max(entry, tp3),
                       alpha=0.07, color=self.TP, zorder=0)

            for i in range(len(df)):
                c = self.UP if df.iloc[i]['close'] >= df.iloc[i]['open'] else self.DOWN
                axv.bar(i, df.iloc[i]['volume'], color=c, width=0.7, alpha=0.7)
            axv.set_xlim(-1, len(df) + 6)
            vmax = df['volume'].max()
            axv.set_ylim(0, vmax * 1.15 if vmax > 0 else 1)
            axv.yaxis.set_major_formatter(
                plt.FuncFormatter(self._fmt_volume))

            step = max(1, len(df) // 5)
            ticks = list(range(0, len(df), step))
            labels = [pd.to_datetime(df.iloc[i]['timestamp'], unit='ms')
                      .strftime('%H:%M') for i in ticks]
            ax.set_xticks(ticks)
            ax.set_xticklabels(labels, fontsize=9, color=self.TXT)
            axv.set_xticks([])

            for a in (ax, axv):
                a.tick_params(colors=self.TXT, labelsize=9)
                a.grid(True, alpha=0.20, color=self.GRID, linestyle='-',
                       linewidth=0.5)
                for sp in a.spines.values():
                    sp.set_color(self.GRID)
                    sp.set_linewidth(1.0)

            ax.yaxis.set_major_formatter(
                plt.FuncFormatter(lambda x, p: self._fmt(x)))

            de = 'LONG' if direction == 'LONG' else 'SHORT'
            de_color = self.UP if direction == 'LONG' else self.DOWN
            ax.set_title(f'{symbol}  •  {timeframe}  •  {de}',
                         color=de_color, fontsize=13,
                         fontweight='bold', pad=10, loc='left')

            risk = abs(entry - sl) / entry * 100
            tp1p = abs(tp1 - entry) / entry * 100
            tp2p = abs(tp2 - entry) / entry * 100
            tp3p = abs(tp3 - entry) / entry * 100
            rr = tp3p / risk if risk > 0 else 0

            info1 = (f'Entry {self._fmt(entry)}   |   '
                     f'SL {self._fmt(sl)} (-{risk:.1f}%)   |   '
                     f'R:R 1:{rr:.1f}   |   Conf {confidence:.0f}%')
            info2 = (f'TP1 {self._fmt(tp1)} (+{tp1p:.1f}%) 40%   |   '
                     f'TP2 {self._fmt(tp2)} (+{tp2p:.1f}%) 35%   |   '
                     f'TP3 {self._fmt(tp3)} (+{tp3p:.1f}%) 25%')

            fig.text(0.5, 0.150, info1, ha='center', va='center',
                     color=self.TXT, fontsize=9.5, fontfamily='monospace',
                     bbox=dict(boxstyle='round,pad=0.4', facecolor='#1e222d',
                               edgecolor=self.GRID, linewidth=1.0))
            fig.text(0.5, 0.095, info2, ha='center', va='center',
                     color=self.TXT, fontsize=9, fontfamily='monospace',
                     bbox=dict(boxstyle='round,pad=0.4', facecolor='#1e222d',
                               edgecolor=self.GRID, linewidth=1.0))

            fn = f'{symbol}_{direction}_{int(time.time()*1000)}.png'
            path = os.path.join(CHART_DIR, fn)
            fig.savefig(path, dpi=120, facecolor=self.BG)
            if os.path.getsize(path) > 10 * 1024 * 1024:
                try:
                    os.remove(path)
                except Exception:
                    pass
                return None
            return path
        except Exception as e:
            log_error('chart', f'{symbol}: {e}')
            return None
        finally:
            if fig is not None:
                try:
                    plt.close(fig)
                except Exception:
                    pass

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

    @staticmethod
    def _fmt_volume(v, pos=None):
        if v >= 1e9:
            return f'{v/1e9:.1f}B'
        if v >= 1e6:
            return f'{v/1e6:.1f}M'
        if v >= 1e3:
            return f'{v/1e3:.1f}K'
        return f'{v:.0f}'


chart_gen = ChartGenerator()


def klines_to_df(klines):
    if not klines:
        return pd.DataFrame()
    return pd.DataFrame([{
        'timestamp': k['timestamp'], 'open': k['open'], 'high': k['high'],
        'low': k['low'], 'close': k['close'], 'volume': k['volume'],
        'taker_buy': k.get('taker_buy_volume', k['volume'] * 0.5),
    } for k in klines])


# ==================== TELEGRAM ====================
def _tg_retry_after(r, default=5):
    try:
        return int(r.json().get('parameters', {}).get('retry_after', default))
    except Exception:
        return default


def _truncate_html(text, max_len=1024):
    if len(text) <= max_len:
        return text
    cut = text[:max_len - 16]
    sp = cut.rfind(' ')
    if sp > max_len - 200:
        cut = cut[:sp]
    cut = re.sub(r'<[^>]*$', '', cut)
    opened = re.findall(r'<(b|i|code|u|s|pre)>', cut)
    closed = re.findall(r'</(b|i|code|u|s|pre)>', cut)
    still_open = list(opened)
    for tag in reversed(opened):
        if closed.count(tag) < still_open.count(tag):
            cut += f'</{tag}>'
            still_open.remove(tag)
    return cut + '…'


def tg_send(chat_id, text, kb=None):
    try:
        data = {'chat_id': chat_id, 'text': text[:4000],
                'parse_mode': 'HTML', 'disable_web_page_preview': True}
        if kb:
            data['reply_markup'] = json.dumps(kb)
        s = session_pool.get()
        try:
            r = s.post(f'https://api.telegram.org/bot{TOKEN}/sendMessage',
                       json=data, timeout=8)
            if r.status_code == 429:
                wait = _tg_retry_after(r)
                log_error('Telegram', f'tg_send 429 для {chat_id}, пауза {wait}с')
                _stop_event.wait(min(wait, 30))
                return None
            if r.status_code == 403:
                _disable_user_autosignals(chat_id)
                return None
            if r.status_code == 200:
                try:
                    j = r.json()
                    if not j.get('ok'):
                        log_error('Telegram', f"tg_send not ok: {j.get('description','')[:120]}")
                        return None
                except Exception:
                    pass
            return r
        finally:
            session_pool.put(s)
    except Exception as e:
        log_error('Telegram', f'tg_send {chat_id}: {e}')
        return None


def tg_photo(chat_id, path, caption, kb=None):
    try:
        if not os.path.exists(path):
            return False
        safe_caption = _truncate_html(caption, max_len=1024)
        with open(path, 'rb') as f:
            files = {'photo': f}
            data = {'chat_id': chat_id, 'parse_mode': 'HTML',
                    'caption': safe_caption}
            if kb:
                data['reply_markup'] = json.dumps(kb)
            r = requests.post(f'https://api.telegram.org/bot{TOKEN}/sendPhoto',
                              files=files, data=data, timeout=30)
            if r.status_code == 200 and r.json().get('ok'):
                return True
            if r.status_code == 429:
                wait = _tg_retry_after(r)
                log_error('Telegram', f'tg_photo 429 для {chat_id}, пауза {wait}с')
                _stop_event.wait(min(wait, 30))
            elif r.status_code == 403:
                logger.info(f'Пользователь {chat_id} заблокировал бота (403)')
                _disable_user_autosignals(chat_id)
            else:
                log_error('Telegram', f'tg_photo: {r.status_code} {r.text[:150]}')
    except Exception as e:
        log_error('Telegram', f'tg_photo: {e}')
    return False


def tg_answer_callback(cbq_id, text=None):
    try:
        payload = {'callback_query_id': cbq_id}
        if text:
            payload['text'] = text
        requests.post(f'https://api.telegram.org/bot{TOKEN}/answerCallbackQuery',
                      json=payload, timeout=5)
    except Exception:
        pass


def _disable_user_autosignals(uid):
    try:
        db_run('UPDATE users SET auto_signals=0 WHERE user_id=?', (uid,))
        logger.info(f'Пользователь {uid} заблокировал бота — auto_signals=0')
    except Exception:
        pass
      # ==================== USER MGMT ====================
def ensure_user(uid, username='', first_name=''):
    if uid is None:
        return
    uname = (username or '').strip().lstrip('@')
    uname_lower = uname.lower()
    now = msk_now().isoformat()
    today = msk_now().strftime('%Y-%m-%d')
    u = db_one('SELECT user_id FROM users WHERE user_id=?', (uid,))
    if not u:
        db_run('INSERT OR IGNORE INTO users '
               '(user_id, username, username_lower, first_name, auto_signals, '
               'joined_at, last_activity, free_today, last_date) '
               'VALUES (?, ?, ?, ?, 1, ?, ?, 0, ?)',
               (uid, uname, uname_lower, first_name or '', now, now, today))
    else:
        if uname:
            db_run('UPDATE users SET username=?, username_lower=?, first_name=?, last_activity=? '
                   'WHERE user_id=?',
                   (uname, uname_lower, first_name or '', now, uid))
        else:
            db_run('UPDATE users SET first_name=?, last_activity=? WHERE user_id=?',
                   (first_name or '', now, uid))


def find_user_by_username(username):
    if not username:
        return None
    clean = username.strip().lstrip('@').lower()
    if not clean:
        return None
    try:
        row = db_one("SELECT user_id, username, first_name, premium_until FROM users "
                     "WHERE username_lower = ? LIMIT 1", (clean,))
        if row:
            return row
        row = db_one("SELECT user_id, username, first_name, premium_until FROM users "
                     "WHERE LOWER(REPLACE(username, '@', '')) = ? LIMIT 1", (clean,))
        if row:
            try:
                db_run("UPDATE users SET username_lower=? WHERE user_id=?",
                       (clean, row['user_id']))
            except Exception:
                pass
            return row
        return None
    except Exception as e:
        log_error('find_user', e)
        return None


def apply_referral(new_uid, referrer_id):
    try:
        if new_uid == referrer_id:
            return
        affected = db_run(
            'UPDATE users SET referred_by=? '
            'WHERE user_id=? AND (referred_by IS NULL OR referred_by=0)',
            (referrer_id, new_uid))
        if affected is None:
            log_error('referral', f'DB error при apply_referral({new_uid}, {referrer_id})')
            return
        if affected == 0:
            return
        with _premium_lock:
            current_until = get_effective_premium_until(referrer_id)
            new_until = (current_until + timedelta(days=REFERRAL_BONUS_DAYS)).isoformat()
            db_run('UPDATE users SET premium_until=?, premium_notified=0 WHERE user_id=?',
                   (new_until, referrer_id))
            invalidate_premium_cache(referrer_id)
        tg_send(referrer_id,
                f"🎉 По вашей ссылке пришел новый пользователь! "
                f"+{REFERRAL_BONUS_DAYS} день премиума.")
    except Exception as e:
        log_error('referral', e)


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


def try_use_signal(uid):
    today = msk_now().strftime('%Y-%m-%d')
    n = db_run(
        'UPDATE users SET '
        'free_today = CASE WHEN last_date = ? THEN free_today + 1 ELSE 1 END, '
        'last_date = ? '
        'WHERE user_id = ? AND (last_date IS NULL OR last_date != ? OR free_today < ?)',
        (today, today, uid, today, FREE_SIGNALS_PER_DAY))
    return bool(n)


_user_signal_cooldown = OrderedDict()
_user_signal_cooldown_lock = threading.Lock()


def check_user_signal_cooldown(uid):
    now = time.time()
    with _user_signal_cooldown_lock:
        last = _user_signal_cooldown.get(uid, 0)
        if now - last < USER_SIGNAL_COOLDOWN_SEC:
            return False
        _user_signal_cooldown[uid] = now
        _user_signal_cooldown.move_to_end(uid)
        while len(_user_signal_cooldown) > 10000:
            _user_signal_cooldown.popitem(last=False)
    return True


# ==================== PREMIUM NOTIFICATIONS ====================
def check_premium_notifications():
    try:
        now = msk_now()
        now_iso = now.isoformat()
        in_24h_iso = (now + timedelta(hours=24)).isoformat()

        soon = db_all(
            "SELECT user_id, premium_until FROM users "
            "WHERE premium_until IS NOT NULL AND premium_until != '' "
            "AND premium_notified = 0 "
            "AND premium_until > ? AND premium_until <= ?",
            (now_iso, in_24h_iso)
        )
        for u in soon:
            if _stop_event.is_set():
                return
            try:
                if not u or u.get('user_id') is None:
                    continue
                uid = int(u['user_id'])
                until = str(u['premium_until'])[:10]
                tg_send(
                    uid,
                    f"⏰ <b>ВАШ ПРЕМИУМ ИСТЕКАЕТ</b>\n\n"
                    f"Дата окончания: <b>{until}</b> (осталось меньше 24 часов)\n\n"
                    f"💎 <b>Не теряйте доступ:</b>\n"
                    f"• Безлимитные сигналы 24/7\n"
                    f"• Плечо до 25x\n"
                    f"• Сигналы даже ночью\n\n"
                    f"🔄 <b>Продлить:</b> {SUPPORT_USERNAME}",
                    {'inline_keyboard': [[
                        {'text': '💎 ПРОДЛИТЬ ПРЕМИУМ',
                         'url': f'https://t.me/{SUPPORT_USERNAME.replace("@", "")}'}
                    ]]}
                )
                db_run("UPDATE users SET premium_notified=1 WHERE user_id=?", (uid,))
                _stop_event.wait(0.1)
            except Exception as e:
                log_error('premium_soon', e)

        expired = db_all(
            "SELECT user_id, premium_until, premium_notified FROM users "
            "WHERE premium_until IS NOT NULL AND premium_until != '' "
            "AND premium_notified IN (0, 1) "
            "AND premium_until <= ?",
            (now_iso,)
        )
        for u in expired:
            if _stop_event.is_set():
                return
            try:
                if not u or u.get('user_id') is None:
                    continue
                uid = int(u['user_id'])
                tg_send(
                    uid,
                    f"🔔 <b>ВАШ ПРЕМИУМ ЗАКОНЧИЛСЯ</b>\n\n"
                    f"Теперь доступно:\n"
                    f"• {FREE_SIGNALS_PER_DAY} бесплатных сигнала в день\n"
                    f"• Без сигналов ночью (23:00–05:00)\n\n"
                    f"💎 <b>Вернуть безлимит 24/7:</b> {SUPPORT_USERNAME}",
                    {'inline_keyboard': [[
                        {'text': '💎 ПРОДЛИТЬ ПРЕМИУМ',
                         'url': f'https://t.me/{SUPPORT_USERNAME.replace("@", "")}'}
                    ]]}
                )
                db_run("UPDATE users SET premium_notified=2 WHERE user_id=?", (uid,))
                invalidate_premium_cache(uid)
                _stop_event.wait(0.1)
            except Exception as e:
                log_error('premium_expired', e)
    except Exception as e:
        log_error('check_premium', e)


# ==================== NIGHT MODE ====================
def is_night_msk():
    h = msk_now().hour
    if NIGHT_START_HOUR > NIGHT_END_HOUR:
        return h >= NIGHT_START_HOUR or h < NIGHT_END_HOUR
    return NIGHT_START_HOUR <= h < NIGHT_END_HOUR


_night_msg_sent = OrderedDict()
_night_msg_lock = threading.Lock()


def notify_premium_available(uid):
    now_ts = time.time()
    with _night_msg_lock:
        last = _night_msg_sent.get(uid, 0)
        if now_ts - last < NIGHT_MSG_COOLDOWN:
            return
        _night_msg_sent[uid] = now_ts
        _night_msg_sent.move_to_end(uid)
        while len(_night_msg_sent) > NIGHT_MSG_MAX_USERS:
            _night_msg_sent.popitem(last=False)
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
        log_error('night_notify', e)


# ==================== SIGNAL LIFECYCLE ====================
def save_signal(sig):
    now = msk_now().isoformat()
    ttl_hours = SIGNAL_TTL_HOURS
    try:
        prof = get_coin_profile(sig['symbol'], sig.get('regime'))
        ttl_hours = int(prof.get('ttl_hours') or SIGNAL_TTL_HOURS)
    except Exception:
        pass
    expires = (msk_now() + timedelta(hours=ttl_hours)).isoformat()
    rows = db.execute(
        'INSERT INTO active_signals '
        '(symbol, direction, entry, stop_loss, tp1, tp2, tp3, '
        'created_at, expires_at, strategy, confidence, leverage, is_active) '
        'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1) '
        'RETURNING id',
        (str(sig['symbol']), str(sig['direction']),
         float(sig['entry']), float(sig['stop_loss']),
         float(sig['take_profit1']), float(sig['take_profit2']),
         float(sig['take_profit3']),
         now, expires, str(sig['strategy']),
         float(sig['confidence']), int(sig['leverage']))
    )
    if rows and rows[0].get('id') is not None:
        return int(rows[0]['id'])
    r = db_one(
        'SELECT id FROM active_signals WHERE symbol=? AND created_at=? '
        'ORDER BY id DESC LIMIT 1',
        (str(sig['symbol']), now)
    )
    if r and r.get('id') is not None:
        return int(r['id'])
    return None


def deactivate_signal(signal_id):
    if not signal_id:
        return
    try:
        db_run('UPDATE active_signals SET is_active=0 WHERE id=?', (signal_id,))
    except Exception as e:
        log_error('deactivate', e)


def mark_sent(user_id, signal_id):
    try:
        db_run('INSERT INTO sent_signals (user_id, signal_id, sent_at) VALUES (?, ?, ?)',
               (user_id, signal_id, msk_now().isoformat()))
    except Exception as e:
        log_error('mark_sent', e)


def check_cooldown(symbol, direction):
    r = db_one('SELECT last_time FROM cooldowns WHERE symbol=? AND direction=?',
               (symbol, direction))
    if r and r.get('last_time'):
        return time.time() - float(r['last_time']) > 900
    return True


def set_cooldown(symbol, direction, seconds=None):
    if seconds is not None:
        ts = time.time() - (900 - seconds)
    else:
        ts = time.time()
    db_run('INSERT OR REPLACE INTO cooldowns (symbol, direction, last_time) '
           'VALUES (?, ?, ?)', (symbol, direction, ts))


def clear_cooldown(symbol, direction):
    try:
        db_run('DELETE FROM cooldowns WHERE symbol=? AND direction=?',
               (symbol, direction))
    except Exception:
        pass


def _compute_pnl_from_hits(entry, sl, tp1, tp2, tp3, d,
                           hit_tp1, hit_tp2, hit_tp3, hit_sl):
    one_r = abs(entry - sl) / entry * 100

    def tp_pnl(tp_price, weight):
        return abs(tp_price - entry) / entry * 100 * weight

    if hit_sl:
        if hit_tp1:
            return 'sl', entry, tp_pnl(tp1, 0.4)
        return 'sl', sl, -one_r

    if hit_tp3:
        pnl = 0.0
        covered = 0.0
        if hit_tp1:
            pnl += tp_pnl(tp1, 0.4)
            covered += 0.4
        if hit_tp2:
            pnl += tp_pnl(tp2, 0.35)
            covered += 0.35
        pnl += tp_pnl(tp3, max(0.0, 1.0 - covered))
        return 'tp3', tp3, pnl
    if hit_tp2:
        pnl = 0.0
        covered = 0.0
        if hit_tp1:
            pnl += tp_pnl(tp1, 0.4)
            covered += 0.4
        pnl += tp_pnl(tp2, max(0.0, 1.0 - covered))
        return 'tp2', tp2, pnl
    if hit_tp1:
        return 'tp1', tp1, tp_pnl(tp1, 0.4)
    return None, None, 0.0


def _scan_hits(s, relevant):
    direction = s['direction']
    sl = float(s['stop_loss'])
    tp1 = float(s['tp1'])
    tp2 = float(s['tp2'])
    tp3 = float(s['tp3'])
    hit_tp1 = hit_tp2 = hit_tp3 = hit_sl = False
    for k in relevant:
        if direction == 'LONG':
            sl_hit = k['low'] <= sl
            tp1_hit = k['high'] >= tp1
            tp2_hit = k['high'] >= tp2
            tp3_hit = k['high'] >= tp3
        else:
            sl_hit = k['high'] >= sl
            tp1_hit = k['low'] <= tp1
            tp2_hit = k['low'] <= tp2
            tp3_hit = k['low'] <= tp3
        if sl_hit and (tp1_hit or tp2_hit or tp3_hit):
            if tp1_hit:
                hit_tp1 = True
            if tp2_hit:
                hit_tp2 = True
            hit_sl = True
            break
        if sl_hit:
            hit_sl = True
            break
        if not hit_tp1 and tp1_hit:
            hit_tp1 = True
        if not hit_tp2 and tp2_hit:
            hit_tp2 = True
        if not hit_tp3 and tp3_hit:
            hit_tp3 = True
        if hit_tp3:
            break
    return {'tp1': hit_tp1, 'tp2': hit_tp2, 'tp3': hit_tp3, 'sl': hit_sl}


def _relevant_klines(s):
    try:
        created = pd.to_datetime(s['created_at'], utc=True)
    except Exception:
        return []
    kl = kline_ws.get_klines(s['symbol'], '15m', limit=150)
    if not kl:
        return []
    created_ms = int(created.timestamp() * 1000)
    return [k for k in kl if k['timestamp'] >= created_ms]


def close_signals_by_klines():
    active = db_all(
        "SELECT id, symbol, direction, entry, stop_loss, tp1, tp2, tp3, "
        "created_at, expires_at, strategy, confidence, leverage, is_active, "
        "hit_tp1, hit_tp2, hit_tp3, hit_sl "
        "FROM active_signals WHERE is_active=1"
    )
    if not active:
        return

    to_close = []
    for s in active:
        if _stop_event.is_set():
            return
        try:
            if not isinstance(s, dict) or 'rows_affected' in s:
                continue
            if not s.get('id'):
                continue
            if not s.get('symbol') or not s.get('direction'):
                continue
            entry = float(s.get('entry') or 0)
            sl = float(s.get('stop_loss') or 0)
            tp1 = float(s.get('tp1') or 0)
            tp2 = float(s.get('tp2') or 0)
            tp3 = float(s.get('tp3') or 0)
            if entry <= 0 or sl <= 0:
                continue
            relevant = _relevant_klines(s)
            if not relevant:
                continue
            hits = _scan_hits(s, relevant)
            result = None
            close_price = None
            pnl = 0.0
            exp_str = s.get('expires_at')
            expired = bool(exp_str) and msk_now().isoformat() > str(exp_str)
            if hits['tp1'] or hits['tp2'] or hits['tp3'] or hits['sl']:
                result, close_price, pnl = _compute_pnl_from_hits(
                    entry, sl, tp1, tp2, tp3, s['direction'],
                    hits['tp1'], hits['tp2'], hits['tp3'], hits['sl']
                )
            elif expired:
                result = 'expired'
                if hits['tp1']:
                    pnl = abs(tp1 - entry) / entry * 100 * 0.4
                else:
                    pnl = 0.0
                close_price = entry
            if result:
                to_close.append((s, result, close_price, pnl, hits))
        except Exception as e:
            log_error('close', f'id={s.get("id") if isinstance(s, dict) else "?"}: {e}')

    if not to_close:
        return

    for s, result, close_price, pnl, hits in to_close:
        try:
            now_iso = msk_now().isoformat()
            db_run('UPDATE active_signals SET is_active=0, closed_at=?, '
                   'result=?, close_price=?, pnl_pct=?, '
                   'hit_tp1=?, hit_tp2=?, hit_tp3=?, hit_sl=?, entry_was_be=? WHERE id=?',
                   (now_iso, result, float(close_price or 0), float(pnl),
                    1 if hits['tp1'] else 0, 1 if hits['tp2'] else 0,
                    1 if hits['tp3'] else 0, 1 if hits['sl'] else 0,
                    1 if hits['sl'] and hits['tp1'] else 0, s['id']))
            db_run('INSERT INTO signal_history '
                   '(symbol, direction, entry, stop_loss, tp1, tp2, tp3, '
                   'result, pnl_pct, created_at, closed_at, strategy, confidence) '
                   'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                   (str(s['symbol']), str(s['direction']),
                    float(s['entry']), float(s['stop_loss']),
                    float(s['tp1']), float(s['tp2']), float(s['tp3']),
                    str(result), float(pnl),
                    s['created_at'], now_iso, str(s['strategy']), float(s['confidence'])))
            logger.info(f'#{s["symbol"]} закрыт: {result} PnL {pnl:+.2f}%')
        except Exception as e:
            log_error('close', f'{s.get("symbol")}: {e}')

    for s, result, close_price, pnl, hits in to_close:
        try:
            close_notify_pool.submit(_notify_close, int(s['id']), s['symbol'],
                                     s['direction'], result, pnl)
        except Exception as e:
            log_error('close_notify', e)


def _notify_close(signal_id, symbol, direction, result, pnl):
    if not signal_id or not symbol or not direction:
        return
    emoji = '🟢' if 'tp' in result else ('🔴' if result == 'sl' else '⚪')
    text_map = {'tp1': 'TP1 ✅', 'tp2': 'TP2 ✅', 'tp3': 'TP3 ✅',
                'sl': 'СТОП ❌', 'expired': 'ИСТЁК ⏰'}
    msg = (f"{emoji} <b>СИГНАЛ ЗАКРЫТ</b>\n\n"
           f"📊 #{symbol} {direction}\n"
           f"Результат: <b>{text_map.get(result, result)}</b>\n"
           f"PnL: <b>{pnl:+.2f}%</b>")
    users = db_all('SELECT DISTINCT user_id FROM sent_signals WHERE signal_id = ?',
                   (signal_id,))
    for u in users:
        if _stop_event.is_set():
            return
        try:
            if not isinstance(u, dict) or 'rows_affected' in u:
                continue
            uid = u.get('user_id')
            if uid is None:
                continue
            tg_send(int(uid), msg)
            _stop_event.wait(0.04)
        except Exception:
            pass


def _notify_partial(signal_id, symbol, direction, level, price, pnl_partial):
    emoji_map = {'tp1': '🟢', 'tp2': '🟢', 'tp3': '🟢', 'sl': '🔴'}
    text_map = {
        'tp1': 'TP1 ВЗЯТ ✅ (закрой 40%)',
        'tp2': 'TP2 ВЗЯТ ✅ (закрой 35%)',
        'tp3': 'TP3 ВЗЯТ ✅ (закрой 25%)',
        'sl': 'СТОП ❌',
    }
    emoji = emoji_map.get(level, '⚪')
    text = text_map.get(level, level.upper())
    if level == 'sl':
        advice = '🔒 После TP1 — стоп в безубыток. После TP2 — подтягивай стоп.'
    elif level == 'tp1':
        advice = '💡 Переведи стоп в безубыток.'
    elif level == 'tp2':
        advice = '💡 Подтяни стоп к уровню TP1.'
    else:
        advice = '💡 Закрой остаток — цель достигнута.'
    msg = (f"{emoji} <b>СИГНАЛ: {text}</b>\n\n"
           f"📊 #{symbol} {direction}\n"
           f"💰 Цена: <code>{ChartGenerator._fmt(price)}</code>\n"
           f"📈 PnL: <b>{pnl_partial:+.2f}%</b>\n\n"
           f"<i>{advice}</i>")
    users = db_all('SELECT DISTINCT user_id FROM sent_signals WHERE signal_id = ?',
                   (signal_id,))
    for u in users:
        if _stop_event.is_set():
            return
        try:
            if not isinstance(u, dict) or 'rows_affected' in u:
                continue
            uid = u.get('user_id')
            if uid is None:
                continue
            kb = {'inline_keyboard': [[
                {'text': '📊 TradingView',
                 'url': f'https://www.tradingview.com/chart/?symbol=BINANCE:{symbol}&interval=15'},
                {'text': '❌ Закрыть сигнал',
                 'callback_data': f'close_{signal_id}'},
            ]]}
            tg_send(int(uid), msg, kb)
            _stop_event.wait(0.04)
        except Exception:
            pass


def check_partial_tps():
    active = db_all(
        "SELECT id, symbol, direction, entry, stop_loss, tp1, tp2, tp3, "
        "created_at, is_active, "
        "hit_tp1, hit_tp2, hit_tp3, hit_sl, last_notified_tp "
        "FROM active_signals WHERE is_active=1"
    )
    if not active:
        return
    for s in active:
        if _stop_event.is_set():
            return
        try:
            if not isinstance(s, dict) or 'rows_affected' in s:
                continue
            if not s.get('id'):
                continue
            if not s.get('symbol') or not s.get('direction'):
                continue
            entry = float(s.get('entry') or 0)
            sl = float(s.get('stop_loss') or 0)
            tp1 = float(s.get('tp1') or 0)
            tp2 = float(s.get('tp2') or 0)
            tp3 = float(s.get('tp3') or 0)
            if entry <= 0 or sl <= 0:
                continue
            relevant = _relevant_klines(s)
            if not relevant:
                continue
            hits = _scan_hits(s, relevant)
            cur_tp1 = int(s.get('hit_tp1') or 0)
            cur_tp2 = int(s.get('hit_tp2') or 0)
            cur_tp3 = int(s.get('hit_tp3') or 0)
            cur_sl = int(s.get('hit_sl') or 0)
            last_notified = int(s.get('last_notified_tp') or 0)
            new_events = []
            if hits['tp1'] and not cur_tp1:
                new_events.append(('tp1', tp1, 1))
            if hits['tp2'] and not cur_tp2:
                new_events.append(('tp2', tp2, 2))
            if hits['tp3'] and not cur_tp3:
                new_events.append(('tp3', tp3, 3))
            if hits['sl'] and not cur_sl:
                new_events.append(('sl', sl, 4))
            if not new_events:
                continue
            db_run(
                'UPDATE active_signals SET '
                'hit_tp1=?, hit_tp2=?, hit_tp3=?, hit_sl=? WHERE id=?',
                (1 if hits['tp1'] else 0, 1 if hits['tp2'] else 0,
                 1 if hits['tp3'] else 0, 1 if hits['sl'] else 0, s['id'])
            )
            for level, price, order in sorted(new_events, key=lambda x: x[2]):
                if order <= last_notified:
                    continue
                pnl_partial = _partial_pnl(entry, sl, tp1, tp2, tp3,
                                           s['direction'], level)
                close_notify_pool.submit(
                    _notify_partial, int(s['id']), s['symbol'], s['direction'],
                    level, price, pnl_partial
                )
                db_run('UPDATE active_signals SET last_notified_tp=? WHERE id=?',
                       (order, s['id']))
        except Exception as e:
            log_error('partial_tps', f'id={s.get("id") if isinstance(s, dict) else "?"}: {e}')


def _partial_pnl(entry, sl, tp1, tp2, tp3, direction, level):
    if level == 'tp1':
        return abs(tp1 - entry) / entry * 100
    if level == 'tp2':
        return abs(tp2 - entry) / entry * 100
    if level == 'tp3':
        return abs(tp3 - entry) / entry * 100
    if level == 'sl':
        return -abs(entry - sl) / entry * 100
    return 0.0


# ==================== PENDING SIGNALS ====================
def save_pending(sig):
    now = msk_now().isoformat()
    expires = (msk_now() + timedelta(minutes=PENDING_TTL_MIN)).isoformat()
    reasons = json.dumps(sig.get('reasons', []), ensure_ascii=False)
    try:
        db_run(
            'INSERT INTO pending_signals '
            '(symbol, direction, entry, stop_loss, tp1, tp2, tp3, strategy, '
            'confidence, leverage, risk_pct, reward_pct, rr_ratio, reasons, '
            'created_at, expires_at, is_active) '
            'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)',
            (str(sig['symbol']), str(sig['direction']),
             float(sig['entry']), float(sig['stop_loss']),
             float(sig['take_profit1']), float(sig['take_profit2']),
             float(sig['take_profit3']), str(sig['strategy']),
             float(sig['confidence']), int(sig['leverage']),
             float(sig['risk_pct']), float(sig['reward_pct']),
             float(sig['rr_ratio']), reasons, now, expires))
        return True
    except Exception as e:
        log_error('pending_save', e)
        return False


def check_pending_signals():
    now_iso = msk_now().isoformat()
    rows = db_all(
        "SELECT id, symbol, direction, entry, stop_loss, tp1, tp2, tp3, "
        "strategy, confidence, leverage, risk_pct, reward_pct, rr_ratio, "
        "reasons, created_at FROM pending_signals "
        "WHERE is_active=1 AND expires_at > ?",
        (now_iso,))
    if not rows:
        return
    tickers = fetch_all_tickers_24h()
    for r in rows:
        if _stop_event.is_set():
            return
        try:
            if not isinstance(r, dict) or 'rows_affected' in r:
                continue
            sym = r.get('symbol')
            if not sym:
                continue
            price = tickers.get(sym, {}).get('price', 0)
            if price <= 0:
                continue
            entry = float(r.get('entry') or 0)
            direction = r.get('direction')
            if entry <= 0:
                continue
            reached = abs(price - entry) / entry <= 0.002
            if not reached:
                continue
            sl = float(r.get('stop_loss') or 0)
            if direction == 'LONG' and price <= sl:
                db_run('UPDATE pending_signals SET is_active=0 WHERE id=?', (r['id'],))
                continue
            if direction == 'SHORT' and price >= sl:
                db_run('UPDATE pending_signals SET is_active=0 WHERE id=?', (r['id'],))
                continue
            try:
                reasons = json.loads(r.get('reasons') or '[]')
            except Exception:
                reasons = []
            sig = {
                'symbol': sym, 'direction': direction,
                'entry': entry, 'stop_loss': sl,
                'take_profit1': float(r.get('tp1') or 0),
                'take_profit2': float(r.get('tp2') or 0),
                'take_profit3': float(r.get('tp3') or 0),
                'risk_pct': float(r.get('risk_pct') or 0),
                'reward_pct': float(r.get('reward_pct') or 0),
                'rr_ratio': float(r.get('rr_ratio') or 0),
                'confidence': float(r.get('confidence') or 0),
                'strategy': r.get('strategy'),
                'leverage': int(r.get('leverage') or 5),
                'reasons': reasons,
                'estimated_time': engine._est_time(r.get('strategy'),
                                                    float(r.get('risk_pct') or 2)),
            }
            db_run('UPDATE pending_signals SET is_active=0 WHERE id=?', (r['id'],))
            broadcast(sig)
        except Exception as e:
            log_error('pending_check', f'{r.get("symbol") if isinstance(r, dict) else "?"}: {e}')


# ==================== BROADCAST ====================
def broadcast(sig):
    current_price = fetch_price_fresh(sig['symbol'])
    if current_price <= 0:
        current_price = fetch_price(sig['symbol'])
    if current_price <= 0:
        log_error('broadcast', f"{sig['symbol']}: нет цены, сигнал отменён")
        set_cooldown(sig['symbol'], sig['direction'], seconds=SHORT_COOLDOWN_SEC)
        return
    drift = abs(current_price - sig['entry']) / sig['entry']
    if drift > PRICE_DRIFT_MAX:
        if drift < 0.05:
            if save_pending(sig):
                logger.info(f"{sig['symbol']}: цена ушла на {drift*100:.2f}% — в pending")
                return
        log_error('broadcast',
                  f"{sig['symbol']}: цена ушла на {drift*100:.2f}%, сигнал отменён")
        set_cooldown(sig['symbol'], sig['direction'], seconds=SHORT_COOLDOWN_SEC)
        return
    depth_usd = fetch_depth(sig['symbol'])
    if depth_usd and depth_usd < MIN_DEPTH_USD:
        sig['leverage'] = min(sig.get('leverage', 5), 5)
        if 'reasons' not in sig:
            sig['reasons'] = []
        sig['reasons'].append(f'Низкая ликвидность (${depth_usd:,.0f})')

    with _broadcast_lock:
        if not _check_correlation_unlocked(sig['symbol'], sig['direction']):
            logger.info(f"{sig['symbol']}: корреляция, сигнал отменён")
            set_cooldown(sig['symbol'], sig['direction'], seconds=SHORT_COOLDOWN_SEC)
            return

    signal_id = save_signal(sig)
    if not signal_id:
        log_error('broadcast', f'Не сохранён сигнал {sig["symbol"]}')
        return

    with _broadcast_lock:
        if not _check_correlation_unlocked(sig['symbol'], sig['direction']):
            logger.info(f"{sig['symbol']}: корреляция (post-save), откат")
            deactivate_signal(signal_id)
            set_cooldown(sig['symbol'], sig['direction'], seconds=SHORT_COOLDOWN_SEC)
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
        log_error('broadcast', 'График не создан, рассылка отменена')
        deactivate_signal(signal_id)
        clear_cooldown(sig['symbol'], sig['direction'])
        return
    users = db_all(
        'SELECT user_id, premium_until, free_today, last_date '
        'FROM users WHERE auto_signals=1'
    )
    if not users:
        deactivate_signal(signal_id)
        try:
            os.remove(path)
        except Exception:
            pass
        return
    sent = 0
    night_skip = 0
    night = is_night_msk()
    now_iso = msk_now().isoformat()
    today = msk_now().strftime('%Y-%m-%d')
    for u in users:
        if _stop_event.is_set():
            break
        try:
            if not isinstance(u, dict) or 'rows_affected' in u:
                continue
            uid_raw = u.get('user_id')
            if uid_raw is None:
                continue
            uid = int(uid_raw)
            prem = bool(u.get('premium_until') and str(u['premium_until'])[:4].isdigit()
                        and str(u['premium_until']) > now_iso)
            if not prem and night:
                night_skip += 1
                notify_premium_available(uid)
                continue
            if not prem:
                used = (int(u.get('free_today') or 0)
                        if str(u.get('last_date') or '') == today else 0)
                if used >= FREE_SIGNALS_PER_DAY:
                    continue
            if tg_photo(uid, path, signal_caption(sig, prem), signal_kb(sig)):
                sent += 1
                mark_sent(uid, signal_id)
                if not prem:
                    try_use_signal(uid)
            _stop_event.wait(0.04)
        except Exception as e:
            log_error('broadcast', f'{u.get("user_id")}: {e}')
    try:
        os.remove(path)
    except Exception:
        pass
    if sent == 0:
        deactivate_signal(signal_id)
        logger.info(f'📤 #{sig["symbol"]}: никто не получил, сигнал снят')
    else:
        logger.info(f'📤 #{sig["symbol"]}: отправлено {sent}/{len(users)} '
                    f'(ночь-пропуск: {night_skip})')


close_notify_pool = ThreadPoolExecutor(max_workers=4, thread_name_prefix='notify')


# ==================== SCANNER (v16.3) ====================
class Scanner:
    def __init__(self, workers=2):
        self.workers = workers
        self.last = 0
        self._stats_lock = threading.Lock()

    @property
    def symbols(self):
        return get_symbols()

    def scan_once(self, force=False):
        if not force and time.time() - self.last < get_scan_interval():
            return
        if rate_limiter.is_globally_blocked():
            logger.info('Скан пропущен: активен бан/пауза')
            return
        self.last = time.time()
        symbols = self.symbols
        logger.info(f'🔍 Скан {len(symbols)} монет (WS-кэш, интервал={get_scan_interval()}с)')
        found = []
        stats = {'total': len(symbols), 'passed_volume': 0,
                 'passed_analyze': 0, 'signals': 0, 'ts': time.time()}
        ex = ThreadPoolExecutor(max_workers=self.workers)
        try:
            futs = {ex.submit(self._one, s, stats): s for s in symbols}
            done, not_done = wait(futs.keys(), timeout=SCAN_TIMEOUT_SEC)
            for f in done:
                if _stop_event.is_set():
                    break
                try:
                    r = f.result(timeout=0)
                    if r:
                        found.append(r)
                except Exception as e:
                    log_error('scan_worker', e)
            for f in not_done:
                f.cancel()
            if not_done:
                logger.warning(f'Скан: {len(not_done)} задач не успели за {SCAN_TIMEOUT_SEC}с')
        finally:
            ex.shutdown(wait=False, cancel_futures=True)
        with _scan_stats_lock:
            scan_stats.update(stats)
        # v16.3: сброс застрявшего weight после скана
        try:
            rl = rate_limiter.status()
            if rl['weight'] > 0 and time.time() - rate_limiter._weight_ts >= 60:
                with rate_limiter._lock:
                    rate_limiter._weight = 0
                    rate_limiter._weight_ts = time.time()
        except Exception:
            pass
        found.sort(key=lambda x: x.get('confidence', 0), reverse=True)
        sent_groups = set()
        sent_count = 0
        for sig in found:
            if _stop_event.is_set():
                break
            group = get_correlation_group(sig['symbol']) or sig['symbol']
            if group in sent_groups:
                continue
            try:
                broadcast(sig)
                sent_groups.add(group)
                sent_count += 1
                if sent_count >= MAX_SIGNALS_PER_SCAN:
                    break
            except Exception as e:
                log_error('broadcast_scan', e)

    def _one(self, symbol, stats=None):
        try:
            if rate_limiter.is_globally_blocked():
                return None
            # v16.3: убран pre-check weight — weight больше не застревает
            if not _symbol_enabled(symbol):
                return None
            k15_pre = kline_ws.get_klines(symbol, '15m', 150)
            # v16.3: 1h fallback только для major (иначе 142 REST-запроса)
            k1h_pre = (kline_ws.get_klines_with_fallback(symbol, '1h', 150)
                       if symbol in MAJOR_SYMBOLS
                       else kline_ws.get_klines(symbol, '1h', 150))
            if k1h_pre and k15_pre:
                df1h_pre = klines_to_df(k1h_pre)
                df15_pre = klines_to_df(k15_pre)
                regime = market_regime(df1h_pre, pd.DataFrame(), df15_pre)
            elif k15_pre:
                regime = market_regime(pd.DataFrame(), pd.DataFrame(),
                                       klines_to_df(k15_pre))
            else:
                regime = 'unknown'
            profile = get_coin_profile(symbol, regime)
            d24 = fetch_24h(symbol)
            if d24['volume'] == 0 and d24['price'] == 0:
                _reject('ticker_empty', symbol)
                return None
            if d24['volume'] < profile['min_volume_24h']:
                _reject(
                    f"vol_low_{int(d24['volume']/1000)}k_lt_{int(profile['min_volume_24h']/1000)}k",
                    symbol
                )
                return None
            if stats is not None:
                with self._stats_lock:
                    stats['passed_volume'] += 1
            price = fetch_price(symbol)
            if price <= 0:
                return None
            k5 = kline_ws.get_klines(symbol, '5m', 150)
            k15 = kline_ws.get_klines(symbol, '15m', 150)
            # v16.3: 1h fallback только для major
            k1h = (kline_ws.get_klines_with_fallback(symbol, '1h', 150)
                   if symbol in MAJOR_SYMBOLS
                   else kline_ws.get_klines(symbol, '1h', 150))
            k4h = kline_ws.get_klines(symbol, '4h', 100)
            if not k5 or not k15:
                return None
            if stats is not None:
                with self._stats_lock:
                    stats['passed_analyze'] += 1
            sig = engine.analyze(symbol, k5, k15, k1h, k4h, price)
            if sig and check_cooldown(sig['symbol'], sig['direction']):
                sig['_klines'] = k5 if is_meme_symbol(symbol) else k15
                if stats is not None:
                    with self._stats_lock:
                        stats['signals'] += 1
                return sig
            return None
        except Exception as e:
            log_error('scan_one', f'{symbol}: {e}')
            return None


scanner = Scanner(workers=SCAN_WORKERS)
# ==================== SIGNAL ENGINE ====================
class SignalEngine:
    def analyze(self, symbol, k5, k15, k1h, k4h, price):
        try:
            df5 = klines_to_df(k5)
            df15 = klines_to_df(k15)
            df1h = klines_to_df(k1h) if k1h else pd.DataFrame()
            df4h = klines_to_df(k4h) if k4h else pd.DataFrame()
            if df5.empty or df15.empty:
                _reject('empty_df', symbol)
                return None
            regime = market_regime(df1h, df4h, df15)
            profile = get_coin_profile(symbol, regime)
            try:
                tq_pre = get_time_quality()
                vol_discount = 1.0
                if tq_pre == 'low':
                    vol_discount = 0.7
                elif tq_pre == 'volatile':
                    vol_discount = 0.85
                if vol_discount < 1.0:
                    profile = dict(profile)
                    profile['min_volume_surge'] = profile['min_volume_surge'] * vol_discount
            except Exception:
                pass

            if is_news_blackout():
                _reject('news_blackout', symbol)
                return None

            try:
                atr_15 = atr(df15['high'], df15['low'], df15['close']).iloc[-1]
                atr_pct_15 = atr_15 / price * 100
            except Exception:
                atr_pct_15 = 0

            if is_meme_symbol(symbol):
                min_atr_pct = 0.4
            elif symbol in MAJOR_SYMBOLS:
                min_atr_pct = 0.15
            else:
                min_atr_pct = 0.25
            if atr_pct_15 < min_atr_pct:
                _reject(f'atr_low_{atr_pct_15:.2f}_lt_{min_atr_pct}', symbol)
                return None

            if regime in ('ranging', 'unknown'):
                er = efficiency_ratio(df15, lookback=20)
                if er < ER_CHOP_THRESHOLD and not is_meme_symbol(symbol):
                    _reject(f'er_chop_{er:.2f}', symbol)
                    return None
                try:
                    _, _, _, bw = bollinger(df15['close'])
                    bw_series = bw.dropna()
                    if len(bw_series) >= 20:
                        pct = (bw_series < bw_series.iloc[-1]).mean()
                        if pct < BB_BW_PCTILE_MIN:
                            _reject(f'bb_squeeze_{pct:.2f}', symbol)
                            return None
                except Exception:
                    pass

            tq = get_time_quality()
            conf_threshold = profile['min_confidence']
            if tq == 'low':
                conf_threshold += 5
            elif tq == 'good' and not is_meme_symbol(symbol):
                conf_threshold -= 5

            candidates = []
            is_meme = is_meme_symbol(symbol)
            if is_meme:
                if _strategy_enabled('meme_momentum'):
                    mm = self._meme_momentum(df5, df15, df1h, df4h, price, symbol, profile)
                    if mm:
                        candidates.append(mm)
                if _strategy_enabled('pump_dump'):
                    pd_ = self._pump_dump(df5, df15, price, symbol, profile)
                    if pd_:
                        candidates.append(pd_)
            else:
                if regime != 'ranging' and _strategy_enabled('breakout'):
                    b = self._breakout(df5, df15, price, '5m', profile, symbol)
                    if b:
                        candidates.append(b)
                if regime not in ('trending',) and _strategy_enabled('bounce'):
                    bo = self._bounce(df15, price, '15m', profile, symbol)
                    if bo:
                        candidates.append(bo)
                if regime in ('trending', 'mixed', 'unknown') and _strategy_enabled('trend'):
                    tr = self._trend_pullback(df1h, df4h, price, '1h', profile, symbol)
                    if tr:
                        candidates.append(tr)
                if regime in ('ranging', 'unknown') and _strategy_enabled('range_trade'):
                    rt = self._range_trade(df15, price, '15m', profile, symbol)
                    if rt:
                        candidates.append(rt)
                if _strategy_enabled('vwap_reversion'):
                    vw = self._vwap_reversion(df15, price, '15m', profile, symbol)
                    if vw:
                        candidates.append(vw)
                if _strategy_enabled('pump_dump'):
                    pd_ = self._pump_dump(df5, df15, price, symbol, profile)
                    if pd_:
                        candidates.append(pd_)
                if _strategy_enabled('liquidity_sweep'):
                    ls = self._liquidity_sweep(df15, price, '15m', profile, symbol)
                    if ls:
                        candidates.append(ls)

            if not candidates:
                _reject('no_candidates', symbol)
                return None
            cand_summary = ', '.join(f"{c['strategy']}:{c['confidence']:.0f}" for c in candidates)
            best = max(candidates, key=lambda x: x['confidence'])
            logger.info(f'[analyze] {symbol} regime={regime} candidates=[{cand_summary}] best={best["strategy"]}:{best["confidence"]:.0f}')
            if not check_chop_filter(df1h, df15, best['strategy'], best['direction'], regime):
                _reject(f"chop_{best['strategy']}", symbol)
                return None

            funding = fetch_funding(symbol)
            oi_change = fetch_oi_change(symbol)
            depth_usd = fetch_depth(symbol)
            conf_axes = compute_confluence(
                df5, df15, df1h, df4h, best['direction'], best['entry'],
                best['stop_loss'], best['take_profit1'],
                funding, oi_change, depth_usd, symbol,
            )
            base_conf = best['confidence']
            conf = base_conf * 0.7 + 30 + conf_axes['total'] * 30
            conf = max(30, min(95, conf))

            reasons = best['reasons']
            conf = check_bollinger(df15, best['direction'], conf, reasons, best['strategy'])
            conf = check_liquidity(df15, best['entry'], best['stop_loss'],
                                   best['take_profit1'], best['direction'], conf, reasons)
            conf = check_volume_extreme(df15, conf, reasons)
            conf = check_cvd_multitf(df5, df15, df1h, best['direction'], conf, reasons)
            conf = check_liquidation(best['symbol'], best['direction'], conf, reasons)
            if best['strategy'] == 'trend':
                conf = check_fibonacci(df15, best['entry'], best['direction'], conf, reasons)
                conf = check_pullback_ratio(df15, best['direction'], conf, reasons)
            conf = check_rsi_divergence(df15, best['direction'], conf, reasons)
            if regime == 'trending' and not df1h.empty:
                t1 = detect_trend(df1h['close'])
                if (t1 == 'БЫЧИЙ' and best['direction'] == 'LONG') or \
                   (t1 == 'МЕДВЕЖИЙ' and best['direction'] == 'SHORT'):
                    conf += 5
            best['confidence'] = max(30, min(95, conf))
            if best['confidence'] < conf_threshold:
                if best['confidence'] >= conf_threshold - 10:
                    with _near_signals_lock:
                        _near_signals.append({
                            'ts': msk_now().strftime('%H:%M:%S'),
                            'symbol': symbol,
                            'direction': best['direction'],
                            'strategy': best['strategy'],
                            'confidence': round(best['confidence'], 0),
                            'threshold': conf_threshold,
                            'rr': best['rr_ratio'],
                        })
                _reject(f"conf_lt_{conf_threshold}", symbol)
                return None
            conf = check_funding(symbol, best['direction'], best['confidence'],
                                 reasons, profile)
            if conf < 0:
                _reject('funding_against', symbol)
                return None
            best['confidence'] = max(30, min(95, conf))
            if best['confidence'] < conf_threshold:
                _reject(f"conf_after_funding_lt_{conf_threshold}", symbol)
                return None
            lev = self._leverage(best['risk_pct'], best['confidence'], profile)
            if lev is None:
                _reject('leverage_none', symbol)
                return None
            best['leverage'] = lev
            best['symbol'] = symbol
            best['regime'] = regime
            best['profile'] = get_profile_name(symbol, regime)
            best['estimated_time'] = self._est_time(best['strategy'], best['risk_pct'])
            best['_df'] = df15
            best['_tf'] = '5m' if is_meme else '15m'
            logger.info(
                f'✅ {symbol} {best["direction"]} {best["strategy"]} '
                f'[{best["profile"]}] | conf {best["confidence"]:.0f}% '
                f'R:R 1:{best["rr_ratio"]:.1f} | lev {best["leverage"]}x '
                f'| regime={regime} tq={tq} | confluence={conf_axes["total"]}'
            )
            return best
        except Exception as e:
            log_error('analyze', f'{symbol}: {e}')
            return None

    def _find_structure_levels(self, df, direction):
        if len(df) < 40:
            return []
        highs = df['high'].values
        lows = df['low'].values
        price = df['close'].iloc[-1]

        levels = []
        for i in range(3, len(df) - 3):
            if direction == 'LONG':
                if highs[i] > highs[i-1] and highs[i] > highs[i-2] and \
                   highs[i] > highs[i+1] and highs[i] > highs[i+2]:
                    if highs[i] > price:
                        levels.append(highs[i])
            else:
                if lows[i] < lows[i-1] and lows[i] < lows[i-2] and \
                   lows[i] < lows[i+1] and lows[i] < lows[i+2]:
                    if lows[i] < price:
                        levels.append(lows[i])

        vp = volume_profile(df)
        if vp:
            for lvl in [vp['poc'], vp['vah'], vp['val']] + vp['hvn']:
                if direction == 'LONG' and lvl > price:
                    levels.append(lvl)
                elif direction == 'SHORT' and lvl < price:
                    levels.append(lvl)

        obs = find_order_blocks(df, direction)
        for ob in obs:
            if direction == 'LONG' and ob['high'] > price:
                levels.append(ob['high'])
            elif direction == 'SHORT' and ob['low'] < price:
                levels.append(ob['low'])
        fvgs = find_fvg(df, direction)
        for fvg in fvgs:
            if direction == 'LONG' and fvg['high'] > price:
                levels.append(fvg['high'])
            elif direction == 'SHORT' and fvg['low'] < price:
                levels.append(fvg['low'])

        levels.sort(key=lambda x: abs(x - price))
        return levels[:5]

    def _build_dynamic_tps_adaptive(self, df, price, sl, direction, strategy,
                                    profile, atr_v):
        risk = abs(price - sl)
        if risk == 0:
            return price, price, price

        mults = profile['tp_mults'].get(strategy, [1.5, 2.5, 3.5])
        base_tp1 = price + risk * mults[0] if direction == 'LONG' else price - risk * mults[0]
        base_tp2 = price + risk * mults[1] if direction == 'LONG' else price - risk * mults[1]
        base_tp3 = price + risk * mults[2] if direction == 'LONG' else price - risk * mults[2]

        levels = self._find_structure_levels(df, direction)
        tp1, tp2, tp3 = base_tp1, base_tp2, base_tp3
        used_levels = set()
        offset = atr_v * profile['offset_atr']

        def _adj(tp, lvl):
            if direction == 'LONG':
                return min(tp, lvl - offset)
            return max(tp, lvl + offset)

        if levels:
            for lvl in levels:
                dist = abs(lvl - price) / risk if risk > 0 else 0
                if dist >= 1.0:
                    tp1 = _adj(tp1, lvl)
                    used_levels.add(lvl)
                    break
            for lvl in levels:
                if lvl in used_levels:
                    continue
                if abs(lvl - tp1) / risk < 0.4:
                    continue
                tp2 = _adj(tp2, lvl)
                used_levels.add(lvl)
                break
            for lvl in levels:
                if lvl in used_levels:
                    continue
                if direction == 'LONG' and lvl > tp2:
                    tp3 = _adj(tp3, lvl)
                elif direction == 'SHORT' and lvl < tp2:
                    tp3 = _adj(tp3, lvl)

        if direction == 'LONG':
            tp1 = max(tp1, price + risk * 0.8)
            tp2 = max(tp2, tp1 + risk * 0.4)
            tp3 = max(tp3, tp2 + risk * 0.4)
        else:
            tp1 = min(tp1, price - risk * 0.8)
            tp2 = min(tp2, tp1 - risk * 0.4)
            tp3 = min(tp3, tp2 - risk * 0.4)

        if direction == 'LONG' and not (tp1 < tp2 < tp3):
            return base_tp1, base_tp2, base_tp3
        if direction == 'SHORT' and not (tp1 > tp2 > tp3):
            return base_tp1, base_tp2, base_tp3
        return tp1, tp2, tp3

    def _calc_sl(self, df, direction, price, atr_v, profile):
        min_d = price * profile['min_risk_pct'] / 100
        max_d = price * profile['max_risk_pct'] / 100
        struct_sl = structure_sl(df, direction, price, atr_v, lookback=10)
        if struct_sl is not None:
            sl_d = abs(price - struct_sl)
            if min_d <= sl_d <= max_d:
                return struct_sl
        atr_stop = atr_v * profile['atr_mult']
        sl_d = max(min_d, min(max_d, atr_stop))
        return price - sl_d if direction == 'LONG' else price + sl_d

    def _meme_momentum(self, df5, df15, df1h, df4h, price, symbol, profile):
        if len(df5) < 30 or len(df15) < 30:
            return None
        closes = df5['close']
        highs = df5['high']
        lows = df5['low']
        opens = df5['open']
        vols = df5['volume']

        body = abs(closes.iloc[-1] - opens.iloc[-1]) / opens.iloc[-1] * 100
        if body < profile['min_candle_impulse']:
            return None

        vol = volume_surge(vols).iloc[-1]
        if pd.isna(vol) or vol < profile['min_volume_surge']:
            return None

        d = None
        lb = 10
        res = highs.iloc[-lb:-1].max()
        sup = lows.iloc[-lb:-1].min()
        if closes.iloc[-1] > res and closes.iloc[-1] > opens.iloc[-1]:
            d = 'LONG'
        elif closes.iloc[-1] < sup and closes.iloc[-1] < opens.iloc[-1]:
            d = 'SHORT'
        if not d:
            return None

        rng = highs.iloc[-1] - lows.iloc[-1]
        if rng <= 0:
            return None
        if d == 'LONG' and (closes.iloc[-1] - lows.iloc[-1]) / rng < 0.65:
            return None
        if d == 'SHORT' and (highs.iloc[-1] - closes.iloc[-1]) / rng < 0.65:
            return None

        prev_open = opens.iloc[-2]
        prev_close = closes.iloc[-2]
        if d == 'LONG' and prev_close < prev_open * 0.98:
            return None
        if d == 'SHORT' and prev_close > prev_open * 1.02:
            return None

        if not df1h.empty and len(df1h) >= 50:
            t1 = detect_trend(df1h['close'])
            if d == 'LONG' and t1 == 'МЕДВЕЖИЙ':
                return None
            if d == 'SHORT' and t1 == 'БЫЧИЙ':
                return None

        r = rsi(closes).iloc[-1]
        if d == 'LONG' and r > 75:
            return None
        if d == 'SHORT' and r < 25:
            return None

        atr_v = atr(highs, lows, closes).iloc[-1]
        if pd.isna(atr_v) or atr_v <= 0:
            return None
        atr_pct = atr_v / price * 100
        if atr_pct < 0.4:
            return None

        sl = self._calc_sl(df5, d, price, atr_v, profile)

        tp1, tp2, tp3 = self._build_dynamic_tps_adaptive(
            df15, price, sl, d, 'meme_momentum', profile, atr_v)

        risk_pct = abs(price - sl) / price * 100
        if risk_pct > profile['max_risk_pct'] or risk_pct < profile['min_risk_pct']:
            return None
        reward_pct = abs(tp3 - price) / price * 100
        rr = reward_pct / risk_pct if risk_pct > 0 else 0
        conf = self._confidence(vol, d, rr, body, 'meme_momentum')
        if not df4h.empty and len(df4h) >= 50:
            t4 = detect_trend(df4h['close'])
            if (d == 'LONG' and t4 == 'БЫЧИЙ') or (d == 'SHORT' and t4 == 'МЕДВЕЖИЙ'):
                conf += 8
        if conf < profile['min_confidence']:
            return None

        return {
            'direction': d, 'entry': round(price, 8),
            'stop_loss': round(sl, 8), 'take_profit1': round(tp1, 8),
            'take_profit2': round(tp2, 8), 'take_profit3': round(tp3, 8),
            'risk_pct': round(risk_pct, 2), 'reward_pct': round(reward_pct, 2),
            'rr_ratio': round(rr, 1), 'confidence': round(conf, 0),
            'strategy': 'meme_momentum', 'timeframe': '5m', 'rsi': round(r, 1),
            'reasons': [
                f'Мем-импульс: объём x{vol:.1f}, тело {body:.1f}%',
                f'ATR {atr_pct:.1f}%, RSI {r:.0f}',
            ],
        }

    def _pump_dump(self, df5, df15, price, symbol, profile):
        if len(df5) < 30:
            return None
        closes = df5['close']
        highs = df5['high']
        lows = df5['low']
        opens = df5['open']
        vols = df5['volume']

        is_meme = is_meme_symbol(symbol)
        min_vol = 5.0 if is_meme else 3.0
        vol = volume_surge(vols).iloc[-1]
        if pd.isna(vol) or vol < min_vol:
            return None

        min_body = 5.0 if is_meme else 2.0
        body_pct = abs(closes.iloc[-1] - opens.iloc[-1]) / opens.iloc[-1] * 100
        if body_pct < min_body:
            return None

        if closes.iloc[-1] > opens.iloc[-1]:
            d = 'SHORT'
        else:
            d = 'LONG'

        min_move = 5.0 if is_meme else 3.0
        prev_5_change = (closes.iloc[-1] - closes.iloc[-6]) / closes.iloc[-6] * 100
        if d == 'SHORT' and prev_5_change < min_move:
            return None
        if d == 'LONG' and prev_5_change > -min_move:
            return None

        r = rsi(closes).iloc[-1]
        if d == 'SHORT' and r < 70:
            return None
        if d == 'LONG' and r > 30:
            return None

        if len(df15) >= 30:
            closes15 = df15['close']
            opens15 = df15['open']
            body15 = abs(closes15.iloc[-1] - opens15.iloc[-1]) / opens15.iloc[-1] * 100
            min_body15 = 1.0 if is_meme else 0.5
            if body15 < min_body15:
                return None

        atr_v = atr(highs, lows, closes).iloc[-1]
        if pd.isna(atr_v) or atr_v <= 0:
            return None
        atr_pct = atr_v / price * 100
        if atr_pct < 0.5:
            return None

        if d == 'SHORT':
            sl = highs.iloc[-1] + atr_v * 0.5
        else:
            sl = lows.iloc[-1] - atr_v * 0.5

        risk_pct = abs(price - sl) / price * 100
        if risk_pct > profile['max_risk_pct'] or risk_pct < profile['min_risk_pct']:
            return None

        tp1, tp2, tp3 = self._build_dynamic_tps_adaptive(
            df15, price, sl, d, 'pump_dump', profile, atr_v)

        reward_pct = abs(tp3 - price) / price * 100
        rr = reward_pct / risk_pct if risk_pct > 0 else 0
        conf = self._confidence(vol, d, rr, body_pct, 'pump_dump')
        if conf < profile['min_confidence']:
            return None

        direction_label = 'ПАМП' if d == 'SHORT' else 'ДАМП'
        return {
            'direction': d, 'entry': round(price, 8),
            'stop_loss': round(sl, 8), 'take_profit1': round(tp1, 8),
            'take_profit2': round(tp2, 8), 'take_profit3': round(tp3, 8),
            'risk_pct': round(risk_pct, 2), 'reward_pct': round(reward_pct, 2),
            'rr_ratio': round(rr, 1), 'confidence': round(conf, 0),
            'strategy': 'pump_dump', 'timeframe': '5m', 'rsi': round(r, 1),
            'reasons': [
                f'{direction_label}: объём x{vol:.1f}, тело {body_pct:.1f}%',
                f'RSI {r:.0f}, 5-свеч. движение {prev_5_change:+.1f}%',
            ],
        }

    def _breakout(self, df, df15, price, tf, profile, symbol):
        if len(df) < 40:
            return None
        closes, highs, lows = df['close'], df['high'], df['low']
        opens, vols = df['open'], df['volume']
        vol = volume_surge(vols).iloc[-1]
        vol_threshold = profile['min_volume_surge']
        if symbol in MAJOR_SYMBOLS and tf == '5m':
            vol_threshold *= 0.7
        if pd.isna(vol) or vol < vol_threshold:
            return None
        body = abs(closes.iloc[-1] - opens.iloc[-1]) / opens.iloc[-1] * 100
        if body < profile['min_candle_impulse']:
            return None

        if abs(closes.iloc[-1] - price) / max(price, 1e-9) > 0.005:
            return None

        lb = min(20, len(df) - 3)
        res = highs.iloc[-lb:-2].max()
        sup = lows.iloc[-lb:-2].min()
        retest_tol = 0.005 if symbol in MAJOR_SYMBOLS else 0.001
        d = None
        if closes.iloc[-2] > res and lows.iloc[-1] >= res * (1 - retest_tol):
            d = 'LONG'
        elif closes.iloc[-2] < sup and highs.iloc[-1] <= sup * (1 + retest_tol):
            d = 'SHORT'
        if not d:
            return None

        if not df15.empty and len(df15) >= 50:
            t15 = detect_trend(df15['close'])
            if d == 'LONG' and t15 == 'МЕДВЕЖИЙ':
                return None
            if d == 'SHORT' and t15 == 'БЫЧИЙ':
                return None

        rng = highs.iloc[-1] - lows.iloc[-1]
        if rng > 0:
            if d == 'LONG' and (closes.iloc[-1] - lows.iloc[-1]) / rng < 0.55:
                return None
            if d == 'SHORT' and (highs.iloc[-1] - closes.iloc[-1]) / rng < 0.55:
                return None

        upper_wick = highs.iloc[-1] - max(closes.iloc[-1], opens.iloc[-1])
        lower_wick = min(closes.iloc[-1], opens.iloc[-1]) - lows.iloc[-1]
        body_abs = abs(closes.iloc[-1] - opens.iloc[-1])
        if d == 'LONG' and upper_wick > body_abs * 0.5:
            return None
        if d == 'SHORT' and lower_wick > body_abs * 0.5:
            return None

        r = rsi(closes).iloc[-1]
        if d == 'LONG' and r > 75:
            return None
        if d == 'SHORT' and r < 25:
            return None

        atr_v = atr(highs, lows, closes).iloc[-1]
        if pd.isna(atr_v) or atr_v <= 0:
            return None

        sl = self._calc_sl(df, d, price, atr_v, profile)

        tp1, tp2, tp3 = self._build_dynamic_tps_adaptive(
            df, price, sl, d, 'breakout', profile, atr_v)

        risk = abs(price - sl) / price * 100
        if risk > profile['max_risk_pct'] or risk < profile['min_risk_pct']:
            return None
        reward = abs(tp3 - price) / price * 100
        rr = reward / risk if risk > 0 else 0
        conf = self._confidence(vol, d, rr, body, 'breakout')
        if not df15.empty and len(df15) >= 50:
            t15 = detect_trend(df15['close'])
            if (d == 'LONG' and t15 == 'БЫЧИЙ') or (d == 'SHORT' and t15 == 'МЕДВЕЖИЙ'):
                conf += 5
        if conf < profile['min_confidence']:
            return None
        return {
            'direction': d, 'entry': round(price, 8),
            'stop_loss': round(sl, 8), 'take_profit1': round(tp1, 8),
            'take_profit2': round(tp2, 8), 'take_profit3': round(tp3, 8),
            'risk_pct': round(risk, 2), 'reward_pct': round(reward, 2),
            'rr_ratio': round(rr, 1), 'confidence': round(conf, 0),
            'strategy': 'breakout', 'timeframe': tf, 'rsi': round(r, 1),
            'reasons': [f'Пробой+retest, объём x{vol:.1f}'],
        }

    def _bounce(self, df, price, tf, profile, symbol):
        if len(df) < 40:
            return None
        closes, highs, lows = df['close'], df['high'], df['low']
        opens, vols = df['open'], df['volume']
        lb = min(40, len(df) - 3)
        res = highs.iloc[-lb:-2].max()
        sup = lows.iloc[-lb:-2].min()
        cc, co = closes.iloc[-1], opens.iloc[-1]

        dist_threshold = 3.0
        d = None
        if (cc - sup) / sup * 100 < dist_threshold and cc > co:
            d = 'LONG'
        elif (res - cc) / cc * 100 < dist_threshold and cc < co:
            d = 'SHORT'
        if not d:
            return None

        prev_open = opens.iloc[-2]
        prev_close = closes.iloc[-2]
        not_confirmed = False
        if d == 'LONG' and prev_close >= prev_open:
            not_confirmed = True
        if d == 'SHORT' and prev_close <= prev_open:
            not_confirmed = True

        body = abs(cc - co) / co * 100
        if body < profile['min_candle_impulse']:
            return None

        rng = highs.iloc[-1] - lows.iloc[-1]
        if rng > 0:
            if d == 'LONG' and (cc - lows.iloc[-1]) / rng < 0.45:
                return None
            if d == 'SHORT' and (highs.iloc[-1] - cc) / rng < 0.45:
                return None

        r = rsi(closes).iloc[-1]
        if d == 'LONG' and r > 70:
            return None
        if d == 'SHORT' and r < 30:
            return None

        atr_v = atr(highs, lows, closes).iloc[-1]
        if pd.isna(atr_v) or atr_v <= 0:
            return None

        sl = sup * 0.995 if d == 'LONG' else res * 1.005
        tp1, tp2, tp3 = self._build_dynamic_tps_adaptive(
            df, price, sl, d, 'bounce', profile, atr_v)

        risk = abs(price - sl) / price * 100
        if risk > profile['max_risk_pct'] or risk < profile['min_risk_pct']:
            return None
        reward = abs(tp3 - price) / price * 100
        rr = reward / risk if risk > 0 else 0
        vol = volume_surge(vols).iloc[-1]
        if pd.isna(vol):
            vol = 1.0
        conf = self._confidence(vol, d, rr, body, 'bounce')
        if not_confirmed:
            conf -= 5
        if conf < profile['min_confidence']:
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

    def _trend_pullback(self, df1h, df4h, price, tf, profile, symbol):
        if df1h.empty or len(df1h) < 50:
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
            if 0 < dist < 2.5:
                d = 'LONG'
        elif t1 == 'МЕДВЕЖИЙ':
            dist = (e20 - cc) / e20 * 100
            if 0 < dist < 2.5:
                d = 'SHORT'
        if not d:
            return None
        r = rsi(closes).iloc[-1]
        if d == 'LONG' and not (40 <= r <= 55):
            return None
        if d == 'SHORT' and not (45 <= r <= 60):
            return None
        _, _, hist = macd(closes)
        hist_norm = float(hist.iloc[-1]) / max(float(cc), 1e-9)
        if d == 'LONG' and hist_norm < -1e-4:
            return None
        if d == 'SHORT' and hist_norm > 1e-4:
            return None
        e50 = ema(closes, 50).iloc[-1]
        if d == 'LONG':
            sl = min(e50, lows.iloc[-3:].min()) * 0.995
        else:
            sl = max(e50, highs.iloc[-3:].max()) * 1.005

        atr_v = atr(highs, lows, closes).iloc[-1]
        if pd.isna(atr_v) or atr_v <= 0:
            atr_v = abs(price - sl)
        tp1, tp2, tp3 = self._build_dynamic_tps_adaptive(
            df1h, price, sl, d, 'trend', profile, atr_v)

        risk = abs(price - sl) / price * 100
        if risk > profile['max_risk_pct'] or risk < profile['min_risk_pct']:
            return None
        reward = abs(tp3 - price) / price * 100
        rr = reward / risk if risk > 0 else 0
        vol = volume_surge(vols).iloc[-1]
        if pd.isna(vol):
            vol = 1.0
        body = abs(float(closes.iloc[-1]) - float(df1h['open'].iloc[-1])) / \
               max(float(df1h['open'].iloc[-1]), 1e-9) * 100
        conf = self._confidence(vol, d, rr, body, 'trend')
        if t4 != 'НЕЙТРАЛЬНО':
            conf += 8
        if conf < profile['min_confidence']:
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

    def _range_trade(self, df15, price, tf, profile, symbol):
        if len(df15) < 50:
            return None
        closes = df15['close']
        highs = df15['high']
        lows = df15['low']
        opens = df15['open']
        vols = df15['volume']

        look = 40
        res = highs.iloc[-look:-1].max()
        sup = lows.iloc[-look:-1].min()
        rng_pct = (res - sup) / sup * 100
        if rng_pct < 3.0 or rng_pct > 15.0:
            return None

        cc = closes.iloc[-1]
        co = opens.iloc[-1]
        d = None
        if (cc - sup) / (res - sup) < 0.25 and cc > co:
            d = 'LONG'
        elif (res - cc) / (res - sup) < 0.25 and cc < co:
            d = 'SHORT'
        if not d:
            return None

        r = rsi(closes).iloc[-1]
        if d == 'LONG' and r > 45:
            return None
        if d == 'SHORT' and r < 55:
            return None

        atr_v = atr(highs, lows, closes).iloc[-1]
        if pd.isna(atr_v) or atr_v <= 0:
            return None

        sl = sup - atr_v * 0.5 if d == 'LONG' else res + atr_v * 0.5
        risk = abs(price - sl) / price * 100
        if risk > profile['max_risk_pct'] or risk < profile['min_risk_pct']:
            return None

        if d == 'LONG':
            tp1 = sup + (res - sup) * 0.4
            tp2 = sup + (res - sup) * 0.7
            tp3 = res
        else:
            tp1 = res - (res - sup) * 0.4
            tp2 = res - (res - sup) * 0.7
            tp3 = sup

        if d == 'LONG' and not (tp1 < tp2 < tp3):
            return None
        if d == 'SHORT' and not (tp1 > tp2 > tp3):
            return None

        reward = abs(tp3 - price) / price * 100
        rr = reward / risk if risk > 0 else 0
        if rr < profile['min_rr']:
            return None

        vol = volume_surge(vols).iloc[-1]
        if pd.isna(vol):
            vol = 1.0
        body = abs(cc - co) / co * 100
        conf = self._confidence(vol, d, rr, body, 'range_trade')
        if conf < profile['min_confidence']:
            return None

        return {
            'direction': d, 'entry': round(price, 8),
            'stop_loss': round(sl, 8), 'take_profit1': round(tp1, 8),
            'take_profit2': round(tp2, 8), 'take_profit3': round(tp3, 8),
            'risk_pct': round(risk, 2), 'reward_pct': round(reward, 2),
            'rr_ratio': round(rr, 1), 'confidence': round(conf, 0),
            'strategy': 'range_trade', 'timeframe': tf, 'rsi': round(r, 1),
            'reasons': [f'Боковик {rng_pct:.1f}%, отбой от границы'],
        }

    def _vwap_reversion(self, df15, price, tf, profile, symbol):
        if len(df15) < 50:
            return None
        closes = df15['close']
        highs = df15['high']
        lows = df15['low']
        opens = df15['open']
        vols = df15['volume']

        typical = (highs + lows + closes) / 3
        vwap = (typical * vols).rolling(20).sum() / vols.rolling(20).sum()
        if vwap.isna().iloc[-1]:
            return None
        vwap_val = vwap.iloc[-1]

        dev_pct = (price - vwap_val) / vwap_val * 100
        if symbol in MAJOR_SYMBOLS:
            threshold = 1.5
        elif is_meme_symbol(symbol):
            threshold = 5.0
        else:
            threshold = 3.0

        d = None
        if dev_pct < -threshold:
            d = 'LONG'
        elif dev_pct > threshold:
            d = 'SHORT'
        if not d:
            return None

        r = rsi(closes).iloc[-1]
        if d == 'LONG' and r > 40:
            return None
        if d == 'SHORT' and r < 60:
            return None

        atr_v = atr(highs, lows, closes).iloc[-1]
        if pd.isna(atr_v) or atr_v <= 0:
            return None

        sl = price - atr_v * 1.5 if d == 'LONG' else price + atr_v * 1.5
        risk = abs(price - sl) / price * 100
        if risk > profile['max_risk_pct'] or risk < profile['min_risk_pct']:
            return None

        if d == 'LONG':
            tp1 = vwap_val
            tp2 = vwap_val + (vwap_val - price) * 0.5
            tp3 = vwap_val + (vwap_val - price)
            tp1, tp2, tp3 = sorted([tp1, tp2, tp3])
        else:
            tp1 = vwap_val
            tp2 = vwap_val - (price - vwap_val) * 0.5
            tp3 = vwap_val - (price - vwap_val)
            tp1, tp2, tp3 = sorted([tp1, tp2, tp3], reverse=True)

        reward = abs(tp3 - price) / price * 100
        rr = reward / risk if risk > 0 else 0
        if rr < 1.5:
            return None

        vol = volume_surge(vols).iloc[-1]
        if pd.isna(vol):
            vol = 1.0
        body = abs(closes.iloc[-1] - opens.iloc[-1]) / opens.iloc[-1] * 100
        conf = self._confidence(vol, d, rr, body, 'vwap_reversion')
        if conf < profile['min_confidence']:
            return None

        return {
            'direction': d, 'entry': round(price, 8),
            'stop_loss': round(sl, 8), 'take_profit1': round(tp1, 8),
            'take_profit2': round(tp2, 8), 'take_profit3': round(tp3, 8),
            'risk_pct': round(risk, 2), 'reward_pct': round(reward, 2),
            'rr_ratio': round(rr, 1), 'confidence': round(conf, 0),
            'strategy': 'vwap_reversion', 'timeframe': tf, 'rsi': round(r, 1),
            'reasons': [f'Отклонение от VWAP {dev_pct:+.1f}%'],
        }

    def _liquidity_sweep(self, df15, price, tf, profile, symbol):
        if len(df15) < 50:
            return None
        closes = df15['close']
        highs = df15['high']
        lows = df15['low']
        opens = df15['open']
        vols = df15['volume']

        look = 20
        if len(df15) < look + 5:
            return None
        hi_prev = highs.iloc[-look-3:-3].max()
        lo_prev = lows.iloc[-look-3:-3].min()
        cc = closes.iloc[-1]
        co = opens.iloc[-1]

        d = None
        sweep_level = None
        recent_high = highs.iloc[-3:].max()
        recent_low = lows.iloc[-3:].min()
        if recent_high > hi_prev and cc < hi_prev:
            d = 'SHORT'
            sweep_level = recent_high
        elif recent_low < lo_prev and cc > lo_prev:
            d = 'LONG'
            sweep_level = recent_low
        if not d:
            return None

        body = abs(cc - co) / co * 100
        if body < 0.05:
            return None

        r = rsi(closes).iloc[-1]
        if d == 'LONG' and r > 50:
            return None
        if d == 'SHORT' and r < 50:
            return None

        atr_v = atr(highs, lows, closes).iloc[-1]
        if pd.isna(atr_v) or atr_v <= 0:
            return None

        if d == 'LONG':
            sl = sweep_level - atr_v * 0.5
        else:
            sl = sweep_level + atr_v * 0.5

        risk = abs(price - sl) / price * 100
        if risk > profile['max_risk_pct'] or risk < profile['min_risk_pct']:
            return None

        if d == 'LONG':
            tp1 = hi_prev * 0.98 if hi_prev > price else price + risk * 1.5
            tp2 = hi_prev
            tp3 = hi_prev * 1.02
        else:
            tp1 = lo_prev * 1.02 if lo_prev < price else price - risk * 1.5
            tp2 = lo_prev
            tp3 = lo_prev * 0.98

        if d == 'LONG':
            tp1, tp2, tp3 = sorted([tp1, tp2, tp3])
        else:
            tp1, tp2, tp3 = sorted([tp1, tp2, tp3], reverse=True)

        reward = abs(tp3 - price) / price * 100
        rr = reward / risk if risk > 0 else 0
        if rr < profile['min_rr']:
            return None

        vol = volume_surge(vols).iloc[-1]
        if pd.isna(vol):
            vol = 1.0
        conf = self._confidence(vol, d, rr, body, 'liquidity_sweep')
        if conf < profile['min_confidence'] - 5:
            return None

        return {
            'direction': d, 'entry': round(price, 8),
            'stop_loss': round(sl, 8), 'take_profit1': round(tp1, 8),
            'take_profit2': round(tp2, 8), 'take_profit3': round(tp3, 8),
            'risk_pct': round(risk, 2), 'reward_pct': round(reward, 2),
            'rr_ratio': round(rr, 1), 'confidence': round(conf, 0),
            'strategy': 'liquidity_sweep', 'timeframe': tf, 'rsi': round(r, 1),
            'reasons': [f'Liquidity sweep: уровень {sweep_level:.4f} снят'],
        }

    def _confidence(self, vol, d, rr, body, strategy='breakout'):
        c_vol = min(1.0, vol / 3.0)
        c_body = min(1.0, body / 1.0)
        c_rr = min(1.0, rr / 4.0)

        weights = {
            'breakout': {'vol': 0.50, 'rr': 0.25, 'body': 0.25},
            'bounce': {'vol': 0.35, 'rr': 0.30, 'body': 0.35},
            'trend': {'vol': 0.30, 'rr': 0.35, 'body': 0.35},
            'meme_momentum': {'vol': 0.50, 'rr': 0.20, 'body': 0.30},
            'pump_dump': {'vol': 0.55, 'rr': 0.15, 'body': 0.30},
            'range_trade': {'vol': 0.35, 'rr': 0.30, 'body': 0.35},
            'vwap_reversion': {'vol': 0.35, 'rr': 0.30, 'body': 0.35},
            'liquidity_sweep': {'vol': 0.45, 'rr': 0.25, 'body': 0.30},
        }.get(strategy, {'vol': 0.40, 'rr': 0.30, 'body': 0.30})

        score = (c_vol * weights['vol'] +
                 c_rr * weights['rr'] +
                 c_body * weights['body'])
        return min(95, max(30, 30 + score * 65))

    def _leverage(self, risk, conf, profile):
        if risk <= 0:
            return None
        max_safe = int(MAX_ACCOUNT_RISK_PCT / risk)
        if max_safe < 1:
            return None
        base = 15 if conf >= 85 else (12 if conf >= 75 else 10)
        return max(1, min(base, max_safe, profile['leverage_max']))

    def _est_time(self, strategy, risk):
        base = {'breakout': 180, 'bounce': 240, 'trend': 480,
                'meme_momentum': 120, 'pump_dump': 60,
                'range_trade': 240, 'vwap_reversion': 180,
                'liquidity_sweep': 240}.get(strategy, 240)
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


# ==================== ФИЛЬТРЫ ====================
def check_cvd_multitf(df5, df15, df1h, direction, confidence, reasons):
    statuses = {}
    for tf, df in [('5m', df5), ('15m', df15), ('1h', df1h)]:
        if not df.empty and len(df) >= 15:
            statuses[tf] = cvd_direction(df, direction, lookback=10)
    if not statuses:
        return confidence
    aligned = sum(1 for s in statuses.values() if s == 'aligned')
    against = sum(1 for s in statuses.values() if s == 'against')
    if aligned == 3:
        return confidence + 10
    if aligned == 2:
        return confidence + 5
    if against >= 2:
        return confidence - 3
    return confidence


def check_funding(symbol, direction, confidence, reasons, profile):
    fr = fetch_funding(symbol)
    if fr is None:
        return confidence
    if direction == 'LONG' and fr > profile['funding_max']:
        confidence -= 15
        if fr > profile['funding_max'] * 2:
            return -1
        return confidence
    if direction == 'SHORT' and fr < -profile['funding_max']:
        confidence -= 15
        if fr < -profile['funding_max'] * 2:
            return -1
        return confidence
    if direction == 'LONG' and fr > profile['funding_max'] * 0.6:
        confidence -= 5
    if direction == 'SHORT' and fr < -profile['funding_max'] * 0.6:
        confidence -= 5
    return confidence


def check_bollinger(df, direction, confidence, reasons, strategy='breakout'):
    if len(df) < 30:
        return confidence
    closes = df['close']
    upper, mid, lower, bw = bollinger(closes)
    bw_series = bw.dropna()
    if len(bw_series) < 20:
        return confidence
    price = closes.iloc[-1]
    pct = (bw_series < bw_series.iloc[-1]).mean()
    if pct < BB_SQUEEZE_PCT:
        if direction == 'LONG' and price > upper.iloc[-1]:
            return confidence + 8
        if direction == 'SHORT' and price < lower.iloc[-1]:
            return confidence + 8
    if strategy == 'bounce':
        if direction == 'LONG' and price > upper.iloc[-1] * 1.02:
            return confidence - 10
        if direction == 'SHORT' and price < lower.iloc[-1] * 0.98:
            return confidence - 10
    return confidence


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
    if pd.isna(avg) or avg <= 0:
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
        for ratio in (0.382, 0.5, 0.618):
            lvl = high - diff * ratio
            if abs(entry - lvl) / max(entry, 1e-9) < FIB_PROXIMITY:
                return confidence + 7
    else:
        for ratio in (0.382, 0.5, 0.618):
            lvl = low + diff * ratio
            if abs(entry - lvl) / max(entry, 1e-9) < FIB_PROXIMITY:
                return confidence + 7
    return confidence


def check_pullback_ratio(df, direction, confidence, reasons):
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


def check_rsi_divergence(df, direction, confidence, reasons):
    if len(df) < 30:
        return confidence
    closes = df['close'].values
    rsis = rsi(df['close']).values
    look = 20
    if len(closes) < 2 * look:
        return confidence
    if direction == 'LONG':
        recent_low_price = closes[-look:].min()
        recent_low_rsi = rsis[-look:].min()
        older_low_price = closes[-2 * look:-look].min()
        older_low_rsi = rsis[-2 * look:-look].min()
        if recent_low_price < older_low_price * 0.998 and recent_low_rsi > older_low_rsi + 2:
            return confidence + 10
    else:
        recent_high_price = closes[-look:].max()
        recent_high_rsi = rsis[-look:].max()
        older_high_price = closes[-2 * look:-look].max()
        older_high_rsi = rsis[-2 * look:-look].max()
        if recent_high_price > older_high_price * 1.002 and recent_high_rsi < older_high_rsi - 2:
            return confidence + 10
    return confidence


def check_chop_filter(df1h, df15, strategy, direction, regime):
    df = df1h if (df1h is not None and not df1h.empty and len(df1h) >= 30) else df15
    if df is None or df.empty or len(df) < 30:
        return True
    if strategy == 'breakout':
        try:
            a = adx(df['high'], df['low'], df['close']).iloc[-1]
            if pd.isna(a):
                return True
            if a < ADX_CHOP_THRESHOLD:
                return False
        except Exception:
            return True
    if strategy == 'bounce':
        t = detect_trend(df['close'])
        if t == 'БЫЧИЙ' and direction == 'SHORT':
            return False
        if t == 'МЕДВЕЖИЙ' and direction == 'LONG':
            return False
    return True


# ==================== NEWS BLACKOUT ====================
def _parse_iso(s):
    if not s:
        return None
    try:
        if isinstance(s, (int, float)):
            return datetime.fromtimestamp(float(s), tz=timezone.utc)
        s = str(s).strip()
        if s.isdigit():
            return datetime.fromtimestamp(int(s), tz=timezone.utc)
        if s.endswith('Z'):
            s = s[:-1] + '+00:00'
        dt = datetime.fromisoformat(s)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except Exception:
        return None


def get_active_news_events():
    try:
        now = msk_now()
        ws = now - timedelta(minutes=NEWS_WINDOW_BEFORE_MIN)
        we = now + timedelta(minutes=NEWS_WINDOW_AFTER_MIN)
        rows = db_all(
            "SELECT event_time, impact, currency, title FROM news_blackout "
            "WHERE impact = 'high' "
            "ORDER BY event_time"
        )
        active = []
        for r in rows:
            if not r or not isinstance(r, dict) or 'rows_affected' in r:
                continue
            ev_dt = _parse_iso(r.get('event_time'))
            if ev_dt is None:
                continue
            ev_utc = ev_dt.astimezone(timezone.utc)
            if not (ws.astimezone(timezone.utc) <= ev_utc <= we.astimezone(timezone.utc)):
                continue
            cur = str(r.get('currency') or '').strip().upper()
            if cur not in NEWS_CURRENCIES:
                continue
            active.append({
                'event_time': str(r.get('event_time')),
                'currency': cur,
                'title': str(r.get('title') or '')[:80],
            })
        return active
    except Exception as e:
        log_error('news_filter', e)
        return []


def is_news_blackout():
    try:
        active = get_active_news_events()
        if active:
            ev = active[0]
            logger.info(f'news_blackout: {ev["currency"]} «{ev["title"]}» @{ev["event_time"]}')
            return True
        return False
    except Exception as e:
        log_error('news_blackout', e)
        return False


def signal_caption(sig, premium=False):
    d = '📈 ЛОНГ' if sig['direction'] == 'LONG' else '📉 ШОРТ'
    badge = '💎 ПРЕМИУМ' if premium else '🆓 БЕСПЛАТНО'
    sname = {'breakout': 'ПРОБОЙ', 'bounce': 'ОТБОЙ',
             'trend': 'ТРЕНД', 'meme_momentum': 'МЕМ-ИМПУЛЬС',
             'pump_dump': 'ПАМП/ДАМП', 'range_trade': 'БОКОВИК',
             'vwap_reversion': 'VWAP-ВОЗВРАТ',
             'liquidity_sweep': 'ЛИКВИДНОСТЬ'}.get(sig['strategy'], '')
    e = sig['entry']
    tp1p = abs(sig['take_profit1'] - e) / e * 100
    tp2p = abs(sig['take_profit2'] - e) / e * 100
    tp3p = abs(sig['take_profit3'] - e) / e * 100
    reasons = ' | '.join(str(x) for x in sig.get('reasons', [])[:4])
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
    t += f"<b>⚠️ 40% TP1 → 35% TP2 → 25% TP3</b>\n"
    t += f"<i>После TP1 — стоп в безубыток. После TP2 — подтягивай стоп.</i>"
    return t


def signal_kb(sig):
    sym = sig['symbol']
    tv_sym = sym if sym.endswith('USDT') else f'{sym}USDT'
    interval = '5' if sig.get('strategy') in ('meme_momentum', 'pump_dump') else '15'
    return {'inline_keyboard': [[
        {'text': '📊 TradingView',
         'url': f'https://www.tradingview.com/chart/?symbol=BINANCE:{tv_sym}&interval={interval}'}
    ]]}


def deliver_signal(chat_id, sig, premium=False):
    path = None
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
        return tg_photo(chat_id, path, signal_caption(sig, premium), signal_kb(sig))
    except Exception as e:
        log_error('deliver', f'{sig["symbol"]}: {e}')
        return False
    finally:
        if path:
            try:
                os.remove(path)
            except Exception:
                pass
              # ==================== COMMANDS ====================
def main_menu(premium=False):
    first_row = [{'text': '🚀 СИГНАЛ'}]
    if premium:
        first_row.append({'text': '📊 СИГНАЛЫ'})
    return {'keyboard': [
        first_row,
        [{'text': '📋 МОИ СИГНАЛЫ'}, {'text': '📈 СТАТИСТИКА'}],
        [{'text': '💎 ПРЕМИУМ'}, {'text': 'ℹ️ О НАС'}],
        [{'text': '❓ ПОМОЩЬ'}],
    ], 'resize_keyboard': True}


def cmd_start(chat_id, first_name='', args=''):
    if not BOT_USERNAME:
        resolve_bot_username()
    try:
        db_run('UPDATE users SET auto_signals=1 WHERE user_id=? AND auto_signals=0', (chat_id,))
    except Exception:
        pass
    if args.startswith('ref_') and args[4:].isdigit():
        try:
            referrer = int(args[4:])
            apply_referral(chat_id, referrer)
        except Exception as e:
            log_error('start_ref', e)
    prem = is_premium(chat_id)
    used = free_used_today(chat_id)
    limit = '∞' if prem else str(FREE_SIGNALS_PER_DAY)
    ref_link = (f"https://t.me/{BOT_USERNAME}?start=ref_{chat_id}"
                if BOT_USERNAME else "(задайте BOT_USERNAME)")
    tg_send(chat_id,
            f"🦊 <b>TRADE CENTER</b>\n\n"
            f"Привет, <b>{first_name or 'трейдер'}</b>!\n\n"
            f"🎯 R:R 1:{MIN_RR}+ | Winrate 50-60%\n"
            f"⚡ Плечо: 5–25x\n"
            f"📊 Лимит: {used}/{limit}\n"
            f"🌙 Ночью (23:00–05:00) бот работает только с Premium\n\n"
            f"<b>Нажми СИГНАЛ для входа!</b>\n"
            f"💬 {SUPPORT_USERNAME}\n\n"
            f"🔗 <b>Твоя реф. ссылка:</b>\n<code>{ref_link}</code>\n"
            f"<i>За каждого друга +{REFERRAL_BONUS_DAYS} день премиума</i>",
            main_menu(prem))


def cmd_about(chat_id):
    text = (
        "🦊 <b>TRADE CENTER</b>\n"
        "───────────────────────\n\n"
        "<b>О нас</b>\n"
        "Trade Center — закрытый бот для торговли на фьючерсах. "
        "Не гадаем на свечах, не слушаем новости. Просто ищем точки входа там, где риск оправдан.\n\n"
        "Каждый сигнал — с чётким стопом и тремя целями. "
        "Если сетапа нет, сигнала не будет. "
        "Статистика открыта, убытки не прячем.\n\n"
        "Ночью бот работает только с Premium-доступом.\n\n"
        f"💬 Поддержка: {SUPPORT_USERNAME}\n"
        "───────────────────────"
    )
    kb = {'inline_keyboard': [[
        {'text': '💎 ПОДКЛЮЧИТЬ ПРЕМИУМ',
         'url': f'https://t.me/{SUPPORT_USERNAME.replace("@", "")}'},
        {'text': '📊 СТАТИСТИКА', 'callback_data': 'stats'}
    ]]}
    tg_send(chat_id, text, kb)


def _pick_diverse_sample(symbols, tickers, n=25):
    try:
        cutoff = time.time() - 900
        rows = db_all(
            "SELECT symbol, direction FROM cooldowns WHERE last_time > ?",
            (cutoff,)
        )
        active_cd = set()
        for r in rows:
            if not isinstance(r, dict) or 'rows_affected' in r:
                continue
            active_cd.add((r.get('symbol'), r.get('direction')))
    except Exception:
        active_cd = set()

    available = [s for s in symbols
                 if (s, 'LONG') not in active_cd or (s, 'SHORT') not in active_cd]
    if not available:
        return []
    sorted_syms = sorted(available,
                         key=lambda s: tickers.get(s, {}).get('volume', 0),
                         reverse=True)
    seen_groups = {}
    out = []
    for s in sorted_syms:
        g = get_correlation_group(s) or s
        if seen_groups.get(g, 0) >= 3:
            continue
        seen_groups[g] = seen_groups.get(g, 0) + 1
        out.append(s)
        if len(out) >= n:
            return out
    chosen = set(out)
    for s in sorted_syms:
        if s in chosen:
            continue
        out.append(s)
        if len(out) >= n:
            break
    return out


def cmd_signal(chat_id):
    prem = is_premium(chat_id)
    if not check_user_signal_cooldown(chat_id):
        tg_send(chat_id, '⏳ Подожди немного перед следующим запросом.', main_menu(prem))
        return
    if rate_limiter.is_globally_blocked():
        left = rate_limiter.status().get('blocked_sec_left', 0)
        tg_send(chat_id,
                f"⏳ Binance временно ограничил запросы (осталось ~{left//60}м). "
                f"Попробуй позже.",
                main_menu(prem))
        return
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
                f"💎 Премиум: {SUPPORT_USERNAME}", main_menu(prem))
        return
    tg_send(chat_id, '🔍 Ищу сигнал...')
    symbols = scanner.symbols
    tickers = fetch_all_tickers_24h()
    sample = _pick_diverse_sample(symbols, tickers, n=25)
    if not sample:
        tg_send(chat_id,
                '❌ Все пары в кулдауне. Попробуй через 15 минут.',
                main_menu(prem))
        return
    found = []
    ex = ThreadPoolExecutor(max_workers=2)
    try:
        futs = {ex.submit(scanner._one, sym): sym for sym in sample}
        try:
            for f in as_completed(futs):
                if _stop_event.is_set():
                    break
                try:
                    r = f.result()
                    if r:
                        found.append(r)
                        break
                except Exception:
                    pass
        finally:
            ex.shutdown(wait=False, cancel_futures=True)
    finally:
        pass
    if not found:
        tg_send(chat_id, '❌ Нет сигналов. Попробуй через минуту.', main_menu(prem))
        return
    sig = found[0]
    with _broadcast_lock:
        if not check_cooldown(sig['symbol'], sig['direction']):
            tg_send(chat_id, '❌ Нет сигналов. Попробуй через минуту.', main_menu(prem))
            return
        if not _check_correlation_unlocked(sig['symbol'], sig['direction']):
            tg_send(chat_id, '❌ Нет сигналов. Попробуй через минуту.', main_menu(prem))
            return
        signal_id = save_signal(sig)
        if not signal_id:
            tg_send(chat_id, '❌ Ошибка сохранения. Попробуй позже.', main_menu(prem))
            return
        set_cooldown(sig['symbol'], sig['direction'])
    ok = deliver_signal(chat_id, sig, prem)
    if ok:
        if not prem:
            try_use_signal(chat_id)
        mark_sent(chat_id, signal_id)
    else:
        deactivate_signal(signal_id)
        clear_cooldown(sig['symbol'], sig['direction'])
        tg_send(chat_id, '❌ Не удалось отправить. Попробуй через минуту.', main_menu(prem))


def _fmt_active_row(s, tickers=None):
    sym = s.get('symbol') or '?'
    d = s.get('direction') or '?'
    entry = float(s.get('entry') or 0)
    if entry <= 0:
        return f"⚪ <b>#{sym}</b> {d} | битые данные\n\n"
    if tickers is None:
        tickers = fetch_all_tickers_24h()
    p = tickers.get(sym, {}).get('price', 0) or entry
    if p == entry:
        return (f"⚪ <b>#{sym}</b> {d}\n"
                f"  Вход {ChartGenerator._fmt(entry)} (цена н/д)\n\n")
    pnl = ((p - entry) / entry * 100 if d == 'LONG'
           else (entry - p) / entry * 100)
    e = '🟢' if pnl > 0.5 else ('🔴' if pnl < -0.5 else '⚪')
    return (f"{e} <b>#{sym}</b> {d} | PnL {pnl:+.1f}%\n"
            f"  Вход {ChartGenerator._fmt(entry)} → {ChartGenerator._fmt(p)}\n\n")


def _valid_row(s):
    return isinstance(s, dict) and 'rows_affected' not in s


def cmd_active(chat_id):
    prem = is_premium(chat_id)
    if prem:
        rows = db_all(
            "SELECT DISTINCT id, symbol, direction, entry, stop_loss, tp1, tp2, tp3, "
            "created_at, expires_at, strategy, confidence, leverage "
            "FROM active_signals WHERE is_active=1 "
            "ORDER BY created_at DESC LIMIT 10"
        )
    else:
        rows = db_all(
            "SELECT DISTINCT a.id, a.symbol, a.direction, a.entry, a.stop_loss, "
            "a.tp1, a.tp2, a.tp3, a.created_at, a.expires_at, "
            "a.strategy, a.confidence, a.leverage "
            "FROM active_signals a "
            "JOIN sent_signals s ON a.id = s.signal_id "
            "WHERE a.is_active = 1 AND s.user_id = ? "
            "ORDER BY a.created_at DESC LIMIT 10",
            (chat_id,)
        )
    rows = [r for r in rows if _valid_row(r)]
    if not rows:
        tg_send(chat_id, '📊 Нет активных сигналов', main_menu(prem))
        return
    tickers = fetch_all_tickers_24h()
    msg = f'<b>📊 АКТИВНЫЕ ({len(rows)})</b>\n\n'
    for s in rows:
        line = _fmt_active_row(s, tickers)
        if line:
            msg += line
    tg_send(chat_id, msg[:4000], main_menu(prem))


def cmd_my_signals(chat_id):
    prem = is_premium(chat_id)
    rows = db_all(
        "SELECT DISTINCT a.id, a.symbol, a.direction, a.entry, a.stop_loss, "
        "a.tp1, a.tp2, a.tp3, a.created_at, a.expires_at, "
        "a.strategy, a.confidence, a.leverage "
        "FROM active_signals a "
        "JOIN sent_signals s ON a.id = s.signal_id "
        "WHERE s.user_id = ? AND a.is_active = 1 "
        "ORDER BY a.created_at DESC LIMIT 10",
        (chat_id,)
    )
    rows = [r for r in rows if _valid_row(r)]
    if not rows:
        tg_send(chat_id, '📋 У вас нет активных сигналов.', main_menu(prem))
        return
    tickers = fetch_all_tickers_24h()
    msg = f'<b>📋 МОИ АКТИВНЫЕ ({len(rows)})</b>\n\n'
    for s in rows:
        line = _fmt_active_row(s, tickers)
        if line:
            msg += line
    tg_send(chat_id, msg[:4000], main_menu(prem))


def cmd_history(chat_id):
    prem = is_premium(chat_id)
    rows = db_all(
        "SELECT a.id, a.symbol, a.direction, a.entry, a.result, a.pnl_pct, "
        "a.created_at, a.closed_at, a.strategy "
        "FROM active_signals a "
        "JOIN sent_signals s ON a.id = s.signal_id "
        "WHERE s.user_id = ? AND a.is_active = 0 AND a.closed_at IS NOT NULL "
        "ORDER BY a.closed_at DESC LIMIT 15",
        (chat_id,)
    )
    rows = [r for r in rows if _valid_row(r)]
    if not rows:
        tg_send(chat_id, '📜 История пуста', main_menu(prem))
        return
    msg = f'<b>📜 ИСТОРИЯ ({len(rows)})</b>\n\n'
    for r in rows:
        result = r.get('result') or '?'
        emoji = '🟢' if result in ('tp1', 'tp2', 'tp3') else ('🔴' if result == 'sl' else '⚪')
        pnl = float(r.get('pnl_pct') or 0)
        d = 'L' if r.get('direction') == 'LONG' else 'S'
        date = str(r.get('closed_at') or '')[:16].replace('T', ' ')
        msg += (f"{emoji} <b>#{r.get('symbol')}</b> {d} {result.upper()} "
                f"<b>{pnl:+.2f}%</b>\n"
                f"  {date}\n\n")
    tg_send(chat_id, msg[:4000], main_menu(prem))


def cmd_stats(chat_id):
    prem = is_premium(chat_id)
    rows = db_all(
        "SELECT result FROM signal_history WHERE closed_at > ?",
        ((msk_now() - timedelta(days=30)).isoformat(),)
    )
    rows = [r for r in rows if _valid_row(r)]
    wins = sum(1 for r in rows if r.get('result') in ('tp1', 'tp2', 'tp3'))
    losses = sum(1 for r in rows if r.get('result') == 'sl')
    total = wins + losses
    wr = wins / total * 100 if total else 0
    tg_send(chat_id,
            f"📈 <b>СТАТИСТИКА (30 дней)</b>\n\n"
            f"🏆 Побед: {wins} | ❌ Поражений: {losses}\n"
            f"📊 Win Rate: {wr:.1f}%\n"
            f"🎯 Сегодня: {free_used_today(chat_id)}/"
            f"{'∞' if prem else FREE_SIGNALS_PER_DAY}",
            main_menu(prem))


def cmd_stats_today(chat_id):
    prem = is_premium(chat_id)
    today_start = msk_now().replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
    rows = db_all(
        "SELECT result, pnl_pct FROM signal_history WHERE closed_at > ?",
        (today_start,)
    )
    rows = [r for r in rows if _valid_row(r)]
    wins = sum(1 for r in rows if r.get('result') in ('tp1', 'tp2', 'tp3'))
    losses = sum(1 for r in rows if r.get('result') == 'sl')
    expired = sum(1 for r in rows if r.get('result') == 'expired')
    total = wins + losses
    wr = wins / total * 100 if total else 0
    total_pnl = sum(float(r.get('pnl_pct') or 0) for r in rows)
    tg_send(chat_id,
            f"📅 <b>СЕГОДНЯ</b>\n"
            f"────────\n"
            f"🏆 W: {wins} | ❌ L: {losses} | ⏰ E: {expired}\n"
            f"📊 WR: {wr:.1f}%\n"
            f"💰 PnL: <b>{total_pnl:+.2f}%</b>",
            main_menu(prem))


def cmd_symbol(chat_id, arg):
    sym = arg.strip().upper()
    if not sym:
        tg_send(chat_id, "❌ Формат: /symbol BTCUSDT", main_menu(True))
        return
    k15 = kline_ws.get_klines(sym, '15m', 100)
    if not k15:
        tg_send(chat_id, f"❌ Нет данных для {sym}", main_menu(True))
        return
    df = klines_to_df(k15)
    price = float(df['close'].iloc[-1])
    r = rsi(df['close']).iloc[-1]
    atr_v = atr(df['high'], df['low'], df['close']).iloc[-1]
    atr_pct = atr_v / price * 100
    cvd_status = cvd_direction(df, 'LONG', lookback=10)
    funding = fetch_funding(sym)
    oi_change = fetch_oi_change(sym)
    profile = get_profile_name(sym)
    trend = detect_trend(df['close'])
    d24 = fetch_24h(sym)
    vol_24h = d24['volume']
    change_24h = d24['change']
    msg = (f"📊 <b>{sym}</b> ({profile})\n"
           f"───────────────────────\n"
           f"💰 Цена: <b>{ChartGenerator._fmt(price)}</b>\n"
           f"📈 24ч: <b>{change_24h:+.2f}%</b>\n"
           f"📊 Объём 24ч: ${vol_24h:,.0f}\n"
           f"📉 Тренд: <b>{trend}</b>\n\n"
           f"<b>Индикаторы:</b>\n"
           f"  RSI(15m): <b>{r:.1f}</b>\n"
           f"  ATR(15m): <b>{atr_pct:.2f}%</b>\n"
           f"  CVD: <b>{cvd_status}</b>\n")
    if funding is not None:
        msg += f"  Funding: <b>{funding:+.4f}%</b>\n"
    else:
        msg += f"  Funding: <i>н/д</i>\n"
    if oi_change is not None:
        msg += f"  OI 5m: <b>{oi_change:+.2f}%</b>\n"
    else:
        msg += f"  OI 5m: <i>н/д</i>\n"
    tg_send(chat_id, msg[:3900], main_menu(True))


def cmd_market(chat_id):
    msg = "🌍 <b>ОБЗОР РЫНКА</b>\n"
    msg += "───────────────────────\n"
    k_btc = kline_ws.get_klines_with_fallback('BTCUSDT', '1h', 50)
    if k_btc:
        df_btc = klines_to_df(k_btc)
        price = float(df_btc['close'].iloc[-1])
        trend = detect_trend(df_btc['close'])
        r = rsi(df_btc['close']).iloc[-1]
        msg += f"<b>BTC:</b> {ChartGenerator._fmt(price)} | {trend} | RSI {r:.0f}\n"
        f_btc = fetch_funding('BTCUSDT')
        if f_btc is not None:
            msg += f"  Funding: {f_btc:+.4f}%\n"
        oi = fetch_oi_change('BTCUSDT')
        if oi is not None:
            msg += f"  OI 5m: {oi:+.2f}%\n"
    k_eth = kline_ws.get_klines_with_fallback('ETHUSDT', '1h', 50)
    if k_eth:
        df_eth = klines_to_df(k_eth)
        price = float(df_eth['close'].iloc[-1])
        trend = detect_trend(df_eth['close'])
        r = rsi(df_eth['close']).iloc[-1]
        msg += f"\n<b>ETH:</b> {ChartGenerator._fmt(price)} | {trend} | RSI {r:.0f}\n"
    k1h = kline_ws.get_klines_with_fallback('BTCUSDT', '1h', 50)
    k4h = kline_ws.get_klines('BTCUSDT', '4h', 50)
    if k1h and k4h:
        regime = market_regime(klines_to_df(k1h), klines_to_df(k4h))
        tq = get_time_quality()
        msg += f"\n<b>Рынок:</b> {regime}\n"
        msg += f"<b>Время:</b> {tq}\n"
        msg += f"<b>Интервал:</b> {get_scan_interval()}с\n"
    active = _count(db_one(
        'SELECT COUNT(*) AS c FROM active_signals WHERE is_active=1'), 'c')
    msg += f"\n<b>Активных сигналов:</b> {active}\n"
    tg_send(chat_id, msg[:3900], main_menu(True))


def cmd_filters(chat_id):
    msg = "⚙️ <b>ФИЛЬТРЫ И НАСТРОЙКИ</b>\n"
    msg += "───────────────────────\n"
    msg += f"<b>Глобальные:</b>\n"
    msg += f"  MIN_RR: 1:{MIN_RR}\n"
    msg += f"  MAX_ACCOUNT_RISK: {MAX_ACCOUNT_RISK_PCT}%\n"
    msg += f"  SIGNAL_TTL: {SIGNAL_TTL_HOURS}ч\n"
    msg += f"  NIGHT: {NIGHT_START_HOUR}:00-{NIGHT_END_HOUR}:00 МСК\n"
    msg += f"  FREE_SIGNALS/DAY: {FREE_SIGNALS_PER_DAY}\n\n"
    msg += f"<b>Профили:</b>\n"
    for name, prof in [('MAJOR', PROFILE_MAJOR), ('ALT', PROFILE_ALT),
                       ('MEME', PROFILE_MEME), ('SCALP', PROFILE_SCALP)]:
        msg += (f"  <b>{name}:</b>\n"
                f"    volume: ${prof['min_volume_24h']:,}\n"
                f"    risk: {prof['min_risk_pct']}-{prof['max_risk_pct']}%\n"
                f"    rr: 1:{prof['min_rr']}\n"
                f"    vol_surge: {prof['min_volume_surge']}x\n"
                f"    impulse: {prof['min_candle_impulse']}%\n"
                f"    conf: {prof['min_confidence']}%\n"
                f"    ttl: {prof['ttl_hours']}ч\n"
                f"    lev_max: {prof['leverage_max']}x\n")
    msg += f"\n<b>Rate limiter:</b>\n"
    msg += f"  MAX_WEIGHT: {BinanceRateLimiter.MAX_WEIGHT}\n"
    msg += f"  SAFE_MARGIN: {BinanceRateLimiter.SAFE_MARGIN}\n"
    msg += f"  INTERVAL: {BinanceRateLimiter.MIN_INTERVAL_BASE}с\n"
    tg_send(chat_id, msg[:3900], main_menu(True))


def cmd_interval(chat_id):
    h = msk_now().hour
    interval = get_scan_interval()
    phase = 'день' if 10 <= h < 22 else 'ночь'
    tg_send(chat_id,
            f"⏱ <b>ИНТЕРВАЛ СКАНА</b>\n"
            f"────────\n"
            f"Текущий: <b>{interval}с</b> ({interval//60}м)\n"
            f"Фаза: {phase}\n"
            f"Время МСК: {h}:00\n\n"
            f"<b>Расписание:</b>\n"
            f"• 10:00-22:00 → 300с (5м)\n"
            f"• 22:00-10:00 → 1800с (30м)",
            main_menu(True))


def cmd_vp(chat_id, arg):
    sym = arg.strip().upper()
    if not sym:
        tg_send(chat_id, "❌ Формат: /vp BTCUSDT", main_menu(True))
        return
    k15 = kline_ws.get_klines(sym, '15m', 100)
    if not k15:
        tg_send(chat_id, f"❌ Нет данных для {sym}", main_menu(True))
        return
    df = klines_to_df(k15)
    vp = volume_profile(df)
    if not vp:
        tg_send(chat_id, f"❌ VP недоступен для {sym}", main_menu(True))
        return
    price = float(df['close'].iloc[-1])
    msg = (f"📊 <b>{sym} VOLUME PROFILE</b>\n"
           f"───────────────────────\n"
           f"💰 Цена: <b>{ChartGenerator._fmt(price)}</b>\n\n"
           f"<b>Ключевые уровни:</b>\n"
           f"  POC: <b>{ChartGenerator._fmt(vp['poc'])}</b>\n"
           f"  VAH: <b>{ChartGenerator._fmt(vp['vah'])}</b>\n"
           f"  VAL: <b>{ChartGenerator._fmt(vp['val'])}</b>\n\n")
    if vp['hvn']:
        msg += "<b>HVN (высокий объём):</b>\n"
        for lvl in vp['hvn']:
            msg += f"  • {ChartGenerator._fmt(lvl)}\n"
    if vp['lvn']:
        msg += "<b>LVN (низкий объём):</b>\n"
        for lvl in vp['lvn']:
            msg += f"  • {ChartGenerator._fmt(lvl)}\n"
    tg_send(chat_id, msg[:3900], main_menu(True))


def cmd_liq(chat_id, arg):
    sym = arg.strip().upper()
    if not sym:
        tg_send(chat_id, "❌ Формат: /liq BTCUSDT", main_menu(True))
        return
    stats = get_liquidation_stats(sym)
    if not stats:
        tg_send(chat_id,
                f"💧 <b>{sym} ЛИКВИДАЦИИ</b>\n"
                f"────────\n"
                f"Нет данных за последние 5м.\n"
                f"<i>Возможно, ликвидаций не было или WS не подключён.</i>",
                main_menu(True))
        return
    msg = (f"💧 <b>{sym} ЛИКВИДАЦИИ (5м)</b>\n"
           f"───────────────────────\n"
           f"Всего: <b>${stats['total_usd']:,.0f}</b>\n"
           f"Событий: <b>{stats['count']}</b>\n\n"
           f"🟢 Лонги: ${stats['long_usd']:,.0f} ({stats['long_pct']:.1f}%)\n"
           f"🔴 Шорты: ${stats['short_usd']:,.0f} ({stats['short_pct']:.1f}%)\n\n")
    if stats['short_pct'] > 70:
        msg += "⚡ <b>Шорт-сквиз</b> — много шортов ликвидировано\n"
    elif stats['long_pct'] > 70:
        msg += "⚡ <b>Лонг-сквиз</b> — много лонгов ликвидировано\n"
    tg_send(chat_id, msg[:3900], main_menu(True))


def cmd_premium(chat_id):
    prem = is_premium(chat_id)
    if prem:
        u = db_one('SELECT premium_until FROM users WHERE user_id=?', (chat_id,))
        until_str = str((u or {}).get('premium_until') or '')[:10] or '—'
        try:
            until_dt = datetime.fromisoformat(str(u['premium_until']))
            days_left = max(0, (until_dt - msk_now()).days)
            extra = f" (осталось ~{days_left} дн.)"
        except Exception:
            extra = ''
        tg_send(chat_id,
                f"💎 <b>ПРЕМИУМ АКТИВЕН</b>\nДо: {until_str}{extra}",
                main_menu(prem))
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
    prem = is_premium(chat_id)
    tg_send(chat_id,
            f"<b>❓ ПОМОЩЬ</b>\n\n"
            f"🎯 R:R: 1:{MIN_RR}+ | Winrate 50-60%\n"
            f"⚡ Плечо: 5–25x\n"
            f"🌙 Ночью (23:00–05:00) бесплатные сигналы не приходят\n\n"
            f"🚀 СИГНАЛ — получить сигнал\n"
            f"📊 СИГНАЛЫ — все активные (премиум)\n"
            f"📋 МОИ СИГНАЛЫ — только ваши\n"
            f"📜 ИСТОРИЯ — закрытые сигналы\n"
            f"📈 СТАТИСТИКА — результаты\n"
            f"📅 СЕГОДНЯ — статистика за день\n"
            f"💎 ПРЕМИУМ — безлимит 24/7\n"
            f"ℹ️ О НАС — информация о проекте\n\n"
            f"💬 {SUPPORT_USERNAME}",
            main_menu(prem))


# ==================== ADMIN ====================
def cmd_admin(chat_id):
    users = _count(db_one('SELECT COUNT(*) AS c FROM users'), 'c')
    premium = _count(db_one(
        "SELECT COUNT(*) AS c FROM users WHERE premium_until > ?",
        (msk_now().isoformat(),)), 'c')
    active = _count(db_one(
        'SELECT COUNT(*) AS c FROM active_signals WHERE is_active=1'), 'c')
    wins = _count(db_one(
        "SELECT COUNT(*) AS c FROM signal_history "
        "WHERE result IN ('tp1','tp2','tp3')"), 'c')
    losses = _count(db_one(
        "SELECT COUNT(*) AS c FROM signal_history WHERE result='sl'"), 'c')
    auto_cnt = _count(db_one(
        "SELECT COUNT(*) AS c FROM users WHERE auto_signals=1"), 'c')
    liq_status = '🟢 ON' if LIQ_WS_ENABLED else '🔴 OFF'
    tg_send(chat_id,
            f"🔧 <b>АДМИН-ПАНЕЛЬ</b>\n"
            f"───────────────────────\n"
            f"👥 Пользователей: <b>{users}</b>\n"
            f"🔔 С автосигналами: <b>{auto_cnt}</b>\n"
            f"💎 Премиум: <b>{premium}</b>\n"
            f"📡 Активных: <b>{active}</b>\n"
            f"🏆 W/L: <b>{wins}/{losses}</b>\n"
            f"📊 Монет: <b>{len(get_symbols())}</b>\n"
            f"💧 Liq WS: {liq_status}\n\n"
            f"<b>🆕 v16:</b>\n"
            f"/set_conf N /set_ttl N /set_rr X /set_min_vol N\n"
            f"/toggle_strategy NAME /toggle_symbol SYM\n"
            f"/regime SYM /test_strategy SYM\n"
            f"/scan_stats /near_miss /wr_by_hour\n\n"
            f"<b>📜 Основные:</b>\n"
            f"/errors /diag /coins /addcoin /delcoin\n"
            f"/broadcast /broadcast_premium\n"
            f"/give /giveuser /refinfo\n\n"
            f"<b>🆕 v15:</b>\n"
            f"/vp SYMBOL /liq SYMBOL\n\n"
            f"<b>🆕 v14:</b>\n"
            f"/symbol /market /filters /interval\n\n"
            f"<b>🆕 v13:</b>\n"
            f"/cvd /atr_check /rsi /weight /rejects /scan_now\n\n"
            f"<b>🆕 v12:</b>\n"
            f"/status /users /signal_stats /top /bancheck /force_scan\n"
            f"/delete_signal /reload_symbols /clear_cache /profile /calibrate",
            main_menu(True))


def cmd_profile(chat_id, arg):
    sym = arg.strip().upper()
    if not sym:
        tg_send(chat_id, "❌ Формат: /profile BTCUSDT", main_menu(True))
        return
    profile = get_coin_profile(sym)
    name = get_profile_name(sym)
    in_set = '✅ в MEME_SYMBOLS' if sym in MEME_SYMBOLS else (
        '🔍 по паттерну' if is_meme_symbol(sym) else '—')
    tg_send(chat_id,
            f"🔍 <b>ПРОФИЛЬ: {sym}</b>\n"
            f"Тип: <b>{name}</b> ({in_set})\n"
            f"───────────────────────\n"
            f"Мин. объём 24ч: ${profile['min_volume_24h']:,}\n"
            f"Риск: {profile['min_risk_pct']}–{profile['max_risk_pct']}%\n"
            f"Мин. R:R: 1:{profile['min_rr']}\n"
            f"Мин. всплеск объёма: {profile['min_volume_surge']}x\n"
            f"Мин. тело свечи: {profile['min_candle_impulse']}%\n"
            f"Мин. confidence: {profile['min_confidence']}%\n"
            f"TTL: {profile['ttl_hours']}ч\n"
            f"Макс. плечо: {profile['leverage_max']}x\n"
            f"Funding max: {profile['funding_max']}%",
            main_menu(True))


def cmd_calibrate(chat_id):
    rows = db_all(
        "SELECT confidence, result FROM signal_history "
        "WHERE closed_at > ? AND confidence IS NOT NULL",
        ((msk_now() - timedelta(days=30)).isoformat(),)
    )
    rows = [r for r in rows if _valid_row(r)]
    if not rows:
        tg_send(chat_id, "📊 Нет данных для калибровки", main_menu(True))
        return
    buckets = {}
    for r in rows:
        c = float(r.get('confidence') or 0)
        b = int(c // 5) * 5
        if b not in buckets:
            buckets[b] = {'w': 0, 'l': 0, 'e': 0}
        if r.get('result') in ('tp1', 'tp2', 'tp3'):
            buckets[b]['w'] += 1
        elif r.get('result') == 'sl':
            buckets[b]['l'] += 1
        elif r.get('result') == 'expired':
            buckets[b]['e'] += 1
    msg = "📊 <b>КАЛИБРОВКА CONFIDENCE (30д)</b>\n"
    msg += "───────────────────────\n"
    for b in sorted(buckets):
        d = buckets[b]
        t = d['w'] + d['l']
        wr = d['w'] / t * 100 if t else 0
        msg += f"  {b}-{b+5}: W{d['w']} L{d['l']} E{d['e']} → WR <b>{wr:.0f}%</b>\n"
    msg += "\n<i>Если WR < 40% на бакете — подними min_confidence выше.</i>"
    tg_send(chat_id, msg, main_menu(True))


def cmd_cvd(chat_id, arg):
    sym = arg.strip().upper()
    if not sym:
        tg_send(chat_id, "❌ Формат: /cvd BTCUSDT", main_menu(True))
        return
    k15 = kline_ws.get_klines(sym, '15m', 100)
    if not k15:
        tg_send(chat_id, f"❌ Нет данных для {sym}", main_menu(True))
        return
    df = klines_to_df(k15)
    cvd = cvd_series(df)
    if cvd is None:
        tg_send(chat_id, f"❌ CVD недоступен", main_menu(True))
        return
    recent = cvd.iloc[-10:]
    delta = recent.iloc[-1] - recent.iloc[0]
    total = float(df['volume'].iloc[-10:].sum())
    buy_total = float(df['taker_buy'].iloc[-10:].sum())
    buy_pct = buy_total / total * 100 if total > 0 else 50
    direction = 'LONG' if delta > 0 else ('SHORT' if delta < 0 else 'нейтр')
    msg = (f"📊 <b>{sym} CVD (10 свечей)</b>\n"
           f"───────────────────────\n"
           f"Δ CVD: <b>{delta:+.2f}</b>\n"
           f"Поток: <b>{direction}</b>\n"
           f"Покупатели: {buy_pct:.1f}% | Продавцы: {100-buy_pct:.1f}%\n"
           f"Объём: ${total:,.0f}")
    tg_send(chat_id, msg[:3900], main_menu(True))


def cmd_atr_check(chat_id, arg):
    sym = arg.strip().upper()
    if not sym:
        tg_send(chat_id, "❌ Формат: /atr_check BTCUSDT", main_menu(True))
        return
    k15 = kline_ws.get_klines(sym, '15m', 50)
    if not k15:
        tg_send(chat_id, f"❌ Нет данных для {sym}", main_menu(True))
        return
    df = klines_to_df(k15)
    a = atr(df['high'], df['low'], df['close']).iloc[-1]
    price = df['close'].iloc[-1]
    atr_pct = a / price * 100
    if is_meme_symbol(sym):
        min_atr = 0.4
        prof = 'MEME'
    elif sym in MAJOR_SYMBOLS:
        min_atr = 0.15
        prof = 'MAJOR'
    else:
        min_atr = 0.25
        prof = 'ALT'
    ok = '✅' if atr_pct >= min_atr else '❌'
    tg_send(chat_id,
            f"📊 <b>{sym}</b> ({prof})\n"
            f"────────\n"
            f"ATR(15m): <b>{atr_pct:.2f}%</b>\n"
            f"Минимум: <b>{min_atr}%</b>\n"
            f"Статус: {ok}",
            main_menu(True))


def cmd_rsi(chat_id, arg):
    sym = arg.strip().upper()
    if not sym:
        tg_send(chat_id, "❌ Формат: /rsi BTCUSDT", main_menu(True))
        return
    k15 = kline_ws.get_klines(sym, '15m', 100)
    if not k15:
        tg_send(chat_id, f"❌ Нет данных для {sym}", main_menu(True))
        return
    df = klines_to_df(k15)
    r = rsi(df['close']).iloc[-1]
    r_series = rsi(df['close'])
    r_min = r_series.iloc[-20:].min()
    r_max = r_series.iloc[-20:].max()
    closes = df['close'].values
    rsis = r_series.values
    look = 20
    div = '—'
    if len(closes) >= 2 * look:
        if closes[-look:].min() < closes[-2 * look:-look].min() * 0.998 and \
           rsis[-look:].min() > rsis[-2 * look:-look].min() + 2:
            div = '🟢 бычья'
        elif closes[-look:].max() > closes[-2 * look:-look].max() * 1.002 and \
             rsis[-look:].max() < rsis[-2 * look:-look].max() - 2:
            div = '🔴 медвежья'
    tg_send(chat_id,
            f"📊 <b>{sym} RSI(15m)</b>\n"
            f"────────\n"
            f"Текущий: <b>{r:.1f}</b>\n"
            f"20 свечей: min {r_min:.1f} / max {r_max:.1f}\n"
            f"Дивергенция: {div}",
            main_menu(True))


def cmd_weight(chat_id):
    rl = rate_limiter.status()
    blocked = rate_limiter.is_globally_blocked()
    msg = (f"📊 <b>RATE LIMITER</b>\n"
           f"───────────────────────\n"
           f"Вес: <b>{rl['weight']}/{rl['max_weight']}</b>\n"
           f"Интервал: <b>{rl['min_interval']}с</b>\n"
           f"Заблокирован: {'🔴 ДА' if blocked else '🟢 НЕТ'}\n"
           f"Осталось: <b>{rl['blocked_sec_left']}с</b>\n"
           f"Причина: <code>{rl['block_reason'] or '—'}</code>\n"
           f"Серия 429: <b>{rl['consecutive_429']}</b>")
    tg_send(chat_id, msg, main_menu(True))


def cmd_rejects(chat_id):
    with _analyze_reject_lock:
        rejects = dict(_analyze_reject_stats)
    if not rejects:
        tg_send(chat_id, "🚫 Нет данных отсева", main_menu(True))
        return
    total = sum(rejects.values())
    msg = f"🚫 <b>ВСЕ ПРИЧИНЫ ОТСЕВА (всего {total})</b>\n"
    msg += "───────────────────────\n"
    for reason, cnt in sorted(rejects.items(), key=lambda kv: kv[1], reverse=True):
        pct = cnt / total * 100 if total else 0
        msg += f"• {reason}: {cnt} ({pct:.1f}%)\n"
    tg_send(chat_id, msg[:3900], main_menu(True))


def cmd_scan_now(chat_id):
    global _analyze_reject_last_reset
    if rate_limiter.is_globally_blocked():
        left = rate_limiter.status().get('blocked_sec_left', 0)
        tg_send(chat_id,
                f"⏳ Скан невозможен — rate limiter заблокирован.\n"
                f"Осталось: <b>{left}с</b>",
                main_menu(True))
        return
    tg_send(chat_id, "🔄 Принудительный скан...", main_menu(True))
    with _analyze_reject_lock:
        _analyze_reject_stats.clear()
    _analyze_reject_last_reset = time.time()
    try:
        scanner.scan_once(force=True)
    except Exception as e:
        tg_send(chat_id, f"❌ Ошибка: {e}", main_menu(True))
        return
    with _scan_stats_lock:
        stats = dict(scan_stats)
    with _analyze_reject_lock:
        rejects = dict(_analyze_reject_stats)
    msg = (f"✅ <b>СКАН ЗАВЕРШЁН</b>\n"
           f"───────────────────────\n"
           f"Всего: {stats.get('total', 0)}\n"
           f"Прошли объём: {stats.get('passed_volume', 0)}\n"
           f"Дошло до analyze: {stats.get('passed_analyze', 0)}\n"
           f"Сигналов: <b>{stats.get('signals', 0)}</b>\n\n")
    if rejects:
        msg += "🚫 <b>Отсевы (этот скан):</b>\n"
        for r, c in sorted(rejects.items(), key=lambda kv: kv[1], reverse=True)[:20]:
            msg += f"• {r}: {c}\n"
    tg_send(chat_id, msg[:3900], main_menu(True))


def cmd_status(chat_id):
    rl = rate_limiter.status()
    active = _count(db_one(
        'SELECT COUNT(*) AS c FROM active_signals WHERE is_active=1'), 'c')
    ws_conn = len(kline_ws._ws_list)
    with _scan_stats_lock:
        stats = dict(scan_stats)
    with _premium_cache_lock:
        cache_size = len(_premium_cache)
    ban = '🔴 АКТИВЕН' if rate_limiter.is_globally_blocked() else '🟢 нет'
    with _liq_lock:
        liq_count = len(_liq_events)
    tg_send(chat_id,
            f"📊 <b>СТАТУС</b>\n"
            f"───────────────────────\n"
            f"🔌 WS-соединений: <b>{ws_conn}</b>\n"
            f"📡 Активных сигналов: <b>{active}</b>\n"
            f"📈 Rate: <b>{rl['weight']}/{rl['max_weight']}</b>\n"
            f"🚫 Бан: {ban}\n"
            f"⏱ Осталось: <b>{rl['blocked_sec_left']}с</b>\n"
            f"🔍 Скан: total={stats.get('total', 0)} "
            f"signals={stats.get('signals', 0)}\n"
            f"💎 Premium-кэш: <b>{cache_size}</b>\n"
            f"📊 Монет: <b>{len(get_symbols())}</b>\n"
            f"🕒 Интервал скана: <b>{get_scan_interval()}с</b>\n"
            f"📊 Time quality: <b>{get_time_quality()}</b>\n"
            f"💧 Liq events: <b>{liq_count}</b>",
            main_menu(True))


def cmd_users(chat_id):
    total = _count(db_one('SELECT COUNT(*) AS c FROM users'), 'c')
    prem = _count(db_one(
        "SELECT COUNT(*) AS c FROM users WHERE premium_until > ?",
        (msk_now().isoformat(),)), 'c')
    auto_on = _count(db_one(
        "SELECT COUNT(*) AS c FROM users WHERE auto_signals=1"), 'c')
    auto_off = total - auto_on
    now = msk_now()
    new_24h = _count(db_one(
        "SELECT COUNT(*) AS c FROM users WHERE joined_at > ?",
        ((now - timedelta(hours=24)).isoformat(),)), 'c')
    new_7d = _count(db_one(
        "SELECT COUNT(*) AS c FROM users WHERE joined_at > ?",
        ((now - timedelta(days=7)).isoformat(),)), 'c')
    active_24h = _count(db_one(
        "SELECT COUNT(*) AS c FROM users WHERE last_activity > ?",
        ((now - timedelta(hours=24)).isoformat(),)), 'c')
    refs = _count(db_one(
        "SELECT COUNT(*) AS c FROM users WHERE referred_by > 0"), 'c')
    tg_send(chat_id,
            f"👥 <b>ПОЛЬЗОВАТЕЛИ</b>\n"
            f"───────────────────────\n"
            f"Всего: <b>{total}</b>\n"
            f"💎 Премиум: <b>{prem}</b>\n"
            f"🔔 Автосигналы вкл: <b>{auto_on}</b>\n"
            f"🔕 Автосигналы выкл: <b>{auto_off}</b>\n"
            f"🔗 Пришли по рефке: <b>{refs}</b>\n\n"
            f"📅 Новых за 24ч: <b>{new_24h}</b>\n"
            f"📅 Новых за 7д: <b>{new_7d}</b>\n"
            f"🟢 Активных за 24ч: <b>{active_24h}</b>",
            main_menu(True))


def cmd_signal_stats(chat_id):
    now = msk_now()
    week_ago = (now - timedelta(days=7)).isoformat()
    month_ago = (now - timedelta(days=30)).isoformat()

    rows_7 = db_all(
        "SELECT result, strategy FROM signal_history WHERE closed_at > ?",
        (week_ago,))
    rows_30 = db_all(
        "SELECT result, strategy FROM signal_history WHERE closed_at > ?",
        (month_ago,))
    rows_7 = [r for r in rows_7 if _valid_row(r)]
    rows_30 = [r for r in rows_30 if _valid_row(r)]

    def _calc(rows):
        w = sum(1 for r in rows if r.get('result') in ('tp1', 'tp2', 'tp3'))
        l = sum(1 for r in rows if r.get('result') == 'sl')
        e = sum(1 for r in rows if r.get('result') == 'expired')
        t = w + l
        return w, l, e, (w / t * 100) if t else 0

    w7, l7, e7, wr7 = _calc(rows_7)
    w30, l30, e30, wr30 = _calc(rows_30)

    strategies = {}
    for r in rows_30:
        st = r.get('strategy') or '?'
        if st not in strategies:
            strategies[st] = {'w': 0, 'l': 0, 'e': 0}
        if r.get('result') in ('tp1', 'tp2', 'tp3'):
            strategies[st]['w'] += 1
        elif r.get('result') == 'sl':
            strategies[st]['l'] += 1
        elif r.get('result') == 'expired':
            strategies[st]['e'] += 1

    by_strat = ''
    for st, d in sorted(strategies.items(), key=lambda kv: kv[1]['w'] + kv[1]['l'], reverse=True):
        t = d['w'] + d['l']
        wr = d['w'] / t * 100 if t else 0
        by_strat += f"  • {st}: {d['w']}/{d['l']} (WR {wr:.0f}%) E:{d['e']}\n"

    tg_send(chat_id,
            f"📈 <b>СТАТИСТИКА СИГНАЛОВ</b>\n"
            f"───────────────────────\n"
            f"<b>7 дней:</b>\n"
            f"  🏆 W: {w7} | ❌ L: {l7} | ⏰ E: {e7}\n"
            f"  📊 WR: <b>{wr7:.1f}%</b>\n\n"
            f"<b>30 дней:</b>\n"
            f"  🏆 W: {w30} | ❌ L: {l30} | ⏰ E: {e30}\n"
            f"  📊 WR: <b>{wr30:.1f}%</b>\n\n"
            f"<b>По стратегиям (30д):</b>\n{by_strat or '  (нет данных)'}",
            main_menu(True))


def cmd_top(chat_id):
    month_ago = (msk_now() - timedelta(days=30)).isoformat()
    best = db_all(
        "SELECT symbol, direction, result, pnl_pct, closed_at "
        "FROM signal_history WHERE closed_at > ? AND pnl_pct IS NOT NULL "
        "ORDER BY pnl_pct DESC LIMIT 5",
        (month_ago,))
    worst = db_all(
        "SELECT symbol, direction, result, pnl_pct, closed_at "
        "FROM signal_history WHERE closed_at > ? AND pnl_pct IS NOT NULL "
        "ORDER BY pnl_pct ASC LIMIT 5",
        (month_ago,))
    best = [r for r in best if _valid_row(r)]
    worst = [r for r in worst if _valid_row(r)]
    msg = "🏆 <b>ТОП-5 (30 дней)</b>\n\n<b>Лучшие:</b>\n"
    if not best:
        msg += "  (нет данных)\n"
    for r in best:
        msg += (f"  🟢 #{r.get('symbol')} {r.get('direction')} "
                f"{float(r.get('pnl_pct') or 0):+.2f}%\n")
    msg += "\n<b>Худшие:</b>\n"
    if not worst:
        msg += "  (нет данных)\n"
    for r in worst:
        msg += (f"  🔴 #{r.get('symbol')} {r.get('direction')} "
                f"{float(r.get('pnl_pct') or 0):+.2f}%\n")
    tg_send(chat_id, msg, main_menu(True))


def cmd_bancheck(chat_id):
    rl = rate_limiter.status()
    blocked = rate_limiter.is_globally_blocked()
    left = rl['blocked_sec_left']
    reason = rl['block_reason'] or '—'
    if blocked:
        hours = left / 3600
        tg_send(chat_id,
                f"🚫 <b>БАН BINANCE АКТИВЕН</b>\n\n"
                f"Осталось: <b>{left}с</b> (≈{hours:.1f}ч)\n"
                f"Причина: <code>{reason}</code>\n\n"
                f"Вес: {rl['weight']}/{rl['max_weight']}\n"
                f"Серия 429: {rl['consecutive_429']}",
                main_menu(True))
    else:
        tg_send(chat_id,
                f"✅ <b>Бана нет</b>\n\n"
                f"Вес: {rl['weight']}/{rl['max_weight']}\n"
                f"Мин. интервал: {rl['min_interval']}с\n"
                f"Серия 429: {rl['consecutive_429']}",
                main_menu(True))


def cmd_force_scan(chat_id):
    if chat_id not in ADMIN_IDS:
        return
    tg_send(chat_id, "🔄 Запускаю скан...", main_menu(True))
    try:
        scanner.scan_once(force=True)
        tg_send(chat_id, "✅ Скан завершён", main_menu(True))
    except Exception as e:
        tg_send(chat_id, f"❌ Ошибка: {e}", main_menu(True))


def cmd_delete_signal(chat_id, arg):
    try:
        sid = int(arg.strip())
    except ValueError:
        tg_send(chat_id, "❌ Формат: /delete_signal ID", main_menu(True))
        return
    row = db_one('SELECT id, symbol FROM active_signals WHERE id=? AND is_active=1', (sid,))
    if not row:
        tg_send(chat_id, f"❌ Активный сигнал {sid} не найден", main_menu(True))
        return
    deactivate_signal(sid)
    tg_send(chat_id, f"✅ Сигнал {sid} (#{row.get('symbol')}) снят", main_menu(True))


def cmd_reload_symbols(chat_id):
    invalidate_symbols_cache()
    syms = get_symbols()
    tg_send(chat_id, f"✅ Монеты перечитаны: {len(syms)}", main_menu(True))


def cmd_broadcast_premium(chat_id, text):
    text = text.strip()
    if not text:
        tg_send(chat_id, "❌ Формат: /broadcast_premium Текст", main_menu(True))
        return
    now_iso = msk_now().isoformat()
    users = db_all(
        'SELECT user_id FROM users WHERE premium_until > ?',
        (now_iso,))
    users = [u for u in users if _valid_row(u)]
    sent = 0
    for u in users:
        if _stop_event.is_set():
            break
        try:
            uid = u.get('user_id')
            if uid is None:
                continue
            if tg_send(int(uid), text):
                sent += 1
            _stop_event.wait(0.04)
        except Exception:
            pass
    tg_send(chat_id, f"✅ Премиум-рассылка: {sent}/{len(users)}", main_menu(True))


def cmd_clear_cache(chat_id):
    clear_all_caches()
    tg_send(chat_id, "✅ Кэши очищены (тикеры сохранены)", main_menu(True))


def cmd_errors(chat_id):
    with _error_log_lock:
        errors = list(error_log)[-40:]
    with _scan_stats_lock:
        stats = dict(scan_stats)
    with _analyze_reject_lock:
        rejects = dict(_analyze_reject_stats)
    msg = "⚠️ <b>ОШИБКИ И СТАТИСТИКА</b>\n"
    msg += "───────────────────────\n\n"
    if stats.get('total', 0) > 0:
        ts = stats.get('ts', 0)
        if ts:
            age = int(time.time() - ts)
            if age < 60:
                age_str = f'{age}с назад'
            elif age < 3600:
                age_str = f'{age//60}м назад'
            else:
                age_str = f'{age//3600}ч назад'
        else:
            age_str = '—'
        msg += f"<b>🔍 Последний скан ({age_str}):</b>\n"
        msg += f"• Всего монет: {stats.get('total', 0)}\n"
        msg += f"• Прошли объём: {stats.get('passed_volume', 0)}\n"
        msg += f"• Дошло до analyze: {stats.get('passed_analyze', 0)}\n"
        msg += f"• Дали сигнал: {stats.get('signals', 0)}\n"
    else:
        msg += "<i>Скан ещё не завершался</i>\n"
    if rejects:
        msg += "\n<b>🚫 Причины отсева:</b>\n"
        top = sorted(rejects.items(), key=lambda kv: kv[1], reverse=True)[:12]
        for reason, cnt in top:
            msg += f"• {reason}: {cnt}\n"
    msg += "\n"
    if not errors:
        msg += "✅ <b>Ошибок не зафиксировано</b>"
    else:
        msg += f"<b>❌ Последние {min(len(errors), 30)} записей:</b>\n"
        for e in reversed(errors[-30:]):
            msg += f"{e.get('ts','')} [{e.get('source','')}] {e.get('msg','')}\n"
    tg_send(chat_id, msg[:3900], main_menu(True))


def cmd_diag(chat_id):
    if chat_id not in ADMIN_IDS:
        return
    lines = ["🔬 <b>ДИАГНОСТИКА</b>\n"]
    try:
        rl = rate_limiter.status()
        lines.append(
            f"<b>Rate limiter:</b>\n"
            f"• weight: {rl['weight']}/{rl['max_weight']}\n"
            f"• interval: {rl['min_interval']}s\n"
            f"• blocked: {rl['blocked_sec_left']}s ({rl['block_reason'] or 'нет'})\n"
            f"• consecutive_429: {rl['consecutive_429']}\n"
        )
    except Exception as e:
        lines.append(f"rate_limiter error: {e}\n")
    try:
        blackout = is_news_blackout()
        lines.append(f"<b>is_news_blackout():</b> {'🔴 True' if blackout else '🟢 False'}\n")
    except Exception as e:
        lines.append(f"is_news_blackout error: {e}\n")
    with _scan_stats_lock:
        stats = dict(scan_stats)
    lines.append(
        f"\n<b>Скан:</b> total={stats.get('total', 0)} "
        f"vol={stats.get('passed_volume', 0)} "
        f"analyze={stats.get('passed_analyze', 0)} "
        f"signals={stats.get('signals', 0)}\n"
    )
    with _liq_lock:
        liq_count = len(_liq_events)
    lines.append(f"<b>Liq events:</b> {liq_count}\n")
    tg_send(chat_id, "".join(lines)[:3900], main_menu(True))


def cmd_coins(chat_id):
    syms = get_symbols()
    msg = f"📊 <b>МОНЕТЫ ({len(syms)})</b>\n\n"
    msg += ", ".join(syms)
    tg_send(chat_id, msg[:3900], main_menu(True))


def cmd_addcoin(chat_id, arg):
    sym = arg.strip().upper()
    if not sym:
        tg_send(chat_id, "❌ Укажи символ: /addcoin BTCUSDT", main_menu(True))
        return
    syms = get_symbols()
    if sym in syms:
        tg_send(chat_id, f"ℹ️ {sym} уже в списке", main_menu(True))
        return
    syms.append(sym)
    if set_symbols(syms):
        tg_send(chat_id, f"✅ Добавлено: {sym} (всего {len(syms)})", main_menu(True))
    else:
        tg_send(chat_id, "❌ Ошибка сохранения", main_menu(True))


def cmd_delcoin(chat_id, arg):
    sym = arg.strip().upper()
    if not sym:
        tg_send(chat_id, "❌ Укажи символ: /delcoin MATICUSDT", main_menu(True))
        return
    syms = get_symbols()
    if sym not in syms:
        tg_send(chat_id, f"ℹ️ {sym} нет в списке", main_menu(True))
        return
    syms.remove(sym)
    if set_symbols(syms):
        tg_send(chat_id, f"✅ Удалено: {sym} (всего {len(syms)})", main_menu(True))
    else:
        tg_send(chat_id, "❌ Ошибка сохранения", main_menu(True))


def cmd_broadcast(chat_id, text):
    text = text.strip()
    if not text:
        tg_send(chat_id, "❌ Формат: /broadcast Текст сообщения", main_menu(True))
        return
    users = db_all('SELECT user_id FROM users')
    users = [u for u in users if _valid_row(u)]
    sent = 0
    for u in users:
        if _stop_event.is_set():
            break
        try:
            uid = u.get('user_id')
            if uid is None:
                continue
            if tg_send(int(uid), text):
                sent += 1
            _stop_event.wait(0.04)
        except Exception:
            pass
    tg_send(chat_id, f"✅ Отправлено {sent}/{len(users)}", main_menu(True))


def _grant_premium(uid, days):
    with _premium_lock:
        current = get_effective_premium_until(uid)
        until = (current + timedelta(days=days)).isoformat()
        db_run('UPDATE users SET premium_until=?, premium_notified=0 WHERE user_id=?',
               (until, uid))
        invalidate_premium_cache(uid)
    return until


def cmd_give_user(chat_id, arg):
    if chat_id not in ADMIN_IDS:
        return
    parts = arg.strip().split()
    if len(parts) < 2:
        tg_send(chat_id, "❌ Формат: /giveuser @username DAYS", main_menu(True))
        return
    username_raw = parts[0]
    days_raw = parts[1]
    try:
        days = min(365, max(1, int(days_raw)))
    except ValueError:
        tg_send(chat_id, "❌ Дни должны быть числом: /giveuser @username 30", main_menu(True))
        return
    user = find_user_by_username(username_raw)
    if not user:
        tg_send(chat_id,
                f"❌ Пользователь {username_raw} не найден в базе.\n"
                f"Возможно, он еще не нажимал /start в боте.",
                main_menu(True))
        return
    uid = int(user['user_id'])
    until = _grant_premium(uid, days)
    tg_send(chat_id,
            f"✅ Премиум {days}д выдан\n"
            f"👤 {username_raw} (ID: <code>{uid}</code>)\n"
            f"📅 До: {until[:10]}",
            main_menu(True))
    try:
        tg_send(uid,
                f"🎉 <b>Вам активирован ПРЕМИУМ на {days} дней!</b>\n\n"
                f"Теперь доступны:\n"
                f"• Безлимитные сигналы 24/7\n"
                f"• Плечо до 25x\n"
                f"• Приоритетная поддержка\n\n"
                f"💬 {SUPPORT_USERNAME}")
    except Exception:
        pass


def cmd_give_id(chat_id, arg):
    if chat_id not in ADMIN_IDS:
        return
    parts = arg.strip().split()
    if len(parts) < 2:
        tg_send(chat_id, "❌ Формат: /give ID DAYS", main_menu(True))
        return
    try:
        uid = int(parts[0])
        days = min(365, max(1, int(parts[1])))
    except ValueError:
        tg_send(chat_id, "❌ Формат: /give 123456 30", main_menu(True))
        return
    exists = db_one('SELECT user_id FROM users WHERE user_id=?', (uid,))
    if not exists:
        tg_send(chat_id, f"❌ Пользователь {uid} не найден", main_menu(True))
        return
    until = _grant_premium(uid, days)
    tg_send(chat_id, f'✅ Премиум {days}д → {uid}\n📅 До: {until[:10]}', main_menu(True))
    try:
        tg_send(uid, f'🎉 Премиум на {days} дней активирован!')
    except Exception:
        pass


def cmd_refinfo(chat_id, arg):
    if chat_id not in ADMIN_IDS:
        return
    q = arg.strip()
    if not q:
        tg_send(chat_id, '❌ Формат: /refinfo @username или /refinfo 123456',
                main_menu(True))
        return
    user = None
    q_clean = q.lstrip('@')
    if q_clean.isdigit():
        user = db_one(
            'SELECT user_id, username, first_name, premium_until FROM users WHERE user_id=?',
            (int(q_clean),))
    if not user:
        user = find_user_by_username(q)
    if not user:
        tg_send(chat_id,
                f'❌ Не найден: <code>{q}</code>\n\n'
                f'Возможные причины:\n'
                f'• Юзер не нажимал /start в боте\n'
                f'• Сменил username\n'
                f'• В Telegram нет @username\n\n'
                f'Попробуй по ID: /refinfo 123456',
                main_menu(True))
        return
    uid = int(user['user_id'])
    refs = db_all(
        'SELECT user_id, username, joined_at FROM users WHERE referred_by=?',
        (uid,))
    refs = [r for r in refs if _valid_row(r)]
    msg = (f"👤 <b>{user.get('username') or '(no username)'}</b> "
           f"(ID <code>{uid}</code>)\n"
           f"💎 premium_until: <code>{user.get('premium_until') or 'NULL'}</code>\n"
           f"🔗 Пригласил: <b>{len(refs)}</b>\n")
    for r in refs:
        msg += f"• {r.get('username') or '(no username)'} (<code>{r['user_id']}</code>) "
        msg += f"{str(r.get('joined_at') or '')[:10]}\n"
    tg_send(chat_id, msg[:3900], main_menu(True))


# ==================== 8 НОВЫХ АДМИН-КОМАНД (v16) ====================
def cmd_set_conf(chat_id, arg):
    if chat_id not in ADMIN_IDS:
        return
    try:
        n = int(arg.strip())
        if not (30 <= n <= 95):
            raise ValueError
    except ValueError:
        tg_send(chat_id, "❌ Формат: /set_conf N (30-95)", main_menu(True))
        return
    set_setting('override_min_confidence', n)
    tg_send(chat_id, f"✅ min_confidence → {n} (для всех профилей)", main_menu(True))


def cmd_set_ttl(chat_id, arg):
    if chat_id not in ADMIN_IDS:
        return
    try:
        n = int(arg.strip())
        if not (1 <= n <= 72):
            raise ValueError
    except ValueError:
        tg_send(chat_id, "❌ Формат: /set_ttl N (1-72ч)", main_menu(True))
        return
    set_setting('override_ttl_hours', n)
    tg_send(chat_id, f"✅ TTL → {n}ч", main_menu(True))


def cmd_set_rr(chat_id, arg):
    if chat_id not in ADMIN_IDS:
        return
    try:
        x = float(arg.strip())
        if not (1.0 <= x <= 5.0):
            raise ValueError
    except ValueError:
        tg_send(chat_id, "❌ Формат: /set_rr X (1.0-5.0)", main_menu(True))
        return
    set_setting('override_min_rr', x)
    tg_send(chat_id, f"✅ min_rr → 1:{x}", main_menu(True))


def cmd_set_min_vol(chat_id, arg):
    if chat_id not in ADMIN_IDS:
        return
    try:
        n = int(arg.strip())
        if n < 0:
            raise ValueError
    except ValueError:
        tg_send(chat_id, "❌ Формат: /set_min_vol N (в USD)", main_menu(True))
        return
    set_setting('override_min_volume_24h', n)
    tg_send(chat_id, f"✅ min_volume_24h → ${n:,}", main_menu(True))


def cmd_toggle_strategy(chat_id, arg):
    if chat_id not in ADMIN_IDS:
        return
    name = arg.strip().lower()
    valid = {'breakout', 'bounce', 'trend', 'meme_momentum', 'pump_dump',
             'range_trade', 'vwap_reversion', 'liquidity_sweep'}
    if name not in valid:
        tg_send(chat_id,
                f"❌ Формат: /toggle_strategy NAME\n"
                f"Доступно: {', '.join(sorted(valid))}",
                main_menu(True))
        return
    cur = _strategy_enabled(name)
    new = '0' if cur else '1'
    set_setting(f'strategy_{name}', new)
    tg_send(chat_id,
            f"✅ {name}: {'🔴 OFF' if new == '0' else '🟢 ON'}",
            main_menu(True))


def cmd_toggle_symbol(chat_id, arg):
    if chat_id not in ADMIN_IDS:
        return
    sym = arg.strip().upper()
    if not sym:
        tg_send(chat_id, "❌ Формат: /toggle_symbol BTCUSDT", main_menu(True))
        return
    cur = _symbol_enabled(sym)
    new = '0' if cur else '1'
    set_setting(f'symbol_{sym}', new)
    tg_send(chat_id,
            f"✅ {sym}: {'🔴 OFF' if new == '0' else '🟢 ON'}",
            main_menu(True))


def cmd_regime(chat_id, arg):
    if chat_id not in ADMIN_IDS:
        return
    sym = arg.strip().upper()
    if not sym:
        tg_send(chat_id, "❌ Формат: /regime BTCUSDT", main_menu(True))
        return
    k15 = kline_ws.get_klines(sym, '15m', 150)
    k1h = kline_ws.get_klines_with_fallback(sym, '1h', 150)
    k4h = kline_ws.get_klines(sym, '4h', 100)
    if not k15 and not k1h:
        tg_send(chat_id, f"❌ Нет данных для {sym}", main_menu(True))
        return
    df15 = klines_to_df(k15) if k15 else pd.DataFrame()
    df1h = klines_to_df(k1h) if k1h else pd.DataFrame()
    df4h = klines_to_df(k4h) if k4h else pd.DataFrame()
    regime = market_regime(df1h, df4h, df15)
    try:
        a = adx(df1h['high'], df1h['low'], df1h['close']).iloc[-1] if not df1h.empty else float('nan')
    except Exception:
        a = float('nan')
    t1 = detect_trend(df1h['close']) if not df1h.empty and len(df1h) >= 50 else '—'
    t4 = detect_trend(df4h['close']) if not df4h.empty and len(df4h) >= 50 else '—'
    prof_name = get_profile_name(sym, regime)
    prof = get_coin_profile(sym, regime)
    er = efficiency_ratio(df15, 20) if not df15.empty else 0.5
    tg_send(chat_id,
            f"🌍 <b>{sym}</b>\n"
            f"────────\n"
            f"Regime: <b>{regime}</b>\n"
            f"ADX(1h): <b>{a:.1f}</b>\n"
            f"ER(15m): <b>{er:.2f}</b>\n"
            f"Тренд 1h: <b>{t1}</b>\n"
            f"Тренд 4h: <b>{t4}</b>\n"
            f"Профиль: <b>{prof_name}</b>\n"
            f"  min_conf={prof['min_confidence']} "
            f"min_rr={prof['min_rr']} ttl={prof['ttl_hours']}ч",
            main_menu(True))


def cmd_test_strategy(chat_id, arg):
    if chat_id not in ADMIN_IDS:
        return
    sym = arg.strip().upper()
    if not sym:
        tg_send(chat_id, "❌ Формат: /test_strategy BTCUSDT", main_menu(True))
        return
    k5 = kline_ws.get_klines(sym, '5m', 150)
    k15 = kline_ws.get_klines(sym, '15m', 150)
    k1h = kline_ws.get_klines_with_fallback(sym, '1h', 150)
    k4h = kline_ws.get_klines(sym, '4h', 100)
    if not k5 or not k15:
        tg_send(chat_id, f"❌ Нет данных (k5/k15) для {sym}", main_menu(True))
        return
    price = fetch_price(sym)
    if price <= 0:
        tg_send(chat_id, f"❌ Нет цены для {sym}", main_menu(True))
        return
    df5 = klines_to_df(k5)
    df15 = klines_to_df(k15)
    df1h = klines_to_df(k1h) if k1h else pd.DataFrame()
    df4h = klines_to_df(k4h) if k4h else pd.DataFrame()
    regime = market_regime(df1h, df4h, df15)
    profile = get_coin_profile(sym, regime)
    try:
        atr_v = atr(df15['high'], df15['low'], df15['close']).iloc[-1]
        atr_pct = atr_v / price * 100
    except Exception:
        atr_v, atr_pct = 0, 0
    try:
        vol5 = volume_surge(df5['volume']).iloc[-1]
    except Exception:
        vol5 = 0
    try:
        r = rsi(df15['close']).iloc[-1]
    except Exception:
        r = 50
    min_atr = 0.4 if is_meme_symbol(sym) else (0.15 if sym in MAJOR_SYMBOLS else 0.25)
    funding = fetch_funding(sym)
    lines = [f"🧪 <b>{sym}</b> | {regime} | {get_profile_name(sym, regime)}\n"]
    lines.append(f"k5={len(k5)} k15={len(k15)} k1h={len(k1h)} k4h={len(k4h)}\n")
    lines.append(f"price={ChartGenerator._fmt(price)}\n")
    lines.append(f"ATR(15m)={atr_pct:.2f}% (min {min_atr}%)\n")
    lines.append(f"vol_surge(5m)={vol5:.2f}x (min {profile['min_volume_surge']:.2f})\n")
    lines.append(f"RSI(15m)={r:.1f}\n")
    if funding is not None:
        lines.append(f"funding={funding:+.4f}% (max {profile['funding_max']}%)\n")
    lines.append(f"conf_min={profile['min_confidence']} rr_min={profile['min_rr']}\n")
    lines.append(f"risk_range={profile['min_risk_pct']}-{profile['max_risk_pct']}%\n")
    lines.append(f"impulse_min={profile['min_candle_impulse']}%\n")
    lines.append("───────────────────────\n")
    def _test(name, fn):
        enabled = '🟢' if _strategy_enabled(name) else '🔴'
        try:
            res = fn()
            if res:
                return (f"{enabled} {name}: ✅ conf {res['confidence']:.0f} "
                        f"RR 1:{res['rr_ratio']:.1f} {res['direction']} "
                        f"risk {res['risk_pct']:.2f}%\n")
            return f"{enabled} {name}: — (нет сетапа)\n"
        except Exception as e:
            return f"{enabled} {name}: ⚠️ {e}\n"
    lines.append(_test('meme_momentum', lambda: engine._meme_momentum(df5, df15, df1h, df4h, price, sym, profile)))
    lines.append(_test('pump_dump', lambda: engine._pump_dump(df5, df15, price, sym, profile)))
    lines.append(_test('breakout', lambda: engine._breakout(df5, df15, price, '5m', profile, sym)))
    lines.append(_test('bounce', lambda: engine._bounce(df15, price, '15m', profile, sym)))
    lines.append(_test('trend', lambda: engine._trend_pullback(df1h, df4h, price, '1h', profile, sym)))
    lines.append(_test('range_trade', lambda: engine._range_trade(df15, price, '15m', profile, sym)))
    lines.append(_test('vwap_reversion', lambda: engine._vwap_reversion(df15, price, '15m', profile, sym)))
    lines.append(_test('liquidity_sweep', lambda: engine._liquidity_sweep(df15, price, '15m', profile, sym)))
    tg_send(chat_id, "".join(lines)[:3900], main_menu(True))


def cmd_scan_stats(chat_id):
    with _scan_stats_lock:
        stats = dict(scan_stats)
    with _analyze_reject_lock:
        rejects = dict(_analyze_reject_stats)
    msg = "📊 <b>СТАТИСТИКА СКАНА (1ч)</b>\n"
    msg += "───────────────────────\n"
    msg += f"Всего монет: {stats.get('total', 0)}\n"
    msg += f"Прошли объём: {stats.get('passed_volume', 0)}\n"
    msg += f"Дошло до analyze: {stats.get('passed_analyze', 0)}\n"
    msg += f"Сигналов: {stats.get('signals', 0)}\n"
    if stats.get('total', 0) > 0:
        pv = stats.get('passed_volume', 0) / max(stats.get('total', 1), 1) * 100
        pa = stats.get('passed_analyze', 0) / max(stats.get('passed_volume', 1), 1) * 100
        sg = stats.get('signals', 0) / max(stats.get('passed_analyze', 1), 1) * 100
        msg += f"\n% volume: {pv:.1f}%\n% analyze: {pa:.1f}%\n% signals: {sg:.1f}%\n"
    if rejects:
        msg += "\n<b>🚫 Топ отсевов:</b>\n"
        top = sorted(rejects.items(), key=lambda kv: kv[1], reverse=True)[:15]
        total = sum(rejects.values())
        for reason, cnt in top:
            pct = cnt / total * 100 if total else 0
            msg += f"• {reason}: {cnt} ({pct:.1f}%)\n"
    tg_send(chat_id, msg[:3900], main_menu(True))


def cmd_near_miss(chat_id):
    with _near_signals_lock:
        items = list(_near_signals)[-20:]
    if not items:
        tg_send(chat_id, "📊 Нет near-miss за последнее время", main_menu(True))
        return
    msg = f"🎯 <b>NEAR-MISS ({len(items)})</b>\n"
    msg += "───────────────────────\n"
    for it in reversed(items):
        msg += (f"• {it['ts']} <b>#{it['symbol']}</b> {it['direction']} "
                f"{it['strategy']} | conf {it['confidence']:.0f}/{it['threshold']} "
                f"RR 1:{it['rr']:.1f}\n")
    tg_send(chat_id, msg[:3900], main_menu(True))


def cmd_wr_by_hour(chat_id):
    rows = db_all(
        "SELECT closed_at, result FROM signal_history "
        "WHERE closed_at > ? AND result IN ('tp1','tp2','tp3','sl')",
        ((msk_now() - timedelta(days=30)).isoformat(),)
    )
    rows = [r for r in rows if _valid_row(r)]
    if not rows:
        tg_send(chat_id, "📊 Нет данных", main_menu(True))
        return
    by_hour = {}
    for r in rows:
        try:
            dt = datetime.fromisoformat(str(r['closed_at']))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            dt_msk = dt.astimezone(MSK_TZ)
            h = dt_msk.hour
        except Exception:
            continue
        if h not in by_hour:
            by_hour[h] = {'w': 0, 'l': 0}
        if r['result'] in ('tp1', 'tp2', 'tp3'):
            by_hour[h]['w'] += 1
        else:
            by_hour[h]['l'] += 1
    msg = "⏰ <b>WR ПО ЧАСАМ МСК (30д)</b>\n"
    msg += "───────────────────────\n"
    for h in sorted(by_hour):
        d = by_hour[h]
        t = d['w'] + d['l']
        wr = d['w'] / t * 100 if t else 0
        bar = '█' * int(wr // 10)
        msg += f"{h:02d}: W{d['w']} L{d['l']} WR {wr:.0f}% {bar}\n"
    tg_send(chat_id, msg[:3900], main_menu(True))


# ==================== WEBHOOK ====================
_seen_max_update_id = -1
_seen_updates_lock = threading.Lock()


def process_update(update):
    global _seen_max_update_id
    try:
        upd_id = update.get('update_id')
        if upd_id is not None:
            with _seen_updates_lock:
                if upd_id <= _seen_max_update_id:
                    return
                _seen_max_update_id = upd_id
        if 'callback_query' in update:
            cq = update['callback_query']
            cid = cq['message']['chat']['id']
            data = cq.get('data', '')
            tg_answer_callback(cq.get('id'))
            if data == 'stats':
                cmd_stats(cid)
            elif data.startswith('close_'):
                try:
                    sid = int(data.replace('close_', ''))
                    row = db_one('SELECT id, symbol FROM active_signals WHERE id=? AND is_active=1', (sid,))
                    if row:
                        deactivate_signal(sid)
                        tg_send(cid, f"✅ Сигнал {sid} (#{row.get('symbol')}) закрыт")
                    else:
                        tg_send(cid, "❌ Сигнал уже закрыт")
                except Exception:
                    pass
            return
        if 'message' in update:
            m = update['message']
            cid = m['chat']['id']
            txt = m.get('text', '')
            u = m.get('from', {})
            if not u:
                return
            ensure_user(cid, u.get('username', ''), u.get('first_name', ''))
            is_admin = cid in ADMIN_IDS
            prem = is_premium(cid)
            if txt.startswith('/start'):
                args = txt.replace('/start', '').strip()
                cmd_start(cid, u.get('first_name', ''), args)
            elif txt.strip() == '🚀 СИГНАЛ':
                cmd_signal(cid)
            elif txt.strip() == '📊 СИГНАЛЫ':
                if not prem:
                    tg_send(cid,
                            "📊 <b>РАЗДЕЛ ДОСТУПЕН ТОЛЬКО В ПРЕМИУМ</b>\n\n"
                            f"💎 Подключить: {SUPPORT_USERNAME}",
                            main_menu(prem))
                else:
                    cmd_active(cid)
            elif txt.strip() == '📋 МОИ СИГНАЛЫ':
                cmd_my_signals(cid)
            elif txt.strip() == '📈 СТАТИСТИКА':
                cmd_stats(cid)
            elif txt.strip() == '💎 ПРЕМИУМ':
                cmd_premium(cid)
            elif txt.strip() == 'ℹ️ О НАС':
                cmd_about(cid)
            elif txt.strip() == '❓ ПОМОЩЬ':
                cmd_help(cid)
            elif txt == '/history':
                cmd_history(cid)
            elif txt == '/stats_today':
                cmd_stats_today(cid)
            elif txt == '/admin' and is_admin:
                cmd_admin(cid)
            elif txt == '/status' and is_admin:
                cmd_status(cid)
            elif txt == '/users' and is_admin:
                cmd_users(cid)
            elif txt == '/signal_stats' and is_admin:
                cmd_signal_stats(cid)
            elif txt == '/top' and is_admin:
                cmd_top(cid)
            elif txt == '/bancheck' and is_admin:
                cmd_bancheck(cid)
            elif txt == '/force_scan' and is_admin:
                cmd_force_scan(cid)
            elif txt == '/reload_symbols' and is_admin:
                cmd_reload_symbols(cid)
            elif txt == '/clear_cache' and is_admin:
                cmd_clear_cache(cid)
            elif txt == '/calibrate' and is_admin:
                cmd_calibrate(cid)
            elif txt == '/errors' and is_admin:
                cmd_errors(cid)
            elif txt == '/diag' and is_admin:
                cmd_diag(cid)
            elif txt == '/coins' and is_admin:
                cmd_coins(cid)
            elif txt == '/weight' and is_admin:
                cmd_weight(cid)
            elif txt == '/rejects' and is_admin:
                cmd_rejects(cid)
            elif txt == '/scan_now' and is_admin:
                cmd_scan_now(cid)
            elif txt == '/market' and is_admin:
                cmd_market(cid)
            elif txt == '/filters' and is_admin:
                cmd_filters(cid)
            elif txt == '/interval' and is_admin:
                cmd_interval(cid)
            elif txt == '/scan_stats' and is_admin:
                cmd_scan_stats(cid)
            elif txt == '/near_miss' and is_admin:
                cmd_near_miss(cid)
            elif txt == '/wr_by_hour' and is_admin:
                cmd_wr_by_hour(cid)
            elif txt.startswith('/vp ') and is_admin:
                cmd_vp(cid, txt.replace('/vp', '', 1).strip())
            elif txt.startswith('/liq ') and is_admin:
                cmd_liq(cid, txt.replace('/liq', '', 1).strip())
            elif txt.startswith('/symbol ') and is_admin:
                cmd_symbol(cid, txt.replace('/symbol', '', 1).strip())
            elif txt.startswith('/profile ') and is_admin:
                cmd_profile(cid, txt.replace('/profile', '', 1).strip())
            elif txt.startswith('/cvd ') and is_admin:
                cmd_cvd(cid, txt.replace('/cvd', '', 1).strip())
            elif txt.startswith('/atr_check ') and is_admin:
                cmd_atr_check(cid, txt.replace('/atr_check', '', 1).strip())
            elif txt.startswith('/rsi ') and is_admin:
                cmd_rsi(cid, txt.replace('/rsi', '', 1).strip())
            elif txt.startswith('/addcoin ') and is_admin:
                cmd_addcoin(cid, txt.replace('/addcoin', '', 1).strip())
            elif txt.startswith('/delcoin ') and is_admin:
                cmd_delcoin(cid, txt.replace('/delcoin', '', 1).strip())
            elif txt.startswith('/broadcast_premium ') and is_admin:
                cmd_broadcast_premium(cid, txt.replace('/broadcast_premium', '', 1).strip())
            elif txt.startswith('/broadcast ') and is_admin:
                cmd_broadcast(cid, txt.replace('/broadcast', '', 1).strip())
            elif txt.startswith('/delete_signal ') and is_admin:
                cmd_delete_signal(cid, txt.replace('/delete_signal', '', 1).strip())
            elif txt.startswith('/giveuser ') and is_admin:
                cmd_give_user(cid, txt.replace('/giveuser', '', 1).strip())
            elif txt.startswith('/refinfo ') and is_admin:
                cmd_refinfo(cid, txt.replace('/refinfo', '', 1).strip())
            elif txt.startswith('/give ') and is_admin:
                cmd_give_id(cid, txt.replace('/give', '', 1).strip())
            elif txt.startswith('/set_conf ') and is_admin:
                cmd_set_conf(cid, txt.replace('/set_conf', '', 1).strip())
            elif txt.startswith('/set_ttl ') and is_admin:
                cmd_set_ttl(cid, txt.replace('/set_ttl', '', 1).strip())
            elif txt.startswith('/set_rr ') and is_admin:
                cmd_set_rr(cid, txt.replace('/set_rr', '', 1).strip())
            elif txt.startswith('/set_min_vol ') and is_admin:
                cmd_set_min_vol(cid, txt.replace('/set_min_vol', '', 1).strip())
            elif txt.startswith('/toggle_strategy ') and is_admin:
                cmd_toggle_strategy(cid, txt.replace('/toggle_strategy', '', 1).strip())
            elif txt.startswith('/toggle_symbol ') and is_admin:
                cmd_toggle_symbol(cid, txt.replace('/toggle_symbol', '', 1).strip())
            elif txt.startswith('/regime ') and is_admin:
                cmd_regime(cid, txt.replace('/regime', '', 1).strip())
            elif txt.startswith('/test_strategy ') and is_admin:
                cmd_test_strategy(cid, txt.replace('/test_strategy', '', 1).strip())
    except Exception as e:
        tb = traceback.format_exc()
        log_error('update', f'{e} | {tb[-300:]}')


update_pool = ThreadPoolExecutor(max_workers=10)
signal_pool = ThreadPoolExecutor(max_workers=2, thread_name_prefix='signal')

_health_active_cache = {'c': 0, 'ts': 0}
_health_lock = threading.Lock()


@app.route(f'/webhook/{TOKEN}', methods=['POST'])
def webhook():
    d = request.get_json()
    if not d:
        return jsonify({'ok': True})
    if 'message' in d and d['message'].get('text', '').strip() == '🚀 СИГНАЛ':
        signal_pool.submit(process_update, d)
    else:
        update_pool.submit(process_update, d)
    return jsonify({'ok': True})


@app.route('/')
def health():
    _reset_reject_stats_if_needed()
    with _scan_stats_lock:
        stats = dict(scan_stats)
    with _analyze_reject_lock:
        rejects = dict(_analyze_reject_stats)
    now = time.time()
    with _health_lock:
        if now - _health_active_cache.get('ts', 0) > 30:
            active_c = _count(db_one(
                'SELECT COUNT(*) AS c FROM active_signals WHERE is_active=1'), 'c')
            _health_active_cache['c'] = active_c
            _health_active_cache['ts'] = now
        active_c = _health_active_cache.get('c', 0)
    with _liq_lock:
        liq_count = len(_liq_events)
    return jsonify({
        'status': 'ok',
        'symbols': len(get_symbols()),
        'active_signals': active_c,
        'last_scan_ts': stats.get('ts', 0),
        'scan': stats,
        'reject_top': sorted(rejects.items(), key=lambda kv: kv[1], reverse=True)[:10],
        'ws_connections': len(kline_ws._ws_list),
        'rate_limiter': rate_limiter.status(),
        'news_blackout_active': is_news_blackout(),
        'liq_events': liq_count,
    })


@app.route('/ping')
def ping():
    return 'pong'


def resolve_bot_username():
    global BOT_USERNAME
    if BOT_USERNAME:
        return BOT_USERNAME
    try:
        r = requests.get(f'https://api.telegram.org/bot{TOKEN}/getMe', timeout=8)
        if r.status_code == 200 and r.json().get('ok'):
            BOT_USERNAME = r.json()['result'].get('username', '')
            if BOT_USERNAME:
                logger.info(f'BOT_USERNAME получен через getMe: @{BOT_USERNAME}')
    except Exception as e:
        log_error('getMe', e)
    return BOT_USERNAME


def set_webhook():
    if not RENDER_URL:
        logger.warning('RENDER_URL не задан — вебхук не установлен')
        return False
    url = f'{RENDER_URL}/webhook/{TOKEN}'
    try:
        requests.get(f'https://api.telegram.org/bot{TOKEN}/deleteWebhook', timeout=10)
        _stop_event.wait(1)
        r = requests.post(f'https://api.telegram.org/bot{TOKEN}/setWebhook',
                          json={'url': url, 'drop_pending_updates': False,
                                'allowed_updates': ['message', 'callback_query']},
                          timeout=10)
        return r.status_code == 200 and r.json().get('ok')
    except Exception as e:
        log_error('set_webhook', e)
        return False


# ==================== BACKGROUND ====================
def daily_stats_loop():
    last_sent_date = None
    while not _stop_event.is_set():
        now = msk_now()
        today_str = now.strftime('%Y-%m-%d')
        if (now.hour > 23 or (now.hour == 23 and now.minute >= 50)) \
                and last_sent_date != today_str:
            logger.info('📢 Запуск ежедневной рассылки статистики')
            try:
                rows = db_all(
                    "SELECT result FROM signal_history WHERE closed_at >= ?",
                    (now.replace(hour=0, minute=0, second=0).isoformat(),)
                )
                rows = [r for r in rows if _valid_row(r)]
                wins = sum(1 for r in rows if r.get('result') in ('tp1', 'tp2', 'tp3'))
                losses = sum(1 for r in rows if r.get('result') == 'sl')
                total = wins + losses
                wr = (wins / total * 100) if total > 0 else 0

                msg = (f"📊 <b>СТАТИСТИКА ЗА ДЕНЬ</b>\n\n"
                       f"📅 Дата: {now.strftime('%d.%m.%Y')}\n"
                       f"🎯 Всего закрыто: {total}\n"
                       f"🏆 Побед: {wins}\n"
                       f"❌ Поражений: {losses}\n"
                       f"📈 Винрейт: <b>{wr:.1f}%</b>\n\n"
                       f"<i>Хорошей торговли и профитных сделок!</i> 🚀")

                users = db_all('SELECT user_id FROM users WHERE auto_signals=1')
                users = [u for u in users if _valid_row(u)]
                sent = 0
                for u in users:
                    if _stop_event.is_set():
                        break
                    try:
                        uid = u.get('user_id')
                        if uid and tg_send(int(uid), msg):
                            sent += 1
                        _stop_event.wait(0.05)
                    except Exception:
                        pass
                logger.info(f'📢 Рассылка статистики: отправлено {sent}/{len(users)}')
                last_sent_date = today_str
            except Exception as e:
                log_error('daily_stats', e)
        _stop_event.wait(30)


def scanner_loop():
    logger.info('🚀 Сканер запущен')
    _stop_event.wait(120)
    last_premium_check = 0
    last_close_check = 0
    last_partial_check = 0
    last_pending_check = 0
    last_cleanup = 0
    while not _stop_event.is_set():
        if rate_limiter.is_globally_blocked():
            _stop_event.wait(60)
            continue
        now = time.time()
        if now - last_close_check >= CLOSE_CHECK_INTERVAL:
            try:
                close_signals_by_klines()
            except Exception as e:
                log_error('close_loop', e)
            last_close_check = now
        if now - last_partial_check >= PARTIAL_TP_CHECK_INTERVAL:
            try:
                check_partial_tps()
            except Exception as e:
                log_error('partial_loop', e)
            last_partial_check = now
        if now - last_pending_check >= 30:
            try:
                check_pending_signals()
            except Exception as e:
                log_error('pending_loop', e)
            last_pending_check = now
        try:
            scanner.scan_once()
        except Exception as e:
            log_error('scan_loop', e)
        if now - last_premium_check > 3600:
            try:
                check_premium_notifications()
            except Exception as e:
                log_error('premium_loop', e)
            last_premium_check = now
        if now - last_cleanup > 86400:
            try:
                cutoff = (msk_now() - timedelta(days=SENT_SIGNALS_TTL_DAYS)).isoformat()
                db_run('DELETE FROM sent_signals WHERE sent_at < ?', (cutoff,))
                db_run('UPDATE pending_signals SET is_active=0 WHERE expires_at < ?',
                       (msk_now().isoformat(),))
            except Exception as e:
                log_error('cleanup_loop', e)
            last_cleanup = now
        try:
            _reset_reject_stats_if_needed()
        except Exception as e:
            log_error('reset_loop', e)
        _stop_event.wait(5)
    logger.info('Сканер остановлен')


def ping_loop():
    if not RENDER_URL:
        return
    while not _stop_event.is_set():
        s = session_pool.get()
        try:
            s.get(f'{RENDER_URL}/ping', timeout=5)
        except Exception:
            pass
        finally:
            session_pool.put(s)
        _stop_event.wait(300)


# ==================== MAIN ====================
if __name__ == '__main__':
    resolve_bot_username()
    init_db()
    rate_limiter._restore_ban()
    logger.info('=' * 60)
    logger.info('TRADE CENTER (v16.3 — bootstrap 5m fix + weight fix)')
    logger.info(f'Поддержка: {SUPPORT_USERNAME}')
    logger.info(f'Бот: @{BOT_USERNAME or "(unknown)"}')
    logger.info(f'MIN_CONFIDENCE: MAJOR={PROFILE_MAJOR["min_confidence"]} '
                f'ALT={PROFILE_ALT["min_confidence"]} '
                f'MEME={PROFILE_MEME["min_confidence"]} '
                f'SCALP={PROFILE_SCALP["min_confidence"]}')
    logger.info(f'RateLimiter: MAX_WEIGHT={BinanceRateLimiter.MAX_WEIGHT}, '
                f'SAFE_MARGIN={BinanceRateLimiter.SAFE_MARGIN}, '
                f'SCAN_WORKERS={SCAN_WORKERS}')
    logger.info(f'Bootstrap: WS_BOOTSTRAP_LIMIT={WS_BOOTSTRAP_LIMIT}, '
                f'BOOTSTRAP_SLEEP={BOOTSTRAP_SLEEP}')
    logger.info(f'Liq WS: {"ON" if LIQ_WS_ENABLED else "OFF"}')
    logger.info('=' * 60)
    if RENDER_URL:
        ok = set_webhook()
        logger.info(f'Webhook: {"OK" if ok else "FAIL"}')
    liq_ws.start()
    symbols = get_symbols()
    logger.info(f'Bootstrap (5m+15m all, 1h+4h major): {len(symbols)} монет...')
    threading.Thread(
        target=kline_ws.bootstrap,
        args=(symbols,),
        daemon=True,
        name='bootstrap'
    ).start()
    kline_ws.start(symbols)
    threading.Thread(target=scanner_loop, daemon=True, name='scanner').start()
    threading.Thread(target=daily_stats_loop, daemon=True, name='daily_stats').start()
    threading.Thread(target=ping_loop, daemon=True, name='ping').start()
    try:
        app.run(host='0.0.0.0', port=PORT, debug=False, threaded=True)
    except Exception as e:
        logger.critical(f'FATAL app.run: {e}')
        kline_ws.stop()
        liq_ws.stop()
        sys.exit(1)

# EOF
