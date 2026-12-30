#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TRADE CENTER — АЛГОРИТМИЧЕСКИЙ ТРЕЙДИНГ
Поддержка: @TradeCenterXXX

ВЕРСИЯ: v17.1.1 — подтверждённый пробой, отбой и сквиз; замороженные зоны ТВХ.
Радар v17.0.9 остаётся тихим, без автоматических уведомлений.
Предыдущая v17.0.7 — независимые группы тикеров, согласованный squeeze и русские названия стакана.
Предыдущая v17.0.6 — Liquidity Guard (Bybit L200 и фактические ликвидации).
Предыдущая v17.0.5 — исправление meme_momentum/VWAP, безопасный повтор ТВХ,
русскоязычные новости и ежедневный net winrate. История предыдущих версий ниже.

v16.4.9 — понятная помощь, кнопки новостей, истории и статистики за сегодня
- Восстановление только полных закрытых 5m→15m→1h→4h; актуальность и guards не ослабляются.
- Кэш закрытых свечей между деплоями в действующей БД, отдельно по биржам; без запросов Bybit.
- Паузы REST соблюдаются. Свечи 1h загружаются вместе с 5m, а не после всех младших ТФ.
- LIVE: 5m,15m,1h,4h; прежняя переменная LIVE_SIGNAL_TFS больше не ограничивает анализ.
- Все 19 стратегий переведены в LIVE один раз при первой загрузке старой БД. Последующие переключения админа сохраняются.
- Устаревшие параметры shadow и NEW_STRATEGIES_LIVE не препятствуют активации. Shadow-трекинг выключен.
- Индивидуальные Score, фильтры, TOP-1, Smart Entry и действующие сигналы сохранены.

Предыдущая версия v16.4.2 — структурные стопы и тейки 5m/15m/1h/4h
- Стоп за структурой, минимум 1.2/1.5/1.5/1.8 ATR (5m/15m/1h/4h) и адаптивный процентный пол; не расширяется на ТВХ.
- Цели по подтверждённым уровням с потолками ATR/структуры; не перескакиваем ближайший уровень ради высокого R:R.
- TP1 >= 1.2R и >= 3x модельных расходов, net R:R >= 1.3; повторная проверка после округления, на ТВХ и рассылке.
- Новостные функции, TOP-1, Smart Entry, доли и прежние активные сигналы сохранены.
- Сравнение старой и новой геометрии offline: --compare-exit-geometry.

Предыдущая версия v16.4.1 — новость в сигнале и важная новость дня
- В торговый сигнал добавлен один релевантный заголовок, источник и ссылка-кнопка; без новостей вид сигнала прежний.
- Не более одной значимой новости в день (20:30 МСК, настраивается); наблюдаемая реакция BTC/ETH за 60 минут по закрытым 5m, без вывода о причинности.
- Бесплатные и Premium-пользователи, независимо от автосигналов; /news_on, /news_off, /news_settings и /news_digest для администратора.
- Идемпотентный журнал дня и получателей; при неопределённой отправке повтор не выполняется.
- Все предыдущие guards, риск, Smart Entry, TOP-1 и модель сопровождения сохранены.

Предыдущая версия v16.4.0 — открытые новости и качество входа
- RSS CoinDesk, Cointelegraph, Decrypt: общий независимый кэш; матчинг по всем парам после фильтра объёма.
- Свежие значимые риски блокируют новые сигналы для соответствующей монеты; рыночные макрособытия — для всех. /news, /news SOLUSDT.
- Дополнительная проверка пробоя, устойчивости объёма, ATR стопа и net R:R после модельных расходов.
- /signal_debug SOLUSDT: сохранённый снимок входа и результат; альтернативный режим observe не создаёт shadow.
- Replay --compare-entry-guard сравнивает новые и прежние правила без подмены исторических новостей.
- Bybit REST guard, TOP-1, Smart Entry, старые записи и стоп на ТВХ после TP2 сохранены.

Предыдущая версия v16.3.2 — стоп на ТВХ после TP2
- Новые сигналы: после TP1 исходный стоп; после TP2 стоп на фактическую ТВХ (со следующей 1m свечи).
- Правило зафиксировано при создании сигнала. Открытые ранее позиции не меняют обещанное сопровождение; версия схемы сохранена.
- Backtest использует то же новое правило. Частичные PnL и уведомления берутся из сохранённого состояния.
- Все предыдущие фильтры, TOP-1, Smart Entry, доли 40/35/25%, TTL и Bybit guards сохранены.

Предыдущая версия v16.3.1 — Bybit REST/WS isolation
- retCode 10006 на public kline: REST полностью на паузе, но LIVE-анализ на проверенном WS допускается.
- HTTP 403/418, HTTP 429, другие retCode, неизвестные и восстановленные паузы оставляют LIVE закрытым.
- Более плавное восстановление REST, счётчик повторов 10006 за 15 минут; лимиты не повышаются.
- TOP-1 / Smart Entry показывают раздельные причины hard API pause, news/DB и shadow.
- Риск, Score, TTL, подтверждения, действующие пользователи и БД сохранены.

Предыдущая версия v16.3.0:
- LIVE 5m/15m по умолчанию; 1h/4h остаются контекстом и доступны по флагу.
- Ускорена обработка закрытий, повторы временных отказов строго до окончания конкурса.
- Shadow по умолчанию не создаёт новые позиции; явное включение LIVE новых стратегий из админки.
- Свежайшая достоверная WS-котировка, приоритет времени над источником.
- TOP-1 ручного поиска также учитывает план ТВХ.
- Резерв доставленного сигнала не удаляется при ошибке активации БД.
- Текстовая рассылка при недоступном графике; исходные лимиты, подтверждения и 24ч TTL сохранены.
- Исправлена обработка отсутствующих taker-buy данных в CSV.
 
Предыдущие изменения v16.2.3:
- FIX: адаптивный минимальный SL от нормального ATR, без подрезания структурного стопа.
- FIX: TP2/TP3 не используют уровни за предыдущей целью, границы TP проверяются одинаково при планировании ТВХ.
- FIX: отбой от поддержки/сопротивления с реальным касанием, подтверждённым закрытием и структурным SL.
- FIX: минимальный риск Smart Entry сравнивается с тем же допуском округления, что и основной анализ.
- Пробой из боковика 5m проверяется только с усиленным подтверждением 15m и реальным CVD.
- /setups: уникальная статистика детекторов и отказов за 15 минут; /test_strategy показывает причины до кандидата.
- breakout: фиксированный уровень 20 свечей, пробой, касание и подтверждение в течение 4 свечей.
- План входа ограничен зоной исходного ретеста, SL за экстремумом; без расширения риска за лимит.
- meme_momentum/VWAP: SL за недавним локальным экстремумом; сохранены остальные условия.
- Коррелированные импульсные стратегии: запрет при сильном встречном движении BTC.
- TOP-1 ранжирует рассчитанную ТВХ; штраф за удаление от ретеста. Уведомления TP+закрытие остатка.
- Offline replay: консервативное приближение входа после конкурса по минутным open; не полный LIVE-бэктест.
- Проверяются допустимые варианты ТВХ, включая исходный вход, если ретест невалиден.
- Для пробоев и тренда дополнительно проверяется сохранённый структурный уровень.
- Smart Money не подменяет обязательную ТВХ FVG серединой произвольной свечи.
- /selection показывает цену и причину отказа каждого варианта ТВХ.
- Проверка закрытых свечей до TOP-1 и повторная проверка исходного уровня на ТВХ.
- /directions, /direction, /direction_stats для администратора. По умолчанию guarded.
- Сохранены Score, Quality, ограничения риска, лимит рассылки, модель TP/SL и TTL.
- /selection показывает детали последних отказов в автоконкурсе.
- /selection24 проверяет исходный фильтр по сохранённым признакам eligible за 24 часа.
- /candidates выводит общий итог и страницы. История прошлых версий сохранена.
- Учитываются свежие котировки publicTrade как резерв WS. Время берётся из сделки.
- Повтор подписки при остановке данных ticker, даже когда соединение отвечает на ping.
- /cvd_status проверяет по объёму 3 и 10 закрытых свечей 5m. /ticker_debug и /errors расширены.
- Ограничены одновременные переподключения. REST backoff и фильтры допуска сохранены.
- Структурный конфирм и проверка пространства по плановой ТВХ.
- SMART ENTRY + SMART MONEY LIVE + компактное сопровождение
- Ожидание ТВХ после TOP-1, сохранение в БД, повторная проверка перед отправкой.
- SM: sweep → CHOCH → FVG, затем реальный ретест. 19 стратегий.
- Один автоматический сигнал на закрытие 5m (общий конкурс 5m/15m/1h/4h), /selection.
- Отбор: направленный конфирм + пространство; рейтинг Score, достижимость целей и история net R.
- Ручной запрос — только запросившему пользователю, без рассылки его результата всем.
- balanced — экспериментальный профиль только в сравнении SHADOW.
- Минимум 2 разных типа конфирмов, направленное подтверждение и правила групп стратегий.
- Ретест + закрытие пробоя считаются одним структурным конфирмом.
- /balanced_stats — сравнение с adaptive только по общим новым снимкам.
- LIVE meme_reversal на 5m: подтверждённый разворот после пампа/дампа; /meme_stats.
- 4 LIVE варианта: breakout_1h, sweep_1h, breakout_4h, trend_4h. Прежние стратегии/настройки сохранены.
- /tf_score, /tf_stats; старшие варианты требуют согласования 4h и 1h, пространства и реального сетапа.
- В v15.9.6.3: JSON heartbeat/ACK, консервативная история CVD, OI checkpoints, REST backoff и устойчивость Turso.
- Короткая карточка сигнала, активные/мои, уведомления TP/SL.
- Сохранены модель закрытия, настройки и БД. Новые записи имеют release 16.2.3.
- Ранний LIVE сигнал до пробоя: сжатие, объём, направленное CVD; /early.
- Ограничены цели по робастному TR/ТФ, риск, погоня за импульсом; без бонуса за раздутый R:R.
- Новый профиль adaptive: дополнительные баллы и настраиваемый минимум применимых конфирмов.
- Сохранены обязательные проверки риска, R:R, объёма, цены, funding, новостей и REST.
- Режимы strict combined и baseline сохранены, параллельный сравнительный SHADOW.
- Диагностика trend 15m/1h, адаптивное пространство по ATR и риску.
- Гипотезы не подтверждены историческим или live тестированием.
- Все 6 экспериментальных конфирмов и альтернативный скоринг из BACKTEST v1.0.
- По умолчанию adaptive, управляемые профили глобально/по стратегиям; baseline для возврата.
- OI из Bybit ticker WS после накопления часа, прежний лимитированный REST-резерв.
- Отдельная статистика профилей и заблокированных сетапов; TTL/история сохранены.
- Гипотезы не подтверждены реальным 90-дневным бэктестом.
- Режимы LIVE/SHADOW/OFF, отдельный порог каждой стратегии, сохранение в БД.
- Теневой мониторинг 1m WS (без дополнительного REST), отдельная модель и статистика.
- Исправлен /top; отчёты по направлениям, стратегиям, версиям и конфирмам.
- Формула Score и исходные сетапы не переобучены на 25 сделках.
- TTL 24ч для новых сигналов, раздельные страницы истории и прозрачный статус сопровождения.
- Уведомления о закрытии хранятся в очереди БД до доставки или подтверждённого отказа.
- CVD по реальным публичным сделкам с проверкой подписки, полноты объёма и окна закрытых свечей.
- Шесть независимых динамических шардов WebSocket; без REST-запросов CVD.
- Настраиваемый live Signal Score, шаг цены биржи, проверка отбоя, общая доставка, список пользователей.
- Bybit V5 public linear market data; Binance выбирается при перезапуске.
- Раздельные свечи, метаданные, лимиты и статистика; без смешения активных сигналов.
- REST: раздельная диагностика HTTP 418, HTTP 429 и локальной паузы веса.
- REST: свой резерв за минуту/5 мин отдельно от наблюдаемого веса общего IP.
- REST: фоновая догрузка/очередь OI ждут свежего высокого веса IP до 90 с.
- Bootstrap: запрашиваются диапазоны пропущенных закрытых свечей; холодная история — 200.
- News: единый фоновой refresh с проверкой свежести, без параллельных SQL из анализаторов.
- WS: диагностика возраста источников и два разнесённых повтора временного отказа.
- ENGINE_VERSION=159 (Bybit), 158 (Binance) и действующие live guards, пороги, стратегии и символы сохранены.
- Диагностика shadow и точных причин отказа, отдельный журнал v15.8.
- Более свежая из действительных WS-цен: kline или 24hr ticker; ограниченный повтор события при временной нехватке данных.
- Независимый поток сопровождения сигналов при сбоях Turso.
- Учёт маршрутов REST и веса IP; пауза сохраняется с запасом.
- Торговые пороги, 12 стратегий и защита live при бане сохранены.
- Проверка временных границ OHLC, непрерывности и актуальности истории.
- Восстановление пропусков без массового REST при reconnect.
- Сохранение антибан-паузы, единый REST budget, контроль свежести перед отправкой.
- Повторная проверка блокировок и модели риска при резервировании.
- Переиспользование потоков сканера; отдельный ограниченный поиск вручную.
- Статистика v15.8 отделена от предыдущих версий; схема БД совместима.
- 12 стратегий и Signal Score v15.5, OHLC lifecycle 154.
- WS !ticker@arr и !markPrice@arr вместо REST в горячем пути.
- Только 5m WS для скана; 15m/1h/4h из полных закрытых 5m.
- Отдельный 1m WS для сопровождения активных сигналов.
- REST pause persisted; во время запрета только наблюдение при доступных WS.
- Ручной список (142 исходных пары) + top-80 USDT perpetual; верификация exchangeInfo.
- Реальный охват уникальных монет за 5 минут, отдельно от партии 32.
- Turso или SQLite WAL, команды миграции, резервного копирования и восстановления.
- Офлайн CSV-бэктест и Telegram webhook/polling (явная настройка).
- Бот не размещает ордера; балл не вероятность прибыли.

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
import hmac
import hashlib
import html
import math
import gzip
import base64
import io
import argparse
import sqlite3
import tempfile
import random
from copy import deepcopy
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP, ROUND_FLOOR, ROUND_CEILING, localcontext
from pathlib import Path
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit, urljoin
import xml.etree.ElementTree as ET
import websocket
from collections import deque, OrderedDict
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from concurrent.futures import ThreadPoolExecutor, as_completed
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
    # Flask run() работает в главном потоке; SystemExit передаёт управление finally.
    raise SystemExit(0)


signal.signal(signal.SIGTERM, _graceful_shutdown)
signal.signal(signal.SIGINT, _graceful_shutdown)

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 512 * 1024

TURSO_URL = os.environ.get('TURSO_URL', '').replace('libsql://', 'https://').rstrip('/')
TURSO_TOKEN = os.environ.get('TURSO_TOKEN', '')
TOKEN = os.environ.get('TOKEN', '')
OFFLINE_MODE = any(x=='--backtest' or x.startswith('--backtest=') for x in sys.argv)
DB_CLI = any(x.split('=',1)[0] in ('--migrate-to-sqlite','--backup-db','--restore-db') for x in sys.argv)
DB_MODE = os.environ.get('DB_MODE','turso').strip().lower()
DB_PATH = os.environ.get('DB_PATH','./trade_center.db')
EXCHANGE = os.environ.get('MARKET_EXCHANGE','bybit').strip().lower()
if EXCHANGE not in ('bybit','binance'):
    raise ValueError('MARKET_EXCHANGE: bybit or binance')
BYBIT_REST = 'https://api.bybit.com'
BYBIT_WS = 'wss://stream.bybit.com/v5/public/linear'
EXCHANGE_NAME = EXCHANGE.upper()
TV_SUFFIX = '.P' if EXCHANGE == 'bybit' else ''

SQLITE_BACKUP_DIR = os.environ.get('SQLITE_BACKUP_DIR','')
if DB_MODE not in ('turso','sqlite'):
    raise ValueError('DB_MODE: turso or sqlite')
if DB_MODE=='sqlite' and (os.environ.get('RENDER_SERVICE_ID') or os.environ.get('RENDER')=='true') and not DB_CLI and not OFFLINE_MODE:
    if os.environ.get('SQLITE_PERSISTENT_DISK_CONFIRMED','0')!='1':
        raise RuntimeError('SQLite on Render requires a persistent disk; set SQLITE_PERSISTENT_DISK_CONFIRMED=1 only after mounting one')

if OFFLINE_MODE:
    TOKEN = 'offline-token'
    TURSO_TOKEN = 'offline-token'
    TURSO_URL = 'https://example.invalid'

WEBHOOK_SECRET = os.environ.get('WEBHOOK_SECRET', '')
# Без отдельной настройки используем секрет, производный от TOKEN, а не TOKEN в URL.
if not WEBHOOK_SECRET and TOKEN:
    WEBHOOK_SECRET = hashlib.sha256(('tc-webhook-v15.4:' + TOKEN).encode()).hexdigest()
if WEBHOOK_SECRET and not re.fullmatch(r'[A-Za-z0-9_-]{1,256}', WEBHOOK_SECRET):
    raise ValueError('WEBHOOK_SECRET: 1–256 символов A-Z a-z 0-9 _ -')
BOT_USERNAME = os.environ.get('BOT_USERNAME', '')
ADMIN_IDS = [int(x) for x in os.environ.get('ADMIN_IDS', '').split(',') if x.strip().isdigit()]
SUPPORT_USERNAME = os.environ.get('SUPPORT_USERNAME', '@TradeCenterXXX')
RENDER_URL = os.environ.get('RENDER_URL', '').rstrip('/')
PORT = int(os.environ.get('PORT') or 8080)
TELEGRAM_MODE=os.environ.get('TELEGRAM_MODE','webhook').strip().lower()
if TELEGRAM_MODE not in ('webhook','polling'):
    raise ValueError('TELEGRAM_MODE: webhook or polling')
BAN_STATE_PATH=os.environ.get('BAN_STATE_PATH',os.path.join(os.path.dirname(os.path.abspath(DB_PATH)),'tc_ban_v156.json') if DB_MODE=='sqlite' else '/tmp/tc_ban_v156.json')

# A user-specified legacy cache/ban path cannot leak Binance data into Bybit.
if EXCHANGE == 'bybit':
    BAN_STATE_PATH += '.bybit'

if RENDER_URL and not RENDER_URL.startswith(('http://', 'https://')):
    RENDER_URL = 'https://' + RENDER_URL

if not DB_CLI and (not TOKEN or (DB_MODE=='turso' and (not TURSO_TOKEN or not TURSO_URL))):
    print('FATAL: требуется TOKEN; для Turso — TURSO_URL и TURSO_TOKEN')
    sys.exit(1)
if not RENDER_URL and not OFFLINE_MODE and not DB_CLI and TELEGRAM_MODE=='webhook':
    print('WARN: RENDER_URL не задан — вебхук не будет установлен')

MIN_RR = 1.8
# Ограничение модельного движения цены × плечо, НЕ риск всего депозита.
MAX_MODEL_MARGIN_LOSS_PCT = 15.0
MAX_ACCOUNT_RISK_PCT = MAX_MODEL_MARGIN_LOSS_PCT  # legacy alias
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
PRICE_DRIFT_MAX = 0.02
MIN_DEPTH_USD = 50_000
CORRELATION_LOCK_HOURS = 1
SHORT_COOLDOWN_SEC = 300

FUNDING_CACHE_TTL = 900
DEPTH_CACHE_TTL = 60
OI_CACHE_TTL = 600
TICKERS_CACHE_TTL = 900
DEPTH_LIMIT = 50

USER_SIGNAL_COOLDOWN_SEC = 30
CLOSE_CHECK_INTERVAL = 60
PARTIAL_TP_CHECK_INTERVAL = 30
SENT_SIGNALS_TTL_DAYS = 30
SIGNAL_TTL_HOURS = 24

WS_CHUNK_SIZE = 50
WS_RECONNECT_MAX_DELAY = 300
BOOTSTRAP_KLINES_LIMIT = 200
# 204 complete hourly bars ensure at least 50 aligned closed 4h bars.
BOOTSTRAP_BYBIT_1H_LIMIT = 204
HISTORY_TFS=('5m','15m','1h','4h')
HISTORY_DB_CACHE_ENABLED=os.getenv('HISTORY_DB_CACHE_ENABLED','1')=='1'
HISTORY_DB_CACHE_TABLE='market_history_cache_v1646'
HISTORY_DB_SHARDS=16
HISTORY_DB_SAVE_SEC=600
HISTORY_DB_MAX_ENCODED=384_000
HISTORY_DB_MAX_DECODED=4_000_000
HISTORY_DB_RESTORE_GRACE=45
HISTORY_DB_FIRST_SAVE_SEC=120
BOOTSTRAP_VOLUME_ONLY=os.getenv('BOOTSTRAP_VOLUME_ONLY','1')=='1'
_history_db_ready=threading.Event()
_history_db_status_lock=threading.Lock()
_history_db_status=dict(loaded=0,saved=0,loaded_at=0,saved_at=0,error='',restored=False)
WS_BOOTSTRAP_LIMIT = BOOTSTRAP_KLINES_LIMIT  # совместимость диагностических команд
WS_BOOTSTRAP_COOLDOWN = 300
BACKGROUND_PRESSURE_COOLDOWN_SEC = 90
BOOTSTRAP_CLOSE_GRACE_SEC = 5
BOOTSTRAP_SLEEP = 1.0  # основной интервал запросов регулирует RateLimiter
WS_MAX_PRICE_AGE_SEC = 15
WS_HISTORY_LIMIT = 600
INTERVAL_MS = {'1m': 60_000, '5m': 300_000, '15m': 900_000,
               '1h': 3_600_000, '4h': 14_400_000}
TP_WEIGHTS = (0.40, 0.35, 0.25)
LIFECYCLE_VERSION = 154
MAX_CLOCK_SKEW_MS = 5_000
KLINE_CACHE_PATH = os.environ.get('KLINE_CACHE_PATH',
    os.path.join(os.path.dirname(os.path.abspath(DB_PATH)),'tc_klines_v154.json.gz')
    if DB_MODE=='sqlite' else '/tmp/tc_klines_v154.json.gz')

if EXCHANGE == 'bybit' and KLINE_CACHE_PATH:
    KLINE_CACHE_PATH += '.bybit'
SCAN_TIMEOUT_SEC = 120
SCAN_WORKERS = max(1,min(6,int(os.getenv('SCAN_WORKERS','4'))))
ENGINE_VERSION = 159 if EXCHANGE == 'bybit' else 158
RELEASE_VERSION = '17.1.1'  # frozen entry confirmations; separate audit cohort
APP_VERSION = '17.1.1'
STOP_POLICY = 'entry_after_tp2'
STOP_POLICY_FIRST_RELEASE = '16.3.2'  # fallback when an older snapshot was unavailable
BYBIT_WS_ONLY_DURING_KLINE_LIMIT = os.getenv('BYBIT_WS_ONLY_DURING_KLINE_LIMIT','1') == '1'
DEFAULT_QUALITY_PROFILE = 'adaptive'
QUALITY_DEFAULT_MIN = 1
QUALITY_PROFILES = ('baseline','trend','cvd','oi','retest','fakeout','space','strategy_score','combined_no_cvd','combined','adaptive')
QUALITY_TEST_PROFILES = QUALITY_PROFILES+('balanced',)
QUALITY_BALANCED_MIN = 2
QUALITY_BALANCED_TREND = frozenset(('trend','meme_momentum','pump_dump','trend_4h'))
QUALITY_KEYS = ('trend','cvd','oi','retest','fakeout','space')
QUALITY_BREAKOUT = frozenset(('breakout','squeeze_breakout','bos_choch','breakout_1h','breakout_4h'))
QUALITY_BASE_WEIGHTS = {'structure':20,'trend':15,'volume':15,'liquidity_cvd':15,'entry':15,'rr':10,'oi':5,'funding':5}
QUALITY_WEIGHTS = {
 'trend':dict(structure=15,trend=30,volume=10,liquidity_cvd=15,entry=10,rr=10,oi=5,funding=5),
 'breakout':dict(structure=15,trend=15,volume=25,liquidity_cvd=15,entry=10,rr=10,oi=5,funding=5),
 'reversal':dict(structure=25,trend=5,volume=10,liquidity_cvd=20,entry=20,rr=10,oi=5,funding=5),
 'oi':dict(structure=15,trend=10,volume=15,liquidity_cvd=15,entry=15,rr=10,oi=15,funding=5)}
QUALITY_SHADOW_REASONS = ('quality_blocked','quality_score_below')
DEFAULT_SHADOW_STRATEGIES = frozenset()  # all strategies live in v16.4.3
SHADOW_MAX_ACTIVE = 24
SHADOW_MAX_PER_STRATEGY = 4
SHADOW_TABLE = 'shadow_signals_v1594'
JOURNAL_TABLE = 'candidate_journal_v1596_bybit' if EXCHANGE == 'bybit' else 'candidate_journal_v1596_binance'
JOURNAL_INDEX = 'idx_candidates_observed_v1596_bybit' if EXCHANGE == 'bybit' else 'idx_candidates_observed_v1596_binance'
STRATEGY_TF = {
    'breakout':'5m', 'bounce':'15m', 'trend':'1h', 'meme_momentum':'5m',
    'pump_dump':'5m', 'range_trade':'15m', 'vwap_reversion':'15m',
    'liquidity_sweep':'15m', 'bos_choch':'15m', 'orderblock_fvg':'15m',
    'squeeze_breakout':'5m', 'oi_divergence':'15m',
    'breakout_1h':'1h', 'sweep_1h':'1h', 'breakout_4h':'4h', 'trend_4h':'4h',
    'meme_reversal':'5m', 'smart_money':'15m', 'early_impulse':'5m',
}
CORE_VERSION='17.1.1'
CORE_FAMILIES={
    'trend':frozenset(('trend','trend_4h')),
    'breakout':frozenset(('breakout','breakout_1h','breakout_4h','squeeze_breakout','bos_choch')),
    'reversal':frozenset(('liquidity_sweep','sweep_1h','pump_dump','meme_reversal','oi_divergence')),
    'smart_money':frozenset(('smart_money','orderblock_fvg')),
    'range':frozenset(('bounce','range_trade','vwap_reversion')),
    'impulse':frozenset(('meme_momentum','early_impulse')),
}
CORE_STRATEGY_FAMILY={st:family for family,names in CORE_FAMILIES.items() for st in names}
if len(CORE_STRATEGY_FAMILY)!=len(STRATEGY_TF) or set(CORE_STRATEGY_FAMILY)!=set(STRATEGY_TF):
    raise RuntimeError('Incomplete 17.0 strategy catalogue')
CORE_UNIFORM_WEIGHTS=dict(setup=23,context=17,entry=15,volume=12,flow=9,geometry=19,derivatives=5)
CORE_WEIGHTS={
    'trend':dict(setup=20,context=25,entry=15,volume=10,flow=7,geometry=18,derivatives=5),
    'breakout':dict(setup=25,context=15,entry=15,volume=15,flow=8,geometry=17,derivatives=5),
    'reversal':dict(setup=26,context=13,entry=17,volume=10,flow=12,geometry=17,derivatives=5),
    'smart_money':dict(setup=27,context=15,entry=18,volume=9,flow=8,geometry=18,derivatives=5),
    'range':dict(setup=25,context=16,entry=16,volume=10,flow=8,geometry=20,derivatives=5),
    'impulse':dict(setup=22,context=15,entry=14,volume=18,flow=12,geometry=14,derivatives=5),
}
assert all(sum(weights.values())==100 and set(weights)==set(CORE_UNIFORM_WEIGHTS) for weights in CORE_WEIGHTS.values())
CORE_CONFLICT_MARGIN=5.
CORE_PREVIOUS_WEIGHT=.25  # historical models are weaker than current evidence
CORE_HISTORY_LIMIT=24.
HIGHER_TF_STRATEGIES = frozenset(('breakout_1h','sweep_1h','breakout_4h','trend_4h'))
SIGNAL_TIMEFRAMES = ('5m','15m','1h','4h')  # supported / historical
# All four timeframes enabled in code. The old Render environment variable
# LIVE_SIGNAL_TFS is intentionally ignored; per-strategy admin controls remain.
LIVE_SIGNAL_TFS = frozenset(SIGNAL_TIMEFRAMES)
NEW_STRATEGIES = frozenset(('bos_choch','orderblock_fvg','squeeze_breakout','oi_divergence'))
# Explicit all-live release; do not allow obsolete Render flags to silently
# turn strategies off. Per-strategy admin off/live is still persistent.
SHADOW_ONLY = False
NEW_STRATEGIES_LIVE = True
SHADOW_TRACKING_ENABLED = False
ALL_LIVE_ACTIVATION_ID = '16.4.3-all-live'
LIVE_SCORE_FLOOR = 75
AUTO_UNIVERSE_TOP_N = max(0,min(120,int(os.environ.get('AUTO_UNIVERSE_TOP_N','80'))))
AUTO_UNIVERSE_MIN_VOLUME = 10_000_000
IMPULSE_RADAR_ENABLED = os.getenv('IMPULSE_RADAR_ENABLED','1')=='1'
IMPULSE_RADAR_ALERTS = False  # silent radar: legacy environment flag cannot enable alerts
IMPULSE_RADAR_MAX_EXTRA = 10
IMPULSE_RADAR_HOLD_SEC = 1800
IMPULSE_RADAR_REST_SEC = 300  # only the existing all-market request, healthy Bybit
IMPULSE_RADAR_NEWS_SEC = 7200
IMPULSE_RADAR_NOTIFY_SEC = 300
TICKER_WS_MAX_AGE = 120
FUNDING_WS_MAX_AGE = 120
REST_METADATA_MAX_AGE = 86400
EVENT_BATCH = max(8,min(96,int(os.getenv('EVENT_BATCH','48'))))
EVENT_FRESH_SEC = 120
JOURNAL_MAX = 4000
JOURNAL_RETENTION_DAYS = 30
BROADCAST_QUEUE_MAX = 1024
# Fixed UTC candle-close cohort. 75s collection + 45s maximum delivery freshness.
# No REST polling, no extrapolated probability and no auto threshold reduction.
SELECTION_COLLECT_SEC = 75
SELECTION_HISTORY_DAYS = 30
SELECTION_HISTORY_LIMIT = 5000
SELECTION_COST_PCT = 0.16  # model round-trip cost assumption; NOT actual account fees
SELECTION_PRIOR_N = 12
SELECTION_MIN_DIRECTION_N = 8  # legacy diagnostic compatibility
SELECTION_PREVIOUS_MODEL_WEIGHT = .35
SELECTION_STRATEGY_WEIGHT = 30.
SELECTION_SIDE_WEIGHT = 10.
SMART_TABLE = 'smart_entries_v1600'
SMART_MAX_PENDING = 64
SMART_WAIT_MIN = {'5m':20,'15m':45,'1h':90,'4h':120}
SMART_QUOTE_MAX_AGE = 8
SMART_DELIVERY_RETRIES = 3  # only after verified zero signal send attempts
SMART_ENTRY_MAX_DRIFT = .001  # only favorable-side quote, within 0.1% AND 10% of stop distance


NEWS_WINDOW_BEFORE_MIN = 5
NEWS_WINDOW_AFTER_MIN = 5
NEWS_CURRENCIES = ('USD', 'USDT')
NEWS_CACHE_MAX_AGE = 30  # сохранён исходный предел свежести
NEWS_REFRESH_INTERVAL = 15
NEWS_REFRESH_RETRY = 15

LIQ_CACHE_TTL = 300
LIQ_MAX_EVENTS = 1000
LIQ_WS_ENABLED = EXCHANGE == 'binance' and os.environ.get('LIQ_WS_ENABLED', '0') == '1'

ANALYZE_DEBUG = os.environ.get('ANALYZE_DEBUG', '1') == '1'
_analyze_reject_stats = {}
_recent_symbol_rejects = OrderedDict()
_candidate_outcomes = {}
_delivery_outcomes = {}
_analyze_reject_lock = threading.Lock()
_analyze_reject_last_reset = time.time()


def _reject(reason, symbol=''):
    if not ANALYZE_DEBUG:
        return
    key = re.sub(r'\d+\.?\d*', '*', str(reason))
    with _analyze_reject_lock:
        _analyze_reject_stats[key] = _analyze_reject_stats.get(key, 0) + 1
        if symbol:
            _recent_symbol_rejects[symbol]=(time.time(),str(reason)[:100])
            _recent_symbol_rejects.move_to_end(symbol)
            while len(_recent_symbol_rejects)>1024:_recent_symbol_rejects.popitem(last=False)
    logger.debug('scan_reject %s: %s', symbol, reason)


def _outcome(bucket, reason):
    with _analyze_reject_lock:
        bucket[reason] = bucket.get(reason, 0) + 1


def _reset_reject_stats_if_needed():
    global _analyze_reject_last_reset
    now = time.time()
    if now - _analyze_reject_last_reset > 3600:
        with _analyze_reject_lock:
            _analyze_reject_stats.clear()
            _candidate_outcomes.clear()
            _delivery_outcomes.clear()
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
    msg = str(msg)
    for secret in (TOKEN, TURSO_TOKEN, WEBHOOK_SECRET):
        if secret:
            msg = msg.replace(secret, '[REDACTED]')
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
    'TURBOUSDT',
    'NEIROUSDT', 'PNUTUSDT', 'ACTUSDT', 'GOATUSDT', 'MOODENGUSDT',
    'MUBARAKUSDT', 'TSTUSDT', 'BROCCOLIUSDT', 'BANUSDT', 'CHILLUSDT',
    '1000PEPEUSDT', '1000SHIBUSDT', '1000BONKUSDT', '1000FLOKIUSDT',
    '1000RATSUSDT', '1000CATUSDT',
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
    'ttl_hours': SIGNAL_TTL_HOURS,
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
    'ttl_hours': SIGNAL_TTL_HOURS,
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
    'ttl_hours': SIGNAL_TTL_HOURS,
    'funding_max': 0.15,
    'leverage_max': 10,
}

PROFILE_SCALP = {
    'min_volume_24h': 500_000,
    'min_risk_pct': 0.5,
    'max_risk_pct': 3.0,
    'min_rr': 1.5,
    'min_volume_surge': 1.5,
    'min_candle_impulse': 0.05,
    'min_confidence': 60,
    'tp_mults': {'range_trade': [1.0, 1.8, 2.5],
                 'vwap_reversion': [1.0, 1.5, 2.0],
                 'liquidity_sweep': [1.5, 2.0, 2.5],
                 'bounce': [1.0, 1.8, 2.5]},
    'atr_mult': 1.5,
    'offset_atr': 0.10,
    'ttl_hours': SIGNAL_TTL_HOURS,
    'funding_max': 0.05,
    'leverage_max': 10,
}

_dynamic_settings = {
    'min_confidence_override': None,
    'live_score_override': None,
    'ttl_override': None,
    'min_rr_override': None,
    'min_volume_override': None,
    'all_live_activation': None,
    'disabled_strategies': set(),
    'shadow_strategies': set(DEFAULT_SHADOW_STRATEGIES),
    'live_strategies': set(),
    'strategy_scores': {},
    'tf_scores': {},
    'direction_modes': {},
    'quality_profile': DEFAULT_QUALITY_PROFILE,
    'strategy_quality': {},
    'quality_min_confirmations': QUALITY_DEFAULT_MIN,
    'disabled_symbols': set(),
}
_dynamic_settings_lock = threading.Lock()


def get_dynamic_confidence(profile):
    with _dynamic_settings_lock:
        if _dynamic_settings['min_confidence_override'] is not None:
            return _dynamic_settings['min_confidence_override']
    return profile['min_confidence']


def required_signal_score(profile, strategy=None):
    with _dynamic_settings_lock:
        override=_dynamic_settings['live_score_override']
        legacy=_dynamic_settings['min_confidence_override']
        specific=_dynamic_settings.get('strategy_scores',{}).get(strategy,0)
        tf_score=_dynamic_settings.get('tf_scores',{}).get(STRATEGY_TF.get(strategy),0)
    base=override if override is not None else max(LIVE_SCORE_FLOOR, legacy if legacy is not None else profile['min_confidence'])
    return max(base,specific,tf_score)

def live_score_label():
    # The default profiles have scores <=75; preserve a previously higher legacy override.
    with _dynamic_settings_lock:
        value=_dynamic_settings['live_score_override']
        legacy=_dynamic_settings['min_confidence_override']
    if value is not None:
        return f'{value:g}/100 (вручную)'
    return f'{max(LIVE_SCORE_FLOOR,legacy or 0):g}/100 (авто)'


def score_allowed(sig,profile):
    try:
        score=float(sig.get('confidence',0))
        return math.isfinite(score) and required_signal_score(profile,sig.get('strategy'))<=score<=100
    except (ValueError,TypeError):
        return False


def get_dynamic_ttl(profile):
    # Fixed by product policy for newly created signals; old DB expiry stays intact.
    return SIGNAL_TTL_HOURS


def get_dynamic_min_rr(profile):
    with _dynamic_settings_lock:
        if _dynamic_settings['min_rr_override'] is not None:
            return _dynamic_settings['min_rr_override']
    return profile['min_rr']


def get_dynamic_min_volume(profile):
    with _dynamic_settings_lock:
        if _dynamic_settings['min_volume_override'] is not None:
            return _dynamic_settings['min_volume_override']
    return profile['min_volume_24h']


def is_strategy_enabled(strategy):
    return strategy_mode(strategy) != 'off'


def strategy_mode(strategy):
    if STRATEGY_TF.get(strategy) not in LIVE_SIGNAL_TFS:
        return 'off'
    with _dynamic_settings_lock:
        if strategy in _dynamic_settings['disabled_strategies']:
            return 'off'
        shadow=strategy in _dynamic_settings.get('shadow_strategies',DEFAULT_SHADOW_STRATEGIES)
        explicit_live=strategy in _dynamic_settings.get('live_strategies',set())
    if SHADOW_ONLY or shadow or (strategy in NEW_STRATEGIES and not (NEW_STRATEGIES_LIVE or explicit_live)):
        return 'shadow' if SHADOW_TRACKING_ENABLED else 'off'
    return 'live'


def is_strategy_live(strategy):
    return strategy_mode(strategy)=='live'


def set_strategy_control(name, mode=None, score=None, change_score=False):
    if name not in STRATEGY_TF or (mode is not None and mode not in ('live','shadow','off')):
        return False
    if change_score and score is not None and (type(score) is not int or not 70<=score<=95):
        return False
    with _dynamic_settings_lock:
        data={k:sorted(v) if isinstance(v,set) else v for k,v in _dynamic_settings.items()}
        disabled=set(data.get('disabled_strategies',[]))
        shadow=set(data.get('shadow_strategies',DEFAULT_SHADOW_STRATEGIES))
        live=set(data.get('live_strategies',[]))
        scores=dict(data.get('strategy_scores',{}))
        if mode is not None:
            disabled.discard(name)
            shadow.discard(name)
            live.discard(name)
            if mode=='off': disabled.add(name)
            if mode=='shadow': shadow.add(name)
            if mode=='live': live.add(name)
        if change_score:
            if score is None: scores.pop(name,None)
            else: scores[name]=score
        data.update(disabled_strategies=sorted(disabled),shadow_strategies=sorted(shadow),live_strategies=sorted(live),strategy_scores=scores)
        if db_run("INSERT OR REPLACE INTO settings (key,value) VALUES ('dynamic_v154',?)",
                  (json.dumps(data,ensure_ascii=False),)) is None:
            return False
        _dynamic_settings.update(disabled_strategies=disabled,shadow_strategies=shadow,live_strategies=live,strategy_scores=scores)
        return True


def quality_profile(strategy=None):
    with _dynamic_settings_lock:
        return _dynamic_settings.get('strategy_quality',{}).get(strategy,_dynamic_settings.get('quality_profile',DEFAULT_QUALITY_PROFILE))


def quality_requirements(profile):
    if profile=='combined': return QUALITY_KEYS
    if profile=='combined_no_cvd': return tuple(x for x in QUALITY_KEYS if x!='cvd')
    return (profile,) if profile in QUALITY_KEYS else ()


def quality_minimum():
    with _dynamic_settings_lock:
        return _dynamic_settings.get('quality_min_confirmations',QUALITY_DEFAULT_MIN)


def set_quality_minimum(value):
    if type(value) is not int or not 1<=value<=4:
        return False
    with _dynamic_settings_lock:
        data={k:sorted(v) if isinstance(v,set) else v for k,v in _dynamic_settings.items()}
        data['quality_min_confirmations']=value
        if db_run("INSERT OR REPLACE INTO settings (key,value) VALUES ('dynamic_v154',?)",
                  (json.dumps(data,ensure_ascii=False),)) is None:
            return False
        _dynamic_settings['quality_min_confirmations']=value
        return True


def adaptive_confirmations(flags):
    # Not-applicable breakout filters and missing data never earn credit.
    values={'trend':flags.get('adaptive_trend'),'cvd':flags.get('cvd'),
            'oi':flags.get('oi'),'space':flags.get('adaptive_space')}
    if flags.get('breakout_applicable') is True:
        # Retest and breakout close describe one structural event, not two
        # independent confirmations. Do not inflate the adaptive score.
        if flags.get('retest') is True:values['retest']=True
        elif flags.get('fakeout') is True:values['fakeout']=True
    return tuple(k for k,v in values.items() if v is True)


def balanced_filter(flags,strategy):
    # Independent categories, no credit for unavailable or non-applicable inputs.
    evidence=[name for name,flag in (
        ('trend','adaptive_trend'),('cvd','cvd'),('oi','oi'),('space','adaptive_space'))
        if flags.get(flag) is True]
    if strategy in QUALITY_BREAKOUT:
        group='breakout'
        if flags.get('breakout_applicable') is True and (flags.get('retest') is True or flags.get('fakeout') is True):
            evidence.append('breakout')  # one category even when both pass
        required='breakout'
    elif strategy in QUALITY_BALANCED_TREND:
        group='trend'
        required='trend'
    elif strategy in STRATEGY_TF:
        group='reversal'
        required=None
    else:
        return dict(group='unknown',confirmations=evidence,failed=['unknown_strategy'])
    failed=[]
    if len(evidence)<QUALITY_BALANCED_MIN:failed.append('min_two')
    if not any(k in evidence for k in ('trend','cvd','breakout')):
        failed.append('direction_missing')
    if required and required not in evidence:
        failed.append('breakout_missing' if group=='breakout' else 'trend_missing')
    # Reversal: CVD or trend direction plus independent OI/space/other direction.
    return dict(group=group,confirmations=evidence,failed=failed)


def quality_policy(profile,flags,baseline,alternative,minimum,threshold,strategy=None,model=None):
    # The same pure decision rule drives evaluation, snapshot comparison and delivery.
    confirmations=adaptive_confirmations(flags)
    if profile in ('adaptive','balanced'):
        # Identical score to adaptive; compare the additional gate, not a simultaneous reweight.
        score=round(min(100.,alternative+(0 if model==CORE_VERSION else len(confirmations))),1) if alternative is not None else None
        if profile=='balanced':
            detail=balanced_filter(flags,strategy)
            failed=detail['failed']
        else:
            failed=[] if len(confirmations)>=minimum else ['min_confirmations']
    else:
        score=alternative if profile in ('strategy_score','combined_no_cvd','combined') else baseline
        failed=[k for k in quality_requirements(profile) if flags.get(k) is not True]
    passed=(score is not None and score>=max(65,threshold) and not failed and
            (profile not in ('adaptive','balanced') or alternative is not None and alternative>=65))
    result=dict(score=score,failed=failed,pass_filter=bool(passed))
    if profile=='balanced':
        result.update(group=detail['group'],confirmations=detail['confirmations'],minimum=QUALITY_BALANCED_MIN)
    return result


def quality_comparison_groups(rows):
    # One physical virtual position per setup; overlapping profile cohorts share its PnL.
    groups={name:[] for name in QUALITY_TEST_PROFILES}
    observed=0
    for row in rows:
        try: variants=json.loads(row.get('score_features') or '{}').get('quality_variants')
        except (ValueError,TypeError,AttributeError):continue
        if not isinstance(variants,dict):continue
        observed+=1
        for profile in groups:
            value=variants.get(profile)
            if isinstance(value,dict) and value.get('pass_filter') is True:
                groups[profile].append(row)
    return groups,observed


def balanced_pair_summary(rows,field='score_features'):
    # Evaluate both profiles on the exact same observations. Never backfill old rows.
    groups={'adaptive':[],'balanced':[]}
    counts=dict(total=0,both=0,adaptive_only=0,balanced_only=0,neither=0)
    reasons={}
    by_group={}
    for row in rows:
        try: variants=json.loads(row.get(field) or '{}').get('quality_variants')
        except (ValueError,TypeError,AttributeError):continue
        if not isinstance(variants,dict):continue
        a,b=variants.get('adaptive'),variants.get('balanced')
        if not isinstance(a,dict) or not isinstance(b,dict):continue
        if type(a.get('pass_filter')) is not bool or type(b.get('pass_filter')) is not bool:continue
        counts['total']+=1
        ap,bp=a['pass_filter'],b['pass_filter']
        group=b.get('group','unknown')
        if group not in ('breakout','trend','reversal','unknown'):group='unknown'
        nums=by_group.setdefault(group,[0,0,0])
        nums[0]+=1;nums[1]+=int(ap);nums[2]+=int(bp)
        if ap:groups['adaptive'].append(row)
        if bp:groups['balanced'].append(row)
        key='both' if ap and bp else 'adaptive_only' if ap else 'balanced_only' if bp else 'neither'
        counts[key]+=1
        if not bp:
            failed=b.get('failed')
            for reason in failed if isinstance(failed,list) and failed else ['score_below']:
                if reason in ('min_two','direction_missing','breakout_missing','trend_missing','unknown_strategy','score_below'):
                    reasons[reason]=reasons.get(reason,0)+1
    return groups,counts,reasons,by_group


def set_quality_control(profile, strategy=None, clear_all=False):
    if strategy is not None and (strategy not in STRATEGY_TF or clear_all):
        return False
    if profile not in QUALITY_PROFILES and not (strategy is not None and profile=='reset'):
        return False
    with _dynamic_settings_lock:
        data={k:sorted(v) if isinstance(v,set) else v for k,v in _dynamic_settings.items()}
        current=data.get('quality_profile',DEFAULT_QUALITY_PROFILE)
        overrides=dict(data.get('strategy_quality',{}))
        if strategy is None:
            current=profile
            if clear_all: overrides={}
        elif profile=='reset':
            overrides.pop(strategy,None)
        else:
            overrides[strategy]=profile
        data.update(quality_profile=current,strategy_quality=overrides,quality_min_confirmations=data.get('quality_min_confirmations',QUALITY_DEFAULT_MIN))
        if db_run("INSERT OR REPLACE INTO settings (key,value) VALUES ('dynamic_v154',?)",
                  (json.dumps(data,ensure_ascii=False),)) is None:
            return False
        _dynamic_settings.update(quality_profile=current,strategy_quality=overrides,quality_min_confirmations=data['quality_min_confirmations'])
        return True


def higher_tf_failure(strategy,direction,flags,flow):
    # Only new variants: enforce higher-timeframe alignment + room to enter.
    if strategy not in ('breakout_1h','sweep_1h','breakout_4h','trend_4h'):
        return None
    if not isinstance(flags,dict):
        return 'higher_tf_missing'
    want='БЫЧИЙ' if direction=='LONG' else 'МЕДВЕЖИЙ'
    if flags.get('trend_4h')!=want or flags.get('trend_1h') not in (want,'НЕЙТРАЛЬНО'):
        return 'higher_tf_trend'
    if flags.get('adaptive_space') is not True:
        return 'higher_tf_space'
    if flow=='against':
        return 'higher_tf_cvd_against'
    if strategy in ('breakout_1h','breakout_4h') and not (flags.get('retest') is True or flags.get('fakeout') is True):
        return 'higher_tf_breakout'
    return None


def meme_reversal_failure(strategy,direction,features,flags):
    if strategy not in ('meme_reversal','pump_dump'):
        return None
    setup=features.get('meme_reversal') if isinstance(features,dict) else None
    if not isinstance(setup,dict) or not isinstance(flags,dict):
        return 'meme_reversal_missing'
    impulse=_safe_num(setup.get('impulse_pct'))
    retrace=_safe_num(setup.get('retrace'))
    burst=_safe_num(setup.get('impulse_volume'))
    confirm=_safe_num(setup.get('confirm_volume'))
    bars=setup.get('post_bars')
    pattern=setup.get('pattern')
    if (setup.get('confirmed') is not True or direction not in ('SHORT','LONG')
            or setup.get('impulse')!=('pump' if direction=='SHORT' else 'dump')
            or impulse is None or impulse<5 or retrace is None or not .18<=retrace<=.60
            or burst is None or burst<2 or confirm is None or confirm<1.10
            or type(bars) is not int or not 1<=bars<=5
            or pattern not in ('exhaustion','structure_break')
            or (strategy=='pump_dump' and pattern!='structure_break')
            or (pattern=='exhaustion')!=(bars==1)):
        return 'meme_reversal_unconfirmed'
    if flags.get('adaptive_space') is not True:
        return 'meme_reversal_space'
    # Unknown CVD never counts as a confirmation. Actual opposite flow rejects.
    if features.get('cvd')=='against':
        return 'meme_reversal_cvd_against'
    return None


def quality_delivery_valid(sig):
    if not target_guard_valid(sig) or early_failure(sig):return False
    # Recheck the selected policy before reserving AND sending to each recipient.
    f=sig.get('features')
    mode=quality_profile(sig.get('strategy'))
    if mode not in QUALITY_PROFILES:return False
    if isinstance(f,dict) and ('direction_check' in f or f.get('direction_version')):
        if selection_gate(sig,planning=True):return False
    if not isinstance(f,dict) or f.get('quality_profile')!=mode or f.get('quality_passed') is not True:
        return False
    core=f.get('core_v17')
    if core is not None and (not isinstance(core,dict) or core.get('version')!=CORE_VERSION or core.get('veto')):
        return False
    flags=f.get('quality_flags',{})
    if not isinstance(flags,dict) or any(flags.get(k) is not True for k in quality_requirements(mode)):
        return False
    if higher_tf_failure(sig.get('strategy'),sig.get('direction'),flags,f.get('cvd')) or meme_reversal_failure(sig.get('strategy'),sig.get('direction'),f,flags):
        return False
    if mode=='adaptive':
        minimum=quality_minimum()
        if f.get('min_confirmations')!=minimum:
            return False
        decision=quality_policy(mode,flags,_safe_num(f.get('baseline_score')),
                                _safe_num(f.get('alternative_score')),minimum,65,model=(f.get('core_v17') or {}).get('version'))
        if not decision['pass_filter']:return False
        expected=decision['score']
    else:
        expected=_safe_num(f.get('alternative_score' if mode in ('strategy_score','combined','combined_no_cvd') else 'baseline_score'))
    actual=_safe_num(sig.get('confidence'))
    return expected is not None and actual is not None and abs(expected-actual)<1e-8


def is_symbol_enabled(symbol):
    with _dynamic_settings_lock:
        return symbol not in _dynamic_settings['disabled_symbols']


def is_meme_symbol(symbol):
    return symbol.upper() in MEME_SYMBOLS


def get_coin_profile(symbol):
    if is_meme_symbol(symbol):
        return PROFILE_MEME
    if symbol in MAJOR_SYMBOLS:
        return PROFILE_MAJOR
    return PROFILE_ALT


def get_coin_profile_by_regime(symbol, regime):
    if is_meme_symbol(symbol):
        return PROFILE_MEME
    if regime == 'ranging':
        return PROFILE_SCALP
    return get_coin_profile(symbol)


def get_profile_name(symbol, regime=None):
    if is_meme_symbol(symbol):
        return 'meme'
    if regime == 'ranging':
        return 'scalp'
    return 'major' if symbol in MAJOR_SYMBOLS else 'alt'


def _clip01(value):
    try:
        v = float(value)
        return min(1.0,max(0.0,v)) if math.isfinite(v) else 0.5
    except (ValueError,TypeError):
        return 0.5


def _safe_num(value,default=None):
    try:
        v = float(value)
        return v if math.isfinite(v) else default
    except (ValueError,TypeError):
        return default


def adaptive_profile(symbol,regime,strategy,df):
    base = get_coin_profile_by_regime(symbol,regime)
    p = dict(base)
    if df is None or len(df)<30:
        return p
    price = float(df['close'].iloc[-1])
    if not price>0:
        return p
    atr_pct = atr(df['high'],df['low'],df['close']) / df['close']*100
    a = _safe_num(atr_pct.iloc[-1])
    med = _safe_num(atr_pct.iloc[:-1].tail(80).median())
    if not a or not med:
        return p
    # Ограниченная адаптация; максимум дистанции SL и минимальный RR не ослабляются.
    # A percentage floor inherited from HTF profiles can exceed ALL feasible
    # targets on calm 5m/15m markets. Use robust preceding ATR and a conservative
    # absolute distance floor instead; the actual structural stop is never tightened.
    tf=STRATEGY_TF.get(strategy)
    if tf in ('5m','15m'):
        floor=.60 if is_meme_symbol(symbol) else .25
        p['min_risk_pct']=min(base['min_risk_pct'],max(floor,.95*med))
    else:
        p['min_risk_pct']=min(base['min_risk_pct'],max(.4*base['min_risk_pct'],1.2*med))
    # A ranging bounce used a 1.0R TP1 while target_guard requires >=1.05R.
    # Preserve the structural cap and RR checks; no targets are forced past resistance.
    if strategy=='bounce' and regime=='ranging':
        p['tp_mults']={**base['tp_mults'],'bounce':[1.1,1.8,2.5]}
    factor = min(1.35,max(0.65,a/med))
    p['min_candle_impulse'] = max(base['min_candle_impulse']*0.45,
                                  min(base['min_candle_impulse']*1.5,med*0.30))
    recent = volume_surge(df['volume']).iloc[:-1].tail(80).dropna()
    q = _safe_num(recent.quantile(0.70),base['min_volume_surge'])
    mult = 1.0 if strategy in ('breakout','meme_momentum','pump_dump','squeeze_breakout') else 0.9
    p['min_volume_surge'] = min(base['min_volume_surge']*1.3,
                                max(base['min_volume_surge']*0.8,q*mult))
    p['atr_mult'] = base['atr_mult']*min(1.15,max(0.9,1/math.sqrt(factor)))
    p['min_atr_pct'] = max(0.025,med*0.45)
    p['atr_reference_pct'] = med
    return p

# ==================== ВРЕМЯ / РЕЖИМ ====================
def get_time_quality():
    h = msk_now().hour
    if 10 <= h < 16:
        return 'good'
    if 16 <= h < 22:
        return 'volatile'
    return 'low'


def get_scan_interval():
    return 60  # резервный проход; основной запуск по событиям

def market_tf_state(frame):
    if frame is None or frame.empty or len(frame)<50:return None
    try:
        trend=detect_trend(frame['close'])
        strength=_safe_num(adx(frame['high'],frame['low'],frame['close']).iloc[-1])
        if strength is None or trend not in ('БЫЧИЙ','МЕДВЕЖИЙ','НЕЙТРАЛЬНО'):return None
        regime='trending' if strength>25 and trend!='НЕЙТРАЛЬНО' else 'ranging' if strength<20 else 'mixed'
        return dict(trend=trend,adx=strength,regime=regime)
    except (KeyError,ValueError,TypeError,IndexError):
        return None


def market_regime(df1h, df4h, df15=None, df5=None):
    one,four=market_tf_state(df1h),market_tf_state(df4h)
    if one and four:
        opposite=one['trend']!='НЕЙТРАЛЬНО' and four['trend']!='НЕЙТРАЛЬНО' and one['trend']!=four['trend']
        if opposite:return 'mixed'
        if one['regime']==four['regime']:return one['regime']
        # A directional 4h and a sideways 1h are a transition/pullback,
        # not a fully confirmed trend nor a free-standing range.
        return 'mixed'
    state=one or four
    if state:return state['regime']
    for frame in (df15,df5):
        state=market_tf_state(frame)
        if state:return state['regime']
    return 'unknown'


QUALITY_CONTINUATION=frozenset(('breakout','squeeze_breakout','trend','trend_4h',
    'breakout_1h','breakout_4h','meme_momentum','early_impulse'))


def quality_news_available(ctx):
    news=ctx.get('public_news') or {}
    return isinstance(news,dict) and bool(news.get('fresh_sources',0))


def market_direction_guard(sig,frame,df1h,df4h,flow):
    """Use actual closed HTF history, not a directional guess from OI or RSS.
    Do not exclude all reversals: demand a local break + hold and flow if
    both high-timeframe directions oppose a countertrend trade.
    """
    one,four=market_tf_state(df1h),market_tf_state(df4h)
    want='БЫЧИЙ' if sig['direction']=='LONG' else 'МЕДВЕЖИЙ'
    against='МЕДВЕЖИЙ' if sig['direction']=='LONG' else 'БЫЧИЙ'
    states=[x for x in (one,four) if x]
    n=sum(x['trend']==against for x in states)
    detail=dict(h1=one,h4=four,opposed=n,aligned=sum(x['trend']==want for x in states),flow=flow)
    reason=''
    if n==2:
        if sig['strategy'] in QUALITY_CONTINUATION:
            reason='htf_both_against'
        else:
            ref=reference_range(frame)
            turn=bool(ref and confirmed_structure_turn(frame,sig['direction'],ref))
            detail['confirmed_turn']=turn
            if not turn or flow!='aligned':reason='htf_reversal_unconfirmed'
    detail['reason']=reason
    sig['features']['market_direction_v1660']=detail
    return reason


class SignalCoreV17:
    @staticmethod
    def grade(values,weights):
        parts={key:round(weight*_clip01(_safe_num(values.get(key),0.)),3) for key,weight in weights.items()}
        return round(min(100.,sum(parts.values())),1),parts

    @staticmethod
    def build(sig,frame,df15,df1h,df4h,atr_value,profile,ctx,flags):
        f=sig['features']; family=CORE_STRATEGY_FAMILY[sig['strategy']]
        sign=1 if sig['direction']=='LONG' else -1
        want='БЫЧИЙ' if sign==1 else 'МЕДВЕЖИЙ'
        away='МЕДВЕЖИЙ' if sign==1 else 'БЫЧИЙ'
        state=f.get('market_direction_v1660') or {}
        one,four=state.get('h1'),state.get('h4')
        flow=f.get('cvd','unavailable')
        regime=sig.get('regime','unknown')
        # Last closed candle for current direction and frozen validated original
        # pattern if Smart Entry waits for a new candle. A fresh gate and
        # direction_recheck still have to pass before delivery.
        bar=frame.iloc[-1]; av=max(float(atr_value),float(sig['entry'])*1e-8)
        body=sign*float(bar['close']-bar['open'])/av
        placement=_clip01(sign*float(bar['close']-bar['low' if sign==1 else 'high'])/max(float(bar['high']-bar['low']),1e-12))
        try:pattern=direction_pattern(sig,frame,av)
        except (ValueError,TypeError,KeyError,IndexError,ArithmeticError):pattern=dict(ok=False,reason='missing_evidence')
        frozen=ctx.get('core_original_pattern')
        if isinstance(frozen,dict) and frozen.get('ok') is True and ctx.get('core_original_symbol')==sig['symbol']:
            origin_pattern=frozen
        else:origin_pattern=pattern
        pattern_ok=origin_pattern.get('ok') is True
        strong=origin_pattern.get('strong') is True and pattern_ok
        # No score from old detector's self-reported confidence. A verified
        # setup receives evidence, a strong variant a small bounded increment.
        setup=1. if strong else .90 if pattern_ok else .42
        if not pattern_ok and flags.get('breakout_applicable') is True and flags.get('retest') is True:
            setup=.60  # confirmed retest alone is partial, not full pattern
        states=[one,four]
        aligned=sum(bool(x and x.get('trend')==want) for x in states)
        opposed=sum(bool(x and x.get('trend')==away) for x in states)
        known=sum(x is not None for x in states)
        neutral=sum(bool(x and x.get('trend')=='НЕЙТРАЛЬНО') for x in states)
        trend_context=(aligned+.65*neutral+.15*opposed)/2.
        local_state=market_tf_state(frame)
        local_regime=local_state['regime'] if local_state else 'unknown'
        if family in ('trend','breakout','impulse'):
            context=trend_context
            if regime=='trending' and aligned>=1:context=min(1.,context+.1)
        elif family=='range':
            # Trading a range during an established directional market is not
            # rewarded merely because an EMA points in the setup direction.
            fit={'ranging':1.,'mixed':.80,'trending':.30,'unknown':.0}.get(regime,0.)
            context=.65*fit+.35*trend_context
        else:
            fit={'ranging':.9,'mixed':.9,'trending':.65,'unknown':0.}.get(regime,0.)
            context=.50*fit+.50*trend_context
            if opposed==2:context=min(context,.55)
        # Distinguish local consolidation from macro regime without overriding HTF vetoes.
        if local_state:
            if family in ('trend','breakout','impulse') and local_regime=='trending' and local_state['trend']==away:context*=.85
            elif family=='range' and local_regime=='trending':context*=.85
        if known<2:context*=.88
        # Actual completed movement. A huge candle is not a good entry if
        # price has run far from the validated level.
        entry=.55*placement+.45*_clip01(.55+.55*max(0.,body))
        ret=frozen_entry_setup(sig) if sig.get('strategy') in ENTRY_CONFIRM_STRATEGIES else None
        if isinstance(ret,dict):
            distance=sign*(float(sig['entry'])-float(ret.get('trigger',ret['level'])))/max(float(ret['ref']),1e-12)
            entry=min(entry,_clip01(1-.50*max(0.,distance)))
        volume_ratio=_safe_num(f.get('volume_ratio'),0.)
        volume=_clip01(.35+.65*max(0.,volume_ratio)/max(1.,_safe_num(profile.get('min_volume_surge'),1.)*1.25)) if volume_ratio>0 else 0.
        cvd={'aligned':1.,'neutral':.50,'against':0.,'unavailable':0.}.get(flow,0.)
        short_flow='unavailable'
        if flow=='unavailable':
            flow_frame=df1h if sig.get('_tf')=='4h' else frame
            short_flow=cvd_direction(flow_frame,sig['direction'],lookback=3)
            cvd={'aligned':.35,'neutral':.15,'against':0.}.get(short_flow,0.)
        volume24=_safe_num(ctx.get('volume24'))
        liq=_clip01(.5+.5*math.log10(max(1.,volume24/max(1.,_safe_num(profile.get('min_volume_24h'),1.))))) if volume24 is not None and volume24>0 else 0.
        # Completely missing CVD contributes zero; verified short flow is capped.
        flow_value=.7*cvd+.3*liq
        cost=entry_cost_snapshot(sig,_safe_num(ctx.get('entry_model_cost_pct'),ENTRY_MODEL_COST_PCT))
        reach=target_reach(sig)
        rr_quality=_clip01(.65+.35*(cost['net_rr']-1.3)/.7) if cost['net_rr']>=1.3 else _clip01(cost['net_rr']/1.3*.65)
        geometry=.6*rr_quality+.4*reach
        # Net-R is capped; unrealistic giant targets cannot exceed max credit.
        if flags.get('adaptive_space') is not True:geometry*=.75
        oi=_safe_num(f.get('oi_change'));funding=_safe_num(f.get('funding_pct'))
        oi_value=_clip01(.5+oi/4.) if oi is not None else 0.
        funding_value=_clip01(.8-sign*funding/max(_safe_num(profile.get('funding_max'),.05),1e-9)*.6) if funding is not None else 0.
        derivatives=.5*oi_value+.5*funding_value
        values=dict(setup=setup,context=context,entry=entry,volume=volume,flow=flow_value,geometry=geometry,derivatives=derivatives)
        baseline,_=SignalCoreV17.grade(values,CORE_UNIFORM_WEIGHTS)
        score,points=SignalCoreV17.grade(values,CORE_WEIGHTS[family])
        veto=''
        if known==0:veto='core_htf_unavailable'
        # Missing one HTF does not ban the entire market; require an actual
        # directional pattern + verified flow for a fallback. Both opposing
        # HTFs already have the stricter market_direction_guard veto.
        elif known==1 and not (pattern_ok and flow=='aligned'):veto='core_partial_context'
        # Mean reversion in a confirmed trend against the setup requires
        # actual strong return/structure and aligned trades.
        elif family=='range' and regime=='trending' and opposed>=1 and not (strong and flow=='aligned'):
            veto='core_range_countertrend'
        elif flow=='against':veto='core_flow_against'
        # No invented positive sentiment; current high-risk headlines retain
        # their independent delivery veto. Missing sources are displayed.
        news=ctx.get('public_news') or {}
        return dict(version=CORE_VERSION,family=family,regime=regime,local_regime=local_regime,baseline=baseline,score=score,
                    points=points,weights=CORE_WEIGHTS[family],values={k:round(v,5) for k,v in values.items()},
                    pattern={k:origin_pattern[k] for k in ('ok','strong','reason','level','invalidate') if k in origin_pattern},
                    htf_known=known,htf_aligned=aligned,htf_opposed=opposed,htf_regimes=[x.get('regime') if x else None for x in states],
                    news_state=news.get('state','unavailable'),short_cvd=short_flow,net_rr=round(cost['net_rr'],4),veto=veto)


# ==================== RATE LIMITER ====================
class BinanceRateLimiter:
    BAN_KEY = 'ban_until'
    MAX_WEIGHT = 600
    SAFE_MARGIN = 300
    HARD_WEIGHT_PCT = 0.60  # совместимость отчётов; единый budget ниже
    MIN_INTERVAL_BASE = 3.0
    MIN_INTERVAL_HIGH = 5.0
    MAX_WAIT_SEC = 120
    BACKOFF_BASE = 2.0

    def __init__(self):
        self._weight = 0
        self._weight_ts = 0
        self._lock = threading.Lock()
        self._request_lock = threading.Lock()
        self._blocked_until = 0
        self._block_reason = ''
        self._ws_signal_pause = False  # set only by verified Bybit kline retCode 10006
        self._last_request_ts = 0
        self._ban_logged = False
        self._consecutive_429 = 0
        self._last_429_ts = 0
        self._persist_pending=False
        self._persist_lock=threading.Lock()
        self._recent_rest=deque()
        self._ip_weight=None
        self._ip_weight_ts=0.0
        self._last_http_status=None
        self._last_http_route=''
        self._last_http_ts=0.0
        self._weight_pause_count=0
        self._http_418_count=0
        self._http_429_count=0

    def _trace(self, route, weight):
        with self._lock:
            now=time.monotonic()
            self._recent_rest.append((now,route,weight,int(time.time()//60)))
            while self._recent_rest and now-self._recent_rest[0][0]>300:
                self._recent_rest.popleft()

    @property
    def budget(self):
        return self.MAX_WEIGHT - self.SAFE_MARGIN

    def _roll_unlocked(self, now):
        minute = int(now // 60) * 60
        if self._weight_ts != minute:
            self._weight_ts = minute
            self._weight = 0
        if self._blocked_until and now >= self._blocked_until:
            self._blocked_until = 0
            self._block_reason = ''
            self._ws_signal_pause = False
            self._ban_logged = False

    def _restore_ban(self):
        try:
            row=db_one(f"SELECT value FROM settings WHERE key='{self.BAN_KEY}'",strict=True)
            until=float(row['value']) if row and row.get('value') else 0
            if os.path.isfile(BAN_STATE_PATH):
                with open(BAN_STATE_PATH,encoding='utf-8') as f:
                    until=max(until,float(json.load(f)['until']))
            if not math.isfinite(until) or until<0:
                raise ValueError('invalid ban_until')
            if until>time.time():
                with self._lock:
                    self._blocked_until=until
                    self._block_reason='API pause (restored)'
                    self._ws_signal_pause=False  # persisted old pause has unknown classification
                logger.warning('Восстановлена пауза API на %sс',int(until-time.time()))
        except Exception as e:
            log_error('restore_ban',e)
            raise RuntimeError('Cannot verify persisted exchange pause; startup stopped') from e

    def _save_ban(self):
        with self._persist_lock:
            self._save_ban_serialized()

    def _save_ban_serialized(self):
        with self._lock:
            until=self._blocked_until
            self._persist_pending=True
        try:
            path=os.path.abspath(BAN_STATE_PATH)
            os.makedirs(os.path.dirname(path),exist_ok=True)
            fd,tmp=tempfile.mkstemp(prefix='.ban_',dir=os.path.dirname(path))
            try:
                with os.fdopen(fd,'w',encoding='utf-8') as f:
                    json.dump({'until':until},f)
                    f.flush()
                    os.fsync(f.fileno())
                os.replace(tmp,path)
            finally:
                if os.path.exists(tmp):
                    os.unlink(tmp)
        except Exception as e:
            log_error('save_ban_local',e)
        try:
            result=db.execute(f"""INSERT INTO settings(key,value) VALUES ('{self.BAN_KEY}',?)
                ON CONFLICT(key) DO UPDATE SET value=excluded.value
                WHERE CAST(settings.value AS REAL)<CAST(excluded.value AS REAL)""",(str(until),),strict=True)
            if not result:
                raise RuntimeError('Ban was not acknowledged by DB')
            with self._lock:
                if self._blocked_until<=until:
                    self._persist_pending=False
        except Exception as e:
            log_error('save_ban',e)

    def _effective_interval(self):
        return self.MIN_INTERVAL_HIGH if self._weight >= self.budget * 0.8 else self.MIN_INTERVAL_BASE

    def acquire(self, weight=1):
        if not 0 <= weight <= self.budget:
            return False
        deadline = time.monotonic() + self.MAX_WAIT_SEC
        while not _stop_event.is_set():
            now = time.time()
            with self._lock:
                self._roll_unlocked(now)
                if self._blocked_until > now:
                    # Блокировка биржи: не создаём очередь ожидающих запросов.
                    return False
                if self._weight + weight > self.budget:
                    delay = max(0.05, self._weight_ts + 60.5 - now)
                else:
                    delay = max(0, self._effective_interval() -
                                (time.monotonic() - self._last_request_ts))
                    if delay <= 0:
                        self._weight += weight
                        self._last_request_ts = time.monotonic()
                        return True
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return False
            _stop_event.wait(min(delay, remaining, 2))
        return False

    def on_response(self, headers, allow_weight_pause=True):
        # Не отбрасываем локальные резервы, и не продлеваем минутное окно.
        try:
            used = int(headers.get('X-MBX-USED-WEIGHT-1M', '-1'))
        except (ValueError, TypeError):
            return
        with self._lock:
            now = time.time()
            self._roll_unlocked(now)
            if used >= 0:
                self._ip_weight, self._ip_weight_ts = used, now
                self._weight = max(self._weight, used)
                if allow_weight_pause and used >= self.budget and now >= self._blocked_until:
                    self._blocked_until = self._weight_ts + 61
                    self._block_reason = f'weight {used}/{self.budget}'
                    self._weight_pause_count += 1
                    logger.info('REST local weight pause: IP=%s, budget=%s, until=%.0f',
                                used,self.budget,self._blocked_until)

    def on_418(self, retry_after):
        with self._lock:
            self._blocked_until = max(self._blocked_until, time.time() + retry_after + 5)
            self._block_reason = f'418 IP BAN, Retry-After={retry_after}s'
            self._ws_signal_pause=False
            self._http_418_count += 1
        self._save_ban()
        log_error('RATE_LIMIT', self._block_reason)

    def on_429(self, retry_after, *, ws_signal_safe=False, streak_window=300):
        now = time.time()
        with self._lock:
            self._roll_unlocked(now)
            previous_hard=now<self._blocked_until and not self._ws_signal_pause
            self._consecutive_429 = self._consecutive_429 + 1 if 0<=now-self._last_429_ts<streak_window else 1
            self._last_429_ts = now
            backoff = max(retry_after, min(3600, retry_after * 2 ** min(8, self._consecutive_429-1)))
            self._blocked_until = max(self._blocked_until, now + backoff + 5)
            # Never weaken a previously hard/unknown pause.
            self._ws_signal_pause=bool(ws_signal_safe and not previous_hard)
            self._persist_pending=True
            if not previous_hard:
                self._block_reason = f'429 Retry-After={retry_after}s'
            self._http_429_count += 1
        self._save_ban()
        detail=getattr(self,'_rate_event',None) or {}
        label=f"{detail.get('source','429')} {detail.get('path','')}".strip()
        log_error('RATE_LIMIT', f'{label}, пауза {backoff:.0f}с')

    def is_globally_blocked(self):
        with self._lock:
            now = time.time()
            self._roll_unlocked(now)
            return now < self._blocked_until

    def blocks_live_signals(self):
        # Binance and all unknown/hard API pauses remain fail closed.
        return self.is_globally_blocked()

    def background_permitted(self):
        # Не начинаем новый фоновый REST сразу после высокой нагрузки на IP.
        # Реальный бан и существующие live guards остаются без изменений.
        with self._lock:
            now=time.time()
            self._roll_unlocked(now)
            return (now>=self._blocked_until and
                    not (self._ip_weight is not None and
                         self._ip_weight>=self.budget and
                         0<=now-self._ip_weight_ts<BACKGROUND_PRESSURE_COOLDOWN_SEC))

    def status(self):
        with self._lock:
            now = time.time()
            self._roll_unlocked(now)
            left = max(0, math.ceil(self._blocked_until - now))
            mono=time.monotonic()
            routes={}
            own_minute=0
            for stamp,route,weight,minute in self._recent_rest:
                if mono-stamp<=300:
                    row=routes.setdefault(route,[0,0]); row[0]+=1; row[1]+=weight
                    if minute==int(now//60):
                        own_minute+=weight
            reason=self._block_reason if left else ''
            kind=('none' if not left else 'http_418' if reason.startswith('418 ')
                  else 'http_429' if reason.startswith('429 ')
                  else 'weight_pause' if reason.startswith('weight ')
                  else 'restored_pause')
            return {
                'exchange':'binance',
                'rest_routes_5m':routes,
                'own_weight_minute':own_minute,
                'own_weight_5m':sum(x[1] for x in routes.values()),
                'own_requests_5m':sum(x[0] for x in routes.values()),
                'block_kind':kind,
                'weight_pause_count':self._weight_pause_count,
                'http_418_count':self._http_418_count,
                'http_429_count':self._http_429_count,
                'last_http_status':self._last_http_status,
                'last_http_route':self._last_http_route,
                'last_http_age':round(now-self._last_http_ts) if self._last_http_ts else None,
                'last_ip_weight':self._ip_weight,
                'ip_weight_age':round(now-self._ip_weight_ts) if self._ip_weight_ts else None,
                'weight': self._weight, 'max_weight': self.MAX_WEIGHT,
                'budget': self.budget, 'blocked_until': self._blocked_until,
                'blocked_sec_left': left, 'block_reason': self._block_reason,
                'min_interval': round(self._effective_interval(), 2),
                'global_pause_sec_left': left,
                'consecutive_429': self._consecutive_429,
            }

    def get(self, url, weight, params=None, timeout=10):
        # Все REST-запросы Binance проходят единую очередь и обработку 418/429.
        # Ограниченное ожидание очереди не блокирует обработчики Telegram навсегда.
        if _stop_event.is_set() or self.is_globally_blocked():
            return None
        if not self._request_lock.acquire(timeout=15):
            return None
        try:
            if not self.acquire(weight):
                return None
            session = session_pool.get()
            try:
                route=url.split(BINANCE,1)[-1]
                self._trace(route,weight)
                response = session.get(url, params=params, timeout=timeout, allow_redirects=False)
                with self._lock:
                    self._last_http_status=response.status_code
                    self._last_http_route=route
                    self._last_http_ts=time.time()
                self.on_response(response.headers, allow_weight_pause=response.status_code not in (418,429))
                if response.status_code in (418, 429):
                    try:
                        retry = max(1, math.ceil(float(response.headers.get('Retry-After'))))
                    except (TypeError, ValueError, OverflowError):
                        retry = None
                    logger.warning('REST limit %s route=%s, declared weight=%s, ip weight=%s',
                                   response.status_code,route,weight,response.headers.get('X-MBX-USED-WEIGHT-1M','unknown'))
                    if response.status_code == 418:
                        # Binance may also return the absolute expiry in the error message.
                        try:
                            msg=str(response.json().get('msg',''))
                            m=re.search(r'banned until\s+(\d{13})',msg,re.I)
                            if m:
                                remaining=math.ceil(int(m.group(1))/1000-time.time())
                                if remaining>0:
                                    retry=max(retry or 1,remaining)
                        except Exception:
                            pass
                        # Без достоверного срока не пробуем REST раньше
                        # максимально указанного Binance срока повторного бана.
                        self.on_418(retry if retry is not None else 72*3600)
                    else:
                        self.on_429(retry if retry is not None else 120)
                    return None
                if response.status_code != 200:
                    log_error('BinanceHTTP', f'{response.status_code} {url.rsplit("/", 1)[-1]}')
                    return None
                with self._lock:
                    if time.time() - self._last_429_ts >= 300:
                        self._consecutive_429 = 0
                return response
            finally:
                session_pool.put(session)
        except Exception as e:
            with self._lock:
                self._last_request_ts=time.monotonic()+5
            log_error('BinanceREST', f'{url.rsplit("/", 1)[-1]}: {e}')
            return None
        finally:
            self._request_lock.release()

class NormalizedResponse:
    """Only for internal legacy interfaces; not a Binance network response."""
    def __init__(self, value):
        self.value = value

    def json(self):
        return self.value


BYBIT_INTERVALS = {'1m':'1','5m':'5','15m':'15','1h':'60','4h':'240'}
BYBIT_TF = {v:k for k,v in BYBIT_INTERVALS.items()}


def bybit_route(route, params):
    """Explicit allowlist: never send a legacy request to Binance in Bybit mode."""
    p = dict(params or {})
    q = {'category':'linear'}
    if 'symbol' in p:
        q['symbol'] = p['symbol']
    if route == '/fapi/v1/exchangeInfo':
        q.update(limit=1000,status='Trading')
        return '/v5/market/instruments-info',q
    if route in ('/fapi/v1/ticker/24hr','/fapi/v1/ticker/price'):
        return '/v5/market/tickers',q
    if route == '/fapi/v1/klines':
        q.update(interval=BYBIT_INTERVALS[p['interval']],limit=min(1000,int(p['limit'])))
        if 'startTime' in p:
            q['start'] = p['startTime']
        if 'endTime' in p:
            q['end'] = p['endTime']
        return '/v5/market/kline',q
    if route == '/fapi/v1/depth':
        q['limit'] = p['limit']
        return '/v5/market/orderbook',q
    if route == '/futures/data/openInterestHist':
        q.update(intervalTime='5min',limit=p['limit'])
        return '/v5/market/open-interest',q
    raise ValueError('unsupported market route: '+route)


def bybit_normalize_rest(route, result, q):
    if route == '/fapi/v1/exchangeInfo':
        return {'symbols':[{'symbol':r['symbol'],'status':'TRADING',
            'contractType':'PERPETUAL','quoteAsset':'USDT',
            'filters':[{'filterType':'PRICE_FILTER','tickSize':(r.get('priceFilter') or {}).get('tickSize')}]}
            for r in result['list'] if r.get('status')=='Trading'
            and r.get('contractType')=='LinearPerpetual' and r.get('quoteCoin')=='USDT'
            and r.get('settleCoin')=='USDT' and not r.get('underlyingTicker')
            and not r.get('isPreListing') and r.get('symbolType') not in ('xstocks','tradfi')]}
    if route == '/fapi/v1/ticker/24hr':
        rows=[]
        for r in result['list']:
            try:
                # Bybit turnover24h is quote currency; price24hPcnt is decimal.
                rows.append({'symbol':r['symbol'],'quoteVolume':r['turnover24h'],
                             'lastPrice':r['lastPrice'],'priceChangePercent':float(r['price24hPcnt'])*100})
            except (TypeError,ValueError,KeyError):
                continue
        return rows
    if route == '/fapi/v1/ticker/price':
        r=next(r for r in result['list'] if r['symbol']==q['symbol'])
        return {'price':r['lastPrice']}
    if route == '/fapi/v1/klines':
        step=INTERVAL_MS[BYBIT_TF[q['interval']]]
        # Bybit results are descending. No historical taker-buy field: use explicit null.
        return [[int(r[0]),r[1],r[2],r[3],r[4],r[5],int(r[0])+step-1,r[6],None,None]
                for r in sorted(result['list'],key=lambda r:int(r[0]))]
    if route == '/fapi/v1/depth':
        return {'bids':result['b'],'asks':result['a']}
    if route == '/futures/data/openInterestHist':
        return [{'timestamp':r['timestamp'],'sumOpenInterest':r['openInterest']} for r in result['list']]
    raise ValueError('unsupported market route: '+route)


class BybitRateLimiter(BinanceRateLimiter):
    BAN_KEY = 'ban_until_bybit'
    MAX_WEIGHT = 80
    SAFE_MARGIN = 20
    MIN_INTERVAL_BASE = 2.5
    MIN_INTERVAL_HIGH = 4.0
    MAX_WAIT_SEC = 30

    def __init__(self):
        super().__init__()
        self._http_403_count=0
        self._rate_event=None
        self._bybit_http429=0
        self._bybit_api_limits=0
        self._bybit_headers={}

    def _limit(self,path,code,header,reset=0):
        cooldown=max(header or 120,reset)
        origin='HTTP 429' if code is None else 'retCode '+str(code)
        with self._lock:
            if code is None:self._bybit_http429+=1
            else:self._bybit_api_limits+=1
            self._rate_event=dict(path=path,source=origin,code=code,at=time.time(),header=header,reset=reset)
            safe_ws=(code==10006 and path=='/v5/market/kline'
                     and self._last_http_status==200 and self._last_http_route==path)
        # 10006 on public historical klines does not invalidate fresh market WS.
        # It is NEVER permission to send another REST request.
        self.on_429(cooldown,ws_signal_safe=safe_ws,streak_window=3600 if safe_ws else 300)

    def _effective_interval(self):
        interval=super()._effective_interval()
        # A previous 429 can indicate shared-IP pressure outside our own budget.
        # Slow recovery rather than immediately returning to the same pace.
        recent=self._rate_event or {}
        kline_limited=recent.get('code')==10006 and recent.get('path')=='/v5/market/kline'
        window=3600 if kline_limited else 900
        if self._last_429_ts and 0<=time.time()-self._last_429_ts<window:
            recovery=(30.0 if self._consecutive_429>=3 else 12.0 if self._consecutive_429==2 else 8.0) if kline_limited else (5.0 if self._consecutive_429>1 else 3.0)
            interval=max(interval,recovery)
        recent_headers=self._bybit_headers or {}
        if (recent_headers.get('remaining') is not None and recent_headers['remaining']<=1
                and 0<=time.time()-recent_headers.get('at',0)<30):
            interval=max(interval,12.0)
        return interval

    def blocks_live_signals(self):
        with self._lock:
            now=time.time()
            self._roll_unlocked(now)
            if now>=self._blocked_until:return False
            ev=self._rate_event or {}
            soft=(BYBIT_WS_ONLY_DURING_KLINE_LIMIT and self._ws_signal_pause
                  and self._block_reason.startswith('429 ') and not self._persist_pending
                  and ev.get('code')==10006 and ev.get('path')=='/v5/market/kline')
            return not soft

    def status(self):
        st=super().status()
        st['exchange']='bybit'
        st['http_403_count']=self._http_403_count
        with self._lock:
            ev=dict(self._rate_event) if self._rate_event else None
            st.update(bybit_http429=self._bybit_http429,bybit_api_limits=self._bybit_api_limits,
                      bybit_headers=dict(self._bybit_headers))
        if ev:
            ev['age']=max(0,int(time.time()-ev['at']))
            recent_window=3600 if ev.get('code')==10006 and ev.get('path')=='/v5/market/kline' else 300
            if ev['age']>=recent_window:st['consecutive_429']=0
            st['rate_event']=ev
            if st['block_kind']=='http_429':
                st['block_reason']=ev['source']+' '+ev['path']
        if st['block_reason'].startswith('403 '):
            st['block_kind']='http_403'
        st['live_signal_blocked']=self.blocks_live_signals()
        st['ws_only_pause']=bool(st['blocked_sec_left'] and not st['live_signal_blocked'])
        return st

    def on_403(self,retry_after=600):
        with self._lock:
            self._blocked_until=max(self._blocked_until,time.time()+max(600,retry_after)+5)
            self._block_reason='403 Bybit: access denied / rate limit'
            self._ws_signal_pause=False
            self._http_403_count+=1
        self._save_ban()
        log_error('RATE_LIMIT',self._block_reason)

    def _request_page(self,path,params,timeout):
        if _stop_event.is_set() or self.is_globally_blocked() or not self.acquire(1):
            return None
        session=session_pool.get()
        try:
            self._trace(path,1)
            r=session.get(BYBIT_REST+path,params=params,timeout=timeout,allow_redirects=False)
            with self._lock:
                self._last_http_status=r.status_code
                self._last_http_route=path
                self._last_http_ts=time.time()
                raw={}
                for name,key in (('X-Bapi-Limit','limit'),('X-Bapi-Limit-Status','remaining'),
                                 ('X-Bapi-Limit-Reset-Timestamp','reset_ms')):
                    try:
                        val=int(r.headers.get(name))
                        if val>=0:raw[key]=val
                    except (TypeError,ValueError,OverflowError):
                        pass
                self._bybit_headers=dict(raw,path=path,at=self._last_http_ts) if raw else {}
            try:
                retry=max(1,math.ceil(float(r.headers.get('Retry-After'))))
            except (TypeError,ValueError,OverflowError):
                retry=None
            if r.status_code==403:
                self.on_403(retry or 600)
                return None
            if r.status_code==418:
                self.on_418(retry or 72*3600)
                return None
            if r.status_code==429:
                self._limit(path,None,retry)
                return None
            if r.status_code!=200:
                log_error('BybitHTTP',f'{r.status_code} {path}')
                return None
            data=r.json()
            code=int(data['retCode'])
            if code in (10009,10010,10024):
                # Explicit region/compliance mismatch is not a temporary load spike.
                self.on_403(max(retry or 0,72*3600))
                return None
            if code in (429,10006,10018):
                try:
                    reset=math.ceil(int(r.headers.get('X-Bapi-Limit-Reset-Timestamp','0'))/1000-time.time())
                except (TypeError,ValueError,OverflowError):
                    reset=0
                self._limit(path,code,retry,max(0,reset))
                return None
            if code!=0:
                log_error('BybitAPI',f'{path}: {code}')
                return None
            # Server time is validated for live data, not inferred from receive time.
            if path in ('/v5/market/tickers','/v5/market/kline'):
                age=time.time()-int(data['time'])/1000
                if not -5<=age<=30:
                    log_error('BybitAPI','stale response timestamp')
                    return None
            return data['result']
        finally:
            session_pool.put(session)

    def get(self,url,weight,params=None,timeout=10):
        if _stop_event.is_set() or self.is_globally_blocked():
            return None
        if not self._request_lock.acquire(timeout=15):
            return None
        try:
            route=url.removeprefix(BINANCE)
            path,q=bybit_route(route,params)
            result=self._request_page(path,q,timeout)
            if result is None:
                return None
            if route=='/fapi/v1/exchangeInfo':
                rows=list(result['list'])
                cursor=result.get('nextPageCursor')
                seen=set()
                for _ in range(10):
                    if not cursor:
                        break
                    if cursor in seen:
                        return None
                    seen.add(cursor)
                    page=self._request_page(path,{**q,'cursor':cursor},timeout)
                    if page is None:
                        return None
                    rows.extend(page['list'])
                    cursor=page.get('nextPageCursor')
                if cursor:
                    return None
                result={'list':rows}
            return NormalizedResponse(bybit_normalize_rest(route,result,q))
        except Exception as e:
            with self._lock:
                self._last_request_ts=time.monotonic()+5
            log_error('BybitREST',str(e))
            return None
        finally:
            self._request_lock.release()


rate_limiter = BybitRateLimiter() if EXCHANGE=='bybit' else BinanceRateLimiter()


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
        self.token = token
        self._local = threading.local()

    @property
    def s(self):
        if not hasattr(self._local, 'session'):
            session = requests.Session()
            session.headers.update({'Authorization': f'Bearer {self.token}',
                                    'Content-Type': 'application/json'})
            self._local.session = session
        return self._local.session

    def _reset_session(self):
        session=getattr(self._local,'session',None)
        if session is not None:
            try:
                session.close()
            except Exception:
                pass
            finally:
                del self._local.session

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

    def execute(self, sql, params=None, retries=None, ignore_errors=None, strict=False):
        stmt_upper=sql.strip().upper()
        readonly=stmt_upper.startswith(('SELECT','EXPLAIN','PRAGMA TABLE_INFO('))
        # Never blindly repeat a mutation when the transport result is unknown.
        retries=(min(2,max(0,int(retries))) if retries is not None else 2) if readonly else 0
        ignore_errors = tuple(ignore_errors or ())
        for attempt in range(retries + 1):
            malformed=False
            try:
                stmt = {'sql': sql}
                if params:
                    stmt['args'] = [self._arg(p) for p in params]
                r = self.s.post(
                    f'{self.url}/v2/pipeline',
                    json={'requests': [{'type': 'execute', 'stmt': stmt}, {'type': 'close'}]},
                    timeout=15,
                )
                if r.status_code != 200:
                    retryable=r.status_code in (408,429,500,502,503,504)
                    if retryable:
                        self._reset_session()
                    if retryable and attempt < retries:
                        delay=2 ** attempt + random.uniform(0,0.5)
                        if r.status_code==429:
                            try:
                                delay=max(delay,float(r.headers.get('Retry-After',0)))
                            except (ValueError,TypeError):
                                delay=max(delay,5)
                        if math.isfinite(delay) and delay<=30 and not _stop_event.wait(delay):
                            continue
                    log_error('Turso', f'HTTP {r.status_code}')
                    if strict:
                        raise RuntimeError('Turso HTTP error')
                    return []
                malformed=True
                data = r.json()
                results = data.get('results') if isinstance(data,dict) else None
                if not isinstance(results,list) or not results or not isinstance(results[0],dict):
                    raise RuntimeError('Turso malformed pipeline response')
                res = results[0]
                malformed=False
                if res.get('type') == 'error':
                    err = res.get('error', {})
                    msg = err.get('message', '') if isinstance(err, dict) else str(err)
                    if any(s in msg for s in ignore_errors):
                        return []
                    log_error('TursoSQL', msg)
                    if strict:
                        raise RuntimeError(msg)
                    return []
                malformed=True
                envelope=res.get('response')
                resp=envelope.get('result') if isinstance(envelope,dict) else None
                if res.get('type')!='ok' or not isinstance(resp,dict):
                    raise RuntimeError('Turso malformed execute result')
                if readonly or ' RETURNING ' in stmt_upper:
                    cols_raw=resp.get('cols')
                    rows_raw=resp.get('rows')
                    if (not isinstance(cols_raw,list) or not cols_raw
                            or not isinstance(rows_raw,list) or
                            any(not isinstance(c,dict) or not isinstance(c.get('name'),(str,type(None))) for c in cols_raw)
                            or any(not isinstance(row,list) or len(row)!=len(cols_raw) for row in rows_raw)):
                        raise RuntimeError('Turso malformed row response; cannot treat as empty')
                malformed=False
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
                transient=isinstance(e,requests.exceptions.RequestException) or malformed
                if transient:
                    self._reset_session()
                if transient and attempt < retries and not _stop_event.wait(2 ** attempt + random.uniform(0,0.5)):
                    continue
                log_error('Turso', str(e))
                if strict:
                    raise
        return []

    @staticmethod
    def _parse(v):
        if v is None:
            return None
        if isinstance(v, dict):
            kind, value = v.get('type'), v.get('value')
            if kind == 'text':
                return str(value) if value is not None else None
            if kind == 'integer':
                return int(value)
            if kind == 'float':
                return float(value)
            if kind == 'null':
                return None
            return TursoDB._parse(value)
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


class SQLiteDB:
    """Один локальный файл, WAL, короткие транзакции, сериализация записей."""
    def __init__(self,path):
        self.path=os.path.abspath(os.path.expanduser(path))
        self._lock=threading.RLock()
        self._local=threading.local()
        os.makedirs(os.path.dirname(self.path),exist_ok=True)

    @property
    def conn(self):
        if not hasattr(self._local,'conn'):
            conn=sqlite3.connect(self.path,timeout=15)
            conn.row_factory=sqlite3.Row
            conn.execute('PRAGMA busy_timeout=15000')
            conn.execute('PRAGMA journal_mode=WAL')
            conn.execute('PRAGMA synchronous=FULL')
            self._local.conn=conn
        return self._local.conn

    def execute(self,sql,params=None,retries=None,ignore_errors=None,strict=False):
        with self._lock:
            try:
                cur=self.conn.execute(sql,tuple(int(v) if isinstance(v,np.integer) else float(v) if isinstance(v,np.floating) else v for v in (params or ())))
                if cur.description:
                    names=[x[0] for x in cur.description]
                    rows=[TursoDB._row(self,names,list(r)) for r in cur.fetchall()]
                else:
                    rows=[{'rows_affected':max(0,cur.rowcount)}]
                self.conn.commit()
                return rows
            except Exception as e:
                self.conn.rollback()
                if any(x in str(e) for x in (ignore_errors or ())):
                    return []
                log_error('SQLite',str(e))
                if strict:
                    raise
                return []

    _parse=staticmethod(lambda v:v)

    def backup(self,destination):
        dest=os.path.abspath(destination)
        if os.path.exists(dest) or dest==self.path:
            raise FileExistsError('Backup destination must be new')
        directory=os.path.dirname(dest)
        os.makedirs(directory,exist_ok=True)
        fd,tmp=tempfile.mkstemp(prefix='.tc_backup_',suffix='.db',dir=directory)
        os.close(fd)
        out=sqlite3.connect(tmp)
        try:
            with self._lock:
                self.conn.backup(out)
            if out.execute('PRAGMA integrity_check').fetchone()[0]!='ok':
                raise RuntimeError('Backup integrity check failed')
            out.close()
            os.link(tmp,dest)
            os.unlink(tmp)
            return dest
        except Exception:
            out.close()
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise


def _sqlite_ident(name):
    if not isinstance(name,str) or not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',name):
        raise ValueError(f'Unsupported identifier: {name}')
    return '"'+name+'"'


def migrate_turso_to_sqlite(source,destination):
    """Read-only export. Stop the old bot first; no consistent remote snapshot across HTTP calls."""
    dest=os.path.abspath(destination)
    if os.path.exists(dest):
        raise FileExistsError('Destination must not exist; no overwrite')
    os.makedirs(os.path.dirname(dest),exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix='.tc_migration_',suffix='.db',dir=os.path.dirname(dest))
    os.close(fd)
    conn=sqlite3.connect(tmp)
    try:
        schema=source.execute("SELECT type,name,tbl_name,sql FROM sqlite_master WHERE sql IS NOT NULL AND name NOT LIKE 'sqlite_%' ORDER BY type,name",strict=True)
        tables=[r for r in schema if r['type']=='table']
        if not {'users','settings','active_signals','signal_history'}<={r['name'] for r in tables}:
            raise RuntimeError('Required tables missing; abort migration')
        for r in tables:
            conn.execute(r['sql'])
        counts={}
        for r in tables:
            name=r['name']; ident=_sqlite_ident(name)
            cols=[v['name'] for v in source.execute('PRAGMA table_info('+ident+')',strict=True)]
            if not cols:
                raise RuntimeError('No columns: '+name)
            selected=','.join(_sqlite_ident(c) for c in cols)
            total=int(source.execute('SELECT COUNT(*) AS n FROM '+ident,strict=True)[0]['n'])
            # Explicit stable sort, including compound keys and tables without ids.
            for offset in range(0,total,250):
                rows=source.execute('SELECT '+selected+' FROM '+ident+' ORDER BY '+selected+' LIMIT ? OFFSET ?',(250,offset),strict=True)
                if len(rows)!=min(250,total-offset):
                    raise RuntimeError('Source changed during migration: '+name)
                conn.executemany('INSERT INTO '+ident+' ('+selected+') VALUES ('+','.join('?' for _ in cols)+')',
                                 [tuple(row[c] for c in cols) for row in rows])
            after=int(source.execute('SELECT COUNT(*) AS n FROM '+ident,strict=True)[0]['n'])
            local=int(conn.execute('SELECT COUNT(*) FROM '+ident).fetchone()[0])
            if not total==after==local:
                raise RuntimeError('Row count mismatch: '+name)
            counts[name]=local
        # Preserve autoincrement counters to avoid IDs being reused for sent_signals.
        seq=source.execute("SELECT name FROM sqlite_master WHERE name='sqlite_sequence'",strict=True)
        if seq:
            for r in source.execute('SELECT name,seq FROM sqlite_sequence',strict=True):
                conn.execute('DELETE FROM sqlite_sequence WHERE name=?',(r['name'],))
                conn.execute('INSERT INTO sqlite_sequence(name,seq) VALUES (?,?)',(r['name'],r['seq']))
        for kind in ('index','view','trigger'):
            for r in schema:
                if r['type']==kind:
                    conn.execute(r['sql'])
        conn.commit()
        if conn.execute('PRAGMA integrity_check').fetchone()[0]!='ok':
            raise RuntimeError('Integrity check failed')
        conn.close()
        # Atomic publication without replacing an existing database.
        os.link(tmp,dest)
        os.unlink(tmp)
        return counts
    except Exception:
        conn.close()
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def run_db_cli():
    parser=argparse.ArgumentParser(description='TRADE CENTER database maintenance; stop bot first')
    actions=parser.add_mutually_exclusive_group(required=True)
    actions.add_argument('--migrate-to-sqlite',metavar='NEW_DB')
    actions.add_argument('--backup-db',metavar='NEW_BACKUP')
    actions.add_argument('--restore-db',metavar='BACKUP')
    parser.add_argument('--restore-to',metavar='NEW_DB')
    args=parser.parse_args()
    if args.migrate_to_sqlite:
        if not (TURSO_URL and TURSO_TOKEN):
            parser.error('TURSO_URL and TURSO_TOKEN required')
        counts=migrate_turso_to_sqlite(TursoDB(TURSO_URL,TURSO_TOKEN),args.migrate_to_sqlite)
        print(json.dumps({'migrated_rows':counts},ensure_ascii=False))
    elif args.restore_db:
        if not args.restore_to or not os.path.isfile(args.restore_db):
            parser.error('Existing backup and --restore-to NEW_DB required')
        source_path=Path(args.restore_db).resolve()
        src=sqlite3.connect(source_path.as_uri()+'?mode=ro',uri=True)
        try:
            if src.execute('PRAGMA integrity_check').fetchone()[0]!='ok':
                raise RuntimeError('Backup integrity check failed')
            adapter=SQLiteDB(str(source_path))
            adapter._local.conn=src
            print(adapter.backup(args.restore_to))
        finally:
            src.close()
    else:
        if DB_MODE!='sqlite' or not os.path.isfile(DB_PATH):
            parser.error('DB_MODE=sqlite and existing DB_PATH required')
        print(SQLiteDB(DB_PATH).backup(args.backup_db))


db = SQLiteDB(DB_PATH) if DB_MODE=='sqlite' and not OFFLINE_MODE else TursoDB(TURSO_URL,TURSO_TOKEN)


def db_one(sql, params=None, ignore_errors=None, strict=False):
    r = db.execute(sql, params, ignore_errors=ignore_errors, strict=strict)
    return r[0] if r else None


def db_all(sql, params=None, ignore_errors=None, strict=False):
    return db.execute(sql, params, ignore_errors=ignore_errors, strict=strict) or []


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
    'LISTAUSDT', 'ORDIUSDT', 'SATSUSDT', '1000SATSUSDT', '1000XUSDT',
    'ZRXUSDT', 'BATUSDT', 'KNCUSDT', 'BALUSDT',
    'SKLUSDT', 'ILVUSDT', 'RPLUSDT', 'UMAUSDT', 'DENTUSDT',
    'CKBUSDT', 'LRCUSDT', 'AGLDUSDT', 'CTSIUSDT', 'OXTUSDT',
    'MATICUSDT', 'WAVESUSDT', 'AGIXUSDT', 'OCEANUSDT',
]

_symbols_cache = {'data': None, 'ts': 0, 'retry': 0, 'generation': 0}
_symbols_cache_lock = threading.Lock()
_symbols_refresh_lock = threading.Lock()
SYMBOLS_CACHE_TTL = 60


def get_symbols(refresh=False):
    now = time.time()
    with _symbols_cache_lock:
        cached=_symbols_cache['data']
        if not refresh:
            return list(cached or ())
        if cached is not None and now-_symbols_cache['ts']<SYMBOLS_CACHE_TTL:
            return list(cached)
        if now<_symbols_cache['retry']:
            return list(cached or ())
    if not _symbols_refresh_lock.acquire(blocking=False):
        with _symbols_cache_lock:
            return list(_symbols_cache['data'] or ())
    try:
        with _symbols_cache_lock:
            generation=_symbols_cache['generation']
            _symbols_cache['retry']=now+30
        row=db_one("SELECT value FROM settings WHERE key='symbols'",strict=True)
        if row and row.get('value') is not None:
            syms=[x.strip() for x in str(row['value']).split(',') if x.strip()]
            with _symbols_cache_lock:
                if generation==_symbols_cache['generation']:
                    _symbols_cache.update(data=syms,ts=time.time(),retry=0)
    except Exception:
        # Never erase last verified configuration on transient outage.
        pass
    finally:
        _symbols_refresh_lock.release()
    with _symbols_cache_lock:
        return list(_symbols_cache['data'] or ())


def symbols_configuration_fresh():
    with _symbols_cache_lock:
        return (_symbols_cache['data'] is not None and
                0<=time.time()-_symbols_cache['ts']<=SYMBOLS_CACHE_TTL*2)


def set_symbols(symbols):
    try:
        if db_run("INSERT OR REPLACE INTO settings (key, value) VALUES ('symbols', ?)",
                  (','.join(symbols),)) is None:
            return False
        with _symbols_cache_lock:
            _symbols_cache.update(data=list(symbols),ts=time.time(),retry=0)
            _symbols_cache['generation']+=1
        return True
    except Exception as e:
        log_error('set_symbols', e)
        return False


def invalidate_symbols_cache():
    with _symbols_cache_lock:
        _symbols_cache.update(ts=0,retry=0)
        _symbols_cache['generation']+=1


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
            last_notified_tp INTEGER DEFAULT 0)""",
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
        f"""CREATE TABLE IF NOT EXISTS {HISTORY_DB_CACHE_TABLE} (
            exchange TEXT NOT NULL, shard INTEGER NOT NULL, stamp INTEGER NOT NULL,
            payload TEXT NOT NULL, PRIMARY KEY(exchange,shard))""",
    ]:
        db.execute(sql, ignore_errors=('already exists',), strict=True)

    for col, ddl in [
        ('premium_notified', 'ALTER TABLE users ADD COLUMN premium_notified INTEGER DEFAULT 0'),
        ('referred_by', 'ALTER TABLE users ADD COLUMN referred_by INTEGER DEFAULT 0'),
        ('username_lower', 'ALTER TABLE users ADD COLUMN username_lower TEXT'),
        ('hit_tp1', 'ALTER TABLE active_signals ADD COLUMN hit_tp1 INTEGER DEFAULT 0'),
        ('hit_tp2', 'ALTER TABLE active_signals ADD COLUMN hit_tp2 INTEGER DEFAULT 0'),
        ('hit_tp3', 'ALTER TABLE active_signals ADD COLUMN hit_tp3 INTEGER DEFAULT 0'),
        ('hit_sl', 'ALTER TABLE active_signals ADD COLUMN hit_sl INTEGER DEFAULT 0'),
        ('last_notified_tp', 'ALTER TABLE active_signals ADD COLUMN last_notified_tp INTEGER DEFAULT 0'),
        ('last_processed_ms', 'ALTER TABLE active_signals ADD COLUMN last_processed_ms INTEGER DEFAULT 0'),
        ('realized_pnl', 'ALTER TABLE active_signals ADD COLUMN realized_pnl REAL DEFAULT 0'),
        ('tracking_stop', 'ALTER TABLE active_signals ADD COLUMN tracking_stop REAL'),
        ('last_market_price', 'ALTER TABLE active_signals ADD COLUMN last_market_price REAL'),
        ('lifecycle_version', 'ALTER TABLE active_signals ADD COLUMN lifecycle_version INTEGER DEFAULT 0'),
        ('engine_version','ALTER TABLE active_signals ADD COLUMN engine_version INTEGER DEFAULT 154'),
        ('engine_version','ALTER TABLE signal_history ADD COLUMN engine_version INTEGER DEFAULT 154'),
        ('signal_id', 'ALTER TABLE signal_history ADD COLUMN signal_id INTEGER'),
        ('lifecycle_version', 'ALTER TABLE signal_history ADD COLUMN lifecycle_version INTEGER DEFAULT 0'),
    ]:
        db.execute(ddl, ignore_errors=('duplicate column name', 'already exists'),strict=True)

    for idx_sql in [
        'CREATE INDEX IF NOT EXISTS idx_active_is_active ON active_signals(is_active)',
        'CREATE INDEX IF NOT EXISTS idx_active_symbol ON active_signals(symbol, is_active)',
        'CREATE INDEX IF NOT EXISTS idx_history_created ON signal_history(created_at)',
        'CREATE INDEX IF NOT EXISTS idx_sent_signal ON sent_signals(signal_id)',
        'CREATE INDEX IF NOT EXISTS idx_sent_user ON sent_signals(user_id)',
        'CREATE INDEX IF NOT EXISTS idx_sent_at ON sent_signals(sent_at)',
        'CREATE INDEX IF NOT EXISTS idx_users_uname ON users(username_lower)',
        'CREATE INDEX IF NOT EXISTS idx_users_prem ON users(premium_until)',
    ]:
        db_run(idx_sql, ignore_errors=('already exists',))

    try:
        row = db_one("SELECT value FROM settings WHERE key='symbols'",strict=True)
        if not row:
            db.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('symbols', ?)",
                   (','.join(dict.fromkeys(DEFAULT_SYMBOLS + sorted(MEME_SYMBOLS))),),strict=True)
        if db_one("SELECT value FROM settings WHERE key='symbols'",strict=True) is None:
            raise RuntimeError('No verified symbol configuration')
    except Exception as e:
        log_error('init_db', e)
        raise

    # Не добавляем удалённые администратором пары обратно при каждом запуске.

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

    init_reliability_schema()
    init_v154_schema()
    init_v155_schema()
    init_close_outbox()
    init_partial_outbox()
    recover_pending_signals()
    init_v1594_schema()
    init_excursion_schema()
    init_smart_entries()
    init_daily_news_schema()
    init_daily_stats_schema()
    load_dynamic_settings()
    activate_all_strategies_once()
    logger.info('DB initialized')


# v17.0.1: only additive tables/columns, no rewriting existing referral or signal records.
REFERRAL_LEDGER='referral_credits_v1701'
DISPATCH_TABLE='signal_dispatch_v1701'
PARTIAL_OUTBOX='partial_delivery_v1701'
UPDATE_INBOX='telegram_inbox_v1701'


def init_reliability_schema():
    db.execute("ALTER TABLE sent_signals ADD COLUMN delivery_state TEXT NOT NULL DEFAULT 'confirmed'",
               ignore_errors=('duplicate column name',),strict=True)
    db.execute(f"""CREATE TABLE IF NOT EXISTS {REFERRAL_LEDGER}(
        new_uid INTEGER PRIMARY KEY, referrer_id INTEGER NOT NULL, days INTEGER NOT NULL,
        credited_at TEXT NOT NULL, premium_until TEXT NOT NULL)""",strict=True)
    # INSERT of a genuinely new referred user and bonus/ledger are one SQL transaction,
    # including on remote libSQL. No ambiguous two-step balance update.
    db.execute(f"""CREATE TRIGGER IF NOT EXISTS tc1701_referral_credit
        AFTER INSERT ON users WHEN NEW.referred_by>0 AND NEW.referred_by<>NEW.user_id
        AND EXISTS(SELECT 1 FROM users WHERE user_id=NEW.referred_by)
        AND NOT EXISTS(SELECT 1 FROM {REFERRAL_LEDGER} WHERE new_uid=NEW.user_id)
        BEGIN
          UPDATE users SET premium_until=strftime('%Y-%m-%dT%H:%M:%f',
            max(julianday('now'),coalesce(julianday(premium_until),0))+{int(REFERRAL_BONUS_DAYS)}, '+3 hours')||'+03:00',
            premium_notified=0 WHERE user_id=NEW.referred_by;
          INSERT INTO {REFERRAL_LEDGER}(new_uid,referrer_id,days,credited_at,premium_until)
          SELECT NEW.user_id,NEW.referred_by,{int(REFERRAL_BONUS_DAYS)},NEW.joined_at,premium_until
          FROM users WHERE user_id=NEW.referred_by;
        END""",strict=True)
    db.execute(f"CREATE INDEX IF NOT EXISTS idx_tc1701_referrer ON {REFERRAL_LEDGER}(referrer_id)",strict=True)
    db.execute("CREATE INDEX IF NOT EXISTS idx_tc1701_users_ref ON users(referred_by)",strict=True)
    db.execute(f"""CREATE TABLE IF NOT EXISTS {DISPATCH_TABLE}(
        signal_id INTEGER NOT NULL,user_id INTEGER NOT NULL,status TEXT NOT NULL,
        attempted_at TEXT NOT NULL,detail TEXT NOT NULL DEFAULT '',
        PRIMARY KEY(signal_id,user_id))""",strict=True)
    db.execute(f"""CREATE TABLE IF NOT EXISTS {UPDATE_INBOX}(
        update_id INTEGER PRIMARY KEY,payload TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'pending',
        lane TEXT NOT NULL,created_at INTEGER NOT NULL,finished_at INTEGER,
        reason TEXT NOT NULL DEFAULT '')""",strict=True)
    db.execute(f"CREATE INDEX IF NOT EXISTS idx_tc1701_inbox ON {UPDATE_INBOX}(status,update_id)",strict=True)


def init_v154_schema():
    required = {'last_processed_ms','realized_pnl','tracking_stop','last_market_price','lifecycle_version'}
    for table, columns in [('active_signals', required), ('signal_history', {'signal_id','lifecycle_version'})]:
        actual = {r.get('name') for r in db_all(f'PRAGMA table_info({table})', strict=True)}
        if not columns <= actual:
            raise RuntimeError(f'Миграция {table} не завершена: {columns-actual}')
    db.execute("""CREATE TABLE IF NOT EXISTS muted_signals (
        user_id INTEGER NOT NULL, signal_id INTEGER NOT NULL,
        PRIMARY KEY(user_id, signal_id))""", strict=True)
    db.execute("""CREATE UNIQUE INDEX IF NOT EXISTS idx_history_signal_v154
                  ON signal_history(signal_id) WHERE signal_id IS NOT NULL""", strict=True)
    db.execute("""CREATE TRIGGER IF NOT EXISTS tc154_close_history
        AFTER UPDATE OF is_active ON active_signals
        WHEN OLD.is_active=1 AND NEW.is_active=0
             AND NEW.lifecycle_version=154 AND NEW.result IN ('tp3','sl','expired')
        BEGIN
            INSERT OR IGNORE INTO signal_history
            (signal_id,symbol,direction,entry,stop_loss,tp1,tp2,tp3,result,pnl_pct,
             created_at,closed_at,strategy,confidence,lifecycle_version)
            VALUES (NEW.id,NEW.symbol,NEW.direction,NEW.entry,NEW.stop_loss,NEW.tp1,
                    NEW.tp2,NEW.tp3,NEW.result,NEW.pnl_pct,NEW.created_at,
                    NEW.closed_at,NEW.strategy,NEW.confidence,NEW.lifecycle_version);
        END""", strict=True)
    # После аварии возвращаем в сопровождение только pending с подтверждённым
    # получателем. Если фото ушло, но запись sent_signals не успела сохраниться,
    # достоверно восстановить доставку невозможно.
    # v17.0.1 defers dispatch recovery until all notification triggers are installed.


def reconcile_dispatch_receipts():
    # Called only at startup or under _delivery_serial_lock. A crash between
    # durable attempt and HTTP response is unknown, never retried as new entry.
    if db_one(f"SELECT signal_id FROM {DISPATCH_TABLE} WHERE status='sending' LIMIT 1",strict=True):
        db.execute(f"""UPDATE {DISPATCH_TABLE} SET status='confirmed',detail='recipient receipt recovered'
            WHERE status='sending' AND EXISTS(SELECT 1 FROM sent_signals r WHERE r.signal_id={DISPATCH_TABLE}.signal_id
              AND r.user_id={DISPATCH_TABLE}.user_id AND r.delivery_state='confirmed')""",strict=True)
        db.execute(f"UPDATE {DISPATCH_TABLE} SET status='uncertain',detail='interrupted' WHERE status='sending'",strict=True)
    db.execute(f"""INSERT INTO sent_signals(user_id,signal_id,sent_at,delivery_state)
        SELECT d.user_id,d.signal_id,d.attempted_at,d.status FROM {DISPATCH_TABLE} d
        JOIN active_signals a ON a.id=d.signal_id
        WHERE d.status IN ('confirmed','uncertain') AND (a.is_active IN (1,2) OR a.result IN ('tp3','sl','expired','cancelled'))
        AND NOT EXISTS(SELECT 1 FROM sent_signals r WHERE r.signal_id=d.signal_id AND r.user_id=d.user_id)""",strict=True)


def begin_dispatch(signal_id,uid):
    return bool(db_one(f"""INSERT INTO {DISPATCH_TABLE}(signal_id,user_id,status,attempted_at)
        VALUES (?,?,'sending',?) ON CONFLICT(signal_id,user_id) DO NOTHING RETURNING signal_id""",
        (signal_id,uid,msk_now().isoformat()),strict=True))


def finish_dispatch(signal_id,uid,status,detail=''):
    if status not in ('confirmed','uncertain','rejected'):raise ValueError('unknown dispatch state')
    return bool(db_one(f"""UPDATE {DISPATCH_TABLE} SET status=?,detail=?
      WHERE signal_id=? AND user_id=? AND status='sending' RETURNING signal_id""",
      (status,str(detail)[:100],signal_id,uid),strict=True))


def uncertain_dispatch(receipt):
    if receipt.get('reason') in ('paused_or_shutdown','not_sent'):return False
    return receipt.get('status') not in (400,401,403,404,429)


def recover_pending_signals(acknowledged_only=False):
    reconcile_dispatch_receipts()
    rows=db_all("""SELECT a.id,a.created_at,a.expires_at,
                    (SELECT MIN(s.sent_at) FROM sent_signals s WHERE s.signal_id=a.id) AS delivered_at
                    FROM active_signals a WHERE a.is_active=2""",strict=True)
    for row in rows:
        delivered=_parse_iso(row.get('delivered_at'))
        created=_parse_iso(row.get('created_at'))
        expires=_parse_iso(row.get('expires_at'))
        if delivered is not None and created is not None and expires is not None and expires>created:
            # Delivery acknowledgement, not actual market execution.
            end=delivered+(expires-created)
            db.execute("UPDATE active_signals SET is_active=1,created_at=?,expires_at=? WHERE id=? AND is_active=2",
                (delivered.astimezone(MSK_TZ).isoformat(),end.astimezone(MSK_TZ).isoformat(),row['id']),strict=True)
        elif not acknowledged_only:
            db.execute("UPDATE active_signals SET is_active=0 WHERE id=? AND is_active=2",(row['id'],),strict=True)


def init_v155_schema():
    for table in ('active_signals','signal_history'):
        if 'engine_version' not in {r.get('name') for r in db_all(f'PRAGMA table_info({table})',strict=True)}:
            raise RuntimeError(f'engine_version migration failed: {table}')
    # Старый trigger v154 сохраняется: после его INSERT маркируем поколение score.
    db.execute("""CREATE TRIGGER IF NOT EXISTS tc155_tag_history
        AFTER INSERT ON signal_history WHEN NEW.signal_id IS NOT NULL
        BEGIN UPDATE signal_history SET engine_version=COALESCE(
           (SELECT engine_version FROM active_signals WHERE id=NEW.signal_id),154)
           WHERE id=NEW.id; END""",strict=True)
    db.execute(f"""CREATE TABLE IF NOT EXISTS {JOURNAL_TABLE} (
        symbol TEXT NOT NULL, strategy TEXT NOT NULL, direction TEXT NOT NULL,
        bar_ts INTEGER NOT NULL, timeframe TEXT NOT NULL, observed_at TEXT NOT NULL,
        score REAL, tier TEXT, rr REAL, status TEXT NOT NULL, reason TEXT NOT NULL,
        entry REAL, stop_loss REAL, tp1 REAL, tp2 REAL, tp3 REAL,
        features TEXT, PRIMARY KEY(symbol,strategy,direction,bar_ts))""",strict=True)
    db.execute(f'CREATE INDEX IF NOT EXISTS {JOURNAL_INDEX} ON {JOURNAL_TABLE}(observed_at)',strict=True)


def init_v1594_schema():
    # Additive migrations: old records keep unknown release / absent features.
    for table in ('active_signals','signal_history'):
        for column,kind in [('release_version','TEXT'),('score_features','TEXT')]:
            db.execute(f'ALTER TABLE {table} ADD COLUMN {column} {kind}',
                       ignore_errors=('duplicate column name','already exists'),strict=True)
        actual={r.get('name') for r in db_all(f'PRAGMA table_info({table})',strict=True)}
        if not {'release_version','score_features'}<=actual:
            raise RuntimeError(f'v1594 migration incomplete: {table}')
    db.execute("""CREATE TRIGGER IF NOT EXISTS tc1594_tag_history
        AFTER INSERT ON signal_history WHEN NEW.signal_id IS NOT NULL
        BEGIN UPDATE signal_history SET
          release_version=(SELECT release_version FROM active_signals WHERE id=NEW.signal_id),
          score_features=(SELECT score_features FROM active_signals WHERE id=NEW.signal_id)
          WHERE id=NEW.id; END""",strict=True)
    db.execute(f"""CREATE TABLE IF NOT EXISTS {SHADOW_TABLE} (
        id INTEGER PRIMARY KEY AUTOINCREMENT, symbol TEXT NOT NULL, strategy TEXT NOT NULL,
        direction TEXT NOT NULL, bar_ts INTEGER NOT NULL, engine_version INTEGER NOT NULL,
        release_version TEXT NOT NULL, score_features TEXT, confidence REAL, reason TEXT,
        entry REAL, stop_loss REAL, tp1 REAL, tp2 REAL, tp3 REAL,
        created_at TEXT, expires_at TEXT, closed_at TEXT, result TEXT, pnl_pct REAL,
        is_active INTEGER DEFAULT 1, lifecycle_version INTEGER DEFAULT 154,
        last_processed_ms INTEGER DEFAULT 0, realized_pnl REAL DEFAULT 0,
        tracking_stop REAL, last_market_price REAL, hit_tp1 INTEGER DEFAULT 0,
        hit_tp2 INTEGER DEFAULT 0, hit_tp3 INTEGER DEFAULT 0, last_notified_tp INTEGER DEFAULT 0,
        UNIQUE(engine_version,release_version,symbol,strategy,direction,bar_ts))""",strict=True)
    db.execute(f'CREATE INDEX IF NOT EXISTS idx_shadow_v1594_active ON {SHADOW_TABLE}(engine_version,is_active)',strict=True)


def persist_dynamic_settings():
    with _dynamic_settings_lock:
        data = {k: sorted(v) if isinstance(v,set) else v for k,v in _dynamic_settings.items()}
        ok = db_run("INSERT OR REPLACE INTO settings (key,value) VALUES ('dynamic_v154',?)",
                    (json.dumps(data, ensure_ascii=False),))
        return ok is not None


def set_live_score_override(value):
    if value is not None and (type(value) is not int or not 70<=value<=95):
        return False
    with _dynamic_settings_lock:
        data={k:sorted(v) if isinstance(v,set) else v for k,v in _dynamic_settings.items()}
        data['live_score_override']=value
        ok=db_run("INSERT OR REPLACE INTO settings (key,value) VALUES ('dynamic_v154',?)",
                  (json.dumps(data,ensure_ascii=False),))
        if ok is None:
            return False
        _dynamic_settings['live_score_override']=value
        return True


def set_tf_score(tf,value):
    if tf not in ('5m','15m','1h','4h') or (value is not None and (type(value) is not int or not 70<=value<=95)):
        return False
    with _dynamic_settings_lock:
        data={k:sorted(v) if isinstance(v,set) else v for k,v in _dynamic_settings.items()}
        scores=dict(data.get('tf_scores',{}))
        if value is None:
            scores.pop(tf,None)
        else:
            scores[tf]=value
        data['tf_scores']=scores
        if db_run("INSERT OR REPLACE INTO settings (key,value) VALUES ('dynamic_v154',?)",
                  (json.dumps(data,ensure_ascii=False),)) is None:
            return False
        _dynamic_settings['tf_scores']=scores
        return True


def load_dynamic_settings():
    row = db_one("SELECT value FROM settings WHERE key='dynamic_v154'",strict=True)
    if not row:
        with _dynamic_settings_lock:
            _dynamic_settings['all_live_activation']=None
        return
    try:
        data = json.loads(row['value'])
        ranges = {'min_confidence_override':(30,95),
                  'min_rr_override':(0.5,10), 'min_volume_override':(0,float('inf'))}
        with _dynamic_settings_lock:
            live=data.get('live_score_override')
            if live is not None and (type(live) is not int or not 70<=live<=95):
                raise ValueError('invalid live_score_override')
            _dynamic_settings['live_score_override']=live
            _dynamic_settings['ttl_override']=None  # legacy setting cannot shorten new signals
            for k,(lo,hi) in ranges.items():
                v = data.get(k)
                if v is None or (isinstance(v,(int,float)) and math.isfinite(v) and lo<=v<=hi):
                    _dynamic_settings[k] = v
            shadow=data.get('shadow_strategies',list(DEFAULT_SHADOW_STRATEGIES))
            scores=data.get('strategy_scores',{})
            if not isinstance(shadow,list) or not all(isinstance(x,str) and x in STRATEGY_TF for x in shadow):
                raise ValueError('invalid shadow_strategies')
            if not isinstance(scores,dict) or not all(k in STRATEGY_TF and type(v) is int and 70<=v<=95 for k,v in scores.items()):
                raise ValueError('invalid strategy_scores')
            _dynamic_settings['shadow_strategies']=set(shadow)
            live=data.get('live_strategies',[])
            if not isinstance(live,list) or not all(isinstance(x,str) and x in STRATEGY_TF for x in live):
                raise ValueError('invalid live_strategies')
            _dynamic_settings['live_strategies']=set(live)
            _dynamic_settings['strategy_scores']=scores
            tf_scores=data.get('tf_scores',{})
            if not isinstance(tf_scores,dict) or not all(k in ('5m','15m','1h','4h') and type(v) is int and 70<=v<=95 for k,v in tf_scores.items()):
                raise ValueError('invalid tf_scores')
            _dynamic_settings['tf_scores']=dict(tf_scores)
            modes=data.get('direction_modes',{})
            if not isinstance(modes,dict) or not all(k in STRATEGY_TF and m in ('guarded','individual','legacy') for k,m in modes.items()):
                raise ValueError('invalid strategy direction modes')
            _dynamic_settings['direction_modes']=dict(modes)
            qp=data.get('quality_profile',DEFAULT_QUALITY_PROFILE)
            qs=data.get('strategy_quality',{})
            if qp not in QUALITY_PROFILES or not isinstance(qs,dict) or not all(k in STRATEGY_TF and v in QUALITY_PROFILES for k,v in qs.items()):
                raise ValueError('invalid persisted quality profiles')
            qmin=data.get('quality_min_confirmations',QUALITY_DEFAULT_MIN)
            if type(qmin) is not int or not 1<=qmin<=4:
                raise ValueError('invalid confirmation minimum')
            if 'quality_min_confirmations' not in data and qp=='combined':
                qp=DEFAULT_QUALITY_PROFILE
            _dynamic_settings['quality_min_confirmations']=qmin
            _dynamic_settings['quality_profile']=qp
            _dynamic_settings['strategy_quality']=dict(qs)
            for k in ('disabled_strategies','disabled_symbols'):
                if isinstance(data.get(k),list):
                    _dynamic_settings[k] = {str(v) for v in data[k]}
            _dynamic_settings['all_live_activation']=data.get('all_live_activation')
    except Exception as e:
        log_error('load_dynamic_settings', e)
        raise RuntimeError('Invalid persisted dynamic settings; startup stopped') from e


def activate_all_strategies_once():
    """One user-authorized update, with its marker in the same DB value.
    Preserve every other persisted preference, including unknown keys. Never
    overwrite a concurrent admin edit or repeat on later process restarts.
    """
    row=db_one("SELECT value FROM settings WHERE key='dynamic_v154'",strict=True)
    if row:
        before=row['value']
        data=json.loads(before)
        if not isinstance(data,dict):raise RuntimeError('Invalid dynamic settings')
        if data.get('all_live_activation')==ALL_LIVE_ACTIVATION_ID:
            return False
    else:
        before=None
        with _dynamic_settings_lock:
            data={k:sorted(v) if isinstance(v,set) else v for k,v in _dynamic_settings.items()}
    data.update(all_live_activation=ALL_LIVE_ACTIVATION_ID,
                disabled_strategies=[],shadow_strategies=[],live_strategies=sorted(STRATEGY_TF))
    payload=json.dumps(data,ensure_ascii=False,allow_nan=False)
    if before is None:
        saved=db_one("INSERT OR IGNORE INTO settings (key,value) VALUES ('dynamic_v154',?) RETURNING value",
                     (payload,),strict=True)
    else:
        saved=db_one("UPDATE settings SET value=? WHERE key='dynamic_v154' AND value=? RETURNING value",
                     (payload,before),strict=True)
    if not saved or saved.get('value')!=payload:
        raise RuntimeError('All-live activation not confirmed; startup stopped to avoid an overwrite')
    load_dynamic_settings()
    if not all(is_strategy_live(name) for name in STRATEGY_TF):
        raise RuntimeError('All-live activation failed validation')
    logger.info('Activated all %s strategies once; individual routing and scores preserved',len(STRATEGY_TF))
    return True


# ==================== КЭШ ПРЕМИУМ ====================
_premium_cache = OrderedDict()
_premium_cache_lock = threading.Lock()
_premium_cache_ttl = 300
_premium_cache_max = 20000
_premium_generation=0
_premium_lock = threading.Lock()


def is_premium(uid,strict=False):
    for _ in range(2):
        now=time.time();wall=msk_now()
        with _premium_cache_lock:
            cached=_premium_cache.get(uid)
            if cached and len(cached)==3:
                val,ts,expiry=cached
                if now-ts<_premium_cache_ttl and (not val or (expiry is not None and wall<expiry)):
                    _premium_cache.move_to_end(uid)
                    return val
                _premium_cache.pop(uid,None)
            generation=_premium_generation
        try:
            u=db_one('SELECT premium_until FROM users WHERE user_id=?',(uid,),strict=True)
        except Exception as e:
            log_error('premium_read',e)
            if strict:raise
            return False
        expiry=_parse_iso(u.get('premium_until')) if u else None
        result=bool(expiry and expiry>msk_now())
        with _premium_cache_lock:
            if generation!=_premium_generation:continue
            _premium_cache[uid]=(result,now,expiry)
            _premium_cache.move_to_end(uid)
            while len(_premium_cache)>_premium_cache_max:_premium_cache.popitem(last=False)
            return result
    if strict:raise RuntimeError('Premium status changed during read; retry later')
    return False


def invalidate_premium_cache(uid=None):
    global _premium_generation
    with _premium_cache_lock:
        _premium_generation+=1
        if uid is None:
            _premium_cache.clear()
        else:
            _premium_cache.pop(uid, None)


def get_effective_premium_until(uid):
    pu=db_one('SELECT premium_until FROM users WHERE user_id=?',(uid,),strict=True)
    if pu is None:raise LookupError('User not found')
    now=msk_now(); expiry=_parse_iso(pu.get('premium_until'))
    return max(now,expiry) if expiry else now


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
    result = (100 - 100 / (1 + rs)).fillna(50.0)
    result = result.mask((al == 0) & (ag > 0), 100.0)
    return result.mask((ag == 0) & (al > 0), 0.0)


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


def volume_surge(volumes, lookback=20):
    avg = volumes.shift(1).rolling(lookback).mean()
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
    buy=pd.to_numeric(df['taker_buy'],errors='coerce')
    total=pd.to_numeric(df['cvd_trade_volume'] if 'cvd_trade_volume' in df else df['volume'],errors='coerce')
    if (buy.isna().any() or total.isna().any() or not np.isfinite(buy).all()
            or not np.isfinite(total).all() or (buy<0).any() or (total<0).any()
            or (buy>total+1e-8).any()):
        return None
    return (2*buy-total).cumsum()


def cvd_measure(df,lookback=10):
    if len(df)<lookback or lookback<1:
        return None
    recent=df.iloc[-lookback:]
    cvd=cvd_series(recent)
    if cvd is None:
        return None
    if 'timestamp' in recent.columns and len(recent)>1:
        gaps=recent['timestamp'].diff().iloc[1:]
        if (gaps<=0).any() or gaps.nunique()!=1:
            return None
    total=float(recent['cvd_trade_volume' if 'cvd_trade_volume' in recent else 'volume'].sum())
    buy=float(recent['taker_buy'].sum())
    return dict(delta=float(cvd.iloc[-1]),volume=total,buy=buy)


def cvd_direction(df, direction, lookback=10):
    m=cvd_measure(df,lookback)
    if m is None:
        return 'unavailable'
    delta=m['delta']
    if abs(delta)<=max(1e-8,m['volume']*1e-12):
        return 'neutral'
    aligned=delta>0 if direction=='LONG' else delta<0
    return 'aligned' if aligned else 'against'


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


# ==================== LIQUIDATION HEATMAP ====================
_liq_events = deque(maxlen=LIQ_MAX_EVENTS)
_liq_lock = threading.Lock()
_liq_symbols = {}


class LiquidationStreamManager:
    WS_URL = os.environ.get('LIQ_WS_URL', 'wss://fstream.binance.com/market/ws/!forceOrder@arr')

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
        delay = 5
        while not _stop_event.is_set() and not self._stop_flag.is_set():
            started=time.monotonic()
            try:
                def on_message(ws, message):
                    self._on_message(message)

                def on_error(ws, error):
                    if not _stop_event.is_set() and not self._stop_flag.is_set():
                        log_error('LiquidationWS', error)

                def on_close(ws, code, msg):
                    logger.warning(f'LiquidationWS: закрыт {code} {msg}')

                def on_open(ws):
                    logger.info('LiquidationWS: соединение открыто')

                ws_app = websocket.WebSocketApp(
                    self.WS_URL,
                    on_message=on_message,
                    on_error=on_error,
                    on_close=on_close,
                    on_open=on_open,
                )
                self._ws = ws_app
                ws_app.run_forever(ping_interval=60,ping_timeout=30)
            except Exception as e:
                log_error('LiquidationWS', f'run: {e}')
            if _stop_event.is_set() or self._stop_flag.is_set():
                break
            if time.monotonic()-started>300:
                delay=5
            _stop_event.wait(delay+random.uniform(0,3))
            delay = min(delay * 2, WS_RECONNECT_MAX_DELAY)

    def _on_message(self, message):
        try:
            data = json.loads(message)
            data = data.get('data',data)
            if str(data.get('st','1')) != '1':
                return
            o = data.get('o', {})
            sym = o.get('s', '')
            side = o.get('S', '')
            qty = float(o.get('z', o.get('l', 0)))
            price = float(o.get('ap', 0)) or float(o.get('p', 0))
            now_ts = int(data.get('E',0))/1000
            if (not sym or side not in ('SELL','BUY') or not math.isfinite(qty) or not math.isfinite(price)
                or qty<=0 or price<=0 or not -5<=time.time()-now_ts<=LIQ_CACHE_TTL):
                return
            usd = qty * price
            if not math.isfinite(usd):
                return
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
    cutoff = time.time()-LIQ_CACHE_TTL
    with _liq_lock:
        rows = [r for r in _liq_events if r['symbol']==symbol and r['ts']>=cutoff]
    long_usd = sum(r['usd'] for r in rows if r['side']=='SELL')
    short_usd = sum(r['usd'] for r in rows if r['side']=='BUY')
    total = long_usd+short_usd
    if total<=0:
        return None
    return {'long_usd':long_usd,'short_usd':short_usd,'total_usd':total,'count':len(rows),
            'long_pct':long_usd/total*100,'short_pct':short_usd/total*100}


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
                        'mid': (highs[i - 2] + lows[i]) / 2, 'idx': i,
                    })
            else:
                if lows[i - 2] > highs[i]:
                    fvgs.append({
                        'low': highs[i], 'high': lows[i - 2],
                        'mid': (highs[i] + lows[i - 2]) / 2, 'idx': i,
                    })
        except Exception:
            continue
    return fvgs[-5:]


# ==================== BINANCE REST ====================
BINANCE = 'https://fapi.binance.com'

_tickers_24h_cache = {'data': {}, 'ts': 0}
_tickers_lock = threading.Lock()
_tickers_fetch_lock = threading.Lock()
_tickers_retry_after = 0.0
_tickers_last_attempt_mono = 0.0
_ws_funding={}
_ws_funding_lock=threading.Lock()
_feed_health={'last_message':0.0,'last_ticker':0.,'last_funding':0.,'connected':False,'reconnects':0}
_feed_lock=threading.Lock()

_exchange_symbols = {'data':None,'ts':0,'retry':0,'tick_sizes':{},'precision_loaded':False}
_exchange_symbols_lock = threading.Lock()
_auto_symbols={'data':[],'ts':0}
_auto_symbols_lock=threading.Lock()
_auto_excluded=set()
_auto_excluded_lock=threading.Lock()


def guard_exchange_database():
    row=db_one("SELECT value FROM settings WHERE key='market_exchange_v159'",strict=True)
    prior=row['value'] if row else 'binance'
    if prior not in ('binance','bybit'):
        raise RuntimeError('Unknown previous market exchange; startup stopped')
    # Old databases without marker contain Binance signals. Do not silently reprice them.
    if prior==EXCHANGE:
        # Even with a marker, reject active signals from incompatible engine
        # generations (e.g. if someone ran the older bot against the same DB).
        query = ('SELECT COUNT(*) AS c FROM active_signals WHERE is_active IN (1,2) AND COALESCE(engine_version,0)<>159'
                 if EXCHANGE=='bybit' else
                 'SELECT COUNT(*) AS c FROM active_signals WHERE is_active IN (1,2) AND engine_version=159')
        incompatible=db_one(query,strict=True)
        if incompatible is None or int(incompatible['c'])!=0:
            raise RuntimeError('Active signals from another market engine; startup stopped')
    if prior!=EXCHANGE:
        active=db_one('SELECT COUNT(*) AS c FROM active_signals WHERE is_active IN (1,2)',strict=True)
        if active is None or int(active['c'])!=0:
            raise RuntimeError('Active/pending signals exist on '+prior+'; finish tracking before exchange switch')
    db.execute("INSERT OR REPLACE INTO settings(key,value) VALUES ('market_exchange_v159',?)",
               (EXCHANGE,),strict=True)
    saved=db_one("SELECT value FROM settings WHERE key='market_exchange_v159'",strict=True)
    if not saved or saved.get('value')!=EXCHANGE:
        raise RuntimeError('Market exchange marker not persisted')


def market_metadata_key():
    return 'exchange_symbols_v159_bybit' if EXCHANGE=='bybit' else 'exchange_symbols_v156'


def parse_tick_size(value):
    try:
        d=Decimal(str(value))
        if not d.is_finite() or d<=0 or d.adjusted()<-24 or d.adjusted()>12:
            return None
        return format(d.normalize(),'f')
    except (InvalidOperation,ValueError,TypeError):
        return None


def instrument_price_steps(rows,valid):
    ticks={}
    for row in rows:
        if row.get('symbol') not in valid:
            continue
        for f in row.get('filters') or []:
            if f.get('filterType')=='PRICE_FILTER':
                tick=parse_tick_size(f.get('tickSize'))
                if tick is not None:
                    ticks[row['symbol']]=tick
                break
    return ticks


def symbol_tick_size(symbol):
    if not symbol:
        return None
    with _exchange_symbols_lock:
        if not 0<=time.time()-_exchange_symbols['ts']<=REST_METADATA_MAX_AGE:
            return None
        return _exchange_symbols.get('tick_sizes',{}).get(symbol)


def model_price_tick(price,symbol,rounding):
    # No extra REST: metadata already held by the verified market catalog.
    raw=symbol_tick_size(symbol)
    if not raw:return float(price)
    with localcontext() as ctx:
        ctx.prec=80
        tick=Decimal(raw)
        value=Decimal(str(price))
        # Floating computations extremely close to a tick should not shift a
        # whole additional tick because of binary arithmetic noise.
        units=value/tick
        nearest=units.quantize(Decimal(1),rounding=ROUND_HALF_UP)
        if abs(units-nearest)<=Decimal('0.000000001'):units=nearest
        return float(units.quantize(Decimal(1),rounding=rounding)*tick)


def align_exit_levels(sig,adjust_stop=True):
    # Stops always move outward (never inside structural invalidation).
    # Targets always move inward; all risk/RR and target guards run afterwards.
    sign=1 if sig['direction']=='LONG' else -1
    rounding=ROUND_FLOOR if sign==1 else ROUND_CEILING
    if adjust_stop:
        sig['stop_loss']=model_price_tick(sig['stop_loss'],sig.get('symbol'),rounding)
    for i in (1,2,3):
        key=f'take_profit{i}'
        sig[key]=model_price_tick(sig[key],sig.get('symbol'),rounding)
    return validate_signal_levels(sig)


def format_market_price(price,symbol=None):
    """Display-only step rounding. No mutation of model prices or execution thresholds."""
    try:
        d=Decimal(str(price))
        if not d.is_finite() or (d and not -40<=d.adjusted()<=20):
            return 'н/д'
        raw=symbol_tick_size(symbol)
        with localcontext() as ctx:
            ctx.prec=80
            if raw:
                tick=Decimal(raw)
                rounded=(d/tick).quantize(Decimal(1),rounding=ROUND_HALF_UP)*tick
                if rounded or not d:
                    return format(rounded,f'.{max(0,-tick.as_tuple().exponent)}f')
            if not d:
                return '0'
            # Fallback until the first instrument metadata refresh: 5 significant
            # digits for ordinary prices, 4 for sub-cent symbols; never round to zero.
            digits=4 if abs(d)<Decimal('0.01') else 5
            rounded=d.quantize(Decimal(1).scaleb(d.adjusted()-digits+1),rounding=ROUND_HALF_UP)
            out=format(rounded,'f')
            return out.rstrip('0').rstrip('.') if '.' in out else out
    except (InvalidOperation,ValueError,TypeError,OverflowError,ZeroDivisionError):
        return 'н/д'


def restore_market_metadata():
    global _auto_excluded
    row=db_one("SELECT value FROM settings WHERE key=?", (market_metadata_key(),),strict=True)
    if row:
        try:
            d=json.loads(row['value'])
            ts=float(d['ts'])
            if 0<=time.time()-ts<=REST_METADATA_MAX_AGE:
                with _exchange_symbols_lock:
                    steps=d.get('tick_sizes',{})
                    ticks={k:parse_tick_size(v) for k,v in steps.items()} if isinstance(steps,dict) else {}
                    _exchange_symbols.update(data=set(d['symbols']),ts=ts,
                       tick_sizes={k:v for k,v in ticks.items() if v},precision_loaded='tick_sizes' in d)
        except (ValueError,TypeError,KeyError):
            logger.warning('Invalid persistent exchangeInfo; waiting for REST verification')
    row=db_one("SELECT value FROM settings WHERE key='auto_excluded_v156'",strict=True)
    if row:
        with _auto_excluded_lock:
            _auto_excluded=set(json.loads(row['value']))


def set_auto_excluded(symbol,excluded):
    with _auto_excluded_lock:
        updated=set(_auto_excluded)
        if excluded:
            updated.add(symbol)
        else:
            updated.discard(symbol)
        if db_run("INSERT OR REPLACE INTO settings(key,value) VALUES ('auto_excluded_v156',?)",(json.dumps(sorted(updated)),)) is None:
            return False
        _auto_excluded.clear()
        _auto_excluded.update(updated)
        return True


def verified_exchange_symbols():
    with _exchange_symbols_lock:
        return set(_exchange_symbols['data'] or ()),bool(_exchange_symbols['data'] is not None and 0<=time.time()-_exchange_symbols['ts']<=REST_METADATA_MAX_AGE)


def bybit_refresh_window(now):
    # Avoid scheduling periodic discovery in the scan/selection window.
    # Initial cold-start loads and expiry recovery are handled separately.
    return 125<=now%300<260


def tradable_symbols(symbols, refresh=False):
    do_fetch=False
    if refresh and not rate_limiter.is_globally_blocked():
        with _exchange_symbols_lock:
            now=time.time()
            cold=_exchange_symbols['data'] is None or not _exchange_symbols.get('precision_loaded')
            age=now-_exchange_symbols['ts']
            due=age>=3600 and (EXCHANGE!='bybit' or bybit_refresh_window(now) or age>=REST_METADATA_MAX_AGE-300)
            if now>=_exchange_symbols['retry'] and (cold or due):
                _exchange_symbols['retry']=now+180
                do_fetch=True
    if do_fetch:
        r=rate_limiter.get(f'{BINANCE}/fapi/v1/exchangeInfo',1,timeout=10)
        if r is not None:
            try:
                rows=r.json()['symbols']
                valid={x['symbol'] for x in rows if x.get('status')=='TRADING' and
                       x.get('contractType')=='PERPETUAL' and x.get('quoteAsset')=='USDT'}
                if valid:
                    ts=time.time()
                    ticks=instrument_price_steps(rows,valid)
                    with _exchange_symbols_lock:
                        _exchange_symbols.update(data=valid,ts=ts,tick_sizes=ticks,precision_loaded=True)
                    db_run("INSERT OR REPLACE INTO settings(key,value) VALUES (?,?)",
                           (market_metadata_key(),json.dumps({'symbols':sorted(valid),'ts':ts,'tick_sizes':ticks}),))
            except Exception as e:
                log_error('exchange_info',e)
    valid,known=verified_exchange_symbols()
    # Непроверенные пары могут собирать WS, но не допускаются к live.
    return [s for s in symbols if not known or s in valid]


class ImpulseRadar:
    """Discovery, not execution. Only independent observed prices. Never writes
    market caches, signals, history, scores, or positions."""
    def __init__(self):
        self.lock=threading.RLock()
        self.points={}
        self.latest={}
        self.hot={}
        self.watch={}
        self.alerted={}
        self.last_alert=0.
        self.snapshot_at=0.
        self.snapshot_count=0

    def _promote(self,sym,row,reason,score,now,**details):
        old=self.hot.get(sym)
        strong=old and old['until']>now and old['score']>score
        if strong:
            return
        self.hot[sym]=dict(row,reason=reason,score=score,detected=now,
                           until=now+IMPULSE_RADAR_HOLD_SEC,**details)

    def observe(self,rows,valid,source,now=None):
        now=time.time() if now is None else float(now)
        if source not in ('rest','ws'):return
        with self.lock:
            if source=='rest' and rows and now>self.snapshot_at:
                self.snapshot_at=now
                self.snapshot_count=sum(sym in valid for sym in rows)
            # Every sample has its own actual price timestamp, never delta receipt age.
            for sym,row in rows.items():
                if sym not in valid or row.get('source')!=source:continue
                if source=='ws' and EXCHANGE=='bybit' and not row.get('bybit_state_confirmed'):continue
                stamp=_safe_num(row.get('price_ts') if source=='ws' else row.get('ts'))
                price=_safe_num(row.get('price')); volume=_safe_num(row.get('volume')); change=_safe_num(row.get('change'))
                max_age=WS_MAX_PRICE_AGE_SEC if source=='ws' else 60
                if stamp is None or not -5<=now-stamp<=max_age or price is None or price<=0 or volume is None or volume<0 or change is None:continue
                key=(sym,source)
                q=self.points.setdefault(key,deque(maxlen=128))
                if q and stamp-q[-1][0]<10:continue
                while q and stamp-q[0][0]>1800:q.popleft()
                item=dict(symbol=sym,price=price,volume=volume,change=change,stamp=stamp,source=source)
                prior=self.latest.get(sym)
                if not prior or stamp>=prior['stamp']:self.latest[sym]=item
                # Both the exchange's real turnover and the existing profile floor
                # are required. No 24h turnover delta is called short-window volume.
                if volume>=get_dynamic_min_volume(get_coin_profile(sym)):
                    best=None
                    for old_t,old_p in q:
                        age=stamp-old_t
                        if age<30 or age>900:continue
                        move=100*(price/old_p-1)
                        if not math.isfinite(move):continue
                        floor=3.0 if age<=300 else 5.0
                        if abs(move)>=floor:
                            score=min(100.,50.+abs(move))
                            if best is None or score>best[0]:best=(score,move,age)
                    if best:
                        self._promote(sym,item,'price_impulse',best[0],now,move=best[1],seconds=best[2])
                    elif abs(change)>=12:
                        # Initial volatility watch, not proof of a new pump.
                        self._promote(sym,item,'day_move',min(45.,20.+abs(change)/4),now)
                q.append((stamp,price))
            self._prune(now,valid)

    def _prune(self,now,valid):
        self.points={k:q for k,q in self.points.items() if k[0] in valid and q and now-q[-1][0]<=1800}
        self.latest={s:r for s,r in self.latest.items() if s in valid and -5<=now-r['stamp']<=1800}
        self.hot={s:r for s,r in self.hot.items() if s in valid and r['until']>now}
        self.alerted={s:t for s,t in self.alerted.items() if now-t<3600}

    def news(self,sym,item,now=None):
        now=time.time() if now is None else float(now)
        with self.lock:
            row=self.latest.get(sym)
            published=_safe_num(item.get('published'))
            if not row or not -5<=now-row['stamp']<=TICKERS_CACHE_TTL or published is None or not 0<=now-published<=IMPULSE_RADAR_NEWS_SEC:
                return
            if row['volume']<get_dynamic_min_volume(get_coin_profile(sym)):return
            self._promote(sym,row,'news_catalyst',46.,now,headline=item['title'],news_url=item['url'])

    def select(self,base,valid,excluded,known,now=None):
        now=time.time() if now is None else float(now)
        if not IMPULSE_RADAR_ENABLED or not AUTO_UNIVERSE_TOP_N:return []
        base=set(base);blocked=set(excluded)
        with self.lock:
            def allowed(s):
                return s in valid and s not in base and s not in blocked and is_symbol_enabled(s)
            self.watch={s:r for s,r in self.watch.items() if allowed(s) and r['until']>now and s in self.hot}
            if known:
                for s in sorted(self.hot,key=lambda s:(-self.hot[s]['score'],s)):
                    if s in self.watch or not allowed(s) or self.hot[s]['until']<=now:continue
                    if len(self.watch)>=IMPULSE_RADAR_MAX_EXTRA:
                        weakest=min(self.watch,key=lambda x:self.hot[x]['score'])
                        if now-self.watch[weakest]['since']<300 or self.hot[s]['score']<self.hot[weakest]['score']+20:continue
                        self.watch.pop(weakest)
                    # Hold slots for 30 minutes. Extend only while independent evidence persists.
                    self.watch[s]=dict(since=now,until=self.hot[s]['until'])
                for s,r in self.watch.items():r['until']=max(r['until'],self.hot[s]['until'])
            return list(self.watch)

    def watches(self):
        with self.lock:return set(self.watch)

    def snapshot(self):
        with self.lock:
            return dict(at=self.snapshot_at,count=self.snapshot_count,watch=dict(self.watch),
                        hot={s:dict(r) for s,r in self.hot.items()},
                        latest={s:dict(r) for s,r in self.latest.items()})

    def take_alert(self,allowed,now=None):
        now=time.time() if now is None else float(now)
        with self.lock:
            if self.last_alert and now-self.last_alert<IMPULSE_RADAR_NOTIFY_SEC:return None
            rows=[r for s,r in self.hot.items() if s in allowed and r['reason']=='price_impulse'
                  and 0<=now-r['detected']<=120 and now-r.get('stamp',0)<=120
                  and (s not in self.alerted or now-self.alerted[s]>=3600)]
            if not rows:return None
            row=max(rows,key=lambda r:r['score'])
            self.alerted[row['symbol']]=now;self.last_alert=now
            return dict(row)


impulse_radar=ImpulseRadar()


def radar_rest_interval(now=None):
    if EXCHANGE!='bybit' or not IMPULSE_RADAR_ENABLED or not AUTO_UNIVERSE_TOP_N:return TICKERS_CACHE_TTL
    status=rate_limiter.status()
    # Do not accelerate while recovering from exchange / shared-IP pressure.
    ev=status.get('rate_event') or {}
    if status.get('blocked_sec_left') or status.get('consecutive_429') or (ev and ev.get('age',0)<3600):
        return TICKERS_CACHE_TTL
    return IMPULSE_RADAR_REST_SEC


def scan_universe(refresh=False):
    configured=tradable_symbols(list(dict.fromkeys(get_symbols(refresh=refresh))),refresh=refresh)
    with _auto_excluded_lock:
        excluded=set(_auto_excluded)
    valid,known=verified_exchange_symbols()
    if refresh and AUTO_UNIVERSE_TOP_N and known:
        with _auto_symbols_lock:
            due=time.time()-_auto_symbols['ts']>=3600 or (not _auto_symbols['data'] and time.time()-_auto_symbols['ts']>=60)
        if due:
            data=fetch_all_tickers_24h()
            ranked=sorted((s for s in valid if s in data and s not in excluded
                           and is_symbol_enabled(s) and data[s]['volume']>=max(AUTO_UNIVERSE_MIN_VOLUME,get_dynamic_min_volume(get_coin_profile(s)))),
                          key=lambda s:data[s]['volume'],reverse=True)
            with _auto_symbols_lock:
                # Не перестраиваем сокеты при временной потере ticker.
                if ranked:
                    _auto_symbols.update(data=ranked[:AUTO_UNIVERSE_TOP_N],ts=time.time())
                elif not _auto_symbols['data']:
                    _auto_symbols['ts']=time.time()
    with _auto_symbols_lock:
        extra=list(_auto_symbols['data']) if AUTO_UNIVERSE_TOP_N else []  # retain last observed auto list during metadata pause
    base=configured+[x for x in extra if x in valid]
    hot=impulse_radar.select(base,valid,excluded,known)
    return [s for s in dict.fromkeys(base+hot)
            if s not in excluded and is_symbol_enabled(s)]


def _fresh_tickers(now=None):
    now=time.time() if now is None else now
    with _tickers_lock:
        return {s:dict(r) for s,r in _tickers_24h_cache['data'].items()
                if 0<=now-r.get('ts',0)<=(TICKER_WS_MAX_AGE if r.get('source')=='ws' else TICKERS_CACHE_TTL)}


_ws_oi_history=OrderedDict()
_ws_oi_lock=threading.Lock()


def remember_ws_oi(symbol,stamp,value):
    # stamp is event UTC seconds, not receipt timestamp. Maintain bounded real samples.
    try:
        stamp=float(stamp);value=float(value)
        if not math.isfinite(stamp) or not math.isfinite(value) or value<=0 or not -5<=time.time()-stamp<=TICKER_WS_MAX_AGE:
            return
    except (ValueError,TypeError):
        return
    with _ws_oi_lock:
        arr=_ws_oi_history.setdefault(symbol,deque(maxlen=18))
        if arr and stamp<=arr[-1][0]:
            return
        if arr and int(stamp//300)==int(arr[-1][0]//300):
            arr[-1]=(stamp,value)
        else:
            arr.append((stamp,value))
        _ws_oi_history.move_to_end(symbol)
        while len(_ws_oi_history)>512:_ws_oi_history.popitem(last=False)


def ws_oi_change(symbol):
    with _ws_oi_lock:
        arr=list(_ws_oi_history.get(symbol,()))
    if not arr or not -5<=time.time()-arr[-1][0]<=TICKER_WS_MAX_AGE:
        return None
    t,value=arr[-1]
    matches=[(ts,v) for ts,v in arr[:-1] if 55*60<=t-ts<=65*60 and v>0]
    if not matches:return None
    _,old=min(matches,key=lambda x:abs(t-x[0]-3600))
    return _safe_num((value/old-1)*100)


def ws_oi_health():
    now=time.time()
    with _ws_oi_lock:
        rows={s:list(r) for s,r in _ws_oi_history.items() if r and -5<=now-r[-1][0]<=95*60}
    ready=sum(ws_oi_change(sym) is not None for sym in rows)
    fresh=sum(-5<=now-r[-1][0]<=TICKER_WS_MAX_AGE for r in rows.values())
    span=max((r[-1][0]-r[0][0] for r in rows.values()),default=0)
    return dict(pairs=len(rows),ready=ready,fresh=fresh,span_min=int(span//60))


def save_ws_oi_cache():
    if EXCHANGE!='bybit' or not KLINE_CACHE_PATH:
        return
    path=KLINE_CACHE_PATH+'.oi.gz'
    temp=None
    try:
        now=time.time()
        with _ws_oi_lock:
            data={s:[(t,v) for t,v in rows if 0<=now-t<=95*60]
                  for s,rows in _ws_oi_history.items() if rows}
        if not any(data.values()):
            return
        directory=os.path.dirname(os.path.abspath(path))
        os.makedirs(directory,exist_ok=True)
        fd,temp=tempfile.mkstemp(prefix='.oi_',dir=directory)
        os.close(fd)
        with gzip.open(temp,'wt',encoding='utf-8',compresslevel=3) as f:
            json.dump(dict(version=1,exchange='bybit',samples=data),f,allow_nan=False)
        os.replace(temp,path)
    except Exception as e:
        log_error('oi_cache_save',e)
    finally:
        if temp and os.path.exists(temp):
            os.unlink(temp)


def load_ws_oi_cache():
    if EXCHANGE!='bybit' or not KLINE_CACHE_PATH:
        return
    path=KLINE_CACHE_PATH+'.oi.gz'
    if not os.path.isfile(path):
        return
    try:
        with gzip.open(path,'rt',encoding='utf-8') as f:
            payload=f.read(4_000_001)
        if len(payload)>4_000_000:
            raise ValueError('OI cache too large')
        data=json.loads(payload)
        if data.get('version')!=1 or data.get('exchange')!='bybit' or not isinstance(data.get('samples'),dict):
            raise ValueError('invalid OI cache namespace')
        now=time.time()
        restored=OrderedDict()
        for sym,rows in list(data['samples'].items())[:512]:
            if not isinstance(sym,str) or not re.fullmatch(r'[A-Z0-9]{2,30}USDT',sym) or not isinstance(rows,list):
                continue
            by_bucket={}
            for item in rows[-18:]:
                try:
                    t,v=map(float,item)
                    # Disk observations must never masquerade as fresh WS data.
                    if math.isfinite(t) and math.isfinite(v) and v>0 and TICKER_WS_MAX_AGE+5<now-t<=95*60:
                        k=int(t//300)
                        if k not in by_bucket or t>by_bucket[k][0]:
                            by_bucket[k]=(t,v)
                except (TypeError,ValueError,OverflowError):
                    continue
            if by_bucket:
                restored[sym]=deque(sorted(by_bucket.values()),maxlen=18)
        with _ws_oi_lock:
            # Only startup restoration, never overwrite a feed observation.
            for sym,rows in restored.items():
                _ws_oi_history.setdefault(sym,rows)
        logger.info('OI: restored historical samples for %s pairs; awaiting fresh WS samples',len(restored))
    except Exception as e:
        log_error('oi_cache_load',e)


def market_ws_message(message):
    """Streams are incremental: update each symbol, don't replace entire cache."""
    try:
        envelope=json.loads(message) if isinstance(message,(str,bytes,bytearray)) else message
        data=envelope.get('data',envelope) if isinstance(envelope,dict) else envelope
        items=data if isinstance(data,list) else [data]
        now=time.time()
        ticks={}; funds={}
        for d in items:
            try:
                if not isinstance(d,dict) or str(d.get('st',1))!='1':
                    continue
                sym=str(d['s'])
                if not re.fullmatch(r'[A-Z0-9]{1,30}USDT',sym):
                    continue
                ts=int(d['E'])/1000
                if not -5<=now-ts<=TICKER_WS_MAX_AGE:
                    continue
                if d.get('e')=='24hrTicker':
                    v=float(d['q']); p=float(d['c']); change=float(d['P'])
                    if math.isfinite(v) and v>=0 and math.isfinite(p) and p>0 and math.isfinite(change) and ts>=ticks.get(sym,{}).get('event_ts',0):
                        price_ts=int(d.get('price_ts',d['E']))/1000
                        if not 0<price_ts<=ts:continue
                        ticks[sym]=dict(volume=v,price=p,change=change,ts=min(ts,now),
                                        event_ts=ts,price_ts=price_ts,source='ws',
                                        bybit_state_confirmed=d.get('bybit_state_confirmed') is True,
                                        bybit_state_session=d.get('bybit_state_session'),
                                        bid1=_safe_num(d.get('bid1')),ask1=_safe_num(d.get('ask1')),
                                        bid_ts=_safe_num(d.get('bid_ts')),ask_ts=_safe_num(d.get('ask_ts')))
                elif d.get('e')=='openInterestUpdate':
                    remember_ws_oi(sym,ts,d.get('oi'))
                elif d.get('e')=='markPriceUpdate':
                    rate=float(d['r'])*100
                    if math.isfinite(rate) and ts>=funds.get(sym,(None,0,0))[2]:
                        funds[sym]=(rate,min(ts,now),ts)
            except (TypeError,ValueError,KeyError,OverflowError):
                continue
        accepted=False
        if ticks:
            with _tickers_lock:
                for s,r in ticks.items():
                    old=_tickers_24h_cache['data'].get(s,{})
                    if old.get('source')!='ws' or r['event_ts']>=old.get('event_ts',0):
                        _tickers_24h_cache['data'][s]=r
                        accepted=True
                if accepted:_tickers_24h_cache['ts']=now
        if funds:
            with _ws_funding_lock:
                for s,r in funds.items():
                    if r[2]>=_ws_funding.get(s,(None,0,0))[2]:
                        _ws_funding[s]=r
        if accepted or funds:
            with _feed_lock:
                _feed_health['last_message']=now
                if accepted:_feed_health['last_ticker']=now
                if funds:_feed_health['last_funding']=now
        return accepted
    except Exception as e:
        log_error('market_ws',e)


def bybit_kline_payload(envelope):
    topic=envelope.get('topic','')
    parts=topic.split('.')
    if len(parts)!=3 or parts[0]!='kline' or parts[1] not in BYBIT_TF:
        return []
    tf,sym=BYBIT_TF[parts[1]],parts[2]
    out=[]
    for bar in envelope.get('data',[]):
        try:
            if str(bar['interval'])!=parts[1] or type(bar['confirm']) is not bool:
                continue
            out.append({'e':'kline','s':sym,'E':int(envelope['ts']),
                        'price_ts':bar.get('timestamp'),
                        'k':{'i':tf,'t':bar['start'],'T':bar['end'],'x':bar['confirm'],
                             'o':bar['open'],'h':bar['high'],'l':bar['low'],
                             'c':bar['close'],'v':bar['volume'],'V':None}})
        except (KeyError,ValueError,TypeError):
            continue
    return out


class BybitTickerDecoder:
    def __init__(self):
        self.rows={}
        self.last={}
        self.last_emit={}
        self.last_price_ts={}
        self.side_ts={}
        self.session_id=os.urandom(16).hex()

    def decode(self,envelope):
        topic=envelope.get('topic','')
        if not topic.startswith('tickers.'):
            return []
        r=envelope.get('data')
        if isinstance(r,list) and len(r)==1:r=r[0]
        if not isinstance(r,dict) or not r:return []
        sym=topic.split('.',1)[1]
        try:stamp=int(envelope['ts'])
        except (KeyError,ValueError,TypeError,OverflowError):return []
        if not re.fullmatch(r'[A-Z0-9]{1,30}USDT',sym) or r.get('symbol',sym)!=sym or stamp<self.last.get(sym,0) or not -5<=time.time()-stamp/1000<=TICKER_WS_MAX_AGE:
            return []
        kind=envelope.get('type')
        if kind=='snapshot':
            self.rows[sym]=dict(r)
            self.last_price_ts.pop(sym,None)
            self.side_ts[sym]={}
        elif kind=='delta' and sym in self.rows:
            self.rows[sym].update(r)
        else:
            return []  # never accept delta without a fresh snapshot after reconnect
        self.last[sym]=stamp
        if 'lastPrice' in r:
            try:valid_price=math.isfinite(float(r['lastPrice'])) and float(r['lastPrice'])>0
            except (TypeError,ValueError,OverflowError):valid_price=False
            if valid_price:self.last_price_ts[sym]=stamp
            else:
                self.last_price_ts.pop(sym,None)
                with _tickers_lock:
                    cached=_tickers_24h_cache['data'].get(sym)
                    if cached and cached.get('bybit_state_session')==self.session_id:
                        cached['bybit_state_confirmed']=False;cached['price_ts']=0
        for field in ('bid1Price','ask1Price'):
            if field in r:
                value=_safe_num(r[field],0)
                if value>0:self.side_ts.setdefault(sym,{})[field]=stamp
                else:self.side_ts.setdefault(sym,{}).pop(field,None)
        # Merge every delta, publish at most ~1 update/second/symbol to reduce CPU.
        if kind!='snapshot' and stamp-self.last_emit.get(sym,0)<1000 and not any(k in r and _safe_num(r[k],0)<=0 for k in ('bid1Price','ask1Price','lastPrice')):
            return []
        self.last_emit[sym]=stamp
        d=self.rows[sym]
        result=[]
        price=_safe_num(d.get('lastPrice'),0)
        volume=_safe_num(d.get('turnover24h'))
        change=_safe_num(d.get('price24hPcnt'))
        if sym in self.last_price_ts and price>0 and volume is not None and volume>=0 and change is not None:
            result.append({'e':'24hrTicker','s':sym,'E':stamp,'price_ts':self.last_price_ts[sym],'c':price,
                           'q':volume,'P':change*100,
                           'bybit_state_confirmed':True,'bybit_state_session':self.session_id,
                           'bid1':d.get('bid1Price'),'ask1':d.get('ask1Price'),
                           'bid_ts':self.side_ts.get(sym,{}).get('bid1Price'),
                           'ask_ts':self.side_ts.get(sym,{}).get('ask1Price')})
        if 'fundingRate' in d:
            result.append({'e':'markPriceUpdate','s':sym,'E':stamp,'r':d['fundingRate']})
        if 'openInterest' in d:
            result.append({'e':'openInterestUpdate','s':sym,'E':stamp,'oi':d['openInterest']})
        return result


_bybit_open_lock=threading.Lock()
_bybit_next_open=0.

def wait_bybit_open(stop):
    # At most one new public connection per second in this process, across all streams.
    global _bybit_next_open
    while not stop():
        with _bybit_open_lock:
            mono=time.monotonic()
            wait=_bybit_next_open-mono
            if wait<=0:
                _bybit_next_open=mono+1.
                return True
        if _stop_event.wait(min(1.,wait)):return False
    return False


def bybit_feed_timeout(ticker,ack,opened,activity,data,now,quote_timeout=35):
    if not ack and now-opened>35:return 'subscription ACK timeout'
    if now-activity>65:return 'JSON heartbeat / market data timeout'
    if ticker and ack and now-max(opened,data)>quote_timeout:return f'no valid quote updates for {quote_timeout}s'
    return None


def run_bybit_ws(topics,handler,register,stop,connected=None):
    """JSON heartbeat and explicit subscription ACK; one bounded attempt."""
    finished=threading.Event()
    last_activity=[time.monotonic()]
    opened_at=[0.0]
    hb_thread=[None]
    ack=threading.Event()
    wanted=set(topics)
    req_id='subscription'
    ticker=bool(topics) and all(t.startswith(('tickers.','orderbook.1.','orderbook.200.','allLiquidation.')) for t in topics) and any(t.startswith(('tickers.','orderbook.')) for t in topics)
    # Independent ticker groups and L1 recover after 35s without a valid
    # accepted quote; per-symbol freshness remains strictly unchanged.
    quote_timeout=35
    name=(topics[0] if topics else '?')+f' +{max(0,len(topics)-1)}'
    last_data=[0.]
    closing=threading.Event()
    closing_lock=threading.Lock()
    def close_once(ws):
        with closing_lock:
            if closing.is_set() or finished.is_set():return
            closing.set()
        try:ws.close()
        except Exception:pass
    def heartbeat(ws):
        last_ping=opened_at[0]
        while not finished.wait(5):
            if closing.is_set():return
            now=time.monotonic()
            if stop():
                close_once(ws)
                return
            timeout=bybit_feed_timeout(ticker,ack.is_set(),opened_at[0],last_activity[0],last_data[0],now,quote_timeout)
            if timeout:
                log_error('BybitWS',name+' '+timeout)
                close_once(ws)
                return
            if now-last_ping>=20:
                try:
                    ws.send(json.dumps({'op':'ping'}))
                    last_ping=now
                except Exception:
                    close_once(ws)
                    return
    def opened(ws):
        if stop():
            close_once(ws)
            return
        opened_at[0]=last_activity[0]=time.monotonic()
        ws.send(json.dumps({'op':'subscribe','req_id':req_id,'args':topics}))
        hb_thread[0]=threading.Thread(target=heartbeat,args=(ws,),daemon=True)
        hb_thread[0].start()
    def message(ws,raw):
        if closing.is_set():return
        if stop():
            close_once(ws)
            return
        try:
            d=json.loads(raw)
            if not isinstance(d,dict):
                return
            if d.get('op')=='pong' or (d.get('op')=='ping' and str(d.get('ret_msg','')).lower()=='pong'):
                last_activity[0]=time.monotonic()
                return
            if d.get('op')=='subscribe':
                if d.get('req_id') not in (None,'',req_id):
                    return
                if d.get('success') is not True:
                    log_error('BybitWS',name+' subscription rejected: '+str(d.get('ret_msg') or d.get('retMsg') or 'success=false')[:140])
                    close_once(ws)
                elif not ack.is_set():
                    ack.set()
                    if not last_data[0]:last_data[0]=time.monotonic()
                    last_activity[0]=time.monotonic()
                    if connected:
                        connected(True)
                return
            # A snapshot can arrive before ACK; preserve it but accept only our topics.
            if isinstance(d.get('topic'),str) and d['topic'] in wanted and isinstance(d.get('data'),(list,dict)):
                accepted=handler(d)
                last_activity[0]=time.monotonic()
                if not ticker or accepted is True:last_data[0]=last_activity[0]
        except Exception as e:
            log_error('BybitWS',e)
    def error(ws,e):
        if not stop() and not closing.is_set():
            log_error('BybitWS',name+' '+str(e))
    ws=websocket.WebSocketApp(BYBIT_WS,on_open=opened,on_message=message,on_error=error)
    if not register(ws):
        return
    try:
        # websocket-client responds to server protocol pings automatically.
        # Only the Bybit application heartbeat controls our timeout.
        ws.run_forever(ping_interval=0)
    finally:
        finished.set()
        if connected and ack.is_set():
            connected(False)
        if hb_thread[0]:
            hb_thread[0].join(timeout=1)
        register(None)


def market_feed_loop():
    if EXCHANGE=='bybit':
        # The same verified universe used by the scanner. All-market REST snapshots
        # are only for initial ranking and periodic discovery; live quotes come from WS.
        while not _stop_event.is_set():
            try:
                valid,known=verified_exchange_symbols()
                if known:
                    bybit_ticker_ws.start([sym for sym in dict.fromkeys(scan_universe()+smart_watch_symbols()) if sym in valid] +
                                          (['BTCUSDT'] if 'BTCUSDT' in valid else []))
            except Exception as exc:
                log_error('BybitTickerLoop',exc)
            _stop_event.wait(10)
        bybit_ticker_ws.stop()
        return
    url='wss://fstream.binance.com/market/stream?streams=!ticker@arr/!markPrice@arr@1s'
    delay=5
    while not _stop_event.is_set():
        started=time.monotonic()
        ws=None
        def opened(_):
            with _feed_lock:
                _feed_health['connected']=True
        def error(_,e):
            if not _stop_event.is_set():
                log_error('market_ws',e)
        try:
            ws=websocket.WebSocketApp(url,on_open=opened,on_message=lambda _,m:market_ws_message(m),on_error=error)
            # websocket-client automatically answers server PING; longer timeout avoids short network jitter.
            ws.run_forever(ping_interval=60,ping_timeout=30)
        except Exception as e:
            log_error('market_ws',e)
        finally:
            with _feed_lock:
                _feed_health['connected']=False
                _feed_health['reconnects']+=1
        if time.monotonic()-started>300:
            delay=5
        _stop_event.wait(delay+random.uniform(0,3))
        delay=min(WS_RECONNECT_MAX_DELAY,delay*2)


def _refresh_rest_tickers():
    # Только резервный фоновый поток. Никогда не опрашиваем REST на каждую монету.
    global _tickers_retry_after,_tickers_last_attempt_mono
    if rate_limiter.is_globally_blocked():
        return
    if not _tickers_fetch_lock.acquire(blocking=False):
        return
    try:
        if time.monotonic()<_tickers_retry_after:
            return
        if EXCHANGE=='bybit' and _tickers_retry_after and not bybit_refresh_window(time.time()):
            return
        if not rate_limiter.background_permitted():return
        # After a rate error keep the original 15-minute cadence.
        interval=radar_rest_interval()
        mono=time.monotonic()
        if _tickers_last_attempt_mono and mono-_tickers_last_attempt_mono<interval:return
        _tickers_last_attempt_mono=mono
        _tickers_retry_after=mono+interval
        r=rate_limiter.get(f'{BINANCE}/fapi/v1/ticker/24hr',40)
        if r is None:
            _tickers_retry_after=max(_tickers_retry_after,time.monotonic()+TICKERS_CACHE_TTL)
            return
        now=time.time()
        data={}
        for d in r.json():
            try:
                sym=d['symbol']
                v,p,change=float(d['quoteVolume']),float(d['lastPrice']),float(d['priceChangePercent'])
                if sym.endswith('USDT') and all(math.isfinite(x) for x in (v,p,change)) and v>=0 and p>0:
                    data[sym]=dict(volume=v,price=p,change=change,ts=now,source='rest')
            except (ValueError,KeyError,TypeError):
                continue
        with _tickers_lock:
            for sym,row in data.items():
                prev=_tickers_24h_cache['data'].get(sym,{})
                if prev.get('source')!='ws' or now-prev.get('ts',0)>TICKER_WS_MAX_AGE:
                    _tickers_24h_cache['data'][sym]=row
            if data:
                _tickers_24h_cache['ts']=now
        if IMPULSE_RADAR_ENABLED and AUTO_UNIVERSE_TOP_N and data:
            valid,known=verified_exchange_symbols()
            if known:impulse_radar.observe(data,valid,'rest',now)
    except Exception as e:
        log_error(EXCHANGE_NAME+'24h',e)
    finally:
        _tickers_fetch_lock.release()


def fetch_all_tickers_24h():
    return _fresh_tickers()


def ticker_for(symbol):
    with _tickers_lock:
        r=dict(_tickers_24h_cache['data'].get(symbol,{}))
    if r and 0<=time.time()-r.get('ts',0)<=(TICKER_WS_MAX_AGE if r.get('source')=='ws' else TICKERS_CACHE_TTL):
        return r
    return None


def fetch_24h(symbol):
    # Legacy diagnostics keep the shape; scanner uses ticker_for() and distinguishes missing.
    return ticker_for(symbol) or {'volume':0,'change':0,'price':0,'source':'missing'}


def ticker_price_snapshot(symbol):
    with _tickers_lock:
        r=_tickers_24h_cache['data'].get(symbol,{})
        if r.get('source')=='ws' and r.get('event_ts') is not None:
            return r['price'],int(r.get('price_ts',r['event_ts'])*1000),'ticker'
    return None


def ticker_context_snapshot(symbol,max_age=WS_MAX_PRICE_AGE_SEC):
    # Bybit delta omits unchanged fields. This is a confirmed quote state,
    # NOT a fresh trade, price touch, or execution timestamp.
    if EXCHANGE!='bybit':return None
    r=ticker_for(symbol)
    if not r or r.get('source')!='ws' or r.get('bybit_state_confirmed') is not True:return None
    event=_safe_num(r.get('event_ts'),0); seen=_safe_num(r.get('price_ts'),0)
    price=_safe_num(r.get('price'),0)
    if 0<seen<=event and 0<=time.time()-event<=max_age and price>0:
        return price,int(event*1000),'ticker_context'
    return None


def ticker_bbo_snapshot(symbol,max_age=SMART_QUOTE_MAX_AGE):
    """Both sides independently explicitly observed on the current WS session.
    An unrelated delta never refreshes bid, ask or last-trade timestamps.
    """
    if EXCHANGE!='bybit':return None
    r=ticker_for(symbol)
    if not r or r.get('source')!='ws' or r.get('bybit_state_confirmed') is not True:return None
    bid,ask,bt,at=(_safe_num(r.get(k),0) for k in ('bid1','ask1','bid_ts','ask_ts'))
    now=int(time.time()*1000)
    if not 0<bid<=ask or not all(0<=now-t<=min(max_age,SMART_QUOTE_MAX_AGE)*1000 for t in (bt,at)):return None
    return bid,ask,int(min(bt,at))


def ticker_fresh_price(symbol,max_age=WS_MAX_PRICE_AGE_SEC):
    item=ticker_price_snapshot(symbol)
    if item and 0<=time.time()*1000-item[1]<=max_age*1000:
        return item[0]
    return 0.0


def fetch_funding_ws(symbol):
    with _ws_funding_lock:
        val=_ws_funding.get(symbol)
    return val[0] if val and 0<=time.time()-val[1]<=FUNDING_WS_MAX_AGE else None


def fetch_price(symbol):
    # Не используем 24h ticker как актуальную котировку.
    return kline_ws.get_price(symbol) or fetch_price_fresh(symbol)


def fetch_price_fresh(symbol):
    response = rate_limiter.get(f'{BINANCE}/fapi/v1/ticker/price', 1,
                                {'symbol': symbol}, timeout=5)
    if response is not None:
        try:
            price = float(response.json()['price'])
            return price if math.isfinite(price) and price > 0 else 0.0
        except Exception as e:
            log_error(EXCHANGE_NAME+'Price', e)
    return 0.0


def fetch_klines(symbol, interval, limit=100, start_time=None, end_time=None):
    limit = min(1000 if EXCHANGE=='bybit' else 1500, max(1, int(limit)))
    weight = 1 if limit < 100 else (2 if limit < 500 else (5 if limit <= 1000 else 10))
    params = {'symbol': symbol, 'interval': interval, 'limit': limit}
    if start_time is not None:
        params['startTime'] = int(start_time)
    if end_time is not None:
        params['endTime'] = int(end_time)
    requested_ms = int(time.time() * 1000)
    response = rate_limiter.get(f'{BINANCE}/fapi/v1/klines', weight, params)
    if response is None:
        return []
    try:
        return [{'timestamp': int(k[0]), 'open': float(k[1]), 'high': float(k[2]),
                 'low': float(k[3]), 'close': float(k[4]), 'volume': float(k[5]),
                 'taker_buy_volume': None if k[9] is None else float(k[9]), 'close_time': int(k[6]),
                 'closed': int(k[6]) < requested_ms} for k in response.json()]
    except Exception as e:
        log_error(EXCHANGE_NAME+'Klines', f'{symbol}: {e}')
        return []


_funding_cache = {}
_funding_cache_lock = threading.Lock()

_depth_cache = {}
_depth_cache_lock = threading.Lock()

_oi_cache = {}
_oi_cache_lock = threading.Lock()


def _cached_market(cache, lock, ttl, symbol, endpoint, weight, params, parse, default):
    with lock:
        if symbol in cache:
            value, ts = cache[symbol]
            if time.time() - ts < (ttl if value is not None else 30):
                return value if value is not None else default
    response = rate_limiter.get(f'{BINANCE}{endpoint}', weight, params, timeout=5)
    if response is None:
        with lock:
            cache[symbol] = (None,time.time())
        return default
    try:
        value = parse(response.json())
        if value is not None:
            with lock:
                cache[symbol] = (value, time.time())
        return value if value is not None else default
    except Exception as e:
        log_error(EXCHANGE_NAME+'Market', f'{endpoint} {symbol}: {e}')
        return default


def fetch_funding(symbol):
    return fetch_funding_ws(symbol)


def fetch_depth(symbol):
    return _cached_market(_depth_cache, _depth_cache_lock, DEPTH_CACHE_TTL,
                          symbol, '/fapi/v1/depth', 2, {'symbol': symbol, 'limit': DEPTH_LIMIT},
                          lambda d: sum(float(p)*float(q) for side in ('bids','asks')
                                        for p,q in d.get(side, [])), 0.0)


def fetch_oi_change(symbol):
    def parse(data):
        if len(data) < 2:
            return None
        data = sorted(data, key=lambda x: int(x.get('timestamp', 0)))
        if not 0<=time.time()-int(data[-1]['timestamp'])/1000<=900:
            return None
        if not 55*60000<=int(data[-1]['timestamp'])-int(data[0]['timestamp'])<=75*60000:
            return None
        first, last = float(data[0]['sumOpenInterest']), float(data[-1]['sumOpenInterest'])
        return (last-first)/first*100 if all(math.isfinite(v) and v>0 for v in (first,last)) else None
    return _cached_market(_oi_cache, _oi_cache_lock, OI_CACHE_TTL,
                          symbol, '/futures/data/openInterestHist', 1,
                          {'symbol': symbol, 'period': '5m', 'limit': 13}, parse, None)

_oi_requests=OrderedDict()
_oi_requests_lock=threading.Lock()


def candidate_oi(symbol,request=False):
    if EXCHANGE=='bybit':
        value=ws_oi_change(symbol)
        if value is not None:return value
    with _oi_cache_lock:
        row=_oi_cache.get(symbol)
    if row and row[0] is not None and time.time()-row[1]<OI_CACHE_TTL:
        return row[0]
    if request and rate_limiter.background_permitted() and (not row or time.time()-row[1]>=60):
        with _oi_requests_lock:
            _oi_requests.setdefault(symbol,time.time())
            while len(_oi_requests)>40:
                _oi_requests.popitem(last=False)
    return None


def oi_worker():
    while not _stop_event.is_set():
        if not rate_limiter.background_permitted():
            _stop_event.wait(10)
            continue
        with _oi_requests_lock:
            item=_oi_requests.popitem(last=False) if _oi_requests else None
        if item and time.time()-item[1]<180:
            if EXCHANGE!='bybit' or ws_oi_change(item[0]) is None:
                fetch_oi_change(item[0])
            _stop_event.wait(5)
        else:
            _stop_event.wait(2)


def clear_all_caches():
    with _funding_cache_lock:
        _funding_cache.clear()
    with _depth_cache_lock:
        _depth_cache.clear()
    with _oi_cache_lock:
        _oi_cache.clear()
    with _ws_oi_lock:
        _ws_oi_history.clear()
    if EXCHANGE=='bybit' and KLINE_CACHE_PATH:
        try:
            os.unlink(KLINE_CACHE_PATH+'.oi.gz')
        except FileNotFoundError:
            pass
        except OSError as e:
            log_error('oi_cache_clear',e)
    invalidate_premium_cache()
    invalidate_symbols_cache()
    with _tickers_lock:
        _tickers_24h_cache['data'] = {}
        _tickers_24h_cache['ts'] = 0
    logger.info('Все кэши очищены')


# ==================== WEBSOCKET KLINE MANAGER ====================
class KlineStreamManager:
    WS_BASE = 'wss://fstream.binance.com/market/stream'

    def __init__(self):
        self._cache = {}
        self._prices = {}
        self._trade_snapshot = None
        self._lock = threading.RLock()
        self._ws_list = []
        self._threads = []
        self._symbols = []
        self._intervals = ['5m']
        self._bootstrap_lock = threading.Lock()
        self._bootstrap_ts = {}
        self._bootstrap_cursor=0
        self._running = False
        self._stop_flag = threading.Event()
        self._generation = 0
        self._last_sub_change = 0.0

    def start(self, symbols):
        symbols = sorted(set(symbols))
        with self._lock:
            if self._running and set(symbols) == set(self._symbols):
                return
            if (self._running and self._intervals == ['5m']
                    and self._symbols and time.monotonic()-self._last_sub_change < 60):
                return
            self._last_sub_change = time.monotonic()
            old = list(self._ws_list)
            self._ws_list = []
            self._threads = []
            self._symbols = symbols
            self._running = True
            self._stop_flag.clear()
            self._generation += 1
            generation = self._generation
            streams = self._build_streams()
        for ws in old:
            try:
                ws.close()
            except Exception:
                pass
        chunks = [streams[i:i+WS_CHUNK_SIZE] for i in range(0, len(streams), WS_CHUNK_SIZE)]
        logger.info('KlineWS: %s стримов, %s соединений', len(streams), len(chunks))
        for idx, chunk in enumerate(chunks):
            t = threading.Thread(target=self._run_chunk, args=(idx, chunk, generation),
                                 daemon=True, name=f'kline_ws_{idx}')
            with self._lock:
                self._threads.append(t)
            t.start()

    def _build_streams(self):
        if EXCHANGE=='bybit':
            return [f'kline.{BYBIT_INTERVALS[tf]}.{sym}' for sym in self._symbols for tf in self._intervals]
        return [f'{sym.lower()}@kline_{tf}' for sym in self._symbols for tf in self._intervals]

    def _run_chunk(self, chunk_idx, streams, generation):
        if EXCHANGE=='bybit':
            # Spread simultaneous handshakes across shards; avoid reconnect bursts.
            if _stop_event.wait(min(8.0,chunk_idx*0.4)+random.uniform(0,0.5)):
                return
            return self._run_bybit_chunk(streams,generation)
        delay = 5
        url = f'{self.WS_BASE}?streams=' + '/'.join(streams)
        while not _stop_event.is_set() and not self._stop_flag.is_set() and generation == self._generation:
            ws_app = None
            started=time.monotonic()
            try:
                def on_message(ws, message):
                    if generation == self._generation:
                        self._on_message(message)

                def on_open(ws):
                    if generation != self._generation or self._stop_flag.is_set():
                        ws.close()
                        return
                    logger.info('KlineWS[%s]: открыт', chunk_idx)

                def on_error(ws, error):
                    if generation == self._generation and not _stop_event.is_set():
                        log_error('KlineWS', f'[{chunk_idx}] {error}')

                ws_app = websocket.WebSocketApp(url, on_message=on_message, on_open=on_open,
                                                on_error=on_error)
                with self._lock:
                    if generation != self._generation:
                        return
                    self._ws_list.append(ws_app)
                # Reconnect не делает REST bootstrap. Единый worker исправляет пропуски.
                ws_app.run_forever(ping_interval=60,ping_timeout=30)
            except Exception as e:
                log_error('KlineWS', f'[{chunk_idx}] {e}')
            finally:
                with self._lock:
                    if ws_app in self._ws_list:
                        self._ws_list.remove(ws_app)
            if generation != self._generation or self._stop_flag.is_set():
                return
            if time.monotonic()-started>300:
                delay=5
            _stop_event.wait(delay+random.uniform(0,3))
            delay = min(delay * 2, WS_RECONNECT_MAX_DELAY)

    def _run_bybit_chunk(self,topics,generation):
        delay=5
        def stop():
            return _stop_event.is_set() or self._stop_flag.is_set() or generation!=self._generation
        while not stop():
            current=[None]
            def register(ws):
                with self._lock:
                    if ws is None:
                        if current[0] in self._ws_list:
                            self._ws_list.remove(current[0])
                        return True
                    if stop():
                        return False
                    current[0]=ws
                    self._ws_list.append(ws)
                    return True
            if not wait_bybit_open(stop) or stop():return
            started=time.monotonic()
            try:
                with self._lock:
                    if stop():return
                    handler,connected=self._bybit_handlers()
                run_bybit_ws(topics,handler,register,stop,connected)
            except Exception as e:
                log_error('BybitWS',e)
            if stop():
                return
            if time.monotonic()-started>90:
                delay=5
            _stop_event.wait(delay+random.uniform(0,3))
            delay=min(delay*2,60)

    def _bybit_handlers(self):
        def handler(d):
            for bar in bybit_kline_payload(d):
                self._on_message(json.dumps(bar))
        return handler,None

    @staticmethod
    def _valid_bar(bar):
        try:
            values = [float(bar[k]) for k in ('open','high','low','close','volume')]
            o,h,l,c,v = values
            # Explicit null means unavailable, not zero or synthetic flow.
            b=bar['taker_buy_volume']
            return (all(math.isfinite(x) for x in values) and 0 < l <= min(o,c) <= max(o,c) <= h
                    and v >= 0 and (b is None or (math.isfinite(float(b)) and 0<=float(b)<=v+1e-8)))
        except (ValueError, KeyError, TypeError):
            return False

    @classmethod
    def _valid_timed_bar(cls, bar, interval, now_ms=None):
        try:
            step = INTERVAL_MS[interval]
            ts = int(bar['timestamp'])
            end = int(bar['close_time']) + 1
            now_ms = int(time.time()*1000) if now_ms is None else int(now_ms)
            return (cls._valid_bar(bar) and ts >= 0 and ts % step == 0
                    and end == ts + step and ts <= now_ms + MAX_CLOCK_SKEW_MS
                    and (not bar.get('closed') or end <= now_ms + MAX_CLOCK_SKEW_MS))
        except (ValueError, KeyError, TypeError, OverflowError):
            return False

    def _merge(self, symbol, interval, bars):
        with self._lock:
            key = (symbol, interval)
            existing = self._cache.get(key, [])
            before = {int(k['timestamp']): k for k in existing}
            for k in bars:
                if not self._valid_timed_bar(k,interval):
                    continue
                ts = int(k['timestamp'])
                old = before.get(ts)
                # REST может быть получен позднее, но содержать устаревшую незакрытую свечу.
                if old and (old.get('closed') or (not k.get('closed') and old.get('event_time', 0) > k.get('event_time', 0))):
                    continue
                before[ts] = k
            self._cache[key] = sorted(before.values(), key=lambda k: k['timestamp'])[-WS_HISTORY_LIMIT:]

    def _on_message(self, message):
        try:
            envelope = json.loads(message)
            payload = envelope.get('data', envelope)
            if payload.get('e') != 'kline' or str(payload.get('st',1))!='1':
                return
            k = payload['k']
            sym, tf = payload['s'], k['i']
            event_ms = int(payload['E'])
            bar = {'timestamp': int(k['t']), 'close_time': int(k['T']),
                   'closed': bool(k['x']), 'event_time': event_ms,
                   'open': float(k['o']), 'high': float(k['h']), 'low': float(k['l']),
                   'close': float(k['c']), 'volume': float(k['v']),
                   'taker_buy_volume': None if k['V'] is None else float(k['V'])}
            now_ms = int(time.time()*1000)
            if (tf not in INTERVAL_MS or tf not in self._intervals
                or not self._valid_timed_bar(bar,tf,now_ms)
                or event_ms > now_ms + MAX_CLOCK_SKEW_MS
                or event_ms < bar['timestamp']
                or (bar['closed'] and event_ms < bar['close_time'])):
                return
            # Delayed frames must not resurrect removed subscriptions.
            with self._lock:
                if sym not in self._symbols:
                    return
                previous = self._prices.get(sym)
                try:
                    price_ms=int(payload.get('price_ts',event_ms))
                except (TypeError,ValueError,OverflowError):
                    price_ms=0  # unknown Bybit last match; retain bar, not a quote
                price_end=bar['close_time'] if 'price_ts' in payload else event_ms
                if (bar['timestamp']<=price_ms<=min(event_ms,price_end,now_ms)
                        and (previous is None or price_ms>=previous[1])):
                    self._prices[sym] = (bar['close'], price_ms)
                # Быстрый путь для обычных обновлений последних свечей.
                key = (sym, tf)
                arr = self._cache.setdefault(key, [])
                if not arr or bar['timestamp'] > arr[-1]['timestamp']:
                    arr.append(bar)
                    del arr[:-WS_HISTORY_LIMIT]
                elif bar['timestamp'] == arr[-1]['timestamp']:
                    previous = arr[-1]
                    if not previous.get('closed') and (bar.get('closed') or event_ms >= previous.get('event_time',0)):
                        arr[-1] = bar
                else:
                    self._merge(sym, tf, [bar])
            if bar['closed'] and tf=='5m':
                derived=self.derive_closed(sym)
                for target,stamp in derived:
                    if 0<=time.time()*1000-stamp<=EVENT_FRESH_SEC*1000:
                        candle_events.push(sym,target,stamp)
            if bar['closed'] and tf in ('5m','15m','1h','4h') and 0 <= time.time()*1000-(bar['close_time']+1) <= EVENT_FRESH_SEC*1000:
                candle_events.push(sym,tf,bar['close_time']+1)
        except Exception as e:
            log_error('KlineWS', f'message: {e}')

    def derive_closed(self,symbol,all_groups=False):
        """Cascade only complete closed adjacent groups (5m→15m→1h→4h).
        A native 1h seed can create valid 4h history without another REST call.
        On WS closes, emit only the current completed window; restore/REST is silent.
        """
        latest=self.get_klines(symbol,'5m',1)
        last_end=int(latest[-1]['close_time'])+1 if latest else 0
        if not all_groups and not last_end:return []
        all_events=[]
        for source,tf in zip(HISTORY_TFS,HISTORY_TFS[1:]):
            base,step=INTERVAL_MS[source],INTERVAL_MS[tf]
            if not all_groups and last_end%step:
                continue
            bars=self.get_klines(symbol,source,WS_HISTORY_LIMIT,contiguous=False)
            if not bars:continue
            buckets={}
            for bar in (bars if all_groups else bars[-step//base:]):
                ts=int(bar['timestamp'])
                key=ts//step*step
                if not all_groups and key+step!=last_end:continue
                buckets.setdefault(key,[]).append(bar)
            result=[]
            for key,group in buckets.items():
                group.sort(key=lambda k:int(k['timestamp']))
                if len(group)!=step//base or [int(k['timestamp']) for k in group]!=list(range(key,key+step,base)):
                    continue
                total={'timestamp':key,'close_time':key+step-1,'closed':True,
                       'event_time':max(int(k.get('event_time',k['close_time'])) for k in group),
                       'open':float(group[0]['open']),'close':float(group[-1]['close']),
                       'high':max(float(k['high']) for k in group),'low':min(float(k['low']) for k in group),
                       'volume':sum(float(k['volume']) for k in group),
                       'taker_buy_volume':None if any(k['taker_buy_volume'] is None for k in group) else sum(float(k['taker_buy_volume']) for k in group)}
                if self._valid_timed_bar(total,tf) and total['close_time']<int(time.time()*1000):
                    result.append(total)
            if result:
                self._merge(symbol,tf,result)
                if not all_groups:
                    all_events.append((tf,int(result[-1]['close_time'])+1))
        return all_events

    def price_sources(self,symbol,now_ms=None):
        with self._lock:
            item=self._prices.get(symbol)
        ticker=ticker_price_snapshot(symbol)
        now=time.time()*1000 if now_ms is None else now_ms
        trade=self._trade_snapshot(symbol) if self._trade_snapshot else None
        return [x for x in ((item[0],item[1],'kline') if item else None,ticker,trade) if x
                and math.isfinite(x[0]) and x[0]>0 and -MAX_CLOCK_SKEW_MS<=now-x[1]]

    def price_snapshot(self,symbol,max_age=WS_MAX_PRICE_AGE_SEC):
        now=time.time()*1000
        snapshots=self.price_sources(symbol,now)
        # A trade may be fresher than an otherwise valid-but-old ticker/kline.
        # It is a price observation only, not a substitute for funding or CVD.
        fresh=[x for x in snapshots if 0<=now-x[1]<=max_age*1000]
        return max(fresh,key=lambda x:(x[1],x[2]!='trade'),default=None)

    def get_price(self, symbol, max_age=WS_MAX_PRICE_AGE_SEC):
        item=self.price_snapshot(symbol,max_age)
        return item[0] if item else 0.0

    def get_analysis_price(self,symbol,max_age=WS_MAX_PRICE_AGE_SEC):
        # Strict observations take precedence; context is scanner-only.
        price=self.get_price(symbol,max_age)
        if price>0:return price
        state=ticker_context_snapshot(symbol,max_age)
        return state[0] if state else 0.0

    def get_klines(self, symbol, interval, limit=100, closed_only=True, contiguous=True):
        with self._lock:
            arr = list(self._cache.get((symbol, interval), []))
        if closed_only:
            arr = [k for k in arr if k.get('closed')]
        if contiguous and arr:
            step = INTERVAL_MS[interval]
            start = len(arr)-1
            while start and arr[start]['timestamp']-arr[start-1]['timestamp'] == step:
                start -= 1
            arr = arr[start:]
        return arr[-limit:]

    def history_ready(self, symbol, interval, minimum=50):
        bars = self.get_klines(symbol, interval, minimum)
        if len(bars) < minimum:
            return False
        step = INTERVAL_MS[interval]
        now_ms = int(time.time()*1000)
        expected_end = now_ms//step*step
        return (int(bars[-1]['close_time'])+1 == expected_end
                and self._valid_timed_bar(bars[-1],interval,now_ms))

    def bootstrap_gap(self,symbol,interval,now_ms=None):
        # Только закрытые свечи. При переходе TF даём WS несколько секунд.
        now_ms=int(time.time()*1000) if now_ms is None else int(now_ms)
        step=INTERVAL_MS[interval]
        expected_end=now_ms//step*step
        if now_ms-expected_end<BOOTSTRAP_CLOSE_GRACE_SEC*1000:
            return None
        depth=BOOTSTRAP_BYBIT_1H_LIMIT if EXCHANGE=='bybit' and interval=='1h' else BOOTSTRAP_KLINES_LIMIT
        existing=self.get_klines(symbol,interval,depth,contiguous=False)
        # Холодный старт сохраняет прежнюю глубину 200; в рабочем кеше
        # восстанавливаем только необходимые для ready последние 50-200.
        target=depth if len(existing)<50 else min(depth,len(existing))
        first=expected_end-target*step
        known={int(k['timestamp']) for k in existing}
        missing=[ts for ts in range(first,expected_end,step) if ts not in known]
        if not missing:
            return None
        return missing[0],missing[-1]+step-1,(missing[-1]-missing[0])//step+1

    def bootstrap(self, symbols, intervals=None):
        # Один worker; все пары, сначала рабочие TF одной пары, затем старшие.
        if not self._bootstrap_lock.acquire(blocking=False):
            return
        try:
            ordered = sorted(set(symbols),key=lambda sym:(sym not in MAJOR_SYMBOLS,sym))
            allowed = set(ordered)
            self._bootstrap_ts = {k:v for k,v in self._bootstrap_ts.items() if k[0] in allowed}
            # Fair per-symbol queue. First load two seeds, then only missing
            # derived history; a rate pause cannot strand 1h/4h at the tail.
            tfs=tuple(intervals) if intervals is not None else ('5m','1h','15m','4h')
            tasks=[(sym,tf) for sym in ordered for tf in tfs]
            if not tasks:return
            offset=self._bootstrap_cursor%len(tasks)
            priority=impulse_radar.watches() if IMPULSE_RADAR_ENABLED and AUTO_UNIVERSE_TOP_N else set()
            priority_tasks=[(sym,tf) for sym,tf in tasks if sym in priority and tf in ('5m','1h')]
            ordered_tasks=priority_tasks+tasks[offset:]+tasks[:offset]
            attempted=0
            derived=set()
            for index,(sym,tf) in enumerate(ordered_tasks,1):
                if attempted>=4:
                    break
                if _stop_event.is_set() or self._stop_flag.is_set() or not rate_limiter.background_permitted():
                    return  # do not advance past the unattempted task
                if index<=len(priority_tasks):
                    if attempted>=2:continue
                else:self._bootstrap_cursor=(offset+index-len(priority_tasks))%len(tasks)
                if BOOTSTRAP_VOLUME_ONLY and sym!='BTCUSDT':
                    # No REST for illiquid / unknown-volume coins. They keep all WS
                    # subscriptions and become eligible as soon as the scanner's volume filter passes.
                    row=ticker_for(sym)
                    if row is None or row['volume']<get_dynamic_min_volume(get_coin_profile(sym)):
                        continue
                if tf!='5m' and sym not in derived and not self.history_ready(sym,tf,50):
                    self.derive_closed(sym,all_groups=True);derived.add(sym)
                if self.history_ready(sym,tf,50):
                    continue
                key=(sym,tf)
                if time.time()-self._bootstrap_ts.get(key,0)<WS_BOOTSTRAP_COOLDOWN:
                    continue
                gap=self.bootstrap_gap(sym,tf)
                if not gap:
                    continue
                start,end,count=gap
                self._bootstrap_ts[key]=time.time()
                attempted+=1
                bars=fetch_klines(sym,tf,limit=count,start_time=start,end_time=end)
                if bars:
                    self._merge(sym,tf,bars)
                    if tf in ('5m','15m','1h'):
                        self.derive_closed(sym,all_groups=True)
                        derived.add(sym)
                _stop_event.wait(BOOTSTRAP_SLEEP)
        finally:
            self._bootstrap_lock.release()

    def load_cache(self):
        if not KLINE_CACHE_PATH or not os.path.isfile(KLINE_CACHE_PATH):
            return
        try:
            with gzip.open(KLINE_CACHE_PATH,'rt',encoding='utf-8') as f:
                data = json.load(f)
            for pair,bars in data.items():
                sym,tf = pair.split('|',1)
                if tf in INTERVAL_MS and isinstance(bars,list):
                    self._merge(sym,tf,bars[-WS_HISTORY_LIMIT:])
            logger.info('Исторический кэш загружен: %s потоков',len(data))
        except Exception as e:
            log_error('kline_cache_load',e)

    def save_cache(self):
        if not KLINE_CACHE_PATH:
            return
        temp = None
        try:
            with self._lock:
                snapshot = {sym+'|'+tf:[k for k in bars if k.get('closed')][-(BOOTSTRAP_BYBIT_1H_LIMIT if EXCHANGE=='bybit' and tf=='1h' else BOOTSTRAP_KLINES_LIMIT):]
                            for (sym,tf),bars in self._cache.items() if sym in self._symbols}
            os.makedirs(os.path.dirname(os.path.abspath(KLINE_CACHE_PATH)),exist_ok=True)
            fd,temp=tempfile.mkstemp(prefix='.klines_',dir=os.path.dirname(os.path.abspath(KLINE_CACHE_PATH)))
            os.close(fd)
            with gzip.open(temp,'wt',encoding='utf-8',compresslevel=3) as f:
                json.dump(snapshot,f,separators=(',',':'),allow_nan=False)
            os.replace(temp,KLINE_CACHE_PATH)
        except Exception as e:
            log_error('kline_cache_save',e)
        finally:
            if temp and os.path.exists(temp):
                try:os.unlink(temp)
                except OSError:pass

    def prune_cache(self):
        with self._lock:
            allowed=set(self._symbols)
            self._cache={k:v for k,v in self._cache.items() if k[0] in allowed}
            self._prices={k:v for k,v in self._prices.items() if k in allowed}
        # bootstrap_ts is worker-owned; prune there instead of racing a running fetch.

    def stop(self):
        with self._lock:
            self._running = False
            self._generation += 1
            self._stop_flag.set()
            sockets = list(self._ws_list)
        for ws in sockets:
            try:
                ws.close()
            except Exception:
                pass


kline_ws=KlineStreamManager()
tracking_ws=KlineStreamManager()
tracking_ws._intervals=['1m']


# ==================== BOUNDED, EXCHANGE-SCOPED CANDLE CHECKPOINTS ====================
# Fixed shards and upserts: no unbounded row growth, no user/trading-state changes.
# Only this isolated background worker touches checkpoints. No exchange requests.
def _history_db_update(**kwargs):
    with _history_db_status_lock:_history_db_status.update(kwargs)


def history_db_status():
    with _history_db_status_lock:st=dict(_history_db_status)
    return dict(st,enabled=HISTORY_DB_CACHE_ENABLED,ready=_history_db_ready.is_set(),
                age_sec=int(max(0,time.time()-st['saved_at'])) if st['saved_at'] else None)


def history_shard(symbol):
    return int.from_bytes(hashlib.sha256(symbol.encode('ascii')).digest()[:2],'big')%HISTORY_DB_SHARDS


def history_snapshot(manager):
    # Take only a bounded copy under the manager lock. Compression outside lock.
    # Cache data is historical OHLC only; never treat it as a new price observation.
    now_ms=int(time.time()*1000)
    with manager._lock:
        symbols=set(manager._symbols)
        rows=[(sym,tf,list(bars[-WS_HISTORY_LIMIT:])) for (sym,tf),bars in manager._cache.items()
              if sym in symbols and tf in HISTORY_TFS and re.fullmatch(r'[A-Z0-9]{2,30}',sym)]
    groups={}
    for sym,tf,bars in rows:
        depth=BOOTSTRAP_BYBIT_1H_LIMIT if EXCHANGE=='bybit' and tf=='1h' else BOOTSTRAP_KLINES_LIMIT
        valid=[b for b in bars if b.get('closed') is True and b['close_time']<now_ms
               and manager._valid_timed_bar(b,tf,now_ms)][-depth:]
        if not valid:continue
        compact=[[int(b['timestamp']),float(b['open']),float(b['high']),float(b['low']),
                  float(b['close']),float(b['volume']),None if b['taker_buy_volume'] is None else float(b['taker_buy_volume'])]
                 for b in valid]
        groups.setdefault(history_shard(sym),{})[sym+'|'+tf]=compact
    return groups


def encode_history_shard(rows):
    raw=json.dumps(rows,separators=(',',':'),allow_nan=False).encode()
    if len(raw)>HISTORY_DB_MAX_DECODED:raise ValueError('history checkpoint too large')
    packed=base64.b64encode(gzip.compress(raw,compresslevel=3,mtime=0)).decode('ascii')
    if len(packed)>HISTORY_DB_MAX_ENCODED:raise ValueError('history checkpoint compressed limit')
    return packed


def decode_history_shard(payload,shard):
    if not isinstance(payload,str) or len(payload)>HISTORY_DB_MAX_ENCODED:raise ValueError('invalid history payload length')
    with gzip.GzipFile(fileobj=io.BytesIO(base64.b64decode(payload,validate=True))) as f:
        decoded=f.read(HISTORY_DB_MAX_DECODED+1)
    if len(decoded)>HISTORY_DB_MAX_DECODED:raise ValueError('history decoded limit')
    obj=json.loads(decoded)
    if not isinstance(obj,dict) or len(obj)>400:raise ValueError('invalid history streams')
    now_ms=int(time.time()*1000);out={}
    for key,items in obj.items():
        sym,sep,tf=key.partition('|')
        if not sep or not re.fullmatch(r'[A-Z0-9]{2,30}',sym) or tf not in HISTORY_TFS or history_shard(sym)!=shard:
            raise ValueError('invalid history stream key')
        if not isinstance(items,list) or len(items)>WS_HISTORY_LIMIT:raise ValueError('invalid history depth')
        bars=[]
        for values in items:
            if not isinstance(values,list) or len(values)!=7 or type(values[0]) is not int:
                raise ValueError('invalid history candle')
            ts,o,h,l,c,v,buy=values;end=ts+INTERVAL_MS[tf]-1
            if any(type(x) not in (int,float) for x in (o,h,l,c,v)) or (buy is not None and type(buy) not in (int,float)):
                raise ValueError('invalid history numbers')
            bar=dict(timestamp=ts,close_time=end,open=float(o),high=float(h),low=float(l),close=float(c),volume=float(v),
                     taker_buy_volume=None if buy is None else float(buy),closed=True,event_time=end)
            if end>=now_ms or not KlineStreamManager._valid_timed_bar(bar,tf,now_ms):
                raise ValueError('invalid history time or OHLC')
            bars.append(bar)
        if bars:out[(sym,tf)]=bars
    return out


def restore_history_db(manager):
    """Partial read is safe to merge; no saves until the entire read succeeded."""
    loaded=0;bad=0;symbols=set()
    # Read in small groups to bound HTTP response size. Never block WS/Telegram.
    for start in range(0,HISTORY_DB_SHARDS,2):
        if _stop_event.is_set():return False
        rows=db.execute(f"""SELECT shard,payload FROM {HISTORY_DB_CACHE_TABLE}
            WHERE exchange=? AND shard>=? AND shard<? ORDER BY shard""",(EXCHANGE,start,start+2),retries=0,strict=True)
        for row in rows:
            try:streams=decode_history_shard(row['payload'],int(row['shard']))
            except Exception as exc:
                bad+=1;logger.warning('History DB shard %s rejected: %s',row.get('shard'),type(exc).__name__);continue
            for (sym,tf),bars in streams.items():
                manager._merge(sym,tf,bars);symbols.add(sym);loaded+=1
    # Derived history can be rebuilt even while the exchange REST is paused.
    for sym in symbols:manager.derive_closed(sym,all_groups=True)
    _history_db_update(loaded=loaded,loaded_at=time.time(),restored=True,error=f'corrupt shards: {bad}' if bad else '')
    _history_db_ready.set()
    logger.info('History DB restored: %s streams, rejected shards=%s',loaded,bad)
    return True


def save_history_db(manager,known_digests):
    if not history_db_status()['restored']:return 0
    groups=history_snapshot(manager)
    count=0;errors=0
    for shard,rows in groups.items():
        if _stop_event.is_set():break
        try:
            packed=encode_history_shard(rows)
            digest=hashlib.sha256(packed.encode()).hexdigest()
            if known_digests.get(shard)==digest:continue
            result=db.execute(f"""INSERT INTO {HISTORY_DB_CACHE_TABLE}(exchange,shard,stamp,payload) VALUES(?,?,?,?)
                ON CONFLICT(exchange,shard) DO UPDATE SET stamp=excluded.stamp,payload=excluded.payload
                WHERE excluded.stamp>={HISTORY_DB_CACHE_TABLE}.stamp""",
                (EXCHANGE,shard,int(time.time()*1000),packed),strict=True)
            if not result:raise RuntimeError('history write not acknowledged')
            known_digests[shard]=digest;count+=1
        except Exception as exc:
            errors+=1;logger.warning('History DB save shard %s: %s',shard,type(exc).__name__)
            break  # database outage: do not hammer remaining shards
    if count:_history_db_update(saved=count,saved_at=time.time())
    _history_db_update(error='checkpoint write failed' if errors else '')
    return count


def history_db_loop():
    if not HISTORY_DB_CACHE_ENABLED:
        _history_db_ready.set();return
    digests={}
    while not _stop_event.is_set():
        try:
            if restore_history_db(kline_ws):break
        except Exception as exc:
            _history_db_update(error='checkpoint read failed')
            logger.warning('History DB restore: %s',type(exc).__name__)
        _stop_event.wait(60)
    # First checkpoint after initial warmup; subsequent writes at most every 10 min.
    delay=HISTORY_DB_FIRST_SAVE_SEC
    while not _stop_event.wait(delay):
        delay=HISTORY_DB_SAVE_SEC
        try:save_history_db(kline_ws,digests)
        except Exception as exc:
            _history_db_update(error='checkpoint failed')
            logger.warning('History DB checkpoint: %s',type(exc).__name__)



BYBIT_TICKER_SHARDS=6


class BybitTickerManager(KlineStreamManager):
    """Independent ticker subscription group with per-session health."""
    def __init__(self):
        super().__init__()
        self._ticker_health=dict(ack=False,raw=0,accepted=0,last_raw=0.,last_valid=0.,session_start=0.,last_event=None)

    def _build_streams(self):
        return [f'tickers.{sym}' for sym in self._symbols]

    def _bybit_handlers(self):
        decoder=BybitTickerDecoder()
        acknowledged=[False];closed=[False]
        with self._lock:
            generation=self._generation
            self._ticker_health.update(ack=False,last_raw=0.,last_valid=0.,session_start=time.time(),last_event=None)
        def current():
            return generation==self._generation and not self._stop_flag.is_set() and not closed[0]
        def handler(d):
            with self._lock:
                if not current():return False
                h=self._ticker_health;h['raw']+=1;h['last_raw']=time.time()
                raw_ts=_safe_num(d.get('ts'))
                if raw_ts is not None:h['last_event']=raw_ts/1000
                payload=decoder.decode(d)
                if not payload:return False
                for row in payload:
                    if row.get('e')=='24hrTicker' and not acknowledged[0]:
                        row['bybit_state_confirmed']=False
                accepted=market_ws_message(payload)
                if accepted:
                    h['accepted']+=1;h['last_valid']=time.time()
                return accepted
        def connected(on):
            with self._lock:
                if on:
                    if not current() or acknowledged[0]:return
                    acknowledged[0]=True
                else:
                    if closed[0]:return
                    closed[0]=True
                    if not acknowledged[0]:return
                    acknowledged[0]=False
                # Never promote invalid price or a disconnected session.
                with _tickers_lock:
                    for sym,row in _tickers_24h_cache['data'].items():
                        if row.get('source')=='ws' and row.get('bybit_state_session')==decoder.session_id:
                            row['bybit_state_confirmed']=bool(on and sym in decoder.last_price_ts and row.get('price_ts',0)>0)
                if generation==self._generation:
                    self._ticker_health['ack']=bool(on)
                with _feed_lock:
                    count=max(0,_feed_health.get('connections',0)+(1 if on else -1))
                    _feed_health.update(connections=count,connected=bool(count))
                    if not on:_feed_health['reconnects']+=1
        return handler,connected

    def diagnostics(self):
        with self._lock:
            return dict(self._ticker_health,symbols=tuple(self._symbols))


class BybitTickerPool:
    """Stable hash assignment: changes in one group do not restart others."""
    def __init__(self):
        self.groups=[BybitTickerManager() for _ in range(BYBIT_TICKER_SHARDS)]
        self.lock=threading.RLock()
        self.stopped=False

    @staticmethod
    def shard(symbol):
        return int.from_bytes(hashlib.sha256(symbol.encode()).digest()[:4],'big')%BYBIT_TICKER_SHARDS

    def start(self,symbols):
        wanted=[[] for _ in self.groups]
        for symbol in sorted(set(symbols)):wanted[self.shard(symbol)].append(symbol)
        with self.lock:
            if self.stopped:return
            for group,syms in zip(self.groups,wanted):group.start(syms)

    def stop(self):
        with self.lock:
            self.stopped=True
            for group in self.groups:group.stop()

    def diagnostics(self):
        return [g.diagnostics() for g in self.groups]


bybit_ticker_ws=BybitTickerPool()

# ==================== BYBIT SMART ENTRY L1 QUOTES ====================
# An L1 snapshot is a displayed executable-side quote, not a match/trade.
# It is never inserted into OHLC, CVD, trade history or lifecycle tracking.
BYBIT_ENTRY_BOOK_ENABLED=os.getenv('BYBIT_ENTRY_BOOK_ENABLED','1')=='1'
ENTRY_BOOK_MAX_SYMBOLS=8
ENTRY_BOOK_RETAIN_SEC=120
ENTRY_BOOK_CHANGE_SEC=15

# Live OBSERVED depth; never a forecast of liquidation trigger levels.
LIQUIDITY_GUARD_ENABLED=os.getenv('LIQUIDITY_GUARD_ENABLED','1')=='1'
LIQUIDITY_REQUIRE_DEPTH=os.getenv('LIQUIDITY_REQUIRE_DEPTH','0')=='1'
LIQUIDITY_WAIT_MS=25_000
LIQUIDITY_MAX_AGE_MS=5_000
LIQUIDITY_WALL_USD=25_000.
LIQUIDITY_WALL_MULT=4.
LIQUIDITY_MAX_WIDEN_R=.45
_liquidity_lock=threading.Lock()
_liquidity_manual={}
_liquidity_decisions=OrderedDict()


class LiquidityDepth:
    """One bounded Bybit L200 book, rebuilt only from a new snapshot.
    Called under the entry book session lock. Wall bins use a fixed width
    for this snapshot generation; any observed disappearance resets age.
    """
    def __init__(self):
        self.clear()

    def clear(self):
        self.bids={};self.asks={};self.stamp=0;self.update=0;self.seq=0
        self.started=0;self.width=0.;self.tracked={}

    @staticmethod
    def changes(rows):
        if not isinstance(rows,list) or len(rows)>400:raise ValueError('depth rows')
        out={}
        for p,q in rows:
            p,q=float(p),float(q)
            if not math.isfinite(p) or not math.isfinite(q) or p<=0 or q<0 or not math.isfinite(p*q):
                raise ValueError('depth level')
            out[p]=q
        return out

    def apply(self,d,now):
        try:
            t=int(d['ts']);data=d['data'];u=int(data['u']);seq=int(data['seq'])
            kind=d['type']
            if t>now or now-t>LIQUIDITY_MAX_AGE_MS or u<=0 or seq<=0:return False
            if kind not in ('snapshot','delta'):raise ValueError('depth type')
            if kind=='delta' and (not self.stamp or u==1):self.clear();return False
            if self.stamp and (t<self.stamp or (kind=='delta' and (u<=self.update or seq<=self.seq))):return False
            changes=[self.changes(data[k]) for k in ('b','a')]
            if kind=='snapshot':
                self.clear()
            elif t-self.stamp>LIQUIDITY_MAX_AGE_MS:
                # The connection may still be alive, but the wall's persistence is not verified.
                self.tracked={};self.started=t
            books=[dict(self.bids),dict(self.asks)]
            for book,delta in zip(books,changes):
                for price,qty in delta.items():
                    if qty:book[price]=qty
                    else:book.pop(price,None)
            bids,asks=books
            if not bids or not asks or max(bids)>=min(asks):raise ValueError('crossed depth')
            self.bids=dict(sorted(bids.items(),reverse=True)[:200])
            self.asks=dict(sorted(asks.items())[:200])
            if not self.width:
                self.width=(max(self.bids)+min(self.asks))*.00025
                self.started=t
            self.stamp,self.update,self.seq=t,u,seq
            self._track(t)
            return True
        except (KeyError,TypeError,ValueError,OverflowError,AttributeError):
            self.clear()
            return False

    def _track(self,t):
        present={}
        for side,book in [('bid',self.bids),('ask',self.asks)]:
            bins={}
            for p,q in book.items():
                k=math.floor(p/self.width)
                low,high,usd=bins.get(k,(p,p,0.))
                bins[k]=(min(p,low),max(p,high),usd+p*q)
            if len(bins)<5:continue
            vals=sorted(v[2] for v in bins.values())
            median=vals[len(vals)//2]
            threshold=max(LIQUIDITY_WALL_USD,LIQUIDITY_WALL_MULT*median)
            for k,(lo,hi,usd) in bins.items():
                if usd<threshold or not math.isfinite(usd):continue
                key=(side,k)
                old=self.tracked.get(key)
                if old and t-old['last']<=LIQUIDITY_MAX_AGE_MS:
                    since=old['since'];sample=old['sample'];count=old['samples']
                    if t-sample>=1000:sample=t;count+=1
                else:since=sample=t;count=1
                present[key]=dict(side=side,low=lo,high=hi,usd=usd,since=since,last=t,sample=sample,samples=count)
        self.tracked=present

    def view(self,now):
        if not self.stamp or not 0<=now-self.stamp<=LIQUIDITY_MAX_AGE_MS:return None
        return dict(stamp=self.stamp,warm=self.stamp-self.started>=3000,
                    bid_low=min(self.bids),bid_high=max(self.bids),
                    ask_low=min(self.asks),ask_high=max(self.asks),
                    walls=[dict(w) for w in self.tracked.values() if w['last']-w['since']>=3000 and w['samples']>=3])


def _liquidity_enabled():
    return EXCHANGE=='bybit' and BYBIT_ENTRY_BOOK_ENABLED and LIQUIDITY_GUARD_ENABLED


def liquidity_plan(sig,av,view):
    """Pure conservative adjustment from persistent displayed orders.
    No widening of target bounds, no reduction of structural risk distance.
    Returns (reason, snapshot), without modifying sig.
    """
    if not validate_signal_levels(sig) or not math.isfinite(av) or av<=0:return 'liquidity_invalid_plan',{}
    e=float(sig['entry']);sl=float(sig['stop_loss']);sign=1 if sig['direction']=='LONG' else -1
    risk=abs(e-sl);targets=[float(sig[f'take_profit{i}']) for i in (1,2,3)]
    result=dict(state='unavailable',base_stop=sl,base_targets=targets[:],new_stop=sl,new_targets=targets[:],
                stop_covered=False,tp1_covered=False,walls=[])
    if not view or not view['warm']:return '',result
    tick=_safe_num(symbol_tick_size(sig['symbol']),0)
    buffer=max(.15*av,2*tick,e*.0003)
    adverse='bid' if sign==1 else 'ask';forward='ask' if sign==1 else 'bid'
    covered=lambda side,p: view[side+'_low']<=p<=view[side+'_high']
    result.update(state='checked',stamp=view['stamp'],buffer=buffer,
                  stop_covered=covered(adverse,sl),tp1_covered=covered(forward,targets[0]))
    new_stop=sl;new_targets=targets[:]
    walls=sorted(view['walls'],key=lambda w:(w['side'],w['low']))
    used=[]
    for w in walls:
        if w['side']!=adverse:continue
        far=w['low'] if sign==1 else w['high']
        near=w['high'] if sign==1 else w['low']
        far_r=sign*(e-far)/risk;near_r=sign*(e-near)/risk
        if far_r<.85 or near_r>1+LIQUIDITY_MAX_WIDEN_R:continue
        desired=far-sign*buffer
        if sign*(new_stop-desired)>e*1e-10:
            if not tick:return 'liquidity_tick_missing',result
            new_stop=model_price_tick(desired,sig['symbol'],ROUND_FLOOR if sign==1 else ROUND_CEILING)
            used.append(dict(w,role='stop'))
    if abs(e-new_stop)>risk*(1+LIQUIDITY_MAX_WIDEN_R)+e*1e-9:return 'liquidity_stop_too_far',result
    # A target is capped ahead of the first qualifying wall in its original
    # segment. A wall is not reused for all three partial targets.
    last=0.;used_forward=set()
    for i,t in enumerate(targets):
        distance=sign*(t-e)
        eligible=[]
        for w in walls:
            if w['side']!=forward or (w['low'],w['high']) in used_forward:continue
            near=w['low'] if sign==1 else w['high']
            d=sign*(near-e)
            if last<d<=distance+buffer:eligible.append((d,w))
        if eligible:
            d,w=min(eligible,key=lambda x:x[0])
            cap=e+sign*(d-buffer)
            if sign*(new_targets[i]-cap)>e*1e-10:
                if not tick:return 'liquidity_tick_missing',result
                new_targets[i]=model_price_tick(cap,sig['symbol'],ROUND_FLOOR if sign==1 else ROUND_CEILING)
                used.append(dict(w,role=f'tp{i+1}'))
                used_forward.add((w['low'],w['high']))
        last=distance
    candidate=dict(sig,stop_loss=new_stop)
    for i,t in enumerate(new_targets,1):candidate[f'take_profit{i}']=t
    if not validate_signal_levels(candidate):return 'liquidity_target_geometry',result
    result.update(new_stop=new_stop,new_targets=new_targets,walls=used,
                  stop_covered=covered(adverse,new_stop),tp1_covered=covered(forward,new_targets[0]),
                  state='adjusted' if used else 'checked')
    return '',result


def liquidity_record(symbol,reason,plan):
    with _liquidity_lock:
        _liquidity_decisions[symbol]=(int(time.time()),reason,plan)
        _liquidity_decisions.move_to_end(symbol)
        while len(_liquidity_decisions)>300:_liquidity_decisions.popitem(last=False)


def liquidity_at_touch(c,q,av):
    if not _liquidity_enabled() or not c.get('features',{}).get('exit_geometry'):return ''
    view=bybit_entry_book.depth_view(c['symbol'])
    if not view or not view['warm']:
        if LIQUIDITY_REQUIRE_DEPTH or time.time()*1000-q['created_ms']<LIQUIDITY_WAIT_MS:
            return 'liquidity_depth_wait'
    reason,plan=liquidity_plan(c,av,view)
    if not reason and plan['state']=='adjusted':
        trial=dict(c,stop_loss=plan['new_stop'])
        for i,t in enumerate(plan['new_targets'],1):trial[f'take_profit{i}']=t
        geometry=dict(c['features']['exit_geometry'],fixed_stop=trial['stop_loss'])
        # Persist only within a cloned candidate; original pending plan and
        # entry window remain unchanged. The full engine recalculates next.
        trial['features']=dict(c['features'],exit_geometry=geometry)
        metrics=exit_geometry_metrics(trial)
        if not metrics or metrics['net_rr']+1e-8<EXIT_MIN_NET_RR:reason='liquidity_net_rr_low'
        elif metrics['tp1_r']+1e-8<EXIT_MIN_TP1_R:reason='liquidity_tp1_r_low'
        else:c.update(trial)
    if plan:
        plan['observed_liquidations']=bybit_entry_book.liquidation_view(c['symbol'])
    liquidity_record(c['symbol'],reason or plan.get('state','unknown'),plan)
    if reason:return reason
    c['features']['liquidity_guard']=plan
    return ''


def liquidity_delivery_reason(sig):
    plan=sig.get('features',{}).get('liquidity_guard')
    if not isinstance(plan,dict):return ''
    if not _liquidity_enabled():return 'liquidity_depth_stale' if plan.get('state')!='unavailable' else ''
    view=bybit_entry_book.depth_view(sig['symbol'])
    if not view or not view['warm']:
        return 'liquidity_depth_stale' if LIQUIDITY_REQUIRE_DEPTH or plan['state']!='unavailable' else ''
    # Rebuild from the pre-adjustment plan, so a disappeared OR changed
    # protective wall cannot silently authorize a stale plan. Do not mutate.
    original=dict(sig,stop_loss=plan['base_stop'])
    for i,t in enumerate(plan['base_targets'],1):original[f'take_profit{i}']=t
    av=_safe_num(sig['features'].get('exit_geometry',{}).get('atr'),0)
    why,current=liquidity_plan(original,av,view)
    if why:return 'liquidity_wall_changed'
    e=float(sig['entry']);sign=1 if sig['direction']=='LONG' else -1
    if (abs(current['new_stop']-sig['stop_loss'])>e*1e-9 or
        any(sign*(sig[f'take_profit{i}']-t)>e*1e-9 for i,t in enumerate(current['new_targets'],1))):
        return 'liquidity_wall_changed'
    return ''


def liquidity_base_stop(sig):
    return _safe_num((sig.get('features',{}).get('liquidity_guard') or {}).get('base_stop'),_safe_num(sig.get('stop_loss')))


class BybitEntryBookManager(KlineStreamManager):
    def __init__(self):
        super().__init__()
        self._intervals=[]  # independent subscription cadence
        self._book_generation=-1
        self._book_session=None
        self._book_ack=False
        self._book_rows={}
        self._book_stamps={}
        self._depth={}
        self._liquidations={}
        self._liquidation_packets={}

    def _build_streams(self):
        streams=['orderbook.1.'+s for s in self._symbols]
        if LIQUIDITY_GUARD_ENABLED:
            streams+=['orderbook.200.'+s for s in self._symbols]
            streams+=['allLiquidation.'+s for s in self._symbols]
        return streams

    def depth_view(self,symbol):
        with self._lock:
            if not self._book_ack or self._book_generation!=self._generation or self._stop_flag.is_set():return None
            book=self._depth.get(symbol)
            return book.view(int(time.time()*1000)) if book else None

    def liquidation_view(self,symbol):
        now=int(time.time()*1000)
        with self._lock:
            if not self._book_ack or self._book_generation!=self._generation or self._stop_flag.is_set() or symbol not in self._symbols:return None
            rows=[r for r in self._liquidations.get(symbol,()) if 0<=now-r[0]<=300000]
        return dict(count=len(rows),long_usd=sum(r[2] for r in rows if r[1]=='Buy'),
                    short_usd=sum(r[2] for r in rows if r[1]=='Sell'))

    def _liquidation_packet(self,symbol,d,now):
        rows=d.get('data')
        if not isinstance(rows,list):return
        try:stamp=int(d['ts'])
        except (KeyError,ValueError,TypeError,OverflowError):return
        if not 0<=now-stamp<=LIQUIDITY_MAX_AGE_MS:return
        fingerprint=(stamp,json.dumps(rows[:2000],sort_keys=True,separators=(',',':')))
        prev=self._liquidation_packets.get(symbol)
        if prev and (stamp<prev[0] or fingerprint==prev):return
        self._liquidation_packets[symbol]=fingerprint
        target=self._liquidations.setdefault(symbol,deque(maxlen=2000))
        for r in rows[:2000]:
            try:
                ts=int(r['T']);side=r['S'];qty=float(r['v']);price=float(r['p']);usd=qty*price
                if r['s']==symbol and side in ('Buy','Sell') and 0<=now-ts<=300000 and qty>0 and price>0 and math.isfinite(usd):
                    target.append((ts,side,usd))
            except (KeyError,TypeError,ValueError,OverflowError):continue


    def _bybit_handlers(self):
        session=object()
        with self._lock:
            generation=self._generation
            self._book_generation=generation
            self._book_session=session
            self._book_ack=False
            self._book_rows.clear()
            self._book_stamps.clear()
            self._depth.clear();self._liquidations.clear();self._liquidation_packets.clear()
        def valid_session():
            return (generation==self._generation and session is self._book_session
                    and not self._stop_flag.is_set())
        def handler(d):
            topic=d.get('topic','')
            if not isinstance(topic,str):return False
            if LIQUIDITY_GUARD_ENABLED and topic.startswith(('orderbook.200.','allLiquidation.')):
                sym=topic.rsplit('.',1)[-1];now=int(time.time()*1000)
                with self._lock:
                    if not valid_session() or sym not in self._symbols:return False
                    if topic.startswith('allLiquidation.'):
                        self._liquidation_packet(sym,d,now)
                        return False  # cannot keep the quote watchdog alive
                    data=d.get('data')
                    if not isinstance(data,dict) or data.get('s')!=sym:
                        self._depth.pop(sym,None);return False
                    book=self._depth.get(sym)
                    if book is None:book=self._depth[sym]=LiquidityDepth()
                    return book.apply(d,now)
            if not topic.startswith('orderbook.1.'):
                return False
            sym=topic.split('.',2)[2]
            try:
                stamp=int(d['ts'])
            except (TypeError,KeyError,ValueError,OverflowError):
                return False
            now=int(time.time()*1000)
            if not 0<=now-stamp<=SMART_QUOTE_MAX_AGE*1000:return False
            data=d.get('data')
            book=None
            try:
                if d.get('type')=='snapshot' and data['s']==sym and len(data['b'])==len(data['a'])==1:
                    bid,bqty=map(float,data['b'][0])
                    ask,aqty=map(float,data['a'][0])
                    if all(math.isfinite(x) and x>0 for x in (bid,bqty,ask,aqty)) and bid<ask:
                        book=(bid,ask,stamp)
            except (TypeError,KeyError,ValueError,OverflowError):
                pass
            with self._lock:
                if not valid_session() or sym not in self._symbols or stamp<self._book_stamps.get(sym,0):return False
                self._book_stamps[sym]=stamp
                if book is None:
                    self._book_rows.pop(sym,None)  # empty/crossed/invalid snapshot invalidates previous quote
                    return False
                self._book_rows[sym]=book
                return True
        def connected(on):
            with self._lock:
                if not valid_session():return
                self._book_ack=bool(on)
                if not on:
                    self._book_rows.clear();self._book_stamps.clear();self._depth.clear();self._liquidations.clear();self._liquidation_packets.clear()
        return handler,connected

    def fresh_book(self,symbol,max_age=SMART_QUOTE_MAX_AGE):
        with self._lock:
            if not self._book_ack or self._book_generation!=self._generation or self._stop_flag.is_set():return None
            row=self._book_rows.get(symbol)
        if not row:return None
        bid,ask,stamp=row
        now=int(time.time()*1000)
        if not 0<=now-stamp<=min(max_age,SMART_QUOTE_MAX_AGE)*1000:return None
        return bid,ask,stamp

    def snapshot(self,sig,max_age=SMART_QUOTE_MAX_AGE):
        row=self.fresh_book(sig.get('symbol'),max_age)
        if row is None:return None
        bid,ask,stamp=row
        entry=_safe_num(sig.get('entry'),0)
        sl=liquidity_base_stop(sig)
        side=sig.get('direction')
        if entry<=0 or sl is None or side not in ('LONG','SHORT'):return None
        # A wide displayed spread cannot serve as entry evidence. Never widen
        # the current Smart Entry price tolerance to accommodate an orderbook.
        limit=min(entry*SMART_ENTRY_MAX_DRIFT,abs(entry-sl)*.10)
        if ask-bid>limit:return None
        return (ask if side=='LONG' else bid,stamp,'orderbook_ask' if side=='LONG' else 'orderbook_bid')

    def diagnostics(self,symbol):
        with self._lock:
            subscribed=symbol in self._symbols
            on=self._book_ack and self._book_generation==self._generation and not self._stop_flag.is_set()
            row=self._book_rows.get(symbol) if on else None
        if not subscribed:return 'Лучшие цены: нет подписки'
        if not row:return 'Лучшие цены: ждём снимок'
        bid,ask,ts=row
        age=max(0,(time.time()*1000-ts)/1000)
        if age>SMART_QUOTE_MAX_AGE:return f'Лучшие цены: устарели ({age:.1f}с), ждём обновление'
        return f'Лучшие цены: покупатели {bid:.8g} / продавцы {ask:.8g} · {age:.1f}с · разница цен {(ask-bid)/((ask+bid)/2)*100:.3f}%'

bybit_entry_book=BybitEntryBookManager()


def smart_entry_quote(sig,max_age=SMART_QUOTE_MAX_AGE):
    # Existing explicit trade/candle-price observations keep priority. Only
    # waiting/triggered Smart Entry can use a separate directional L1 fallback.
    quote=kline_ws.price_snapshot(sig['symbol'],max_age)
    trigger=(sig.get('features',{}).get('smart_entry') or {}).get('trigger_ms',0)
    if quote and quote[1]>=trigger:return quote
    if EXCHANGE=='bybit' and BYBIT_ENTRY_BOOK_ENABLED:
        book=bybit_entry_book.snapshot(sig,max_age)
        if book and book[1]>=trigger:return book
        row=ticker_bbo_snapshot(sig['symbol'],max_age)
        if row:
            bid,ask,stamp=row
            e=_safe_num(sig.get('entry'),0);sl=liquidity_base_stop(sig) or 0
            if e>0 and sl>0 and stamp>=trigger and ask-bid<=min(e*SMART_ENTRY_MAX_DRIFT,abs(e-sl)*.10):
                return (ask if sig['direction']=='LONG' else bid,stamp,'orderbook_ask' if sig['direction']=='LONG' else 'orderbook_bid')
    return quote


def entry_book_guard(sig,final=False):
    """If a fresh same-exchange L1 exists, a last trade is not enough when
    executable-side price/spread no longer fits the existing entry zone.
    No extra subscriptions or REST calls. Missing L1 retains trade fallback.
    """
    if EXCHANGE!='bybit' or not BYBIT_ENTRY_BOOK_ENABLED:return ''
    row=bybit_entry_book.fresh_book(sig.get('symbol')) or ticker_bbo_snapshot(sig.get('symbol'))
    if row is None:return ''
    bid,ask,_=row
    entry=_safe_num((sig.get('features',{}).get('smart_entry') or {}).get('planned_entry'),_safe_num(sig.get('entry')))
    sl=liquidity_base_stop(sig)
    if entry is None or sl is None or entry<=0:return 'entry_book_invalid_plan'
    limit=min(entry*SMART_ENTRY_MAX_DRIFT,abs(entry-sl)*.10)
    if ask-bid>limit:return 'entry_spread_wide'
    sign=1 if sig.get('direction')=='LONG' else -1
    executable=ask if sign==1 else bid
    if not 0<=sign*(entry-executable)<=limit:return 'entry_book_outside_tvh'
    if final:
        actual=_safe_num(sig.get('entry'))
        if actual is None or actual<=0 or abs(executable-actual)/actual>.0005:return 'entry_book_drift'
    return ''


def entry_book_watch_symbols(now_ms):
    # Only current, bounded pending watches. AUTO before manual, oldest first.
    with _smart_lock:
        rows=sorted((q for q in _smart_pending.values() if q['deadline_ms']>now_ms),
                    key=lambda q:(bool(q['owner']),q['created_ms'],q['id']))
        pending=list(dict.fromkeys(q['sig']['symbol'] for q in rows))
    with _liquidity_lock:
        for sym,deadline in list(_liquidity_manual.items()):
            if deadline<=now_ms:_liquidity_manual.pop(sym,None)
        return list(dict.fromkeys(pending+list(_liquidity_manual)))[:ENTRY_BOOK_MAX_SYMBOLS]


def entry_book_loop():
    recent={}
    current=[]
    changed=0.
    try:
        while not _stop_event.is_set():
            now=time.monotonic()
            pending=entry_book_watch_symbols(int(time.time()*1000))
            # Retain recently claimed watches long enough for the final
            # per-recipient delivery guards. No unbounded market subscriptions.
            recent={s:t for s,t in recent.items() if now-t<ENTRY_BOOK_RETAIN_SEC}
            for sym in pending:recent[sym]=now
            wanted=list(dict.fromkeys(pending+sorted(recent,key=recent.get,reverse=True)))[:ENTRY_BOOK_MAX_SYMBOLS]
            if set(wanted)!=set(current) and (not current or now-changed>=ENTRY_BOOK_CHANGE_SEC):
                try:
                    bybit_entry_book.start(wanted)
                    current=wanted;changed=now
                except Exception as exc:
                    log_error('EntryBookWS',exc)
                    if _stop_event.wait(15):return
            _stop_event.wait(2)
    finally:
        bybit_entry_book.stop()



# ==================== BYBIT PUBLIC TRADE CVD ====================
BYBIT_CVD_ENABLED = os.getenv('BYBIT_CVD_ENABLED','1') == '1'
CVD_BASE_MS = 300_000
CVD_HISTORY_BUCKETS = 150  # 12.5h; enough for 10 closed 1h candles
CVD_ID_LIMIT = 1024        # bounded recent duplicate protection per symbol
CVD_SHARDS = 6
CVD_VOLUME_REL_TOL = 0.001  # only accept matched candle volume, within 0.1%


class BybitCVDStore:
    """In-memory base-asset aggressor volume, never synthesized/backfilled by REST.

    A symbol is covered only after a confirmed subscription and the next full
    five-minute bucket. On disconnect retain only entirely elapsed buckets
    outside the heartbeat uncertainty margin. Explicit gaps remain unknown.
    Independent candle volume reconciliation is required on every scored candle.
    """
    def __init__(self):
        self.lock=threading.RLock()
        self.rows={}
        self.saved=OrderedDict()
        self.counts=dict(trades=0,duplicates=0,invalid=0,volume_mismatch=0,verified=0)

    def _archive(self,sym,row,now):
        # The socket may have been silent before disconnect was detected.
        # Never retain the current/recent uncertain bucket as covered.
        cutoff=(now-90_000)//CVD_BASE_MS*CVD_BASE_MS
        floor=now//CVD_BASE_MS*CVD_BASE_MS-CVD_HISTORY_BUCKETS*CVD_BASE_MS
        covered={t for t in row['covered'] if floor<=t<cutoff}
        covered.update(range(max(floor,row['since']),cutoff,CVD_BASE_MS))
        covered.update(t for t in row.get('verified_buckets',set()) if floor<=t and t+CVD_BASE_MS<=now)
        if covered:
            self.saved[sym]=(covered,{t:v for t,v in row['buckets'].items() if t in covered})
            self.saved.move_to_end(sym)
            while len(self.saved)>512:
                self.saved.popitem(last=False)
        else:
            self.saved.pop(sym,None)

    def activate(self, symbols, token, now_ms, retain_current=True):
        with self.lock:
            for sym in symbols:
                # The local clock may differ from exchange time; skip the partial
                # bucket and the small configured clock-skew margin.
                start=(int(now_ms)+MAX_CLOCK_SKEW_MS+CVD_BASE_MS-1)//CVD_BASE_MS*CVD_BASE_MS
                old=self.rows.get(sym)
                if old is not None:
                    if retain_current:
                        self._archive(sym,old,int(now_ms))
                    else:
                        # Invalid trade payload: its missing timestamp is unknown.
                        # Discard this session's coverage, not the previously frozen data.
                        trusted=set(old['covered'])|set(old.get('verified_buckets',()))
                        self.saved[sym]=(trusted,{t:v for t,v in old['buckets'].items() if t in trusted})
                covered,buckets=self.saved.pop(sym,(set(),{}))
                floor=start-CVD_HISTORY_BUCKETS*CVD_BASE_MS
                covered={t for t in covered if floor<=t<start}
                self.rows[sym]=dict(token=token,since=start,
                                    buckets={t:v for t,v in buckets.items() if t in covered},
                                    covered=covered,seen=OrderedDict(),last=0,
                                    quote=None,activated=int(now_ms),verified_buckets=set())

    def deactivate(self, token, symbols=None, now_ms=None):
        now=int(time.time()*1000) if now_ms is None else int(now_ms)
        with self.lock:
            keys=list(self.rows) if symbols is None else list(symbols)
            for sym in keys:
                if sym in self.rows and self.rows[sym]['token'] is token:
                    self._archive(sym,self.rows[sym],now)
                    del self.rows[sym]

    def ingest(self, envelope, token, now_ms=None):
        if not isinstance(envelope,dict) or not isinstance(envelope.get('topic'),str) or not envelope['topic'].startswith('publicTrade.'):
            return
        sym=envelope['topic'].split('.',1)[1]
        now=int(time.time()*1000) if now_ms is None else int(now_ms)
        with self.lock:
            row=self.rows.get(sym)
            if row is None or row['token'] is not token:
                return
            data=envelope.get('data')
            if not isinstance(data,list) or len(data)>1024:
                self.counts['invalid']+=1
                self.activate([sym],token,now,retain_current=False)
                return
            for trade in data:
                try:
                    ts=int(trade['T'])
                    trade_id=trade['i']
                    side=trade['S']
                    size=float(trade['v'])
                    if (trade['s']!=sym or side not in ('Buy','Sell') or
                            not isinstance(trade_id,str) or not 0<len(trade_id)<=128 or
                            not math.isfinite(size) or size<=0 or ts<=0 or ts>now+MAX_CLOCK_SKEW_MS):
                        raise ValueError('bad trade')
                except (KeyError,TypeError,ValueError,OverflowError):
                    self.counts['invalid']+=1
                    # Unknown missing volume: do not keep an apparently complete history.
                    self.activate([sym],token,now,retain_current=False)
                    return
                if trade_id in row['seen']:
                    self.counts['duplicates']+=1
                    continue
                # A partially covered bucket can provide a real quote even
                # though it cannot provide volume confirmation.
                if (trade.get('BT',False) is False and row['activated']<=ts<=now
                        and (not row['quote'] or ts>row['quote'][1])):
                    try:p=float(trade.get('p'))
                    except (ValueError,TypeError,OverflowError):p=None
                    if p is not None and math.isfinite(p) and p>0 and now-ts<=15000:
                        row['quote']=(p,ts,'trade')
                if ts<row['since']:
                    continue
                if now-ts>120_000:
                    self.counts['invalid']+=1
                    self.activate([sym],token,now,retain_current=False)
                    return
                # All public fills (including RPI/block if present) in base units.
                # If their convention differs from candle volume, the candle will
                # remain unverified instead of guessing its buy/sell split.
                bucket=ts//CVD_BASE_MS*CVD_BASE_MS
                row['verified_buckets'].discard(bucket)  # late fill requires new reconciliation
                values=row['buckets'].setdefault(bucket,[0.0,0.0])
                values[0 if side=='Buy' else 1]+=size
                row['seen'][trade_id]=None
                if len(row['seen'])>CVD_ID_LIMIT:
                    row['seen'].popitem(last=False)
                if len(row['buckets'])>CVD_HISTORY_BUCKETS:
                    removed=min(row['buckets'])
                    del row['buckets'][removed]
                    row['covered'].discard(removed)
                    row['verified_buckets'].discard(removed)
                row['last']=max(row['last'],ts)
                self.counts['trades']+=1

    def price_snapshot(self,symbol):
        with self.lock:
            row=self.rows.get(symbol)
            return row['quote'] if row else None

    def _flow_locked(self,row,start,step,volume,now,record=True):
        if (row is None or step not in (CVD_BASE_MS,3*CVD_BASE_MS,12*CVD_BASE_MS)
                or start%step or start+step>now
                or start<now-(CVD_HISTORY_BUCKETS+1)*CVD_BASE_MS
                or not math.isfinite(volume) or volume<0):
            return None
        buy=sell=0.0
        for ts in range(start,start+step,CVD_BASE_MS):
            if ts<row['since'] and ts not in row['covered']:
                return None  # gap, even if a candle reports zero volume
            b,s=row['buckets'].get(ts,(0.0,0.0))
            buy+=b
            sell+=s
        total=buy+sell
        if not math.isfinite(total) or abs(total-volume)>max(1e-8,volume*CVD_VOLUME_REL_TOL):
            if step==CVD_BASE_MS and 'verified_buckets' in row:row['verified_buckets'].discard(start)
            if record:self.counts['volume_mismatch']+=1
            return None
        if volume==0:
            return (0.0,0.0) if total==0 else None
        if total<=0:
            return None
        if step==CVD_BASE_MS and 'verified_buckets' in row:
            row['verified_buckets'].add(start)
        if record:self.counts['verified']+=1
        # Keep actual public fill amounts; the candle is only a completeness
        # reference. Never invent the side of any missing volume.
        return buy,total

    def _flow_row(self,symbol):
        row=self.rows.get(symbol)
        if row is not None:return row
        saved=self.saved.get(symbol)
        if saved:return dict(since=float('inf'),covered=saved[0],buckets=saved[1])
        return None

    def verified_tail(self,symbol,bars,now_ms):
        # Reconcile closed 5m bars and remember individually verified buckets.
        # No increments to score counters; no gap is marked as verified.
        end=now_ms//CVD_BASE_MS*CVD_BASE_MS
        verified=0
        with self.lock:
            row=self._flow_row(symbol)
            if not row:return 0
            for b in reversed(bars[-10:]):
                try:
                    t=int(b['timestamp']);v=float(b['volume'])
                    if (b.get('closed') is not True or t+CVD_BASE_MS!=end
                            or int(b['close_time'])+1!=end or v<=0):break
                    if self._flow_locked(row,t,CVD_BASE_MS,v,now_ms,record=False) is None:break
                except (KeyError,ValueError,TypeError,OverflowError):break
                verified+=1
                end=t
        return verified

    def enrich(self, symbol, tf, df, now_ms=None, lookback=10):
        if df.empty:
            return df
        step=INTERVAL_MS.get(tf,0)
        now=int(time.time()*1000) if now_ms is None else int(now_ms)
        # Work only on the trailing scoring window, not 200 historic candles.
        # Avoid changing the original OHLC cache / REST call or persisted bars.
        idx=df.index[-lookback:]
        items=[(i,int(df.at[i,'timestamp']),float(df.at[i,'volume'])) for i in idx]
        with self.lock:
            row=self._flow_row(symbol)
            results=[(i,self._flow_locked(row,t,step,v,now)) for i,t,v in items]
        df['taker_buy']=float('nan')
        df['cvd_trade_volume']=float('nan')
        for i,v in results:
            if v is not None:
                df.at[i,'taker_buy'],df.at[i,'cvd_trade_volume']=v
        return df

    def status(self, now_ms=None):
        now=int(time.time()*1000) if now_ms is None else int(now_ms)
        with self.lock:
            counts=dict(self.counts)
            rows=list(self.rows.values())
            counts.update(subscribed=len(rows),last_trade_ms=max((r['last'] for r in rows),default=0),
                          retained_buckets=sum(len(r['covered']) for r in rows)+sum(len(v[0]) for v in self.saved.values()))
            end=now//CVD_BASE_MS*CVD_BASE_MS
            counts['age_ready_early']=sum(all(t>=r['since'] or t in r['covered']
                    for t in range(end-3*CVD_BASE_MS,end,CVD_BASE_MS)) for r in rows)
            for tf,step in [('5m',CVD_BASE_MS),('15m',3*CVD_BASE_MS),('1h',12*CVD_BASE_MS)]:
                # Age is necessary but not sufficient; actual candle reconciliation
                # is performed on demand. Do not label this verified coverage.
                end=now//step*step
                counts['age_ready_'+tf]=sum(all(t>=r['since'] or t in r['covered']
                    for t in range(end-10*step,end,CVD_BASE_MS)) for r in rows)
            return counts


class BybitCVDSession:
    """One stable shard. Only the changed topics are resubscribed, not the shard."""
    def __init__(self,store,desired):
        self.store=store
        self.desired=desired
        self.token=object()
        self.active=set()
        self.pending=None
        self.seq=0
        self.lock=threading.RLock()
        self.closed=False

    def sync(self,ws,now_ms):
        with self.lock:
            if self.closed:
                return False
            if self.pending is not None:
                if now_ms-self.pending[3]>30_000:
                    return False
                return True
            want=set(self.desired())
            remove=self.active-want
            add=want-self.active
            if not remove and not add:
                return True
            op,syms=('unsubscribe',remove) if remove else ('subscribe',add)
            syms=set(sorted(syms)[:12])
            self.seq+=1
            req_id=str(self.seq)
            self.pending=(op,req_id,syms,now_ms)
            if remove:
                self.store.deactivate(self.token,syms,now_ms)
            ws.send(json.dumps(dict(op=op,req_id=req_id,args=['publicTrade.'+s for s in sorted(syms)])))
            return True

    def handle(self,d,now_ms):
        if not isinstance(d,dict):
            return False
        with self.lock:
            if self.closed:
                return False
            op=d.get('op')
            if op in ('subscribe','unsubscribe'):
                if not self.pending:
                    return True  # late duplicate ACK, never activate anything
                expected,req_id,syms,_=self.pending
                if d.get('req_id') not in (None,'',req_id):
                    return True  # unrelated/stale ACK; keep waiting for ours
                if op!=expected or d.get('success') is not True:
                    return False
                if op=='subscribe':
                    self.active.update(syms)
                    self.store.activate(syms,self.token,now_ms)
                else:
                    self.active.difference_update(syms)
                self.pending=None
                return True
            if str(d.get('topic','')).startswith('publicTrade.'):
                sym=d['topic'].split('.',1)[1]
                if sym in self.active:
                    self.store.ingest(d,self.token,now_ms)
            return True

    def disconnect(self):
        with self.lock:
            self.closed=True
            self.store.deactivate(self.token)
            self.pending=None
            self.active.clear()


class BybitCVDManager:
    def __init__(self,store):
        self.store=store
        self.lock=threading.RLock()
        self.desired=[set() for _ in range(CVD_SHARDS)]
        self.threads={}
        self.sockets={}
        self.stop_event=threading.Event()
        self.reconnects=0

    def update(self,symbols):
        groups=[set() for _ in range(CVD_SHARDS)]
        for sym in symbols:
            # Stable shard assignment independent of ordering and catalog changes.
            idx=int.from_bytes(hashlib.sha256(sym.encode()).digest()[:4],'big')%CVD_SHARDS
            groups[idx].add(sym)
        with self.lock:
            if self.stop_event.is_set():
                return
            self.desired=groups
            for idx,group in enumerate(groups):
                if group and (idx not in self.threads or not self.threads[idx].is_alive()):
                    t=threading.Thread(target=self._worker,args=(idx,),daemon=True,name=f'cvd_ws_{idx}')
                    self.threads[idx]=t
                    t.start()

    def _wanted(self,idx):
        with self.lock:
            return set(self.desired[idx])

    def _attempt(self,idx):
        session=BybitCVDSession(self.store,lambda:self._wanted(idx))
        done=threading.Event()
        last_activity=[time.monotonic()]
        controller=[None]
        closing=threading.Event()
        closing_lock=threading.Lock()
        def close(ws):
            with closing_lock:
                if closing.is_set() or done.is_set():return
                closing.set()
            session.disconnect()
            try:
                ws.close()
            except Exception:
                pass
        def control(ws):
            last_ping=time.monotonic()
            while not done.is_set() and not self.stop_event.is_set() and not _stop_event.is_set():
                if closing.is_set():return
                try:
                    mono=time.monotonic()
                    if mono-last_activity[0]>65:
                        log_error('BybitCVD','JSON heartbeat / trade data timeout')
                        break
                    if not session.sync(ws,int(time.time()*1000)):
                        log_error('BybitCVD','subscription ACK timeout')
                        break
                    if mono-last_ping>=20:
                        ws.send(json.dumps({'op':'ping'}))
                        last_ping=mono
                except Exception:
                    break
                if done.wait(5):
                    return
            close(ws)
        def opened(ws):
            last_activity[0]=time.monotonic()
            controller[0]=threading.Thread(target=control,args=(ws,),daemon=True,name=f'cvd_control_{idx}')
            controller[0].start()
        def message(ws,raw):
            if closing.is_set() or done.is_set():return
            try:
                d=json.loads(raw)
                if isinstance(d,dict) and (d.get('op')=='pong' or (d.get('op')=='ping' and str(d.get('ret_msg','')).lower()=='pong')):
                    last_activity[0]=time.monotonic()
                    return
                if not session.handle(d,int(time.time()*1000)):
                    if closing.is_set() or session.closed:return
                    if isinstance(d,dict):
                        detail=f"op={d.get('op')} id={d.get('req_id')} success={d.get('success')} " + str(d.get('ret_msg') or d.get('retMsg') or '')
                    else:detail='unexpected non-object response'
                    log_error('BybitCVD',f'[{idx}] ACK rejected: '+detail[:160])
                    close(ws)
                    return
                topic=d.get('topic')
                if isinstance(topic,str) and topic.startswith('publicTrade.') and isinstance(d.get('data'),list):
                    with session.lock:
                        if topic.split('.',1)[1] in session.active:
                            last_activity[0]=time.monotonic()
            except Exception as e:
                log_error('BybitCVD',e)
                close(ws)
        def error(ws,e):
            if not closing.is_set() and not self.stop_event.is_set() and not _stop_event.is_set():
                log_error('BybitCVD',f'[{idx}] {e}')
            # WebSocketApp tears down failed connections. Avoid closing the
            # same descriptor recursively from its own on_error callback.
            closing.set()
            session.disconnect()
        ws=websocket.WebSocketApp(BYBIT_WS,on_open=opened,on_message=message,on_error=error)
        with self.lock:
            if self.stop_event.is_set() or _stop_event.is_set():
                return
            self.sockets[idx]=ws
        try:
            ws.run_forever(ping_interval=0)
        finally:
            done.set()
            session.disconnect()
            if controller[0]:
                controller[0].join(timeout=1)
            with self.lock:
                if self.sockets.get(idx) is ws:
                    del self.sockets[idx]

    def _worker(self,idx):
        if self.stop_event.wait(idx*0.6+random.uniform(0,0.6)):
            return
        delay=5
        while not self.stop_event.is_set() and not _stop_event.is_set():
            if not self._wanted(idx):
                self.stop_event.wait(10)
                continue
            if not wait_bybit_open(lambda:self.stop_event.is_set() or _stop_event.is_set()):return
            started=time.monotonic()
            try:
                self._attempt(idx)
            except Exception as e:
                log_error('BybitCVD',e)
            if self.stop_event.is_set() or _stop_event.is_set():
                return
            with self.lock:
                self.reconnects+=1
            if time.monotonic()-started>90:
                delay=5
            self.stop_event.wait(delay+random.uniform(0,3))
            delay=min(delay*2,60)

    def status(self):
        with self.lock:
            result=dict(enabled=EXCHANGE=='bybit' and BYBIT_CVD_ENABLED,
                        desired=sum(map(len,self.desired)),connections=len(self.sockets),
                        reconnects=self.reconnects)
        result.update(self.store.status())
        return result

    def stop(self):
        self.stop_event.set()
        with self.lock:
            sockets=list(self.sockets.values())
        for ws in sockets:
            try:
                ws.close()
            except Exception:
                pass


bybit_cvd_store=BybitCVDStore()
bybit_cvd_manager=BybitCVDManager(bybit_cvd_store)
if EXCHANGE=='bybit' and BYBIT_CVD_ENABLED:
    kline_ws._trade_snapshot=bybit_cvd_store.price_snapshot


def cvd_feed_loop():
    if EXCHANGE!='bybit' or not BYBIT_CVD_ENABLED:
        return
    try:
        while not _stop_event.is_set():
            try:
                valid,known=verified_exchange_symbols()
                if known:
                    symbols=[s for s in dict.fromkeys(scan_universe()+smart_watch_symbols()) if s in valid]
                    bybit_cvd_manager.update(symbols)
                    now=int(time.time()*1000)
                    for sym in symbols:
                        bybit_cvd_store.verified_tail(sym,kline_ws.get_klines(sym,'5m',10),now)
            except Exception as e:
                log_error('cvd_feed',e)
            _stop_event.wait(60)
    finally:
        bybit_cvd_manager.stop()


def cvd_live_frame(symbol,tf,df,now_ms=None):
    if EXCHANGE=='bybit':
        if BYBIT_CVD_ENABLED:
            return bybit_cvd_store.enrich(symbol,tf,df,now_ms)
        if not df.empty:
            df['taker_buy']=float('nan')
            df['cvd_trade_volume']=float('nan')
    return df


def cvd_verified_summary(symbols=None,now_ms=None):
    if EXCHANGE!='bybit' or not BYBIT_CVD_ENABLED:return 'CVD 5m отключён'
    now=int(time.time()*1000) if now_ms is None else int(now_ms)
    selected=list(dict.fromkeys(scan_universe() if symbols is None else symbols))
    tails=[bybit_cvd_store.verified_tail(sym,kline_ws.get_klines(sym,'5m',10),now) for sym in selected]
    return (f"Сверено CVD 5m по объёму · EARLY 3 свечи: {sum(t>=3 for t in tails)}/{len(tails)}"
            f" | 10 свечей: {sum(t>=10 for t in tails)}/{len(tails)}")


def cvd_health_text():
    if EXCHANGE!='bybit':
        return 'CVD: Binance — taker buy из свечей'
    s=bybit_cvd_manager.status()
    return (f"CVD: {'Bybit publicTrade' if s['enabled'] else 'отключён'} | WS {s['connections']} | "
            f"подписано {s['subscribed']}/{s['desired']}\n"
            f"{cvd_verified_summary()}\n"
            f"По 10 свечей до сверки объёма: "
            f"5m {s['age_ready_5m']}, 15m {s['age_ready_15m']}, 1h {s['age_ready_1h']}\n"
            f"Сделок {s['trades']:,} | дубли {s['duplicates']} | восстановлений WS {s['reconnects']}\n"
            f"Сохранено полных 5m интервалов после разрывов: {s['retained_buckets']} (проверка объёма обязательна)\n"
            f"Проверок объёма: OK {s['verified']}, несовпадения {s['volume_mismatch']} | ошибки данных {s['invalid']}")


def market_metadata_loop():
    last_ban_sync=0
    while not _stop_event.is_set():
        try:
            if rate_limiter._persist_pending and time.monotonic()-last_ban_sync>=60:
                last_ban_sync=time.monotonic()
                rate_limiter._save_ban()
            scan_universe(refresh=True)
            if (EXCHANGE=='bybit' or not any(r['source']=='ws' for r in _fresh_tickers().values())) and not rate_limiter.is_globally_blocked():
                _refresh_rest_tickers()
        except Exception as e:
            log_error('market_metadata_loop',e)
        _stop_event.wait(10)


def market_data_loop():
    last_snapshot=0
    while not _stop_event.is_set():
        try:
            configured=list(dict.fromkeys(scan_universe(refresh=False)+smart_watch_symbols()))
            valid,known=verified_exchange_symbols()
            if not known:
                live=_fresh_tickers()
                observed=[x for x in configured if x in live and live[x]['source']=='ws']
                # During ban, retain previous subscriptions if there is no ticker data; never blindly churn.
                with kline_ws._lock:
                    prior=list(kline_ws._symbols)
                selected=list(dict.fromkeys([x for x in prior if x in configured]+observed+['BTCUSDT']))
            else:
                selected=list(dict.fromkeys([s for s in configured if s in valid]+['BTCUSDT']))
            kline_ws.start(selected)
            if time.monotonic()-last_snapshot>=300:
                if known:
                    kline_ws.prune_cache()
                    kline_ws.save_cache()
                save_ws_oi_cache()
                last_snapshot=time.monotonic()
        except Exception as e:
            log_error('market_data_loop',e)
        _stop_event.wait(10)


def tracking_subscriptions_loop():
    tracking_recent={}
    while not _stop_event.is_set():
        try:
            active=db_all('SELECT DISTINCT symbol FROM active_signals WHERE is_active=1',strict=True)
            try:
                active+=db_all(f'SELECT DISTINCT symbol FROM {SHADOW_TABLE} WHERE is_active=1 AND engine_version=?',
                               (ENGINE_VERSION,),strict=True)
            except Exception as e:
                log_error('shadow_subscriptions',e)  # Keep live tracking independent of shadow read errors.
            now=time.monotonic()
            for row in active:
                if row.get('symbol'):
                    tracking_recent[row['symbol']]=now
            tracking_recent={sym:seen for sym,seen in tracking_recent.items() if now-seen<300}
            tracking_ws.start(list(tracking_recent))
            tracking_ws.prune_cache()
        except Exception as e:
            # Keep current subscriptions if DB failed; never interpret an outage as zero active signals.
            log_error('tracking_subscriptions',e)
        _stop_event.wait(10)


def bootstrap_loop():
    if HISTORY_DB_CACHE_ENABLED:_history_db_ready.wait(HISTORY_DB_RESTORE_GRACE)
    while not _stop_event.is_set():
        if rate_limiter.background_permitted():
            valid,known=verified_exchange_symbols()
            if known:
                try:
                    kline_ws.bootstrap([s for s in scan_universe()+['BTCUSDT'] if s in valid])
                except Exception as e:
                    log_error('bootstrap_loop',e)
        _stop_event.wait(10)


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
        "SELECT symbol, direction FROM active_signals WHERE is_active IN (1,2) AND created_at > ?",
        (since,), strict=True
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
    _render_lock = threading.Lock()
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
        with self._render_lock:
            return self._generate(symbol, klines, entry, sl, tp1,tp2,tp3,direction,confidence,timeframe,max_candles)

    def _generate(self,symbol,klines,entry,sl,tp1,tp2,tp3,direction,confidence,timeframe,max_candles):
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
                (entry, self.ENTRY, f'ENTRY {self._fmt(entry,symbol)}', '--', 1.5),
                (sl, self.SL, f'SL {self._fmt(sl,symbol)}', ':', 1.3),
                (tp1, self.TP, f'TP1 {self._fmt(tp1,symbol)}', '-', 1.1),
                (tp2, self.TP, f'TP2 {self._fmt(tp2,symbol)}', '-', 1.1),
                (tp3, self.TP, f'TP3 {self._fmt(tp3,symbol)}', '-', 1.1),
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
                plt.FuncFormatter(lambda x, p: self._fmt(x,symbol)))

            de = 'LONG' if direction == 'LONG' else 'SHORT'
            de_color = self.UP if direction == 'LONG' else self.DOWN
            ax.set_title(f'{symbol}  •  {timeframe}  •  {de}',
                         color=de_color, fontsize=13,
                         fontweight='bold', pad=10, loc='left')

            risk = abs(entry - sl) / entry * 100
            tp1p = abs(tp1 - entry) / entry * 100
            tp2p = abs(tp2 - entry) / entry * 100
            tp3p = abs(tp3 - entry) / entry * 100
            rr = sum(w * v for w,v in zip(TP_WEIGHTS,(tp1p,tp2p,tp3p))) / risk if risk > 0 else 0

            info1 = (f'Entry {self._fmt(entry,symbol)}   |   '
                     f'SL {self._fmt(sl,symbol)} (-{risk:.1f}%)   |   '
                     f'R:R 1:{rr:.2f}   |   Score {confidence:.1f}/100')
            info2 = (f'TP1 {self._fmt(tp1,symbol)} (+{tp1p:.1f}%) 40%   |   '
                     f'TP2 {self._fmt(tp2,symbol)} (+{tp2p:.1f}%) 35%   |   '
                     f'TP3 {self._fmt(tp3,symbol)} (+{tp3p:.1f}%) 25%')

            fig.text(0.5, 0.150, info1, ha='center', va='center',
                     color=self.TXT, fontsize=9.5, fontfamily='monospace',
                     bbox=dict(boxstyle='round,pad=0.4', facecolor='#1e222d',
                               edgecolor=self.GRID, linewidth=1.0))
            fig.text(0.5, 0.095, info2, ha='center', va='center',
                     color=self.TXT, fontsize=9, fontfamily='monospace',
                     bbox=dict(boxstyle='round,pad=0.4', facecolor='#1e222d',
                               edgecolor=self.GRID, linewidth=1.0))

            fn = f'{symbol}_{direction}_{time.time_ns()}.png'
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
    def _fmt(p,symbol=None):
        return format_market_price(p,symbol)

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

def render_signal_photo(sig):
    """Bounded, in-memory PNG for one sendPhoto with the final entry caption."""
    try:
        from PIL import Image,ImageDraw,ImageFont
        if not validate_signal_levels(sig):return None
        bars=[b for b in sig.get('_klines',[])[-50:] if KlineStreamManager._valid_bar(b)]
        if len(bars)<20:return None
        w,h=1280,720
        img=Image.new('RGB',(w,h),'#131722');d=ImageDraw.Draw(img)
        fontdir=os.path.join(matplotlib.get_data_path(),'fonts','ttf')
        def font(size,bold=False):
            return ImageFont.truetype(os.path.join(fontdir,'DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'),size)
        f=font(19);small=font(15);head=font(27,True);label=font(17,True)
        bg='#131722';grid='#2d3747';txt='#dce2ed';up='#0ecb81';down='#f6465d';gold='#f0b90b'
        e,sl,t1,t2,t3=(float(sig[k]) for k in ('entry','stop_loss','take_profit1','take_profit2','take_profit3'))
        fmt=lambda x:format_market_price(x,sig['symbol'])
        d.text((70,22),f"{sig['symbol']}  /  {sig.get('_tf','15m')}  /  {sig['direction']}",font=head,fill=up if sig['direction']=='LONG' else down)
        left,right,top,bottom=72,992,85,516
        low=min([e,sl,t1,t2,t3]+[float(b['low']) for b in bars])
        high=max([e,sl,t1,t2,t3]+[float(b['high']) for b in bars])
        pad=max((high-low)*.065,high*1e-8);low-=pad;high+=pad
        y=lambda price:round(top+(high-price)/(high-low)*(bottom-top))
        d.rectangle((left,min(y(e),y(sl)),right,max(y(e),y(sl))),fill='#301f2c')
        d.rectangle((left,min(y(e),y(t3)),right,max(y(e),y(t3))),fill='#17312e')
        for i in range(6):
            yy=top+i*(bottom-top)//5
            d.line((left,yy,right,yy),fill=grid,width=1)
            d.text((left+5,yy+3),fmt(high-i*(high-low)/5),fill='#8995a8',font=small)
        for i in range(6):
            x=left+i*(right-left)//5
            d.line((x,top,x,bottom),fill=grid,width=1)
        step=(right-left-30)/len(bars);cw=max(3,int(step*.65))
        vmax=max(float(b['volume']) for b in bars) or 1
        for i,b in enumerate(bars):
            x=round(left+15+step*(i+.5));o,c,hig,lo=map(float,(b['open'],b['close'],b['high'],b['low']))
            color=up if c>=o else down
            d.line((x,y(hig),x,y(lo)),fill=color,width=2)
            d.rectangle((x-cw//2,min(y(o),y(c)),x+cw//2,max(min(y(o),y(c))+1,max(y(o),y(c)))),fill=color)
            vh=round(float(b['volume'])/vmax*88)
            if vh:d.rectangle((x-cw//2,622-vh,x+cw//2,622),fill=color)
            if i%max(1,len(bars)//5)==0:
                stamp=datetime.fromtimestamp(int(b['timestamp'])/1000,MSK_TZ).strftime('%H:%M')
                d.text((x-20,627),stamp,font=small,fill=txt)
        # Exact level lines; label y can move with a connector to avoid overlap.
        levels=sorted([(y(e),gold,'ENTRY',e),(y(sl),down,'SL',sl),(y(t1),up,'TP1',t1),(y(t2),up,'TP2',t2),(y(t3),up,'TP3',t3)])
        labelys=[]
        for yy,_,_,_ in levels:labelys.append(max(yy,labelys[-1]+32 if labelys else top+15))
        if labelys[-1]>bottom-12:
            delta=labelys[-1]-(bottom-12);labelys=[v-delta for v in labelys]
        for (yy,color,name,price),ly in zip(levels,labelys):
            d.line((left,yy,right,yy),fill=color,width=2)
            d.line((right,yy,right+22,ly),fill=color,width=2)
            d.rounded_rectangle((right+23,ly-14,w-14,ly+14),radius=6,fill=bg,outline=color,width=1)
            d.text((right+31,ly-11),f'{name} {fmt(price)}',font=label,fill=color)
        risk=abs(e-sl)/e*100
        d.text((left,670),f"SL {risk:.2f}%  |  R:R 1:{weighted_rr(sig):.2f}  |  Score {sig['confidence']:.1f}/100  |  MSK",font=f,fill=txt)
        out=io.BytesIO();img.save(out,format='PNG',compress_level=2)
        return out.getvalue()
    except Exception as exc:
        log_error('signal_photo',type(exc).__name__)
        return None



def klines_to_df(klines):
    if not klines:
        return pd.DataFrame()
    klines = sorted({int(k['timestamp']): k for k in klines if k.get('closed', True)}.values(), key=lambda k: k['timestamp'])
    return pd.DataFrame([{
        'timestamp': k['timestamp'], 'open': k['open'], 'high': k['high'],
        'low': k['low'], 'close': k['close'], 'volume': k['volume'],
        'taker_buy': k.get('taker_buy_volume'),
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


_tg_pause_lock=threading.Lock()
_tg_paused_until=0.0


def _tg_pause_active():
    with _tg_pause_lock:
        return time.monotonic() < _tg_paused_until


def _tg_pause(seconds):
    global _tg_paused_until
    with _tg_pause_lock:
        _tg_paused_until=max(_tg_paused_until,time.monotonic()+max(1,seconds))


def tg_send(chat_id, text, kb=None, receipt=None):
    if receipt is not None:
        receipt.clear()
    if _stop_event.is_set() or _tg_pause_active():
        if receipt is not None:
            receipt['reason']='paused_or_shutdown'
        return None
    try:
        data = {'chat_id': chat_id, 'text': _truncate_html(text,max_len=4000),
                'parse_mode': 'HTML', 'disable_web_page_preview': True}
        if kb:
            data['reply_markup'] = json.dumps(kb)
        s = session_pool.get()
        try:
            r = s.post(f'https://api.telegram.org/bot{TOKEN}/sendMessage',
                       json=data, timeout=8)
            if receipt is not None:
                receipt['status']=r.status_code
            if r.status_code == 429:
                wait = _tg_retry_after(r)
                if receipt is not None:
                    receipt['retry_after']=wait
                log_error('Telegram', f'tg_send 429 для {chat_id}, пауза {wait}с')
                _tg_pause(wait)
                return None
            if r.status_code == 403:
                _disable_user_autosignals(chat_id)
                return None
            if r.status_code == 200 and r.json().get('ok'):
                return r
            log_error('Telegram', f'tg_send failed: HTTP {r.status_code}')
            return None
        finally:
            session_pool.put(s)
    except Exception as e:
        if receipt is not None:
            receipt['reason']='uncertain_transport'
        log_error('Telegram', f'tg_send {chat_id}: {e}')
        return None


def tg_photo(chat_id, path, caption, kb=None, photo_id=None, receipt=None):
    if receipt is not None:receipt.clear()
    if _stop_event.is_set() or _tg_pause_active():
        if receipt is not None:receipt["reason"]="paused_or_shutdown"
        return False
    try:
        if not photo_id and not isinstance(path,bytes) and not os.path.exists(path):
            if receipt is not None:receipt["reason"]="not_sent"
            return False
        data = {'chat_id':chat_id,'parse_mode':'HTML','caption':_truncate_html(caption,max_len=1024)}
        if kb:
            data['reply_markup']=json.dumps(kb)
        url=f'https://api.telegram.org/bot{TOKEN}/sendPhoto'
        if photo_id:
            r=requests.post(url,data={**data,'photo':photo_id},timeout=8)
        elif isinstance(path,bytes):
            r=requests.post(url,files={'photo':('signal.png',path,'image/png')},data=data,timeout=8)
        else:
            with open(path,'rb') as f:
                r=requests.post(url,files={'photo':f},data=data,timeout=30)
        if receipt is not None:
            receipt['status']=r.status_code
        if r.status_code==200:
            payload=r.json()
            if payload.get('ok'):
                if receipt is not None:
                    photos=payload.get('result',{}).get('photo') or []
                    if photos:
                        receipt['file_id']=photos[-1].get('file_id')
                return True
        if r.status_code==429:
            wait=_tg_retry_after(r)
            log_error('Telegram',f'tg_photo 429 для {chat_id}, пауза {wait}с')
            _tg_pause(wait)
        elif r.status_code==403:
            logger.info(f'Пользователь {chat_id} заблокировал бота (403)')
            _disable_user_autosignals(chat_id)
        else:
            log_error('Telegram',f'tg_photo: {r.status_code} {r.text[:150]}')
    except Exception as e:
        if receipt is not None:receipt['reason']='uncertain_transport'
        log_error('Telegram', f'tg_photo: {e}')
    return False


def tg_answer_callback(cbq_id, text=None):
    try:
        payload = {'callback_query_id': cbq_id}
        if text:
            payload['text'] = text
        session=session_pool.get()
        try:session.post(f'https://api.telegram.org/bot{TOKEN}/answerCallbackQuery',json=payload,timeout=3)
        finally:session_pool.put(session)
    except Exception:
        pass


def _disable_user_autosignals(uid):
    try:
        db_run('UPDATE users SET auto_signals=0,daily_news=0,daily_stats=0 WHERE user_id=?', (uid,))
        logger.info(f'Пользователь {uid} заблокировал бота — auto_signals=0')
    except Exception:
        pass


def signal_caption(sig, premium=False):
    d = '📈 ЛОНГ' if sig['direction'] == 'LONG' else '📉 ШОРТ'
    badge = '💎 ПРЕМИУМ' if premium else '🆓 БЕСПЛАТНО'
    sname = {'breakout': 'ПРОБОЙ', 'bounce': 'ОТБОЙ',
             'trend': 'ТРЕНД', 'meme_momentum': 'МЕМ-ИМПУЛЬС',
             'pump_dump': 'ПАМП/ДАМП', 'range_trade': 'БОКОВИК',
             'vwap_reversion': 'VWAP-ВОЗВРАТ',
             'liquidity_sweep': 'ЛИКВИДНОСТЬ', 'bos_choch':'BOS/CHOCH',
             'orderblock_fvg':'OB/FVG', 'squeeze_breakout':'SQUEEZE',
             'oi_divergence':'OI DIVERGENCE','breakout_1h':'ПРОБОЙ','sweep_1h':'ЛИКВИДНОСТЬ',
             'breakout_4h':'ПРОБОЙ','trend_4h':'ТРЕНД','meme_reversal':'МЕМ-РАЗВОРОТ','smart_money':'SMART MONEY','early_impulse':'ДО ИМПУЛЬСА'}.get(sig['strategy'], '')
    if sig['strategy']=='early_impulse':
        sname='РАННИЙ ПАМП' if sig['direction']=='LONG' else 'РАННИЙ ДАМП'
    if sig['strategy']=='meme_reversal':
        sname='ПОСЛЕ ПАМПА' if sig['direction']=='SHORT' else 'ПОСЛЕ ДАМПА'
    if sig['strategy']=='bounce':
        sname='ОТБОЙ ОТ ПОДДЕРЖКИ' if sig['direction']=='LONG' else 'ОТБОЙ ОТ СОПРОТИВЛЕНИЯ'
    e = sig['entry']
    tp1p = abs(sig['take_profit1'] - e) / e * 100
    tp2p = abs(sig['take_profit2'] - e) / e * 100
    tp3p = abs(sig['take_profit3'] - e) / e * 100
    sym=html.escape(str(sig['symbol']))
    fmt=lambda price:html.escape(ChartGenerator._fmt(price,sig['symbol']))
    tf=sig.get('_tf') or STRATEGY_TF.get(sig['strategy'],'')
    tf_label=f" · {tf}" if tf in ('5m','15m','1h','4h') else ""
    t=f"🎯 <b>#{sym} {d}</b> · {sname}{tf_label}\n"
    t+=f"{badge} · {EXCHANGE_NAME} · Расч. {sig['leverage']}x\n\n"
    quote_src=(sig.get('features',{}).get('smart_entry') or {}).get('quote_source')
    entry_note=' · котировка стакана' if quote_src in ('orderbook_bid','orderbook_ask') else ''
    t+=f"📍 Вход: <code>{fmt(e)}</code>{entry_note}\n"
    t+=f"🛑 Стоп: <code>{fmt(sig['stop_loss'])}</code> (−{sig['risk_pct']:.1f}%)\n"
    t+=f"🎯 TP1: <code>{fmt(sig['take_profit1'])}</code> (+{tp1p:.1f}%) · 40%\n"
    t+=f"🎯 TP2: <code>{fmt(sig['take_profit2'])}</code> (+{tp2p:.1f}%) · 35%\n"
    t+=f"🎯 TP3: <code>{fmt(sig['take_profit3'])}</code> (+{tp3p:.1f}%) · 25%\n\n"
    net=exit_geometry_metrics(sig)
    net_label=f" · net 1:{net['net_rr']:.2f}" if net else ""
    t+=f"R:R 1:{sig['rr_ratio']:.2f}{net_label} · Score {sig['confidence']:.1f}/100 · {sig.get('tier','—')}\n"
    t+=f"⏳ {SIGNAL_TTL_HOURS}ч · <i>Модель до расходов</i>\n"
    t+="🛑 Стоп → ТВХ после TP2"
    lg=sig.get('features',{}).get('liquidity_guard')
    if lg:
        if lg['state']=='unavailable':t+="\n💧 Стакан: глубина недоступна"
        elif lg['state']=='adjusted':t+="\n💧 Стакан: SL/TP учтены"
        else:t+="\n💧 Стакан: проверен"
        if lg['state']!='unavailable' and not (lg['stop_covered'] and lg['tp1_covered']):
            t+=" · охват ограничен"
    t+=signal_news_caption(sig,max(0,1000-len(t)))
    return t


def signal_kb(sig):
    sym = sig['symbol']
    tv_sym = sym if sym.endswith('USDT') else f'{sym}USDT'
    interval = {'5m':'5','15m':'15','1h':'60','4h':'240'}.get(sig.get('_tf') or STRATEGY_TF.get(sig.get('strategy')), '15')
    rows=[[{'text':'📊 TradingView',
             'url':f'https://www.tradingview.com/chart/?symbol={EXCHANGE_NAME}:{tv_sym}{TV_SUFFIX}&interval={interval}'}]]
    news=signal_news_item(sig)
    if news:rows.append([{'text':f'📰 Источник: {news["source"]}','url':news['url']}])
    return {'inline_keyboard':rows}


def _guard_fail(diagnostics, reason):
    if diagnostics is not None:
        diagnostics['reason']=reason
    return False


def smart_delivery_zone(sig, diagnostics=None):
    if not entry_recovery_touch_ready(sig):
        return _guard_fail(diagnostics,'recovery_touch_missing')
    f=sig.get('features',{}).get('smart_entry')
    if not isinstance(f,dict) or 'trigger_ms' not in f:
        return True
    e=_safe_num(f.get('planned_entry'),0)
    reason=entry_book_guard(sig,final=True)
    if reason:return _guard_fail(diagnostics,reason)
    q=smart_entry_quote(sig)
    if e<=0:return _guard_fail(diagnostics,'invalid_planned_entry')
    if not q:return _guard_fail(diagnostics,'quote_missing_or_stale')
    if sig.get('strategy') in ENTRY_CONFIRM_STRATEGIES and isinstance(frozen_entry_setup(sig),dict):
        if not breakout_entry_allowed(sig,q[0]):return _guard_fail(diagnostics,'frozen_entry_zone_lost')
    evidence=sig['features'].get('direction_check')
    if evidence and evidence.get('mode')!='legacy':
        if not evidence.get('rechecked_ms') or not direction_inside(evidence,q[0],at_touch=True):
            return _guard_fail(diagnostics,'direction_outside_touch')
    now=int(time.time()*1000)
    if not 0<=now-q[1]<=SMART_QUOTE_MAX_AGE*1000:
        return _guard_fail(diagnostics,'quote_missing_or_stale')
    if q[1]<f['trigger_ms']:return _guard_fail(diagnostics,'quote_before_trigger')
    sign=1 if sig['direction']=='LONG' else -1
    actual=float(sig['entry'])
    if not 0<=sign*(e-q[0])<=min(e*SMART_ENTRY_MAX_DRIFT,abs(e-liquidity_base_stop(sig))*.10):
        return _guard_fail(diagnostics,'price_left_entry_zone')
    if not abs(q[0]-actual)/actual<=.0005:
        return _guard_fail(diagnostics,'price_drift_after_touch')
    return True


def delivery_valid(sig, diagnostics=None):
    if diagnostics is not None:diagnostics.clear()
    if not smart_delivery_zone(sig,diagnostics):
        if diagnostics is not None:diagnostics.setdefault('reason','smart_delivery_zone')
        return False
    if _stop_event.is_set():return _guard_fail(diagnostics,'shutdown')
    if rate_limiter.blocks_live_signals():return _guard_fail(diagnostics,'hard_api_pause')
    if not symbols_configuration_fresh():return _guard_fail(diagnostics,'symbols_not_fresh')
    if not is_strategy_live(sig.get('strategy','')):return _guard_fail(diagnostics,'strategy_not_live')
    if not is_symbol_enabled(sig.get('symbol','')) or not is_strategy_enabled(sig.get('strategy','')):
        return _guard_fail(diagnostics,'disabled')
    if not 0<=time.time()*1000-sig.get('decision_ms',0)<=EVENT_FRESH_SEC*1000:
        return _guard_fail(diagnostics,'event_expired')
    if not signal_price_valid(sig):return _guard_fail(diagnostics,'price_invalid_or_stale')
    if is_news_blackout():return _guard_fail(diagnostics,'news_blackout')
    reason=public_news_block_reason(sig['symbol'])
    if reason:return _guard_fail(diagnostics,reason)
    reason=entry_plan_quality_reason(sig)
    if reason:return _guard_fail(diagnostics,reason)
    reason=liquidity_delivery_reason(sig)
    if reason:return _guard_fail(diagnostics,reason)
    if not funding_delivery_valid(sig,diagnostics):
        if diagnostics is not None:diagnostics.setdefault('reason','market_guard')
        return False
    if not smart_delivery_zone(sig,diagnostics):
        if diagnostics is not None:diagnostics.setdefault('reason','smart_delivery_zone')
        return False
    reason=liquidity_delivery_reason(sig)
    if reason:return _guard_fail(diagnostics,reason)
    return True


def funding_delivery_valid(sig, diagnostics=None):
    valid, known = verified_exchange_symbols()
    rate = fetch_funding_ws(sig.get('symbol',''))
    ticker=ticker_for(sig.get('symbol',''))
    if not symbols_configuration_fresh() or not known or sig.get('symbol') not in valid:
        return _guard_fail(diagnostics,'symbols_not_fresh')
    if rate is None:return _guard_fail(diagnostics,'funding_missing')
    if not ticker or ticker.get('source')!='ws':return _guard_fail(diagnostics,'ticker_ws_missing')
    profile = get_coin_profile_by_regime(sig['symbol'],sig.get('regime'))
    if not rate*(1 if sig['direction']=='LONG' else -1)<=profile['funding_max']:
        return _guard_fail(diagnostics,'funding_against')
    if not _safe_num(ticker.get('volume'),0)>=max(get_dynamic_min_volume(profile),get_dynamic_min_volume(get_coin_profile(sig['symbol']))):
        return _guard_fail(diagnostics,'volume_low')
    if not weighted_rr(sig)>=get_dynamic_min_rr(profile):return _guard_fail(diagnostics,'weighted_rr_low')
    if not score_allowed(sig,profile):return _guard_fail(diagnostics,'score_low')
    if not quality_delivery_valid(sig):return _guard_fail(diagnostics,'quality_blocked')
    return True


def deliver_signal(chat_id, sig, premium=False):
    # One signal message: chart with caption, or text if rendering is unavailable.
    try:
        caption,kb=signal_caption(sig,premium),signal_kb(sig)
        photo=render_signal_photo(sig)
        if not delivery_valid(sig):return False
        if photo:return tg_photo(chat_id,photo,caption,kb)
        return tg_send(chat_id,caption,kb) is not None
    except Exception as e:
        log_error('deliver',f'{sig["symbol"]}: {e}')
        return False


# ==================== USER MGMT ====================
def referral_id_from_start(args):
    if not isinstance(args,str):return 0
    m=re.fullmatch(r'ref_([1-9][0-9]{0,18})',args.strip())
    return int(m[1]) if m and int(m[1])<=9223372036854775807 else 0


def ensure_user(uid, username='', first_name='', referrer_id=0):
    if uid is None:return
    uname=(username or '').strip().lstrip('@'); now=msk_now(); stamp=now.isoformat()
    today=now.strftime('%Y-%m-%d')
    referrer_id=int(referrer_id or 0)
    # Normal messages for an existing account with the same Telegram handle:
    # one confirmed conditional write, no global registration lock. If the
    # handle changed/recycled or account is new, fall back to the full identity
    # and referral path. Never bypass registration for referral /start links.
    if not referrer_id:
        known=db_one("""UPDATE users SET username=?,username_lower=?,first_name=?,last_activity=?
            WHERE user_id=? AND COALESCE(username_lower,'')=? RETURNING user_id""",
            (uname,uname.lower(),first_name or '',stamp,uid,uname.lower()),strict=True)
        if known is not None:
            if known.get('user_id')!=uid:raise RuntimeError('User update not confirmed')
            return False
    # Lock also serializes cache invalidation with other grants in this process.
    # Database INSERT and trigger protect correctness across instances.
    with _premium_lock:
        existing=db_one('SELECT user_id,username_lower FROM users WHERE user_id=?',(uid,),strict=True)
        if existing is None:
            try:
                inserted=db.execute("""INSERT OR IGNORE INTO users
                    (user_id,username,username_lower,first_name,auto_signals,joined_at,last_activity,free_today,last_date,referred_by)
                    VALUES (?,?,?,?,1,?,?,0,?,CASE WHEN ?>0 AND ?<>?
                    AND EXISTS(SELECT 1 FROM users WHERE user_id=?) AND NOT EXISTS(SELECT 1 FROM referral_credits_v1701 WHERE new_uid=?) THEN ? ELSE 0 END)
                    RETURNING referred_by""",
                    (uid,uname,uname.lower(),first_name or '',stamp,stamp,today,
                     referrer_id,referrer_id,uid,referrer_id,uid,referrer_id),strict=True)
            finally:
                # A lost response may follow a committed referral insert. Do not retain stale cached Free/Premium status.
                invalidate_premium_cache(uid)
                if referrer_id:invalidate_premium_cache(referrer_id)
            if inserted:
                invalidate_premium_cache(uid)
                credited=int(inserted[0].get('referred_by') or 0)
                if credited:
                    invalidate_premium_cache(credited)
                    # Confirmed insert means trigger and credit committed together.
                    referral_notice=credited
                else:referral_notice=0
            else:referral_notice=0
        else:referral_notice=0
        if existing or not inserted:
            db.execute('UPDATE users SET username=?,username_lower=?,first_name=?,last_activity=? WHERE user_id=?',
                       (uname,uname.lower(),first_name or '',stamp,uid),strict=True)
        if uname and (not existing or existing.get('username_lower')!=uname.lower()):
            # Telegram supplies the current username; obsolete claims on another
            # stored account cannot be used to grant Premium by a recycled handle.
            db.execute("UPDATE users SET username='',username_lower='' WHERE username_lower=? AND user_id<>?",(uname.lower(),uid),strict=True)
    if referral_notice:
        tg_send(referral_notice,f"🎉 По вашей ссылке пришёл новый пользователь! +{REFERRAL_BONUS_DAYS} день Premium.")
    return bool(referral_notice)


def find_user_by_username(username):
    clean=(username or '').strip().lstrip('@').lower()
    if not clean:return None
    try:
        rows=db_all("SELECT user_id,username,first_name,premium_until FROM users WHERE username_lower=? OR LOWER(REPLACE(username,'@',''))=? LIMIT 2",(clean,clean),strict=True)
        if len(rows)!=1:return None
        return rows[0]
    except Exception as e:
        log_error('find_user',e);return None


def apply_referral(new_uid, referrer_id):
    # Referral credit is issued exclusively at registration in ensure_user.
    # Never attach a referrer to an already registered user.
    return False


def free_used_today(uid):
    today = msk_now().strftime('%Y-%m-%d')
    u = db_one('SELECT free_today, last_date FROM users WHERE user_id=?', (uid,))
    if not u or str(u.get('last_date', '')) != today:
        return 0
    return int(u.get('free_today') or 0)


def can_receive(uid):
    if is_premium(uid):
        return True
    return free_used_today(uid) < FREE_SIGNALS_PER_DAY


def try_use_signal(uid):
    today = msk_now().strftime('%Y-%m-%d')
    n = db_run(
        'UPDATE users SET '
        'free_today = CASE WHEN last_date = ? THEN COALESCE(free_today,0) + 1 ELSE 1 END, '
        'last_date = ? '
        'WHERE user_id = ? AND (last_date IS NULL OR last_date != ? OR COALESCE(free_today,0) < ?)',
        (today, today, uid, today, FREE_SIGNALS_PER_DAY))
    return bool(n)


def refund_signal(uid, day):
    return bool(db_run("UPDATE users SET free_today=MAX(0,free_today-1) WHERE user_id=? AND last_date=?",
           (uid,day)))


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
            "AND julianday(premium_until) > julianday(?) AND julianday(premium_until) <= julianday(?)",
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
                if not db_one("SELECT user_id FROM users WHERE user_id=? AND premium_until=? AND premium_notified=0",(uid,u["premium_until"]),strict=True):continue
                sent=tg_send(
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
                if sent is not None:
                    db_run("UPDATE users SET premium_notified=1 WHERE user_id=? AND premium_until=? AND premium_notified=0",(uid,u["premium_until"]))
                _stop_event.wait(0.1)
            except Exception as e:
                log_error('premium_soon', e)

        expired = db_all(
            "SELECT user_id, premium_until, premium_notified FROM users "
            "WHERE premium_until IS NOT NULL AND premium_until != '' "
            "AND premium_notified IN (0, 1) "
            "AND julianday(premium_until) <= julianday(?)",
            (now_iso,)
        )
        for u in expired:
            if _stop_event.is_set():
                return
            try:
                if not u or u.get('user_id') is None:
                    continue
                uid = int(u['user_id'])
                if not db_one("SELECT user_id FROM users WHERE user_id=? AND premium_until=? AND premium_notified IN (0,1)",(uid,u["premium_until"]),strict=True):continue
                sent=tg_send(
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
                if sent is not None:
                    db_run("UPDATE users SET premium_notified=2 WHERE user_id=? AND premium_until=? AND premium_notified IN (0,1)",(uid,u["premium_until"]))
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
def validate_signal_levels(sig):
    try:
        e, sl, t1, t2, t3 = [float(sig[k]) for k in
                             ('entry','stop_loss','take_profit1','take_profit2','take_profit3')]
        if not all(math.isfinite(x) and x > 0 for x in (e,sl,t1,t2,t3)):
            return False
        return (sl < e < t1 < t2 < t3 if sig['direction'] == 'LONG'
                else t3 < t2 < t1 < e < sl if sig['direction'] == 'SHORT' else False)
    except (ValueError, TypeError, KeyError):
        return False


def weighted_rr(sig):
    r = abs(float(sig['entry'])-float(sig['stop_loss']))
    return sum(w*abs(float(sig[f'take_profit{i}'])-float(sig['entry']))
               for i,w in enumerate(TP_WEIGHTS,1))/r if r > 0 else 0.0


def signal_price_valid(sig):
    # Проверка свежей котировки перед любой отправкой, в том числе ручной.
    if not validate_signal_levels(sig):
        return False
    smart=(sig.get('features',{}).get('smart_entry') or {})
    if 'trigger_ms' in smart:
        q=smart_entry_quote(sig)
        current=q[0] if q and q[1]>=smart['trigger_ms'] else 0
    else:
        current=kline_ws.get_price(sig['symbol'])
    if not current:
        return False
    e, sl, tp1 = (float(sig[k]) for k in ('entry','stop_loss','take_profit1'))
    max_drift = min(PRICE_DRIFT_MAX, abs(e-sl)/e*0.25)
    if abs(current-e)/e > max_drift:
        return False
    return sl < current < tp1 if sig['direction'] == 'LONG' else tp1 < current < sl


def save_signal(sig, ttl_hours=None):
    if not validate_signal_levels(sig):
        return None
    now = msk_now()
    expires = now + timedelta(hours=SIGNAL_TTL_HOURS)
    rows = db.execute(
        """INSERT INTO active_signals
        (symbol,direction,entry,stop_loss,tp1,tp2,tp3,created_at,expires_at,
         strategy,confidence,leverage,is_active,tracking_stop,lifecycle_version,engine_version,release_version,score_features)
        SELECT ?,?,?,?,?,?,?,?,?,?,?,?,2,?,?,?,?,?
        WHERE NOT EXISTS (SELECT 1 FROM active_signals WHERE symbol=?
                          AND is_active IN (1,2)) RETURNING id""",
        (sig['symbol'],sig['direction'],sig['entry'],sig['stop_loss'],
         sig['take_profit1'],sig['take_profit2'],sig['take_profit3'],
         now.isoformat(),expires.isoformat(),sig['strategy'],sig['confidence'],
         int(sig['leverage']),sig['stop_loss'],LIFECYCLE_VERSION,ENGINE_VERSION,RELEASE_VERSION,feature_snapshot(sig),
         sig['symbol'],))
    return int(rows[0]['id']) if rows and rows[0].get('id') is not None else None


def activate_signal(signal_id, ttl_hours, delivered_at=None):
    now = delivered_at or msk_now()
    expires = now + timedelta(hours=SIGNAL_TTL_HOURS)
    for _ in range(2):
        changed=db_run("""UPDATE active_signals SET is_active=1,created_at=?,expires_at=?
                          WHERE id=? AND is_active=2""",
                       (now.isoformat(), expires.isoformat(), signal_id))
        if changed:
            return True
        # A response may be lost after the UPDATE committed; verify state.
        try:
            row=db_one('SELECT is_active FROM active_signals WHERE id=?',(signal_id,),strict=True)
            if row and row.get('is_active')==1:return True
        except Exception as e:
            log_error('activate_verify',e)
        if _stop_event.wait(.2):break
    return False

def deactivate_signal(signal_id):
    if not signal_id:
        return
    try:
        db_run('UPDATE active_signals SET is_active=0 WHERE id=?', (signal_id,))
    except Exception as e:
        log_error('deactivate', e)


def mark_sent(user_id, signal_id, delivery_state="confirmed", sent_at=None):
    for attempt in range(2):
        changed = db_run("""INSERT INTO sent_signals(user_id,signal_id,sent_at,delivery_state)
            SELECT ?,?,?,? WHERE NOT EXISTS
            (SELECT 1 FROM sent_signals WHERE user_id=? AND signal_id=?)""",
            (user_id,signal_id,sent_at or msk_now().isoformat(),delivery_state,user_id,signal_id))
        if changed is not None:
            return True
        if _stop_event.wait(0.25):
            break
    log_error('mark_sent',f'Не сохранён получатель {user_id}, сигнал {signal_id}')
    return False


def check_cooldown(symbol, direction):
    r = db_one('SELECT last_time FROM cooldowns WHERE symbol=? AND direction=?',
               (symbol, direction), strict=True)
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


def _signed_pnl(entry, price, direction):
    sign = 1 if direction == 'LONG' else -1
    return sign * (price-entry)/entry*100


def _compute_pnl_from_hits(entry, sl, tp1, tp2, tp3, d,
                           hit_tp1, hit_tp2, hit_tp3, hit_sl):
    # Совместимый вспомогательный расчёт: TP1/TP2 сами по себе не закрывают сигнал.
    hits = (hit_tp1,hit_tp2,hit_tp3)
    realized = sum(w*_signed_pnl(entry,p,d) for w,p,h in zip(TP_WEIGHTS,(tp1,tp2,tp3),hits) if h)
    remaining = max(0.0,1-sum(w for w,h in zip(TP_WEIGHTS,hits) if h))
    if hit_sl:
        return 'sl',sl,realized + remaining*_signed_pnl(entry,sl,d)
    if hit_tp3:
        return 'tp3',tp3,realized
    return None,None,realized


def _signal_time_ms(s, field):
    dt = _parse_iso(s.get(field))
    if dt is None:
        raise ValueError(f'Invalid {field}')
    return int(dt.timestamp()*1000)


def _next_tracking_ms(s):
    # Время открытия минутной свечи. Для первой неполной минуты только close.
    created = _signal_time_ms(s, 'created_at')
    stored = int(s.get('last_processed_ms') or 0)
    return stored if stored > 0 and int(s.get('lifecycle_version') or 0)==LIFECYCLE_VERSION else created // 60000 * 60000


_tracking_retry={}
_tracking_retry_lock=threading.Lock()


def _tracking_bars(s, now_ms):
    start = _next_tracking_ms(s)
    expires = _signal_time_ms(s, 'expires_at')
    end = min(expires, now_ms)
    if end <= start:
        return []
    cached = tracking_ws.get_klines(s['symbol'],'1m',WS_HISTORY_LIMIT,contiguous=False)
    by_ts = {int(k['timestamp']): k for k in cached if k.get('closed') and k['timestamp']>=start}
    # Одна ограниченная порция REST при недостающей истории (reconnect/рестарт).
    needed = min(200, max(0, (end-start)//60000))
    missing = needed and any(start + i*60000 not in by_ts for i in range(needed))
    fetch_missing=False
    if missing and not rate_limiter.is_globally_blocked():
        key=(s['symbol'],start)
        with _tracking_retry_lock:
            mono=time.monotonic()
            for old in [k for k,v in _tracking_retry.items() if mono-v>300]:
                _tracking_retry.pop(old,None)
            if mono-_tracking_retry.get(key,float('-inf'))>=30:
                _tracking_retry[key]=mono
                fetch_missing=True
    if fetch_missing:
        data = fetch_klines(s['symbol'],'1m',limit=200,start_time=start,end_time=min(end-1,start+200*60000-1))
        if data:
            tracking_ws._merge(s['symbol'],'1m',data)
            for k in data:
                if k.get('closed') and kline_ws._valid_timed_bar(k,'1m',now_ms):
                    by_ts[int(k['timestamp'])] = k
    # Не перескакиваем через пробелы: PnL не выдумывается при пропущенных данных.
    bars = []
    ts = start
    while ts in by_ts and ts+60000 <= end and len(bars) < 200:
        bars.append(by_ts[ts])
        ts += 60000
    return bars


def init_excursion_schema():
    fields={'mfe_r':'REAL','mae_r':'REAL','excursion_bars':'INTEGER NOT NULL DEFAULT 0',
            'excursion_complete':'INTEGER NOT NULL DEFAULT 0'}
    for table in ('active_signals','signal_history'):
        cols={r['name'] for r in db_all(f'PRAGMA table_info({table})',strict=True)}
        for name,typ in fields.items():
            if name not in cols:db.execute(f'ALTER TABLE {table} ADD COLUMN {name} {typ}',ignore_errors=('duplicate column',),strict=True)
    db.execute("""CREATE TRIGGER IF NOT EXISTS tc1710_excursions
        AFTER INSERT ON signal_history WHEN NEW.signal_id IS NOT NULL
        BEGIN
            UPDATE signal_history SET
              mfe_r=(SELECT a.mfe_r FROM active_signals a WHERE a.id=NEW.signal_id),
              mae_r=(SELECT a.mae_r FROM active_signals a WHERE a.id=NEW.signal_id),
              excursion_bars=COALESCE((SELECT a.excursion_bars FROM active_signals a WHERE a.id=NEW.signal_id),0),
              excursion_complete=COALESCE((SELECT a.excursion_complete FROM active_signals a WHERE a.id=NEW.signal_id),0)
            WHERE id=NEW.id;
        END""",strict=True)


def stop_policy_after_tp2(s):
    """Use a policy frozen with each new signal; unknown historical rows are legacy."""
    if s.get('release_version') in (STOP_POLICY_FIRST_RELEASE,'16.4.0','16.4.1','16.4.2','16.4.3','16.4.4','16.4.5','16.4.6','16.4.7','16.4.8','16.5.0','16.5.1','16.6.0','17.0.0','17.0.1','17.0.2','17.0.3','17.0.4','17.0.5','17.0.6','17.0.7','17.0.8','17.0.9','17.1.0',RELEASE_VERSION):
        return True
    try:
        frozen=json.loads(s.get('score_features') or '{}')
        return isinstance(frozen,dict) and frozen.get('stop_policy')==STOP_POLICY
    except (ValueError,TypeError):
        return False


def advance_signal(s, bars, now_ms):
    """Чистая детерминированная OHLC-модель. Триггеры стопа приоритетны.
    Применение нового стопа после TP начинается со следующей свечи.
    На первой неполной минуте используется только close. TTL: последний
    проверенный close не позднее срока; без данных сигнал остаётся на проверке.
    """
    created = _signal_time_ms(s,'created_at')
    expires = _signal_time_ms(s,'expires_at')
    direction = s['direction']
    e, initial_sl, *tps = [float(s[k]) for k in ('entry','stop_loss','tp1','tp2','tp3')]
    if not validate_signal_levels({'entry':e,'stop_loss':initial_sl,
        'take_profit1':tps[0],'take_profit2':tps[1],'take_profit3':tps[2],'direction':direction}):
        raise ValueError('Некорректные уровни сигнала')
    cursor = _next_tracking_ms(s)
    # Старые незакрытые сигналы реконструируем по 1m с начала, не доверяя флагам v15.3.
    migrated = int(s.get('lifecycle_version') or 0) != LIFECYCLE_VERSION
    hits = [False]*3 if migrated else [bool(s.get(f'hit_tp{i}')) for i in (1,2,3)]
    realized = 0.0 if migrated else float(s.get('realized_pnl') or 0)
    stop = initial_sl if migrated else float(s.get('tracking_stop') or initial_sl)
    delayed_be = stop_policy_after_tp2(s)
    last_price = None if migrated else s.get('last_market_price')
    remaining = max(0.0, 1-sum(w for w,h in zip(TP_WEIGHTS,hits) if h))
    result = None
    close_price = None
    closed_ms = None
    events = []
    last_notified = int(s.get('last_notified_tp') or 0)
    risk=abs(e-initial_sl)
    sign=1 if direction=='LONG' else -1
    exc_bars=0 if migrated else int(s.get('excursion_bars') or 0)
    mfe=max(0.,float(s.get('mfe_r') or 0)) if exc_bars else 0.
    mae=max(0.,float(s.get('mae_r') or 0)) if exc_bars else 0.
    complete=bool(s.get('excursion_complete')) if exc_bars else cursor==created//60000*60000
    def observe(*prices):
        nonlocal mfe,mae,exc_bars
        changes=[sign*(p-e)/risk for p in prices]
        mfe=max(mfe,*changes);mae=max(mae,*(-x for x in changes));exc_bars+=1
    for k in sorted(bars,key=lambda x:int(x['timestamp'])):
        ts = int(k['timestamp'])
        if ts < cursor:
            continue
        if ts != cursor or ts+60000 > min(now_ms,expires) or not k.get('closed',True):
            break
        o,h,l,c = [float(k[x]) for x in ('open','high','low','close')]
        if ts%60000 or not all(math.isfinite(x) for x in (o,h,l,c)) or not 0<l<=min(o,c)<=max(o,c)<=h:
            break
        if ts < created:
            o=h=l=c   # экстремумы до создания сигнала неизвестны
        cursor = ts+60000
        last_price = c
        # При неоднозначном OHLC: сначала старый стоп, не начисляем не доказанные TP.
        stop_hit = l <= stop if direction=='LONG' else h >= stop
        if stop_hit:
            close_price = min(o,stop) if direction=='LONG' else max(o,stop)
            realized += remaining*_signed_pnl(e,close_price,direction)
            result, closed_ms = 'sl',cursor-1
            observe(o,close_price) # extremes on the exit bar are not proven pre-exit
            break
        for i,tp in enumerate(tps):
            if hits[i]:
                continue
            if (h>=tp if direction=='LONG' else l<=tp):
                hits[i] = True
                realized += TP_WEIGHTS[i]*_signed_pnl(e,tp,direction)
                remaining = max(0.0,remaining-TP_WEIGHTS[i])
                if i < 2 and i+1 > last_notified:
                    events.append((f'tp{i+1}',tp,realized,i+1))
                if i==2:
                    result,close_price,closed_ms = 'tp3',tp,cursor-1
                    break
        if result:
            observe(o,close_price)
            break
        observe(h,l)
        if delayed_be:
            # TP1 realizes 40% but does not move the stop. After TP2, move the
            # remaining 25% to the actual entry, never loosening a stored stop.
            if hits[1]:
                stop = max(stop,e) if direction=='LONG' else min(stop,e)
        elif hits[1]:
            stop = tps[0]   # already issued legacy signals retain their plan
        elif hits[0]:
            stop = e
    # Последняя полная минута, доступная до TTL. Не используем послесрочные цены.
    expiry_boundary = expires//60000*60000
    if not result and now_ms>=expires and cursor>=expiry_boundary and last_price is not None:
        result,close_price,closed_ms = 'expired',float(last_price),expires
        realized += remaining*_signed_pnl(e,close_price,direction)
    # Ничего не меняем, если нет новых проверенных свечей.
    if cursor == _next_tracking_ms(s) and not result:
        return None
    return {'cursor':cursor,'hits':hits,'realized':realized,'stop':stop,
            'last_price':last_price,'result':result,'close_price':close_price,
            'closed_ms':closed_ms,'events':events,
            'mfe_r':mfe if exc_bars else None,'mae_r':mae if exc_bars else None,
            'excursion_bars':exc_bars,'excursion_complete':int(bool(exc_bars and complete)),
            'last_notified':max([last_notified]+[ev[3] for ev in events])}


_lifecycle_lock = threading.Lock()


def close_signals_by_klines():
    if not _lifecycle_lock.acquire(blocking=False):
        return
    try:
        # Recovery is serialized with broadcasts so it cannot change the TTL of
        # a reservation currently being sent to its first recipient.
        if _delivery_serial_lock.acquire(blocking=False):
            try:
                recover_pending_signals(acknowledged_only=True)
            finally:
                _delivery_serial_lock.release()
        active = db_all("SELECT * FROM active_signals WHERE is_active=1 ORDER BY id", strict=True)
        for s in active:
            if _stop_event.is_set():
                return
            try:
                now_ms = int(time.time()*1000)
                bars = _tracking_bars(s,now_ms)
                state = advance_signal(s,bars,now_ms)
                if state is None:
                    if now_ms > _signal_time_ms(s,'expires_at') + 120000:
                        log_error('tracking_gap', f"{s['symbol']} id={s['id']}: нет непрерывных котировок до TTL")
                    continue
                result = state['result']
                closed = datetime.fromtimestamp(state['closed_ms']/1000,MSK_TZ).isoformat() if result else None
                hits = state['hits']
                # UPDATE + trigger history атомарны; условие cursor защищает от двойной обработки.
                changed = db_run("""UPDATE active_signals SET
                    last_processed_ms=?,realized_pnl=?,tracking_stop=?,last_market_price=?,
                    hit_tp1=?,hit_tp2=?,hit_tp3=?,hit_sl=?,last_notified_tp=?,
                    lifecycle_version=?,is_active=?,result=?,closed_at=?,close_price=?,pnl_pct=?,
                    mfe_r=?,mae_r=?,excursion_bars=?,excursion_complete=?
                    WHERE id=? AND is_active=1 AND COALESCE(last_processed_ms,0)=?""",
                    (state['cursor'],state['realized'],state['stop'],state['last_price'],
                     *(int(x) for x in hits),int(result=='sl'),state['last_notified'],
                     LIFECYCLE_VERSION,0 if result else 1,result,closed,state['close_price'],
                     state['realized'] if result else None,state['mfe_r'],state['mae_r'],state['excursion_bars'],state['excursion_complete'],
                     s['id'],int(s.get('last_processed_ms') or 0)))
                if not changed:
                    continue
                # TP and final notifications now use durable, atomic SQL outboxes.
            except Exception as e:
                log_error('tracking',f"id={s.get('id')}: {e}")
    finally:
        _lifecycle_lock.release()


def feature_snapshot(sig):
    try:
        # Preserve only decision-time values, never recompute from future candles.
        snapshot=dict(sig.get('features') or {})
        snapshot['stop_policy']=STOP_POLICY
        tf=sig.get('_tf') or sig.get('timeframe')
        if tf in ('5m','15m','1h','4h'):snapshot['timeframe']=tf
        return json.dumps(snapshot,ensure_ascii=False,allow_nan=False)
    except (ValueError,TypeError):
        return json.dumps({'stop_policy':STOP_POLICY})


def record_shadow(c):
    if c.get('status')!='observation' or not validate_signal_levels(c):
        return False
    mode=strategy_mode(c.get('strategy'))
    if c.get('reason')=='quality_compare':
        f=c.get('features',{})
        variants=f.get('quality_variants',{})
        if mode=='off' or f.get('quality_comparison_ready') is not True or not isinstance(variants,dict) or not any(isinstance(v,dict) and v.get('pass_filter') is True for v in variants.values()):
            return False
    elif c.get('reason') in QUALITY_SHADOW_REASONS:
        if mode=='off' or c.get('features',{}).get('baseline_eligible') is not True:return False
    elif c.get('reason') in ('shadow_strategy','shadow_global'):
        if mode!='shadow':return False
    else:return False
    if not signal_price_valid(c) or not 0<=time.time()*1000-c.get('decision_ms',0)<=EVENT_FRESH_SEC*1000:
        return False
    now=msk_now()
    # Atomic cap + dedup; no quota, cooldown, live table or notifications.
    try:
        n=db_run(f"""INSERT OR IGNORE INTO {SHADOW_TABLE}
            (symbol,strategy,direction,bar_ts,engine_version,release_version,score_features,confidence,reason,
             entry,stop_loss,tp1,tp2,tp3,created_at,expires_at,tracking_stop,lifecycle_version)
            SELECT ?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?
            WHERE (SELECT COUNT(*) FROM {SHADOW_TABLE} WHERE engine_version=? AND is_active=1) < ?
            AND (SELECT COUNT(*) FROM {SHADOW_TABLE} WHERE engine_version=? AND strategy=? AND is_active=1) < ?
            AND NOT EXISTS (SELECT 1 FROM {SHADOW_TABLE} WHERE engine_version=? AND symbol=? AND strategy=? AND direction=? AND is_active=1)""",
            (c['symbol'],c['strategy'],c['direction'],int(c['bar_ts']),ENGINE_VERSION,RELEASE_VERSION,
             feature_snapshot(c),c['confidence'],c['reason'],c['entry'],c['stop_loss'],c['take_profit1'],
             c['take_profit2'],c['take_profit3'],now.isoformat(),(now+timedelta(hours=SIGNAL_TTL_HOURS)).isoformat(),
             c['stop_loss'],LIFECYCLE_VERSION,ENGINE_VERSION,SHADOW_MAX_ACTIVE,ENGINE_VERSION,c['strategy'],SHADOW_MAX_PER_STRATEGY,ENGINE_VERSION,c['symbol'],c['strategy'],c['direction']))
        _outcome(_candidate_outcomes,'shadow saved' if n else 'shadow skipped (cap/duplicate/db)')
        return bool(n)
    except Exception as e:
        log_error('shadow_record',e)
        return False


def shadow_step():
    rows=db_all(f'SELECT * FROM {SHADOW_TABLE} WHERE engine_version=? AND is_active=1 ORDER BY id',
                (ENGINE_VERSION,),strict=True)
    now_ms=int(time.time()*1000)
    cached={}
    for s in rows:
        try:
            sym=s['symbol']
            if sym not in cached:
                cached[sym]=tracking_ws.get_klines(sym,'1m',WS_HISTORY_LIMIT,contiguous=False)
            state=advance_signal(s,cached[sym],now_ms)
            if state is not None:
                result=state['result']
                closed=datetime.fromtimestamp(state['closed_ms']/1000,MSK_TZ).isoformat() if result else None
                hits=state['hits']
                db_run(f"""UPDATE {SHADOW_TABLE} SET last_processed_ms=?,realized_pnl=?,tracking_stop=?,
                       last_market_price=?,hit_tp1=?,hit_tp2=?,hit_tp3=?,last_notified_tp=?,
                       is_active=?,result=?,closed_at=?,pnl_pct=?
                       WHERE id=? AND is_active=1 AND COALESCE(last_processed_ms,0)=?""",
                       (state['cursor'],state['realized'],state['stop'],state['last_price'],
                        *(int(h) for h in hits),state['last_notified'],0 if result else 1,result,closed,
                        state['realized'] if result else None,s['id'],int(s.get('last_processed_ms') or 0)))
            elif now_ms>_signal_time_ms(s,'expires_at')+120000:
                # Missing WS history: never invent results; exclude from WR/PnL.
                db_run(f"""UPDATE {SHADOW_TABLE} SET is_active=0,result='data_gap',closed_at=?,pnl_pct=NULL
                       WHERE id=? AND is_active=1 AND COALESCE(last_processed_ms,0)=?""",
                       (msk_now().isoformat(),s['id'],int(s.get('last_processed_ms') or 0)))
        except Exception as e:
            log_error('shadow_tracking',f"id={s.get('id')}: {e}")


_shadow_queue=deque(maxlen=64)
_shadow_queue_lock=threading.Lock()


def queue_shadow(c):
    # Disable new experimental observations without deleting history.
    if not SHADOW_TRACKING_ENABLED:return
    # Scanners must not wait for shadow database I/O.
    with _shadow_queue_lock:
        dropped=len(_shadow_queue)==_shadow_queue.maxlen
        _shadow_queue.append(dict(c))
    if dropped:
        _outcome(_candidate_outcomes,'shadow queue overflow')


def drain_shadow_queue():
    with _shadow_queue_lock:
        batch=[_shadow_queue.popleft() for _ in range(min(4,len(_shadow_queue)))]
    for c in batch:
        try:
            record_shadow(c)
        except Exception as e:
            log_error('shadow_queue',e)


def shadow_loop():
    next_track=0
    while not _stop_event.is_set():
        try:
            if time.monotonic()>=next_track:
                shadow_step()
                next_track=time.monotonic()+180
            drain_shadow_queue()
        except Exception as e:
            log_error('shadow_loop',e)
            next_track=time.monotonic()+30
        _stop_event.wait(1)


def _notify_tracking_events(s,state):
    # Final notice uses the durable DB outbox, enriched with all attained TPs.
    # Do not send redundant partial notices after a final close.
    if state['result']:
        return
    if state['events']:
        level,price,pnl,_=max(state['events'],key=lambda ev:ev[3])
        _notify_partial(int(s['id']),s['symbol'],s['direction'],level,price,pnl)


def check_partial_tps():
    # Совместимость с диагностикой. Единственный обработчик предотвращает гонку.
    close_signals_by_klines()


# ==================== PERSISTENT FINAL NOTIFICATIONS ====================
CLOSE_NOTIFY_MAX_ATTEMPTS=12


def init_close_outbox():
    db.execute("""CREATE TABLE IF NOT EXISTS close_delivery_v1593 (
        signal_id INTEGER NOT NULL,user_id INTEGER NOT NULL,
        status TEXT NOT NULL DEFAULT 'pending', attempts INTEGER NOT NULL DEFAULT 0,
        next_try INTEGER NOT NULL DEFAULT 0, created_at INTEGER NOT NULL,
        last_error TEXT NOT NULL DEFAULT '',
        PRIMARY KEY(signal_id,user_id))""",strict=True)
    db.execute("""CREATE INDEX IF NOT EXISTS idx_close_delivery_v1593_pending
        ON close_delivery_v1593(status,next_try)""",strict=True)
    # Atomic with confirmed lifecycle closure. No replay of historical closures.
    db.execute("""CREATE TRIGGER IF NOT EXISTS tc1593_close_delivery
        AFTER UPDATE OF is_active ON active_signals
        WHEN OLD.is_active=1 AND NEW.is_active=0 AND NEW.lifecycle_version=154
             AND NEW.result IN ('tp3','sl','expired')
        BEGIN
            INSERT OR IGNORE INTO close_delivery_v1593(signal_id,user_id,created_at)
            SELECT DISTINCT NEW.id,s.user_id,CAST(strftime('%s','now') AS INTEGER)
            FROM sent_signals s WHERE s.signal_id=NEW.id AND s.user_id IS NOT NULL
                AND NOT EXISTS (SELECT 1 FROM muted_signals m
                                WHERE m.user_id=s.user_id AND m.signal_id=NEW.id);
        END""",strict=True)
    # A rare send/close race: a confirmed recipient registered just after the
    # closing transaction still gets the final notice. Not a history backfill.
    db.execute("""CREATE TRIGGER IF NOT EXISTS tc1593_close_late_receipt
        AFTER INSERT ON sent_signals
        WHEN EXISTS (SELECT 1 FROM active_signals a WHERE a.id=NEW.signal_id
            AND a.is_active=0 AND a.lifecycle_version=154 AND a.result IN ('tp3','sl','expired')
            AND julianday(a.closed_at)>=julianday('now','-1 day')
            AND NOT EXISTS (SELECT 1 FROM muted_signals m WHERE m.signal_id=a.id AND m.user_id=NEW.user_id))
        BEGIN
            INSERT OR IGNORE INTO close_delivery_v1593(signal_id,user_id,created_at)
            VALUES (NEW.signal_id,NEW.user_id,CAST(strftime('%s','now') AS INTEGER));
        END""",strict=True)


def init_partial_outbox():
    db.execute(f"""CREATE TABLE IF NOT EXISTS {PARTIAL_OUTBOX}(
        signal_id INTEGER NOT NULL,user_id INTEGER NOT NULL,phase INTEGER NOT NULL,
        status TEXT NOT NULL DEFAULT 'pending',attempts INTEGER NOT NULL DEFAULT 0,
        next_try INTEGER NOT NULL DEFAULT 0,created_at INTEGER NOT NULL,
        last_error TEXT NOT NULL DEFAULT '',PRIMARY KEY(signal_id,user_id,phase))""",strict=True)
    db.execute(f"CREATE INDEX IF NOT EXISTS idx_tc1701_partial_due ON {PARTIAL_OUTBOX}(status,next_try)",strict=True)
    db.execute(f"""CREATE TRIGGER IF NOT EXISTS tc1701_partial_delivery AFTER UPDATE OF hit_tp1,hit_tp2 ON active_signals
        WHEN NEW.is_active=1 AND NEW.lifecycle_version=154 AND
        ((NEW.hit_tp2=1 AND coalesce(OLD.hit_tp2,0)=0) OR (NEW.hit_tp1=1 AND coalesce(OLD.hit_tp1,0)=0))
        BEGIN INSERT OR IGNORE INTO {PARTIAL_OUTBOX}(signal_id,user_id,phase,created_at)
        SELECT NEW.id,r.user_id,CASE WHEN NEW.hit_tp2=1 THEN 2 ELSE 1 END,CAST(strftime('%s','now') AS INTEGER)
        FROM sent_signals r WHERE r.signal_id=NEW.id AND r.user_id IS NOT NULL
          AND NOT EXISTS(SELECT 1 FROM muted_signals m WHERE m.user_id=r.user_id AND m.signal_id=NEW.id); END""",strict=True)
    # A late receipt of an already reached TP needs the current state, not stale TP1.
    db.execute(f"""CREATE TRIGGER IF NOT EXISTS tc1701_partial_late_receipt AFTER INSERT ON sent_signals
        WHEN EXISTS(SELECT 1 FROM active_signals a WHERE a.id=NEW.signal_id AND a.is_active=1
          AND a.lifecycle_version=154 AND a.hit_tp1=1)
        BEGIN INSERT OR IGNORE INTO {PARTIAL_OUTBOX}(signal_id,user_id,phase,created_at)
        SELECT a.id,NEW.user_id,CASE WHEN a.hit_tp2=1 THEN 2 ELSE 1 END,CAST(strftime('%s','now') AS INTEGER)
        FROM active_signals a WHERE a.id=NEW.signal_id AND a.is_active=1 AND NOT EXISTS
          (SELECT 1 FROM muted_signals m WHERE m.user_id=NEW.user_id AND m.signal_id=a.id); END""",strict=True)
    # Cancelled by administrator: notify recipients but do NOT include in trading PnL.
    db.execute("""CREATE TRIGGER IF NOT EXISTS tc1701_cancel_notice AFTER UPDATE OF is_active ON active_signals
        WHEN OLD.is_active=1 AND NEW.is_active=0 AND NEW.result='cancelled'
        BEGIN INSERT OR IGNORE INTO close_delivery_v1593(signal_id,user_id,created_at)
        SELECT NEW.id,r.user_id,CAST(strftime('%s','now') AS INTEGER) FROM sent_signals r
        WHERE r.signal_id=NEW.id AND NOT EXISTS(SELECT 1 FROM muted_signals m WHERE m.signal_id=NEW.id AND m.user_id=r.user_id); END""",strict=True)
    db.execute("""CREATE TRIGGER IF NOT EXISTS tc1701_cancel_late_receipt AFTER INSERT ON sent_signals
        WHEN EXISTS(SELECT 1 FROM active_signals a WHERE a.id=NEW.signal_id AND a.is_active=0
          AND a.result='cancelled' AND julianday(a.closed_at)>=julianday('now','-1 day'))
        BEGIN INSERT OR IGNORE INTO close_delivery_v1593(signal_id,user_id,created_at)
        SELECT NEW.signal_id,NEW.user_id,CAST(strftime('%s','now') AS INTEGER)
        WHERE NOT EXISTS(SELECT 1 FROM muted_signals m WHERE m.signal_id=NEW.signal_id AND m.user_id=NEW.user_id); END""",strict=True)


def partial_notice(s,phase):
    direction='ЛОНГ' if s['direction']=='LONG' else 'ШОРТ'
    fmt=lambda v:html.escape(ChartGenerator._fmt(v,s['symbol'])) if _safe_num(v,0)>0 else 'н/д'
    pnl=_safe_num(s.get('realized_pnl'))
    return (f"🟢 <b>#{html.escape(str(s['symbol']))} {direction} · TP{phase} ✅</b>\n"
        f"🎯 Следующая цель TP{phase+1}: <code>{fmt(s.get(f'tp{phase+1}'))}</code>\n"
        f"🛑 Стоп: <code>{fmt(s.get('tracking_stop'))}</code>\n"
        f"Модель: {40 if phase==1 else 75}% закрыто · фикс. PnL "
        +(f"{pnl:+.2f}%" if pnl is not None else 'н/д')+' (до расходов)')


def delivery_uncertain_prefix(state):
    return '⚠️ Начальная доставка не подтверждена; это сопровождение на случай, если вы получили сигнал.\n' if state=='uncertain' else ''


def deliver_partial_batch(limit=20):
    if _stop_event.is_set() or _tg_pause_active():return 0
    rows=db_all(f"""SELECT signal_id,user_id,phase FROM {PARTIAL_OUTBOX}
        WHERE status='pending' AND next_try<=? ORDER BY next_try,signal_id,phase LIMIT ?""",(int(time.time()),max(1,min(50,int(limit)))),strict=True)
    handled=0
    for q in rows:
        if _stop_event.is_set() or _tg_pause_active():break
        sid,uid,phase=(int(q[k]) for k in ('signal_id','user_id','phase'));n=int(time.time())
        claim=db_one(f"""UPDATE {PARTIAL_OUTBOX} SET attempts=attempts+1,next_try=?
            WHERE signal_id=? AND user_id=? AND phase=? AND status='pending' AND next_try<=? RETURNING attempts""",
            (n+120,sid,uid,phase,n),strict=True)
        if not claim:continue
        attempt=int(claim['attempts']);status='pending';reason='';retry=n
        a=db_one("""SELECT a.*,(SELECT delivery_state FROM sent_signals r WHERE r.signal_id=a.id AND r.user_id=? ORDER BY CASE delivery_state WHEN 'confirmed' THEN 0 ELSE 1 END LIMIT 1) AS delivery_state,
          EXISTS(SELECT 1 FROM muted_signals m WHERE m.signal_id=a.id AND m.user_id=?) AS muted
          FROM active_signals a WHERE a.id=?""",(uid,uid,sid),strict=True)
        current=2 if a and a.get('hit_tp2') else 1 if a and a.get('hit_tp1') else 0
        if not a or a.get('is_active')!=1 or a.get('muted') or current!=phase:
            status,reason='skipped','closed, muted or superseded'
        elif attempt>CLOSE_NOTIFY_MAX_ATTEMPTS:status,reason='failed','retry limit'
        else:
            interval={'5m':'5','15m':'15','1h':'60','4h':'240'}.get(STRATEGY_TF.get(a.get('strategy')),'15')
            kb={'inline_keyboard':[[{'text':'📊 TradingView','url':f'https://www.tradingview.com/chart/?symbol={EXCHANGE_NAME}:{a["symbol"]}{TV_SUFFIX}&interval={interval}'},{'text':'🔕 Без обновлений','callback_data':f'close_{sid}'}]]}
            receipt={};ack=tg_send(uid,delivery_uncertain_prefix(a.get('delivery_state'))+partial_notice(a,phase),kb,receipt=receipt)
            if ack is not None:status='sent'
            elif receipt.get('status') in (400,403):status,reason='failed' if receipt['status']==400 else 'blocked',f"Telegram {receipt['status']}"
            elif attempt>=CLOSE_NOTIFY_MAX_ATTEMPTS:status,reason='failed','retry limit'
            else:
                reason=str(receipt.get('reason') or receipt.get('status') or 'uncertain_delivery')[:100]
                retry=n+max(min(3600,30*2**min(10,attempt-1)),int(receipt.get('retry_after') or 0))
        db.execute(f"UPDATE {PARTIAL_OUTBOX} SET status=?,next_try=?,last_error=? WHERE signal_id=? AND user_id=? AND phase=? AND attempts=? AND status='pending'",
                   (status,retry,reason,sid,uid,phase,attempt),strict=True)
        handled+=1
    return handled


def close_notice_text(s):
    if s.get('result')=='cancelled':
        return f"⚪ <b>#{html.escape(str(s.get('symbol') or '?'))} · СИГНАЛ СНЯТ АДМИНИСТРАТОРОМ</b>\nСопровождение прекращено. Результат сделки не рассчитан."
    pnl=_safe_num(s.get('pnl_pct'))
    emoji='🟢' if pnl is not None and pnl>1e-8 else '🔴' if pnl is not None and pnl<-1e-8 else '⚪'
    label=f'{pnl:+.2f}%' if pnl is not None else 'н/д'
    sym=html.escape(str(s.get('symbol') or '?')[:35])
    d='ЛОНГ' if s.get('direction')=='LONG' else 'ШОРТ'
    reached=max([0]+[i for i in (1,2,3) if s.get(f'hit_tp{i}')==1])
    result=signal_result_label(s.get('result'),s)
    detail=(f' · TP{reached} ✅' if reached and s.get('result') not in ('tp3','sl') else '')
    return (f"{emoji} <b>#{sym} {d} · СИГНАЛ ЗАКРЫТ</b>\n"
            f"{result}{detail}\n"
            f"Итог (модель): <b>{label}</b> · до расходов")


def deliver_close_batch(limit=20):
    if _stop_event.is_set() or _tg_pause_active():
        return 0
    now=int(time.time())
    rows=db_all("""SELECT q.signal_id,q.user_id,a.id,a.symbol,a.direction,a.result,
        a.pnl_pct,a.entry,a.close_price,a.closed_at,a.hit_tp1,a.hit_tp2,a.hit_tp3,
        (SELECT delivery_state FROM sent_signals r WHERE r.signal_id=q.signal_id AND r.user_id=q.user_id ORDER BY CASE delivery_state WHEN 'confirmed' THEN 0 ELSE 1 END LIMIT 1) AS delivery_state,
        EXISTS(SELECT 1 FROM muted_signals m WHERE m.signal_id=q.signal_id AND m.user_id=q.user_id) AS muted
        FROM close_delivery_v1593 q JOIN active_signals a ON a.id=q.signal_id
        WHERE q.status='pending' AND q.next_try<=? ORDER BY q.next_try,q.signal_id,q.user_id LIMIT ?""",
        (now,max(1,min(50,int(limit)))),strict=True)
    handled=0
    for s in rows:
        if _stop_event.is_set() or _tg_pause_active():
            break
        n=int(time.time())
        sid,uid=int(s['signal_id']),int(s['user_id'])
        # Lease avoids two overlapping instances claiming the same notice.
        claim=db_one("""UPDATE close_delivery_v1593 SET attempts=attempts+1,next_try=?
            WHERE signal_id=? AND user_id=? AND status='pending' AND next_try<=?
            RETURNING attempts""",(n+120,sid,uid,n),strict=True)
        if not claim:
            continue
        attempt=int(claim['attempts'])
        status='pending'
        reason=''
        retry_at=n
        if s.get('muted'):
            status,reason='skipped','muted'
        elif attempt>CLOSE_NOTIFY_MAX_ATTEMPTS:
            status,reason='failed','retry limit'
        else:
            receipt={}
            delivered=tg_send(uid,delivery_uncertain_prefix(s.get('delivery_state'))+close_notice_text(s),receipt=receipt)
            http=receipt.get('status')
            if delivered is not None:
                status='sent'
            elif http==403:
                status,reason='blocked','Telegram 403'
            elif http==400:
                status,reason='failed','Telegram 400'
            else:
                reason=f'Telegram {http}' if http else str(receipt.get('reason') or 'uncertain_delivery')[:100]
                if attempt>=CLOSE_NOTIFY_MAX_ATTEMPTS:
                    status='failed'
                else:
                    retry_at=n+max(min(3600,30*2**min(10,attempt-1)),int(receipt.get('retry_after') or 0))
        changed=db_run("""UPDATE close_delivery_v1593 SET status=?,next_try=?,last_error=?
            WHERE signal_id=? AND user_id=? AND status='pending' AND attempts=?""",
            (status,retry_at,reason,sid,uid,attempt))
        if changed is None:
            log_error('close_delivery',f'Не сохранён итог уведомления {sid}/{uid}; повтор после аренды.')
        handled+=1
        if _stop_event.wait(.05):
            break
    return handled


def close_delivery_loop():
    while not _stop_event.is_set():
        try:
            n=deliver_close_batch()
            n+=deliver_partial_batch()
        except Exception as e:
            log_error('close_delivery',e)
            n=0
        _stop_event.wait(2 if n>=20 else 20)


def cmd_close_delivery(chat_id):
    if chat_id not in ADMIN_IDS:
        return
    try:
        rows=db_all("SELECT status,COUNT(*) AS n FROM close_delivery_v1593 GROUP BY status",strict=True)
        counts={r['status']:int(r['n']) for r in rows}
        msg=("<b>📬 УВЕДОМЛЕНИЯ О ЗАКРЫТИИ</b>\n"
             f"Доставлено: {counts.get('sent',0)}\n"
             f"Ожидают/повтор: {counts.get('pending',0)}\n"
             f"Блокировка: {counts.get('blocked',0)} | ошибка: {counts.get('failed',0)}\n"
             f"Отключены: {counts.get('skipped',0)}\n"
             "Счётчики с установки v15.9.3 (хранение 30 дней).")
        tg_send(chat_id,msg,main_menu(True))
    except Exception as e:
        log_error('close_delivery_stats',e)
        tg_send(chat_id,'⚠️ Не удалось получить статистику уведомлений.')



def _notify_partial(signal_id, symbol, direction, level, price, pnl_partial):
    if level not in ('tp1','tp2'):return
    # Read committed state so queued old TP1 cannot obscure the new TP3 target.
    row=db_one('SELECT * FROM active_signals WHERE id=? AND is_active=1',(signal_id,),strict=True)
    if not row or row.get('lifecycle_version')!=LIFECYCLE_VERSION:return
    phase=2 if row.get('hit_tp2') else 1 if row.get('hit_tp1') else 0
    if level!=f'tp{phase}' or row.get('hit_tp3'):return
    d='ЛОНГ' if direction=='LONG' else 'ШОРТ'
    fmt=lambda v:html.escape(ChartGenerator._fmt(v,symbol)) if _safe_num(v,0)>0 else 'н/д'
    pnl=_safe_num(row.get('realized_pnl'))
    msg=(f"🟢 <b>#{html.escape(str(symbol))} {d} · TP{phase} ✅</b>\n"
         f"🎯 Следующая цель TP{phase+1}: <code>{fmt(row.get(f'tp{phase+1}'))}</code>\n"
         f"🛑 Стоп: <code>{fmt(row.get('tracking_stop'))}</code>\n"
         f'Модель: {40 if phase==1 else 75}% закрыто · фикс. PnL '+(f'{pnl:+.2f}%' if pnl is not None else 'н/д')+' (до расходов)')
    interval={'5m':'5','15m':'15','1h':'60','4h':'240'}.get(STRATEGY_TF.get(row.get('strategy')),'15')
    users = db_all('SELECT DISTINCT s.user_id FROM sent_signals s WHERE s.signal_id=? '
                   'AND NOT EXISTS (SELECT 1 FROM muted_signals m WHERE m.user_id=s.user_id AND m.signal_id=s.signal_id)',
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
                 'url': f'https://www.tradingview.com/chart/?symbol={EXCHANGE_NAME}:{symbol}{TV_SUFFIX}&interval={interval}'},
                {'text': '🔕 Без обновлений',
                 'callback_data': f'close_{signal_id}'},
            ]]}
            tg_send(int(uid), msg, kb)
            _stop_event.wait(0.04)
        except Exception:
            pass


def _partial_pnl(entry, sl, tp1, tp2, tp3, direction, level):
    hits = {'tp1':1,'tp2':2,'tp3':3}.get(level,0)
    if level == 'sl':
        return _signed_pnl(entry,sl,direction)
    return sum(w*_signed_pnl(entry,p,direction) for w,p in zip(TP_WEIGHTS[:hits],(tp1,tp2,tp3)[:hits]))

# ==================== BROADCAST ====================
def reserve_signal(sig,ttl_hours=None,diagnostics=None):
    def refuse(reason):
        if diagnostics is not None:diagnostics['reason']=reason
        _outcome(_delivery_outcomes,'reserve: '+reason)
        return None
    if not validate_signal_levels(sig) or not is_symbol_enabled(sig.get('symbol','')) or not is_strategy_enabled(sig.get('strategy','')):
        return refuse('validation_or_disabled')
    if not entry_recovery_touch_ready(sig):return refuse('recovery_waiting_touch')
    if is_news_blackout():
        return refuse('news_or_db_guard')
    public_reason=public_news_block_reason(sig['symbol'])
    if public_reason:return refuse(public_reason)
    entry_reason=entry_plan_quality_reason(sig)
    if entry_reason:return refuse(entry_reason)
    if rate_limiter.blocks_live_signals() or not is_strategy_live(sig.get('strategy','')) or sig.get('status')!='eligible' or sig.get('tier') not in ('S','A','B'):
        return refuse('live_guard')
    valid,known=verified_exchange_symbols()
    funding=fetch_funding_ws(sig.get('symbol',''))
    if not known or sig.get('symbol') not in valid:return refuse('symbols_not_fresh')
    if funding is None:return refuse('funding_missing')
    funding_diag={}
    if not funding_delivery_valid(sig,funding_diag):return refuse(funding_diag.get('reason','market_guard'))
    p=get_coin_profile_by_regime(sig['symbol'],sig.get('regime'))
    if weighted_rr(sig) < get_dynamic_min_rr(p) or not score_allowed(sig,p):
        return refuse('rr_or_score_changed')
    if funding*(1 if sig['direction']=='LONG' else -1)>p['funding_max']:
        return refuse('funding_against')
    if not 0<=time.time()*1000-sig.get('decision_ms',0)<=EVENT_FRESH_SEC*1000:
        return refuse('event_expired')
    if not signal_price_valid(sig):
        _reject('price_drift_or_stale',sig['symbol'])
        return refuse('price_drift_or_stale')
    with _broadcast_lock:
        current_news=public_news_snapshot(sig['symbol'])
        if current_news['block']:return refuse('public_news_recheck')
        sig.setdefault('features',{})['public_news']=current_news
        if rate_limiter.blocks_live_signals() or not signal_price_valid(sig) or not 0<=time.time()*1000-sig.get('decision_ms',0)<=EVENT_FRESH_SEC*1000:
            return refuse('live_or_price_recheck')
        if not is_strategy_live(sig.get('strategy','')) or not score_allowed(sig,p) or not quality_delivery_valid(sig):
            return refuse('strategy_or_score_changed')
        if not check_cooldown(sig['symbol'],sig['direction']):
            return refuse('cooldown')
        if not _check_correlation_unlocked(sig['symbol'],sig['direction']):
            return refuse('correlation')
        sid = save_signal(sig,ttl_hours)
        if not sid:
            return refuse('db_not_reserved')
        if sid:
            _outcome(_delivery_outcomes,'reserved')
            set_cooldown(sig['symbol'],sig['direction'])
        return sid


_tradegpt_export=None
_delivery_report_lock=threading.Lock()
_delivery_serial_lock=threading.Lock()
_last_delivery_report={}
_RETRY_GUARDS=frozenset(('quote_missing_or_stale','quote_before_trigger','price_left_entry_zone',
    'price_drift_after_touch','price_invalid_or_stale','event_expired','funding_missing','ticker_ws_missing',
    'price_drift_or_stale','telegram_pause','broadcast_busy','entry_book_outside_tvh',
    'entry_book_drift','entry_spread_wide','liquidity_depth_stale','liquidity_wall_changed'))


def cleanup_unsent_reservation(signal_id,sig):
    # Never authorize retry without a confirmed cancellation of an unsent record.
    try:
        with _broadcast_lock:
            rows=db.execute("""UPDATE active_signals SET is_active=0
                WHERE id=? AND is_active=2 AND NOT EXISTS
                (SELECT 1 FROM sent_signals WHERE signal_id=?) RETURNING id""",
                (signal_id,signal_id),strict=True)
            if not rows or rows[0].get('id')!=signal_id:return False
            rows=db.execute('DELETE FROM cooldowns WHERE symbol=? AND direction=?',
                (sig['symbol'],sig['direction']),strict=True)
            return bool(rows and 'rows_affected' in rows[0])
    except Exception as e:
        log_error('delivery_cleanup',e)
        return False



def _publish_delivery_report(report):
    with _delivery_report_lock:
        _last_delivery_report.clear()
        _last_delivery_report.update(report)
    for k in ('sent','night','quota_or_db','telegram_failed','telegram_blocked','guard_skipped','telegram_pause','activation_failed'):
        n=report.get(k,0)
        if n:
            with _analyze_reject_lock:
                _delivery_outcomes['recipient_'+k]=_delivery_outcomes.get('recipient_'+k,0)+n
    return dict(report)


def broadcast_recipients(requester_id=None):
    if requester_id is None:
        return db_all('SELECT user_id,premium_until,free_today,last_date FROM users WHERE auto_signals=1 ORDER BY last_activity DESC,user_id DESC',strict=True)
    # A manual request is private to the requester, not another auto blast.
    return db_all('SELECT user_id,premium_until,free_today,last_date FROM users WHERE user_id=?',
                  (requester_id,),strict=True)


def broadcast(sig, ttl_hours=None, requester_id=None):
    if not _delivery_serial_lock.acquire(timeout=15):
        _outcome(_delivery_outcomes,'broadcast_busy')
        return {'requester_delivered':False,'reason':'broadcast_busy','sent':0,'send_attempts':0,'retryable':True}
    try:
        return _broadcast_impl(sig,ttl_hours,requester_id)
    finally:
        _delivery_serial_lock.release()


def _broadcast_impl(sig, ttl_hours=None, requester_id=None):
    ttl_hours=SIGNAL_TTL_HOURS
    sig['_ttl']=ttl_hours
    report=dict(symbol=sig.get('symbol','?'),source='manual' if requester_id is not None else 'auto',
                ts=time.time(),selected=0,sent=0,premium_sent=0,free_sent=0,night=0,quota_or_db=0,photo_sent=0,text_sent=0,
                telegram_failed=0,telegram_blocked=0,guard_skipped=0,telegram_pause=0,
                activation_failed=0,uncertain=0,requester_delivered=False,reason='',guard_reason='',send_attempts=0,
                retryable=False,cleanup_confirmed=False)
    def finish(reason=''):
        report['reason']=reason
        return _publish_delivery_report(report)
    if rate_limiter.blocks_live_signals() or SHADOW_ONLY or sig.get('status')!='eligible':
        _outcome(_delivery_outcomes,'broadcast_live_guard')
        return finish('live_guard')
    if not signal_price_valid(sig):
        _reject('price_drift_or_stale',sig['symbol'])
        _outcome(_delivery_outcomes,'broadcast_stale_price')
        report.update(guard_reason='price_invalid_or_stale',retryable=True)
        return finish('stale_price')
    with _depth_cache_lock:
        cached_depth=_depth_cache.get(sig['symbol'])
    depth_usd=cached_depth[0] if cached_depth and time.time()-cached_depth[1]<=DEPTH_CACHE_TTL else None
    if not depth_usd or depth_usd<MIN_DEPTH_USD:
        sig['leverage']=min(sig.get('leverage',5),5)
    reserve_diag={}
    signal_id=reserve_signal(sig,ttl_hours,reserve_diag)
    if not signal_id:
        report['guard_reason']=reserve_diag.get('reason','unknown_reservation')
        report['retryable']=report['guard_reason'] in ('price_drift_or_stale','event_expired','funding_missing','ticker_ws_missing')
        return finish('not_reserved')
    activated=False
    possible_delivery=False
    photo=None;photo_id=None
    refund_confirmed=True
    reason='completed'
    try:
        # Final geometry graph, generated once in memory before recipient guards.
        users=broadcast_recipients(requester_id)
        if users:photo=render_signal_photo(sig)
        report['selected']=len(users)
        if not users:
            reason='no_subscribers'
        else:
            seen=set()
            for index,u in enumerate(users):
                remaining=len(users)-index
                if _tg_pause_active():
                    report['telegram_pause']+=remaining
                    reason='telegram_pause'
                    break
                guard={}
                if not delivery_valid(sig,guard):
                    report['guard_reason']=guard.get('reason','unknown_guard')
                    report['guard_skipped']+=remaining
                    reason='delivery_guard'
                    break
                uid=int(u['user_id'])
                if uid in seen:
                    continue
                seen.add(uid)
                try:prem=is_premium(uid,strict=True)
                except Exception:
                    report["quota_or_db"]+=1;continue
                if not prem and is_night_msk():
                    notify_premium_available(uid)
                    report['night']+=1
                    continue
                caption,kb=signal_caption(sig,prem),signal_kb(sig)
                day=msk_now().strftime('%Y-%m-%d')
                if not prem and not try_use_signal(uid):
                    report['quota_or_db']+=1
                    continue
                guard={}
                if not delivery_valid(sig,guard):
                    if not prem:
                        refund_confirmed=refund_signal(uid,day)
                    report['guard_reason']=guard.get('reason','unknown_guard')
                    report['guard_skipped']+=remaining
                    reason='delivery_guard'
                    break
                receipt={}
                # Persist the intent before HTTP; no signal send without an auditable record.
                try:
                    started=begin_dispatch(signal_id,uid)
                except Exception as e:
                    log_error("dispatch_begin",e);started=False
                if not started:
                    if not prem:refund_confirmed=refund_signal(uid,day)
                    report["quota_or_db"]+=1;reason="dispatch_db"
                    break
                # One photo+caption request; no separate unsolicited chart.
                # Never resend on timeout/unknown acknowledgement.
                guard={}
                if not delivery_valid(sig,guard):
                    # No network request was attempted. Fence the intent so startup cannot
                    # confuse this case with an interrupted HTTP send.
                    if not finish_dispatch(signal_id,uid,'rejected','guard before HTTP'):
                        possible_delivery=True
                    if not prem:refund_confirmed=refund_signal(uid,day)
                    report['guard_reason']=guard.get('reason','unknown_guard')
                    report['guard_skipped']+=remaining;reason='delivery_guard'
                    break
                previous_possible=possible_delivery
                possible_delivery=True  # until the response is classified and durably recorded
                report['send_attempts']+=1
                if photo:
                    delivered=tg_photo(uid,photo,caption,kb,photo_id=photo_id,receipt=receipt)
                    if delivered:
                        photo_id=receipt.get('file_id') or photo_id
                        report['photo_sent']+=1
                    # Only explicit rejected photo (HTTP 400) permits a text fallback,
                    # and only after another fresh delivery guard.
                    elif receipt.get('status')==400 and delivery_valid(sig):
                        report['send_attempts']+=1
                        delivered=tg_send(uid,caption,kb,receipt=receipt) is not None
                        if delivered:report['text_sent']+=1
                else:
                    delivered=tg_send(uid,caption,kb,receipt=receipt) is not None
                    if delivered:report['text_sent']+=1
                if not delivered:
                    unknown=uncertain_dispatch(receipt)
                    status='uncertain' if unknown else 'rejected'
                    try:
                        persisted=finish_dispatch(signal_id,uid,status,receipt.get('reason') or receipt.get('status','unknown'))
                    except Exception as e:
                        log_error('dispatch_finish',e);persisted=False
                    possible_delivery=previous_possible or unknown or not persisted
                    if unknown or not persisted:
                        report['uncertain']+=1
                        # Keep possible recipients under lifecycle tracking. Do not send the
                        # entry again, and label their future notices as uncertain.
                        attempt_row=db_one(f'SELECT attempted_at FROM {DISPATCH_TABLE} WHERE signal_id=? AND user_id=?',(signal_id,uid),strict=True)
                        attempted=(attempt_row or {}).get('attempted_at')
                        if not mark_sent(uid,signal_id,'uncertain',attempted):
                            log_error('dispatch',f'Possible recipient {uid}/{signal_id} awaits reconciliation')
                        if not activated:
                            activated=activate_signal(signal_id,ttl_hours,_parse_iso(attempted) or msk_now())
                            if not activated:report['activation_failed']+=1;reason='activation_failed';break
                    elif not prem:
                        refund_signal(uid,day)
                    key='telegram_blocked' if receipt.get('status')==403 else 'telegram_failed'
                    report[key]+=1
                    _stop_event.wait(0.06)
                    continue
                try:
                    finish_dispatch(signal_id,uid,'confirmed','Telegram acknowledged')
                except Exception as e:log_error('dispatch_finish',e)
                report['sent']+=1
                report['premium_sent' if prem else 'free_sent']+=1
                if requester_id==uid:
                    report['requester_delivered']=True
                delivered_at=msk_now()
                if not mark_sent(uid,signal_id):
                    tg_send(uid,'⚠️ Ошибка регистрации получателя; обновления могут быть недоступны.')
                if not activated:
                    activated=activate_signal(signal_id,ttl_hours,delivered_at)
                    if activated and requester_id is None and _tradegpt_export is not None:
                        _tradegpt_export.remember_auto(sig, delivered_at.timestamp())
                    if not activated:
                        log_error('broadcast',f'Не активирован доставленный сигнал {signal_id}')
                        report['activation_failed']+=1
                        reason='activation_failed'
                        break
                _stop_event.wait(0.06)
    except Exception as e:
        log_error('broadcast',e)
        reason='exception'
    finally:
        if not activated:
            if not report['sent'] and not possible_delivery:
                if report['send_attempts']==0:
                    report['cleanup_confirmed']=cleanup_unsent_reservation(signal_id,sig)
                    report['retryable']=bool(report['cleanup_confirmed'] and refund_confirmed and not report['quota_or_db'] and
                        (reason=='telegram_pause' or (reason=='delivery_guard' and report['guard_reason'] in _RETRY_GUARDS)))
                else:
                    # No watch retry after any delivery attempt, even an uncertain timeout.
                    deactivate_signal(signal_id)
                    clear_cooldown(sig['symbol'],sig['direction'])
            else:
                # The Telegram acknowledgement exists; do not lose the delivered
                # signal on a temporary database error. Startup / lifecycle recovery
                # can activate it using its persisted sent_signals receipt.
                log_error('broadcast',f'Сигнал {signal_id} с подтверждённой/возможной доставкой оставлен pending для восстановления')
    _outcome(_delivery_outcomes,'broadcast_delivered' if report['sent'] else 'broadcast_no_recipient')
    if report['uncertain'] and not report['sent'] and reason=='completed':reason='delivery_uncertain'
    logger.info('📤 #%s: доставлено %s/%s; %s; guard=%s attempts=%s retryable=%s',sig['symbol'],report['sent'],report['selected'],reason,report['guard_reason'],report['send_attempts'],report['retryable'])
    return finish(reason)


close_notify_pool = ThreadPoolExecutor(max_workers=4, thread_name_prefix='notify')


# ==================== v15.8: EVENT QUEUE / CANDIDATE JOURNAL ====================
class CandleEventQueue:
    def __init__(self,max_keys=3000):
        self._lock = threading.Lock()
        self.pending = OrderedDict()
        self.last = OrderedDict()
        self.retries = OrderedDict()
        self.max_keys = max_keys
        self.dropped = 0
        self.expired = 0

    def push(self,symbol,tf,closed_ms,force=False):
        if tf not in LIVE_SIGNAL_TFS:
            return False
        key = (symbol,tf)
        with self._lock:
            if int(closed_ms) <= self.last.get(key,-1) and not force:
                return False
            if int(closed_ms)>self.last.get(key,-1):
                self.retries.pop(key,None)
            self.last[key] = max(int(closed_ms),self.last.get(key,-1))
            self.last.move_to_end(key)
            while len(self.last)>self.max_keys*2:
                self.last.popitem(last=False)
            old = self.pending.get(key,(-1,False))
            self.pending[key] = (max(int(closed_ms),old[0]),bool(force or old[1]))
            while len(self.pending)>self.max_keys:
                self.pending.popitem(last=False)
                self.dropped+=1
            return True

    def defer(self,symbol,events):
        # Only transient pre-analysis failure, max 2 retries per event; no REST and no forced duplicates.
        if not events:
            return set()
        scheduled=set()
        now=int(time.time()*1000)
        with self._lock:
            for tf,(stamp,force) in events.items():
                key=(symbol,tf)
                if force or not 0<=now-stamp<SELECTION_COLLECT_SEC*1000 or self.last.get(key)!=stamp:
                    continue
                old=self.retries.get(key)
                count=old[1] if old and old[0]==stamp else 0
                if count>=2 or (old and old[2] is not None):
                    continue
                # Второй повтор не тратим сразу вслед за первым, даём реальному
                # WS-обновлению время прийти. Максимум два, тот же срок события.
                delay=3 if count==0 else 10
                if now+delay*1000-stamp>=SELECTION_COLLECT_SEC*1000:
                    continue
                self.retries[key]=(stamp,count+1,time.monotonic()+delay)
                scheduled.add(tf)
                self.retries.move_to_end(key)
                while len(self.retries)>self.max_keys:
                    self.retries.popitem(last=False)
        return scheduled

    def drain(self,limit=EVENT_BATCH):
        result={}
        now=int(time.time()*1000)
        mono=time.monotonic()
        with self._lock:
            for key,(stamp,count,due) in list(self.retries.items()):
                if self.last.get(key)!=stamp or not 0<=now-stamp<SELECTION_COLLECT_SEC*1000:
                    self.retries.pop(key,None)
                elif due is not None and mono>=due:
                    if key not in self.pending and len(self.pending)<self.max_keys:
                        self.pending[key]=(stamp,False)
                        self.retries[key]=(stamp,count,None)
            # Late events cannot compete; do not make newer symbols wait behind them.
            for (sym,tf),(ts,force) in list(self.pending.items()):
                if not 0<=now-ts<SELECTION_COLLECT_SEC*1000:
                    self.pending.pop((sym,tf),None)
                    self.expired+=1
                    continue
                if sym not in result and len(result)>=limit:
                    continue
                self.pending.pop((sym,tf),None)
                result.setdefault(sym,{})[tf]=(ts,force)
        return result

    def status(self):
        with self._lock:
            return len(self.pending),self.dropped


candle_events = CandleEventQueue()
_journal = deque()
_journal_lock = threading.Lock()
_journal_dropped = 0
_journal_flushed = 0
_broadcast_pending = OrderedDict()
_broadcast_pending_lock = threading.Lock()


def record_candidate(c):
    global _journal_dropped
    features = dict(c.get('features',{}),analysis_release=RELEASE_VERSION)
    row = (str(c.get('symbol','')),str(c.get('strategy','')),str(c.get('direction','')),
           int(c.get('bar_ts',0)),str(c.get('_tf','')),msk_now().isoformat(),
           _safe_num(c.get('confidence')) if c.get('tier') in ('S','A','B','C') else None,
           c.get('tier','—'),_safe_num(c.get('rr_ratio')) if c.get('features') else _safe_num(c.get('rr_ratio')),str(c.get('status','rejected')),
           str(c.get('reason',''))[:180],*(_safe_num(c.get(k)) for k in ('entry','stop_loss','take_profit1','take_profit2','take_profit3')),
           json.dumps(features,ensure_ascii=False,allow_nan=False))
    with _journal_lock:
        if len(_journal)>=JOURNAL_MAX:
            _journal.popleft()
            _journal_dropped+=1
        _journal.append(row)


def flush_candidates():
    global _journal_flushed,_journal_dropped
    with _journal_lock:
        batch = [_journal.popleft() for _ in range(min(25,len(_journal)))]
    if not batch:
        return 0
    sql = f'INSERT OR IGNORE INTO {JOURNAL_TABLE}(symbol,strategy,direction,bar_ts,timeframe,observed_at,score,tier,rr,status,reason,entry,stop_loss,tp1,tp2,tp3,features) VALUES '
    sql += ','.join(['('+','.join(['?']*17)+')']*len(batch))
    # Replace transient OI pending result with a final evaluation of the same bar.
    sql += f" ON CONFLICT(symbol,strategy,direction,bar_ts) DO UPDATE SET observed_at=excluded.observed_at,score=excluded.score,tier=excluded.tier,rr=excluded.rr,status=excluded.status,reason=excluded.reason,entry=excluded.entry,stop_loss=excluded.stop_loss,tp1=excluded.tp1,tp2=excluded.tp2,tp3=excluded.tp3,features=excluded.features WHERE {JOURNAL_TABLE}.reason IN ('quality_oi_pending','early_cvd_missing','ticker_ws_missing','funding_missing','breakout_single_spike','watch_cvd_missing','watch_oi_missing')"

    try:
        n = db_run(sql,tuple(v for row in batch for v in row))
    except Exception as e:
        log_error('candidate_journal',e)
        n = None
    with _journal_lock:
        if n is None:
            for row in reversed(batch):
                if len(_journal)<JOURNAL_MAX:
                    _journal.appendleft(row)
                else:
                    _journal_dropped += 1
        else:
            _journal_flushed += int(n)
    return n


def candidate_journal_loop():
    delay=1
    while not _stop_event.is_set():
        try:
            n=flush_candidates()
            delay=min(60,delay*2) if n is None else 1
        except Exception as e:
            log_error('candidate_journal_loop',e)
            delay=min(60,delay*2)
        _stop_event.wait(delay)


# ==================== TOP-1 SELECTION ====================
_selection_counts={}
_selection_last={}
_gate_rejections=deque(maxlen=7)

def _selection_count(reason,n=1):
    with _broadcast_pending_lock:
        _selection_counts[reason]=_selection_counts.get(reason,0)+n

def selection_status():
    with _broadcast_pending_lock:
        return dict(pending=len(_broadcast_pending),counts=dict(_selection_counts),last=dict(_selection_last))

# ==================== STRATEGY-SPECIFIC DIRECTION ====================
DIRECTION_RULES={
    'breakout':'Пробой 5m с объёмом на пробое, закрытый ретест и удержание зоны',
    'bounce':'Касание границы диапазона, возврат, последующий пробой локальной структуры',
    'trend':'Откат к EMA20 на 1h и возобновление движения',
    'meme_momentum':'Пробой 9 свечей с объёмом и сильным закрытием',
    'pump_dump':'Остановка импульса и пробой локального уровня возврата',
    'range_trade':'Отбой от внешней четверти диапазона к центру',
    'vwap_reversion':'Сокращение отклонения от VWAP20 и движение к средней',
    'liquidity_sweep':'Вынос за диапазон и возврат со сломом локальной структуры',
    'bos_choch':'Закрытие за экстремумом 20 свечей с объёмом',
    'orderblock_fvg':'Касание пересечения OB и FVG и выход из зоны',
    'squeeze_breakout':'Сжатие Bollinger, выход с объёмом, отдельный закрытый ретест',
    'oi_divergence':'Разворот импульса за экстремумом свечи при росте OI',
    'breakout_1h':'Ретест 1h после пробоя 20 свечей в сторону 4h',
    'sweep_1h':'Вынос уровня 1h и возврат с объёмом в сторону 4h',
    'breakout_4h':'Закрепление 4h над или под уровнем после ретеста',
    'trend_4h':'Иерархия EMA20/50 и возврат за EMA20 на 4h',
    'meme_reversal':'Слом после пампа или дампа либо отбой с подтверждённым потоком',
    'smart_money':'Снятие ликвидности, CHOCH и ретест внутри FVG',
    'early_impulse':'Давление внутри диапазона и согласованный CVD трёх свечей',
}
DIRECTION_MODES=('guarded','individual','legacy')
if set(DIRECTION_RULES)!=set(STRATEGY_TF):raise RuntimeError('Incomplete strategy direction configuration')


def direction_mode(name):
    with _dynamic_settings_lock:
        return _dynamic_settings.get('direction_modes',{}).get(name,'guarded')


def set_direction_mode(name,mode):
    if name not in STRATEGY_TF or mode not in DIRECTION_MODES:return False
    with _dynamic_settings_lock:
        data={k:sorted(v) if isinstance(v,set) else v for k,v in _dynamic_settings.items()}
        updated=dict(data.get('direction_modes',{}))
        if mode=='guarded':updated.pop(name,None)
        else:updated[name]=mode
        data['direction_modes']=updated
        if db_run("INSERT OR REPLACE INTO settings (key,value) VALUES ('dynamic_v154',?)",
                  (json.dumps(data,ensure_ascii=False),)) is None:return False
        _dynamic_settings['direction_modes']=updated
    return True


def direction_bars(frame,tf,end):
    # The origin and the recheck each use a contiguous, closed window.
    if tf not in INTERVAL_MS or len(frame)<50:return False
    step=INTERVAL_MS[tf]
    if 'closed' in frame and not frame['closed'].eq(True).all():return False
    ts=frame['timestamp'].to_numpy(dtype=float)
    if not np.isfinite(ts).all() or ts[-1]+step!=end or end%step or not (np.diff(ts)==step).all():return False
    o,h,l,c,v=(frame[k].to_numpy(dtype=float) for k in ('open','high','low','close','volume'))
    return bool(all(np.isfinite(a).all() for a in (o,h,l,c,v)) and (l>0).all() and (v>=0).all()
                and (l<=np.minimum(o,c)).all() and (h>=np.maximum(o,c)).all() and h[-1]>l[-1])


def range_turn_evidence(frame,direction,av):
    if len(frame)<41 or av<=0:return None
    sign=1 if direction=='LONG' else -1
    front,back=('high','low') if sign==1 else ('low','high')
    last=frame.iloc[-1];previous=frame.iloc[-2]
    floor=min(sign*frame[back].iloc[-41:-2]);top=max(sign*frame[front].iloc[-41:-2])
    width=top-floor;close=sign*float(last['close']);ob=sign*float(last['open'])
    span=float(last['high']-last['low'])
    swing=min(sign*float(last[back]),sign*float(previous[back]))
    if (width<=0 or span<=0 or not floor<close<floor+.25*width
            or not -.5*av<=swing-floor<=.35*av
            or close<=ob or close<=sign*float(previous['close'])
            or (close-sign*float(last[back]))/span<.55):return None
    return dict(level=float(sign*floor),opposite=float(sign*top),swing=float(sign*swing))


def vwap_return_evidence(frame,direction,av):
    if len(frame)<21 or av<=0:return None
    sign=1 if direction=='LONG' else -1
    v=frame['volume'];typical=(frame['high']+frame['low']+frame['close'])/3
    levels=(typical*v).rolling(20).sum()/v.rolling(20).sum()
    level=_safe_num(levels.iloc[-1]);old=_safe_num(levels.iloc[-2])
    if level is None or old is None or min(level,old)<=0:return None
    last=frame.iloc[-1];previous=frame.iloc[-2]
    distance=sign*(level-float(last['close']))
    earlier=sign*(old-float(previous['close']))
    span=float(last['high']-last['low'])
    if (span<=0 or not earlier>distance>0 or earlier-distance<=.04*av
            or sign*float(last['close']-previous['close'])<=.04*av
            or sign*float(last['close']-last['open'])<=0
            or sign*(float(last['close'])-float(last['low' if sign==1 else 'high']))/span<.55):return None
    return dict(level=level,shrink=earlier-distance)


def direction_pattern(sig,frame,av):
    """Directional coordinates: increasing values always favour the setup.
    Store levels in real market prices, never signed prices or future closes.
    """
    st=sig['strategy']; tf=sig['_tf']; side=sig['direction']; f=sig['features']
    if (side not in ('LONG','SHORT') or STRATEGY_TF.get(st)!=tf or not math.isfinite(av)
            or av<=0 or not direction_bars(frame,tf,sig['decision_ms'])):
        return dict(ok=False,reason='invalid_data')
    sign=1 if side=='LONG' else -1
    o,h,l,c,v=(frame[k].to_numpy(dtype=float) for k in ('open','high','low','close','volume'))
    front,back=(h,l) if sign==1 else (-l,-h)
    op=sign*o; x=sign*c; last=float(x[-1])
    body=last-op[-1]; push=last-x[-2]
    strength=(last-back[-1])/max(float(front[-1]-back[-1]),1e-12)
    vol=_safe_num(f.get('volume_ratio'),0.)
    flags=f.get('quality_flags',{})
    want='БЫЧИЙ' if sign==1 else 'МЕДВЕЖИЙ'
    above=flags.get('trend_4h')==want
    result=dict(ok=False,reason='no_pattern',atr=float(av),body_atr=round(float(body/av),4),
                placement=round(float(strength),4),volume_ratio=vol)
    def finish(check,why,level,limit,extra=False,ceiling=None):
        # A directional alternative requires stronger evidence than a basic pass.
        nums=[level,limit]+([] if ceiling is None else [ceiling])
        if not all(math.isfinite(a) and sign*a>0 for a in nums):
            return dict(ok=False,reason='invalid_level')
        ok=bool(check and last>limit and (ceiling is None or last<ceiling))
        result.update(ok=ok,reason='ok' if ok else why,level=float(sign*level),
                      invalidate=float(sign*limit),strong=bool(ok and extra))
        if ceiling is not None:result['ceiling']=float(sign*ceiling)
        return result

    if st=='breakout':
        frozen=f.get('breakout_retest')
        if isinstance(frozen,dict):
            level=sign*float(frozen['level'])
            return finish(breakout_frozen_check(sig,frame) is None,'break_retest_lost',level,level,
                          sign*(float(sig['entry'])-float(frozen['level']))<=.60*float(frozen['ref']))
        level=max(front[-20:-2])
        return finish(x[-2]>level and last>level and body>0 and strength>=.55,
                      'break_hold',level,level-.12*av,
                      back[-1]<=level+.25*av and back[-1]>=level-.45*av and last-level>=.12*av and vol>=1.2)
    if st=='bounce':
        frozen=f.get('bounce_structure')
        if not isinstance(frozen,dict) or frozen.get('kind')!='bounce':return dict(ok=False,reason='bounce_structure_missing')
        trigger=sign*float(frozen['trigger'])
        return finish(bounce_frozen_check(sig,frame) is None,'bounce_trigger_lost',trigger,trigger,
                      sign*(float(sig['entry'])-float(frozen['trigger']))<=.60*float(frozen['ref']))
    if st=='trend':
        e20=sign*ema(frame['close'],20).to_numpy(dtype=float)
        level=e20[-1]
        return finish(detect_trend(frame['close'])==want and trend_resume_evidence(frame,side,av) and (back[-3:]-e20[-3:]).min()<=.4*av
                      and last>level and body>0 and push>0 and e20[-1]>e20[-3],
                      'ema_resume',level,level-.2*av,last>front[-2] and strength>=.65)
    if st=='meme_momentum':
        level=max(front[-10:-1])
        return finish(last>level and body>0 and strength>=.65 and vol>=1.2,
                      'meme_drive',level,level-.08*av,vol>=2. and body>=.55*av and strength>=.8)
    if st in ('meme_reversal','pump_dump'):
        setup=f.get('meme_reversal',{})
        if meme_reversal_failure(st,side,f,flags):return dict(ok=False,reason='bad_impulse')
        level=sign*float(setup['trigger']); extreme=sign*float(setup['extreme'])
        prior=sign*float(setup['origin'])
        structure=setup.get('pattern')=='structure_break'
        crossed=x[-2]<=level<last and extreme<level<prior and body>0 and strength>=.65
        if st=='pump_dump':
            return finish(crossed and structure and setup['post_bars']>=2 and push>0,
                          'post_impulse',level,level-.12*av,setup['confirm_volume']>=1.3 and body>=.35*av)
        return finish(crossed and (structure or f.get('cvd')=='aligned') and setup['post_bars']<=5,
                      'meme_turn',level,level-.1*av,structure and setup['confirm_volume']>=1.25)
    if st=='range_trade':
        floor=min(back[-41:-2]); top=max(front[-41:-2]); width=top-floor
        return finish(range_turn_evidence(frame,side,av) is not None,
                      'range_return',floor,floor,last>front[-2] and back[-1]<=floor+.12*width,ceiling=floor+.5*width)
    if st=='vwap_reversion':
        typical=(h+l+c)/3
        def vwap(offset):
            w=v[offset-20:offset]; total=w.sum()
            if total<=0:return math.nan
            return sign*float((w*typical[offset-20:offset]).sum()/total)
        level=vwap(len(v)); old=vwap(len(v)-1)
        shrink=(old-x[-2])-(level-last)
        result['distance_reduction_atr']=round(float(shrink/av),4) if math.isfinite(shrink) else None
        return finish(vwap_return_evidence(frame,side,av) is not None,
                      'vwap_not_returning',level,min(back[-2:]),last>front[-2] and strength>=.65 and vol>=1.,
                      ceiling=level)
    if st=='liquidity_sweep':
        level=min(back[-26:-6]); opposite=max(front[-26:-6]); wick=min(back[-6:])
        ambiguous=max(front[-6:])>opposite and last<opposite
        ref=reference_range(frame)
        turned=bool(ref and not liquidity_sweep_evidence(frame,side,sign*float(level),ref))
        return finish(wick<level<last and not ambiguous and turned and strength>=.65 and body>0 and push>0 and vol>=1.05,
                      'sweep_reclaim',level,level-.08*av,
                      last>front[-2]+.1*av and last>level+.15*av and vol>=1.2)
    if st=='bos_choch':
        level=max(front[-21:-1])
        return finish(x[-2]<=level and last>level+.08*av and body>.15*av and vol>=1.05 and strength>=.6,
                      'structure_close',level,level-.08*av,body>.55*av and strength>=.75 and vol>=1.5)
    if st=='orderblock_fvg':
        frozen=f.get('ob_fvg_zone')
        if isinstance(frozen,dict):
            lo,hi=sorted([sign*float(frozen['low']),sign*float(frozen['high'])])
            if not (int(frozen['block_ms'])<int(frozen['gap_ms'])<sig['decision_ms']):return dict(ok=False,reason='ob_zone_time')
            return finish(lo<hi and back[-1]<=hi and front[-1]>=lo and last>hi and body>0 and strength>=.6,
                          'ob_frozen_rejection',hi,lo,push>.25*av and last>front[-2] and vol>=1.15)
        past=frame.iloc[:-1]
        gaps=find_fvg(past,side)
        for block in reversed(find_order_blocks(past,side)):
            for gap in reversed(gaps):
                lower=max(block['low'],gap['low']); upper=min(block['high'],gap['high'])
                if lower>=upper:continue
                lo,hi=sorted([sign*float(lower),sign*float(upper)])
                if back[-1]<=hi and front[-1]>=lo and last>hi and body>0:
                    return finish(strength>=.6,'ob_rejection',hi,lo,push>.25*av and last>front[-2] and vol>=1.15)
        return dict(ok=False,reason='ob_no_overlap')
    if st=='squeeze_breakout':
        frozen=f.get('breakout_retest')
        if not isinstance(frozen,dict) or frozen.get('kind')!='squeeze':return dict(ok=False,reason='squeeze_retest_missing')
        level=sign*float(frozen['level'])
        return finish(breakout_frozen_check(sig,frame) is None,'squeeze_retest_lost',level,level,
                      sign*(float(sig['entry'])-float(frozen['level']))<=.60*float(frozen['ref']))
    if st=='oi_divergence':
        level=front[-2]
        return finish(x[-2]-op[-5]<-1.5*av and last>level and body>0 and strength>=.6
                      and _safe_num(f.get('oi_change'),0)>=.5,
                      'oi_turn',level,level-.10*av,vol>=1.25 and body>.5*av and last>max(front[-3:-1]))
    if st in ('breakout_1h','breakout_4h'):
        frozen=f.get('breakout_retest')
        if not isinstance(frozen,dict):return dict(ok=False,reason='hour_retest_missing')
        level=sign*float(frozen['level'])
        held=breakout_frozen_check(sig,frame) is None
        return finish(above and held,'hour_retest',level,level)
    if st=='sweep_1h':
        level=min(back[-26:-6])
        ref=reference_range(frame)
        turned=bool(ref and not liquidity_sweep_evidence(frame,side,sign*float(level),ref))
        opposite=max(front[-26:-6])
        ambiguous=max(front[-6:])>opposite and last<opposite
        return finish(above and not ambiguous and min(back[-6:])<=level-.12*av and last>=level+.12*av and body>=.12*av
                      and turned and strength>=.60 and vol>=1.,'hour_sweep',level,level-.1*av)
    if st=='trend_4h':
        level=sign*float(ema(frame['close'],20).iloc[-1])
        slow=sign*float(ema(frame['close'],50).iloc[-1])
        return finish(above and trend_resume_evidence(frame,side,av) and level>slow and -.6*av<=back[-1]-level<=.25*av and last>=level+.08*av
                      and body>=.12*av and strength>=.6,'four_hour_ema',level,level-.2*av)
    if st=='smart_money':
        sm=f['smart_money']
        lo,hi=sorted([sign*float(sm['fvg_low']),sign*float(sm['fvg_high'])])
        level=sign*float(sm['entry']); sweep=sign*float(sm['sweep'])
        return finish(sm.get('confirmed') is True and sm['direction']==side and sweep<lo<level<hi
                      and sweep<sign*float(sm['swept_level']) and last>sign*float(sm['choch'])
                      and body>0 and hi-lo>0,'sm_sequence',level,lo,False)
    if st=='early_impulse':
        setup=f['early_impulse']
        lo,hi=sorted([sign*float(setup['band_low']),sign*float(setup['band_high'])])
        return finish(early_failure(sig) is None and lo<last<hi and body>0 and setup['volume_ratio']>=1.30,
                      'early_band',hi,lo,False,ceiling=hi)
    return dict(ok=False,reason='unknown_strategy')


def direction_inside(report,price,at_touch=False):
    # Closed candles must hold the original level, not a moving substitute.
    p=_safe_num(price); limit=_safe_num(report.get('invalidate'))
    if p is None or limit is None or min(p,limit)<=0:return False
    sign=1 if report.get('side')=='LONG' else -1
    if sign*(p-limit)<=0:return False
    if 'ceiling' in report and sign*(float(report['ceiling'])-p)<=0:return False
    if at_touch and report['strategy']=='smart_money':
        return sign*(float(report['zone_end'])-p)>0
    return True


def direction_compare(sig,old,report,mode):
    # Preserve ALL prior vetoes except a missing directional confirmation, and
    # substitute that only in the explicitly enabled per-strategy variant.
    if mode=='legacy':return old
    if old not in (None,'direction_missing'):return old
    if report.get('ok') is not True:
        return 'dir_'+str(report.get('reason') or 'invalid')[:48]
    if old is None:return None
    if mode!='individual' or report.get('strong') is not True:return old
    flags=sig['features']['quality_flags']
    against='МЕДВЕЖИЙ' if sig['direction']=='LONG' else 'БЫЧИЙ'
    trends=[flags.get(k) for k in ('trend_15m','trend_1h','trend_4h') if k in flags]
    if len(trends)!=2 or any(t not in ('БЫЧИЙ','МЕДВЕЖИЙ','НЕЙТРАЛЬНО') for t in trends):return old
    if all(t==against for t in trends):return old
    if sig['features'].get('cvd') not in ('neutral','unavailable','aligned'):return old
    return None


def direction_snapshot(sig,frame,av):
    st=sig['strategy']; tf=sig['_tf']; f=sig['features']
    mode=direction_mode(st)
    try:
        report=direction_pattern(sig,frame,av)
        if st=='smart_money' and report['ok']:
            sm=f['smart_money']
            report['zone_end']=float(sm['fvg_high'] if sig['direction']=='LONG' else sm['fvg_low'])
    except (ValueError,TypeError,KeyError,IndexError,ArithmeticError):
        report=dict(ok=False,reason='missing_evidence')
    report.update(version=1,mode=mode,strategy=st,side=sig['direction'],tf=tf,origin=int(sig['decision_ms']))
    report['source_status']=sig.get('status')
    # A configured non-live strategy can be inspected without entering TOP-1.
    probe=dict(sig,status='eligible') if sig.get('reason') in ('shadow_strategy','shadow_global') else sig
    original=legacy_selection_gate(probe,planning=True)
    report['previous']=original or 'ok'
    report['individual']=direction_compare(sig,original,report,'individual') or 'ok'
    report['effective']=direction_compare(sig,original,report,mode) or 'ok'
    f['direction_check']=report
    return report


def direction_recheck(sig,old,frame,now_ms):
    """Revalidate the frozen setup after the last fresh quote reached its TVH."""
    prior=old['features'].get('direction_check')
    if prior is None:
        # Legacy waiting plans must pass the original full gate. No new route for them.
        return 'direction_data_missing' if old['features'].get('direction_version') else None
    if not isinstance(prior,dict):return 'direction_data_missing'
    report=dict(prior)
    sig['features']['direction_check']=report
    sig['features']['direction_version']=1
    st=sig['strategy']; mode=direction_mode(st)
    if mode!=report.get('mode'):return 'direction_mode_changed'
    if mode=='legacy':return None
    if report.get('ok') is not True:return 'direction_unconfirmed'
    tf=sig['_tf']; step=INTERVAL_MS[tf]; end=now_ms//step*step
    origin=old['features']['smart_entry']['origin_ms']
    if (origin!=report.get('origin') or origin%step or end<origin or not direction_bars(frame,tf,end)
            or int(frame['timestamp'].iloc[0])>origin-step):return 'direction_history'
    sign=1 if sig['direction']=='LONG' else -1
    since=frame[frame['timestamp']>=origin]
    if not all(direction_inside(report,p) for p in since['close']):return 'level_lost'
    if not direction_inside(report,sig['entry'],at_touch=True):return 'outside_trigger'
    if st in ('trend','trend_4h'):
        level=float(ema(frame['close'],20).iloc[-1])
        slow=float(ema(frame['close'],50).iloc[-1])
        if sign*(level-slow)<=0 or sign*(float(frame['close'].iloc[-1])-level)<=0:return 'ema_lost'
    elif st=='vwap_reversion':
        recent=frame.tail(20)
        total=float(recent['volume'].sum())
        if total<=0:return 'vwap_missing'
        vwap=float(((recent['high']+recent['low']+recent['close'])*recent['volume']).sum()/(3.*total))
        if sign*(vwap-sig['entry'])<=0:return 'vwap_reached'
    elif st=='oi_divergence' and _safe_num(sig['features'].get('oi_change'),0)<.5:return 'oi_lost'
    elif st=='meme_reversal' and sig['features']['meme_reversal'].get('pattern')=='exhaustion' and sig['features'].get('cvd')!='aligned':
        return 'exhaustion_flow_lost'
    elif st=='early_impulse' and early_failure(sig):return 'early_expired'
    if len(since):
        last=frame.iloc[-1]
        if (sign*(float(last['close'])-float(last['open']))<-.5*float(report['atr'])
                and sign*(float(last['close'])-float(frame['close'].iloc[-2]))<0):return 'opposite_close'
    report['rechecked_ms']=end
    return None


def selection_gate(sig,planning=False,historical=False):
    old=legacy_selection_gate(sig,planning)
    f=sig.get('features') or {}
    if not isinstance(f,dict):return old or 'direction_data_missing'
    report=f.get('direction_check')
    if report is None:
        if f.get('direction_version'):return 'direction_data_missing'
        return old  # v16.1 waiting plans / legacy journal snapshots
    if (not isinstance(report,dict) or report.get('version')!=1
            or report.get('strategy')!=sig.get('strategy') or report.get('side')!=sig.get('direction')
            or report.get('tf')!=STRATEGY_TF.get(sig.get('strategy'))
            or report.get('mode') not in DIRECTION_MODES):
        return 'direction_data_missing'
    mode=report['mode']
    if not historical and mode!=direction_mode(sig['strategy']):return 'direction_mode_changed'
    if old not in (None,'direction_missing'):return old
    if mode!='legacy' and report.get('ok') is True:
        origin=(f.get('smart_entry') or {}).get('origin_ms',sig.get('decision_ms'))
        if report.get('origin')!=origin or report.get('reason')!='ok':return 'direction_snapshot_stale'
        if not direction_inside(report,sig['entry']):return 'dir_level_lost'
    return direction_compare(sig,old,report,mode)


def cmd_directions(chat_id,arg=''):
    if chat_id not in ADMIN_IDS:return
    parts=arg.lower().split()
    if len(parts)>2 or (parts and parts[0] not in DIRECTION_RULES) or (len(parts)==2 and parts[1] not in DIRECTION_MODES):
        tg_send(chat_id,'/direction название [guarded|individual|legacy] · список /directions',main_menu(True))
        return
    if len(parts)==2:
        try:ok=set_direction_mode(*parts)
        except Exception as exc:
            log_error('direction_setting',exc);ok=False
        if not ok:
            tg_send(chat_id,'Не удалось сохранить режим. Проверьте /directions.',main_menu(True))
            return
    lines=['🧭 <b>Направление по стратегиям</b>',
           'guarded · нужны прежнее и профильное подтверждения',
           'individual · сильная структура может закрыть только direction_missing',
           'legacy · правила 16.1.2','']
    for name in ([parts[0]] if parts else DIRECTION_RULES):
        lines.append(f"<b>{name}</b> {STRATEGY_TF[name]} · {strategy_mode(name).upper()} · {direction_mode(name)}")
        lines.append(DIRECTION_RULES[name])
    lines.extend(['','/direction_stats · сверка журнала за сутки',
                  '/direction название guarded|individual|legacy',
                  'Проверьте журнал до смены режима. Смена режима не включает стратегию. Открытые сигналы сохраняются.'])
    kb=main_menu(True)
    if parts:
        name=parts[0]
        active=direction_mode(name)
        kb={'inline_keyboard':[
            [dict(text=('✓ ' if m==active else '')+m,callback_data=f'tc_dir:{name}:{m}') for m in DIRECTION_MODES],
            [dict(text='Сравнение за 24ч',callback_data=f'tc_dirstats:{name}'),
             dict(text='Назад',callback_data=f'tc_strategy:{name}')]]}
        lines.append('Смена режима отменяет ожидания этой стратегии, созданные при другом режиме в 16.2.')
    tg_send(chat_id,'\n'.join(lines),kb)


def cmd_direction_stats(chat_id,arg=''):
    if chat_id not in ADMIN_IDS:return
    parts=arg.lower().split()
    name=parts.pop(0) if parts and parts[0] in STRATEGY_TF else None
    page=_report_page(parts[0] if parts else '')
    if not page or len(parts)>1:
        tg_send(chat_id,'/direction_stats [стратегия] [страница]',main_menu(True));return
    try:
        now=msk_now(); size=150
        params=[(now-timedelta(days=1)).isoformat(),now.isoformat()]
        extra=' AND strategy=?' if name else ''
        if name:params.append(name)
        rows=db_all(f"""SELECT strategy,direction,features FROM {JOURNAL_TABLE}
            WHERE observed_at>=? AND observed_at<=? AND status='eligible' AND reason='passed'{extra}
            ORDER BY observed_at DESC,symbol,strategy,direction,bar_ts DESC LIMIT ? OFFSET ?""",
            tuple(params+[size+1,(page-1)*size]),strict=True)
        counts={};missing=0;why={};add=0
        for row in rows[:size]:
            try:
                f=json.loads(row.get('features') or '{}')
                d=f.get('direction_check')
                if (not isinstance(d,dict) or d.get('version')!=1 or d.get('strategy')!=row['strategy']
                        or d.get('side')!=row['direction'] or not all(isinstance(d.get(k),str) and d[k]
                            for k in ('previous','individual','effective'))):raise ValueError()
            except (TypeError,ValueError,AttributeError,KeyError):
                missing+=1;continue
            was=d['previous']=='ok'; new=d['individual']=='ok'
            key=0 if was and new else 1 if new else 2 if was else 3
            add+=int(key==1)
            rec=counts.setdefault(row['strategy'],[0]*5)
            rec[key]+=1;rec[4]+=int(d['effective']=='ok')
            if not new:
                k=d['individual'];why[k]=why.get(k,0)+1
        lines=[f'🧭 <b>Направление · 24ч · стр. {page}</b>',
               f'На странице {min(size,len(rows))} passed · без нового снимка {missing}',
               'Оба / только individual / только прежний / оба отклонили / допуск при настройке на момент проверки']
        for k,r in sorted(counts.items()):
            lines.append(html.escape(k)+' · '+' / '.join(map(str,r)))
        if not counts:lines.append('Нет сопоставимых снимков. Старые записи не содержат необходимых уровней и свечей.')
        else:
            lines.append(f'Только individual · {add} на этой странице')
            if why:lines.append('Причины отказа individual · '+', '.join(html.escape(k)+' '+str(n) for k,n in sorted(why.items(),key=lambda z:-z[1])[:6]))
        lines.append('Сравнение до плана ТВХ, включая ручные проверки. Исходы сделок не моделируются.')
        if len(rows)>size:lines.append(f"Далее /direction_stats {name+' ' if name else ''}{page+1}")
        tg_send(chat_id,'\n'.join(lines),main_menu(True))
    except Exception as exc:
        log_error('direction_stats',exc)
        tg_send(chat_id,'Не удалось прочитать журнал направлений.',main_menu(True))


def legacy_selection_gate(sig,planning=False):
    """Last-stage LIVE filter: score by itself is insufficient."""
    if sig.get('status')!='eligible' or not validate_signal_levels(sig):
        return 'not_eligible'
    f=sig.get('features')
    flags=f.get('quality_flags') if isinstance(f,dict) else None
    if not isinstance(flags,dict):
        return 'snapshot_missing'
    if early_failure(sig):return early_failure(sig)
    if sig.get('strategy')=='smart_money':
        sm=f.get('smart_money')
        if not isinstance(sm,dict) or sm.get('confirmed') is not True or sm.get('direction')!=sig.get('direction'):
            return 'sm_unconfirmed'
    if not planning and flags.get('adaptive_space') is not True:
        return 'space_missing'
    if f.get('cvd')=='against':
        return 'cvd_against'
    # Neither rising OI, space nor unavailable CVD confirms direction.
    structure=(flags.get('breakout_applicable') is True and
               (flags.get('retest') is True or flags.get('fakeout') is True))
    if sig.get('strategy') in QUALITY_BREAKOUT and not structure:
        return 'breakout_unconfirmed'
    if flags.get('adaptive_trend') is True or flags.get('cvd') is True:
        return None
    # Direction may come from an actual closed directional structure, never
    # from OI, space, neutral CVD or a non-applicable breakout flag. Ordinary
    # breakouts need the closed retest; do not override both opposing HTFs.
    against='МЕДВЕЖИЙ' if sig['direction']=='LONG' else 'БЫЧИЙ'
    both_against=(flags.get('trend_15m')==against and flags.get('trend_1h')==against)
    if sig['strategy'] in QUALITY_BREAKOUT and structure and flags.get('retest') is True and not both_against:
        return None
    # The reversal strategy already verified actual sweep, CHOCH, displacement
    # and FVG at detection. Its direction is not an EMA-cross requirement.
    # Require explicit valid geometry, not simply a strategy label.
    if sig['strategy']=='smart_money':
        sm=f['smart_money']
        entry=_safe_num(sm.get('entry')); lo=_safe_num(sm.get('fvg_low')); hi=_safe_num(sm.get('fvg_high'))
        sweep=_safe_num(sm.get('sweep')); choch=_safe_num(sm.get('choch'))
        sign=1 if sig['direction']=='LONG' else -1
        if None not in (entry,lo,hi,sweep,choch) and 0<lo<entry<hi and sweep>0 and choch>0:
            if sign*(entry-sweep)>0 and sign*(choch-sweep)>0 and sign*(sweep-float(sig['stop_loss']))>0:
                return None
    # Meme-reversal must be a validated structure break, not exhaustion alone.
    if sig['strategy']=='meme_reversal' and isinstance(f.get('meme_reversal'),dict):
        if f['meme_reversal'].get('pattern')=='structure_break' and meme_reversal_failure(sig['strategy'],sig['direction'],f,flags) is None:
            return None
    return 'direction_missing'

def history_model_cost(row):
    # Old rows use the documented historic 0.16% assumption. For new rows
    # honor the exact cost model frozen at entry, not today's environment.
    try:
        f=json.loads(row.get('score_features') or '{}')
        candidate=_safe_num((f.get('exit_geometry') or {}).get('cost_pct'))
        if candidate is None:candidate=_safe_num(((f.get('entry_quality') or {}).get('cost') or {}).get('cost_pct'))
        if candidate is not None and 0<=candidate<=2:return candidate
    except (ValueError,TypeError,AttributeError):pass
    return SELECTION_COST_PCT


def history_net_r(row):
    try:
        e=float(row['entry']); sl=float(row['stop_loss']); pnl=float(row['pnl_pct'])
        risk=abs(e-sl)/e*100
        if not all(math.isfinite(x) for x in (e,sl,pnl,risk)) or min(e,sl,risk)<=0:return None
        return (pnl-history_model_cost(row))/risk
    except (ValueError,TypeError,KeyError,ZeroDivisionError,OverflowError):return None


def selection_history(rows):
    # Older releases are weak priors, never silently blended into current N.
    groups={}
    for row in rows:
        r=history_net_r(row)
        strategy=row.get('strategy');direction=row.get('direction')
        if r is None or strategy not in STRATEGY_TF or direction not in ('LONG','SHORT'):continue
        r=max(-2.,min(3.,r))
        cohort='current' if row.get('release_version')==RELEASE_VERSION else 'previous'
        try:
            f=json.loads(row.get('score_features') or '{}')
            regime=(f.get('core_v17') or {}).get('regime') or (f.get('entry_quality') or {}).get('regime')
        except (ValueError,TypeError,AttributeError):regime=None;f={}
        tf=f.get('timeframe') if isinstance(f,dict) else None
        keys=[(cohort,strategy,None),(cohort,strategy,direction),(cohort,'__side__',direction)]
        if regime in ('trending','ranging','mixed','unknown'):
            keys.extend(((cohort,strategy,direction,regime),(cohort,'__side__',direction,regime)))
            if tf in ('5m','15m','1h','4h'):
                keys.append((cohort,strategy,direction,regime,tf))
        for key in keys:
            n,total=groups.get(key,(0,0.))
            groups[key]=(n+1,total+r)
    return groups


def load_selection_history(stamp):
    end=datetime.fromtimestamp(stamp/1000,MSK_TZ)
    rows=db_all("""SELECT strategy,direction,entry,stop_loss,pnl_pct,release_version,score_features FROM signal_history
                   WHERE engine_version=? AND lifecycle_version=? AND closed_at>=? AND closed_at<=?
                   AND pnl_pct IS NOT NULL ORDER BY closed_at DESC,id DESC LIMIT ?""",
                (ENGINE_VERSION,LIFECYCLE_VERSION,(end-timedelta(days=SELECTION_HISTORY_DAYS)).isoformat(),
                 end.isoformat(),SELECTION_HISTORY_LIMIT),strict=True)
    return selection_history(rows)


def selection_prior(history,strategy,direction):
    current=history.get(('current',strategy,direction),(0,0.))
    previous=history.get(('previous',strategy,direction),(0,0.))
    n,total=current; p,old=previous
    w=SELECTION_PREVIOUS_MODEL_WEIGHT
    # Opposite direction of the same strategy is not a substitute for live
    # evidence of this side. If empty, whole-strategy prior is very weak.
    scope='strategy_direction'
    if n+p==0 and strategy!='__side__':
        n,total=history.get(('current',strategy,None),(0,0.))
        p,old=history.get(('previous',strategy,None),(0,0.))
        shrink=SELECTION_PRIOR_N+20
        w*=.5
        scope='strategy_prior'
    else:shrink=SELECTION_PRIOR_N
    effective=n+w*p
    posterior=(total+w*old)/(effective+shrink)
    return n,p,posterior,scope if n+p else 'none',total


def selection_rank(sig,history):
    flags=sig['features']['quality_flags']
    nconfirm=sum(flags.get(name) is True for name in ('adaptive_trend','cvd','oi','adaptive_space'))
    nconfirm+=int(flags.get('breakout_applicable') is True and
                  (flags.get('retest') is True or flags.get('fakeout') is True))
    n,p,shrunk,source,total=selection_prior(history,sig['strategy'],sig['direction'])
    sn,sp,side,_,_=selection_prior(history,'__side__',sig['direction'])
    rr=weighted_rr(sig)
    score=float(sig['confidence'])
    reach=_safe_num((sig['features'].get('smart_entry') or {}).get('plan_reach'),target_reach(sig))
    # Stronger shrinkage-adjusted history, not a veto based on a handful of losses.
    adjustment=SELECTION_STRATEGY_WEIGHT*max(-1.,min(1.,shrunk))+SELECTION_SIDE_WEIGHT*max(-1.,min(1.,side))
    core=sig['features'].get('core_v17')
    regime_n=regime_old_n=tf_n=tf_old_n=0
    history_gate=False
    if isinstance(core,dict) and core.get('version')==CORE_VERSION:
        regime=core['regime'];strategy=sig['strategy'];direction=sig['direction']
        # Blend rather than add overlapping strategy/direction/regime cohorts.
        # Small N gets prior shrinkage. Older release records get 0.25 weight.
        n0,r0=history.get(('current',strategy,direction),(0,0.))
        n1,r1=history.get(('previous',strategy,direction),(0,0.))
        base=(r0+CORE_PREVIOUS_WEIGHT*r1)/(12+n0+CORE_PREVIOUS_WEIGHT*n1)
        regime_n,regime_sum=history.get(('current',strategy,direction,regime),(0,0.))
        regime_old_n,regime_old_sum=history.get(('previous',strategy,direction,regime),(0,0.))
        nw=regime_n+CORE_PREVIOUS_WEIGHT*regime_old_n
        regime_prior=(regime_sum+CORE_PREVIOUS_WEIGHT*regime_old_sum+12*base)/(12+nw)
        tf=sig.get('_tf') or sig.get('timeframe')
        tf_n,tf_sum=history.get(('current',strategy,direction,regime,tf),(0,0.))
        tf_old_n,tf_old_sum=history.get(('previous',strategy,direction,regime,tf),(0,0.))
        tf_weight=tf_n+CORE_PREVIOUS_WEIGHT*tf_old_n
        if tf_weight:
            # Nested cohort (not a second bonus). Sparse TF estimates shrink
            # strongly toward the same strategy/direction/regime estimate.
            regime_prior=(tf_sum+CORE_PREVIOUS_WEIGHT*tf_old_sum+20*regime_prior)/(20+tf_weight)
        # Direction across the same regime only, weakly capped; no global
        # ban on longs because an earlier week was bearish.
        sd,sr=history.get(('current','__side__',direction,regime),(0,0.))
        od,orr=history.get(('previous','__side__',direction,regime),(0,0.))
        side_regime=(sr+CORE_PREVIOUS_WEIGHT*orr)/(20+sd+CORE_PREVIOUS_WEIGHT*od)
        adjustment=max(-CORE_HISTORY_LIMIT,min(CORE_HISTORY_LIMIT, 26*regime_prior+8*side_regime))
        shrunk=regime_prior;side=side_regime;source='strategy_direction_regime'
        n,p,total=n0,n1,r0
        # No extra points for the same confirmations already in Score.
        rank=score+adjustment
        if regime_n>=30 and regime_sum/regime_n<=-.5:
            history_gate=not ((core.get('pattern') or {}).get('strong') is True and flags.get('cvd') is True and score>=80)
    else:
        rank=score+3*reach+2*nconfirm+2*int(flags.get('space') is True)+adjustment
    if not all(math.isfinite(x) for x in (score,rr,rank)):
        raise ValueError('invalid rank')
    return dict(rank=round(rank,4),score=score,rr=round(rr,4),reach=reach,confirmations=nconfirm,
                historical_n=n,historical_previous_n=p,historical_net_r=round(total/n,4) if n else None,
                historical_shrunk_r=round(shrunk,4),historical_scope=source,
                side_n=sn,side_previous_n=sp,side_shrunk_r=round(side,4),history_adjustment=round(adjustment,4),
                regime_n=regime_n,regime_previous_n=regime_old_n,tf_n=tf_n,tf_previous_n=tf_old_n,history_gate=history_gate)


def selection_preflight(sig):
    # No extra exchange calls. Reserve/delivery still repeat all existing guards.
    if selection_gate(sig) or not delivery_valid(sig):
        return False
    if not is_symbol_enabled(sig['symbol']) or not quality_delivery_valid(sig):
        return False
    p=get_coin_profile_by_regime(sig['symbol'],sig.get('regime'))
    if not score_allowed(sig,p) or weighted_rr(sig)<get_dynamic_min_rr(p):
        return False
    if not 0<=time.time()*1000-sig.get('decision_ms',0)<=EVENT_FRESH_SEC*1000:
        return False
    if not check_cooldown(sig['symbol'],sig['direction']) or not check_correlation(sig['symbol'],sig['direction']):
        return False
    return db_one('SELECT id FROM active_signals WHERE symbol=? AND is_active IN (1,2) LIMIT 1',
                  (sig['symbol'],),strict=True) is None

def select_best_signal(candidates,history,preflight=None,plan_aware=False):
    ranked=[]
    for sig in candidates:
        try:
            if selection_gate(sig,planning=True):
                continue
            rank_sig=smart_entry_plan(sig) if plan_aware else sig
            if rank_sig is None:continue
            detail=selection_rank(rank_sig,history)
            if detail.get('history_gate'):
                if preflight is not None:_selection_count('core_history_guard')
                continue
            if plan_aware:
                detail.update(planned_entry=rank_sig['entry'],plan_route=rank_sig['features']['smart_entry']['plan_route'])
            ranked.append((sig,detail))
        except (ValueError,TypeError,KeyError,OverflowError):
            continue
    ranked.sort(key=lambda x:(-x[1]['rank'],-x[1]['score'],-x[1]['reach'],
                              x[0]['symbol'],x[0]['strategy'],x[0]['direction']))
    blocked=set();checked={}
    def ready(item):
        key=id(item)
        if key not in checked:checked[key]=preflight is None or preflight(item)
        return checked[key]
    by_symbol={}
    for candidate,detail in ranked:by_symbol.setdefault(candidate['symbol'],[]).append((candidate,detail))
    for sig,detail in ranked:
        sym=sig['symbol']
        if sym in blocked or not ready(sig):continue
        family_set={CORE_STRATEGY_FAMILY[k['strategy']] for k,_ in by_symbol[sym] if k['direction']==sig['direction']}
        same_side=sum(k['direction']==sig['direction'] for k,_ in by_symbol[sym])
        if (sig['features'].get('core_v17') or {}).get('version')==CORE_VERSION:
            # One hypothesis per symbol/side. Same-side variants are not
            # independent votes, and a valid competitive opposite side is
            # uncertainty, not a second signal.
            opposite=[(other,d) for other,d in by_symbol[sym]
                      if other['direction']!=sig['direction'] and d['score']>=detail['score']-CORE_CONFLICT_MARGIN]
            if any(ready(other) for other,_ in opposite):
                blocked.add(sym)
                if preflight is not None:_selection_count('core_direction_conflict')
                continue
        detail.update(same_side_setups=same_side,same_side_families=len(family_set),conflict_symbols=len(blocked))
        winner=dict(sig,features=dict(sig['features'],selection=detail))
        return winner,len(ranked)
    return None,len(ranked)

def claim_auto_window(stamp):
    # Monotonic atomic claim in the existing settings table; survives restart,
    # even with two replicas. A failed/uncertain write cannot authorize a blast.
    rows=db.execute("""INSERT INTO settings(key,value) VALUES (?,?)
        ON CONFLICT(key) DO UPDATE SET value=excluded.value
        WHERE CAST(settings.value AS INTEGER)<CAST(excluded.value AS INTEGER)
        RETURNING value""",('top1_auto_window_'+str(ENGINE_VERSION),str(stamp)),strict=True)
    return bool(rows and str(rows[0].get('value'))==str(stamp))

def queue_broadcast(sig):
    why=public_news_block_reason(sig['symbol']) or selection_gate(sig,planning=True)
    plan_debug={}
    if not why and smart_entry_plan(sig,plan_debug) is None:
        reasons=[x.get('reason') for x in plan_debug.get('attempts',[]) if x.get('reason')]
        why='space_missing' if reasons and set(reasons)=={'space'} else 'plan_invalid:'+(reasons[-1] if reasons else 'geometry')
    if why:
        _selection_count('gate:'+why)
        _remember_gate_rejection(sig,why,plan_debug)
        return False
    stamp=sig.get('decision_ms')
    if type(stamp) is not int or stamp%INTERVAL_MS['5m'] or not 0<=time.time()*1000-stamp<SELECTION_COLLECT_SEC*1000:
        _selection_count('late_candidate')
        return False
    key=(stamp,sig['symbol'],sig['strategy'],sig['direction'])
    with _broadcast_pending_lock:
        # Recheck under the same lock as cohort extraction at the deadline.
        if not 0<=time.time()*1000-stamp<SELECTION_COLLECT_SEC*1000:
            _selection_counts['late_candidate']=_selection_counts.get('late_candidate',0)+1
            return False
        old=_broadcast_pending.get(key)
        if old is None or sig['confidence']>=old['confidence']:
            _broadcast_pending[key]=sig
        if len(_broadcast_pending)>BROADCAST_QUEUE_MAX:
            worst=min(_broadcast_pending,key=lambda k:(_broadcast_pending[k]['confidence'],k))
            _broadcast_pending.pop(worst,None)
            _selection_counts['capacity_drop']=_selection_counts.get('capacity_drop',0)+1
        return key in _broadcast_pending

def take_ready_cohort(now_ms):
    # All batches for the same candle close compete. 5m/15m/1h/4h share
    # this timestamp. Late arrivals cannot open a second contest.
    with _broadcast_pending_lock:
        ready=sorted({key[0] for key in _broadcast_pending
                      if now_ms-key[0]>=SELECTION_COLLECT_SEC*1000})
        if not ready:
            return None,[]
        stamp=ready[0]
        candidates=[_broadcast_pending.pop(key) for key in list(_broadcast_pending) if key[0]==stamp]
        return stamp,candidates

def finish_auto_cohort(stamp,candidates):
    summary=dict(stamp=stamp,candidates=len(candidates),ranked=0,winner=None,reason='no_valid_candidate')
    try:
        if not 0<=time.time()*1000-stamp<=EVENT_FRESH_SEC*1000:
            summary['reason']='expired_window'
            return
        if SHADOW_ONLY:
            summary['reason']='shadow_only'
            return
        if rate_limiter.blocks_live_signals():
            summary['reason']='hard_api_pause'
            return
        if is_news_blackout():
            summary['reason']='news_or_db_guard'
            return
        summary['ws_only']=rate_limiter.is_globally_blocked()
        if summary['ws_only']:_selection_count('cohort_ws_only')
        history=load_selection_history(stamp)
        sig,count=select_best_signal(candidates,history,smart_plan_preflight,plan_aware=True)
        summary['ranked']=count
        if not sig:
            return
        summary.update(winner=sig['symbol'],strategy=sig['strategy'],direction=sig['direction'],
                       **sig['features']['selection'])
        if not 0<=time.time()*1000-stamp<=EVENT_FRESH_SEC*1000:
            summary['reason']='expired_window'
            return
        pending=enqueue_smart_entry(sig,owner=0)
        if not pending:
            summary['reason']='pending_duplicate_or_invalid'
            return
        summary['reason']='waiting_entry'
        summary['planned_entry']=pending['sig']['entry']
        _selection_count('pending_created')
    except Exception as e:
        summary['reason']='selection_error'
        log_error('selection',e)
    finally:
        with _broadcast_pending_lock:
            _selection_last.clear()
            _selection_last.update(summary)

def broadcast_loop():
    while not _stop_event.is_set():
        stamp,candidates=take_ready_cohort(int(time.time()*1000))
        if stamp is not None:
            finish_auto_cohort(stamp,candidates)
        try:
            smart_entry_tick()
        except Exception as e:
            log_error('smart_entry_tick',e)
        _stop_event.wait(.5)


# ==================== SMART ENTRY ====================
_smart_lock=threading.RLock()
_smart_pending={}
_smart_counts={}
_smart_last_auto_slot=-1

def init_smart_entries():
    db.execute(f"""CREATE TABLE IF NOT EXISTS {SMART_TABLE} (
        id INTEGER PRIMARY KEY AUTOINCREMENT, engine INTEGER NOT NULL, origin_ms INTEGER NOT NULL,
        owner INTEGER NOT NULL, symbol TEXT NOT NULL, direction TEXT NOT NULL,
        created_ms INTEGER NOT NULL, deadline_ms INTEGER NOT NULL, status TEXT NOT NULL,
        reason TEXT NOT NULL DEFAULT '', payload TEXT NOT NULL,
        claimed_slot INTEGER NOT NULL DEFAULT -1, delivery_retries INTEGER NOT NULL DEFAULT 0,
        UNIQUE(engine,origin_ms,owner))""",strict=True)
    # Additive migration; existing users, signals and watches are unchanged.
    cols={r['name'] for r in db_all(f'PRAGMA table_info({SMART_TABLE})',strict=True)}
    for col,default in (('claimed_slot',-1),('delivery_retries',0)):
        if col not in cols:
            db.execute(f'ALTER TABLE {SMART_TABLE} ADD COLUMN {col} INTEGER NOT NULL DEFAULT {default}',
                       strict=True,ignore_errors=('duplicate column name',))
    db.execute(f"CREATE INDEX IF NOT EXISTS idx_smart_entries_wait ON {SMART_TABLE}(engine,status,deadline_ms)",strict=True)

def smart_planned_space(sig,entry):
    # Recompute the same pivot clearance rule at the actual planned entry,
    # including levels between old price and new entry. No assumed empty space.
    bars=sig.get('_klines') or []
    if len(bars)<50:return False
    bars=bars[-100:]
    if any(b.get('closed') is not True for b in bars):return False
    sign=1 if sig['direction']=='LONG' else -1
    key='high' if sign==1 else 'low'
    values=[_safe_num(b.get(key)) for b in bars]
    if any(v is None or v<=0 for v in values):return False
    levels=[v for i,v in enumerate(values) if 2<=i<len(values)-2 and sign*(v-entry)>0
            and all(sign*(v-values[k])>0 for k in (i-2,i-1,i+1,i+2))]
    structural=_snapshot_structure_levels(sig)
    if structural is not None:
        levels=[v for v in structural if sign*(v-entry)>entry*1e-10]
    atr_pct=_safe_num(sig.get('features',{}).get('atr_pct'))
    if atr_pct is None or atr_pct<=0:return False
    atr_v=max(float(sig['entry'])*atr_pct/100,entry*1e-8)
    risk=abs(entry-float(sig['stop_loss']))
    goal=abs(float(sig['take_profit1'])-entry)
    factor=.6 if sig['strategy'] in QUALITY_BREAKOUT|{'trend','trend_4h','meme_momentum','pump_dump'} else .4
    minimum=min(goal,max(.5*atr_v,factor*risk))
    nearest=(min(levels) if sign==1 else max(levels)) if levels else None
    return nearest is None or sign*(nearest-entry)>=minimum

def smart_entry_plan(sig,diagnostics=None):
    """Try only pre-existing levels, never weaken structural or risk gates."""
    if diagnostics is not None:
        diagnostics.clear()
        diagnostics['attempts']=[]
    def record(route,entry,reason):
        if diagnostics is not None:
            diagnostics['attempts'].append(dict(route=route,entry=entry,reason=reason))
    why=selection_gate(sig,planning=True)
    if why:
        record('base',None,why)
        return None
    original=float(sig['entry']); sl=float(sig['stop_loss'])
    sign=1 if sig['direction']=='LONG' else -1
    risk=abs(original-sl)
    f=sig.get('features',{})
    st=sig['strategy']
    mandatory=st=='smart_money'
    structure=f.get('smart_money' if mandatory else 'meme_reversal',{})
    level=_safe_num(structure.get('entry' if mandatory else 'trigger')) if isinstance(structure,dict) else None
    evidence=f.get('direction_check')
    guard=bool(evidence and evidence.get('mode')!='legacy')
    bars=sig.get('_klines') or []
    choices=[]
    recovered=f.get('entry_recovery')
    ret=frozen_entry_setup(sig) if st in ENTRY_CONFIRM_STRATEGIES else None
    if recovered is not None:
        if not entry_recovery_plan_valid(sig):
            record('recovery',original,'recovery_plan_invalid');return None
        choices.append(('original',original))  # frozen alternative, never try another TVH here
    elif isinstance(ret,dict):
        near=_safe_num(ret.get('entry_near')); far=_safe_num(ret.get('entry_far'))
        if near is None or far is None:return None
        # Favour a price inside the confirmed retest zone, no late original fallback.
        # Distances bounded by original risk below; never manufacture targets.
        choices.extend([('retest_zone',(near+far)/2),('retest_edge',far),('original',original)])
    elif mandatory:
        # A stored FVG entry is mandatory. Never substitute a generic candle.
        choices.append(('fvg',level))
    elif st=='early_impulse':
        choices.append(('original',original))
    else:
        if level is not None:
            choices.append(('trigger',level))
        elif bars and bars[-1].get('closed') is True:
            op=_safe_num(bars[-1].get('open'))
            cl=_safe_num(bars[-1].get('close'))
            if op is not None and cl is not None:
                choices.append(('midpoint',(op+cl)/2))
        # A second candidate may use the actual frozen breakout/EMA level.
        # It is not a newly invented price and is subject to the same bounds.
        if guard and evidence.get('ok') is True and st in ('breakout','breakout_1h','breakout_4h','trend','trend_4h'):
            choices.append(('structure',_safe_num(evidence.get('level'))))
        # Even if the midpoint fails, the original fully confirmed price
        # can still be a plan, NOT a broadcast. It requires a new live touch.
        choices.append(('original',original))
    seen=set()
    for route,e in choices:
        if e is None or e<=0:
            record(route,e,'price_missing')
            continue
        if route!='original':
            e=model_price_tick(e,sig.get('symbol'),ROUND_FLOOR if sign==1 else ROUND_CEILING)
        if route!='original' and (sign*(original-e)<=0 or (not mandatory and sign*(original-e)>.45*risk)):
            record(route,e,'entry_distance')
            continue
        if e in seen:continue
        seen.add(e)
        if isinstance(ret,dict) and not breakout_entry_allowed(sig,e):
            record(route,e,'breakout_entry_zone')
            continue
        if guard and not direction_inside(evidence,e,at_touch=True):
            record(route,e,'direction_level')
            continue
        planned=dict(sig,entry=float(e),features=dict(f))
        if not validate_signal_levels(planned):
            record(route,e,'risk_geometry')
            continue
        rp=abs(e-sl)/e*100
        # Match _evaluate and replay's numerical tolerance at exact risk boundaries.
        if not float(sig.get('_min_risk',0))-1e-6<=rp<=float(sig.get('_max_risk',100))+1e-6:
            record(route,e,'risk_bounds')
            continue
        # For a confirmed 5m/15m setup, a more favorable entry may make the
        # old target distances exceed the same fixed caps. Shorten only, before
        # creating the watch. Never extend a target or widen the original SL.
        if e!=original and (isinstance(ret,dict) or STRATEGY_TF.get(st) in ('5m','15m')):
            snapshot=f.get('target_guard')
            if isinstance(snapshot,dict) and snapshot.get('version')==1:
                ref=_safe_num(snapshot.get('ref'),0.)
                barrier=_safe_num(snapshot.get('barrier'),e)
                if ref>0:
                    caps,_=target_caps(planned,ref,max(0.,sign*(barrier-e)))
                    raw=[sign*(float(planned[f'take_profit{i}'])-e) for i in (1,2,3)]
                    distances=[min(d,cap) for d,cap in zip(raw,caps)]
                    gap=exit_target_gap(planned,ref,abs(e-sl))
                    for i in (1,0):distances[i]=min(distances[i],distances[i+1]-gap)
                    if any(d+max(1e-10,e*1e-10)<r for d,r in zip(distances,raw)):
                        for i,d in enumerate(distances,1):planned[f'take_profit{i}']=e+sign*d
                        planned['features']['plan_targets_shortened']=True
        if not align_exit_levels(planned,adjust_stop=False):
            record(route,e,'tick_geometry')
            continue
        entry_veto=entry_plan_quality_reason(planned)
        if entry_veto:
            record(route,e,entry_veto)
            continue
        rr=weighted_rr(planned)
        if rr<float(sig.get('_min_rr',0)):
            record(route,e,'weighted_rr_low')
            continue
        if not target_guard_valid(planned):
            record(route,e,'target_guard')
            continue
        old_target=f['target_guard']
        ref=float(old_target['ref'])
        barrier=_safe_num(old_target.get('barrier'),e)
        caps,normal=target_caps(planned,ref,max(0.,sign*(barrier-e)))
        distances=[abs(float(planned[f'take_profit{i}'])-e) for i in (1,2,3)]
        local_rr=sum(w*min(d,n) for w,d,n in zip(TP_WEIGHTS,distances,normal))/abs(e-sl)
        if local_rr<float(sig.get('_min_rr',0)):
            record(route,e,'local_reward_low')
            continue
        plan_reach=max(0.,1.-.4*max(min(2.,d/n) for d,n in zip(distances,normal)))
        # Do not fake the original space snapshot or assume a better price
        # has no nearby pivot. Recompute clearance for every new entry.
        if not (f['quality_flags'].get('adaptive_space') is True if e==original else smart_planned_space(dict(sig,take_profit1=planned['take_profit1']),e)):
            record(route,e,'space')
            continue
        planned.update(risk_pct=rp,rr_ratio=rr,reward_pct=rp*rr)
        initial=float(recovered['original_entry']) if recovered is not None else original
        plan_route='recovery:'+str(recovered['route']) if recovered is not None else route
        planned['features']['smart_entry']=dict(original_entry=initial,planned_entry=e,origin_ms=int(sig['decision_ms']),
                                                 retest=e!=initial,planned_space=True,plan_route=plan_route,
                                                 plan_reach=round(plan_reach,4),local_rr=round(local_rr,4))
        record(plan_route,e,'ok')
        return planned
    return None

def smart_plan_preflight(sig,owner=0):
    planned=smart_entry_plan(sig)
    if (planned is None or SHADOW_ONLY or rate_limiter.blocks_live_signals()
            or not is_strategy_live(sig['strategy']) or not is_symbol_enabled(sig['symbol'])):
        return False
    if public_news_block_reason(sig['symbol']) or entry_plan_quality_reason(planned):return False
    if not quality_delivery_valid(sig) or not funding_delivery_valid(planned):
        return False
    q=kline_ws.price_snapshot(sig['symbol'])
    # Planning may use confirmed ticker state, as does scanner analysis.
    # This never creates trigger_ms and never authorizes reservation or sending:
    # smart_touch still requires a new trade/explicit price or fresh directional L1.
    if not q and EXCHANGE=='bybit' and BYBIT_ENTRY_BOOK_ENABLED:
        q=ticker_context_snapshot(sig['symbol'])
    if not q:return False
    price=float(q[0]); sl=float(planned['stop_loss']); tp=float(planned['take_profit1'])
    if not (sl<price<tp if sig['direction']=='LONG' else tp<price<sl):
        return False
    if not check_cooldown(sig['symbol'],sig['direction']) or not check_correlation(sig['symbol'],sig['direction']):
        return False
    if db_one('SELECT id FROM active_signals WHERE symbol=? AND is_active IN (1,2) LIMIT 1',
              (sig['symbol'],),strict=True) is not None:
        return False
    # Don't choose a candidate that cannot be enqueued while the next ranked
    # setup is still valid. The INSERT remains the authoritative atomic guard.
    now=int(time.time()*1000)
    return db_one(f"""SELECT id FROM {SMART_TABLE} WHERE engine=? AND owner=?
        AND ((origin_ms=?) OR (status='waiting' AND deadline_ms>? AND (?<>0 OR symbol=?)))
        LIMIT 1""",(ENGINE_VERSION,owner,sig['decision_ms'],now,owner,sig['symbol']),strict=True) is None

def _smart_decode(row):
    sig=json.loads(row['payload'])
    if not target_guard_valid(sig) or selection_gate(sig,planning=True) or not isinstance(sig.get('features',{}).get('smart_entry'),dict):
        raise ValueError('invalid persisted smart setup')
    f=sig['features']
    if f.get('entry_recovery') is not None:
        r=f['entry_recovery'];se=f['smart_entry']
        if (not entry_recovery_plan_valid(sig) or se.get('planned_entry')!=r.get('planned_entry')
                or se.get('origin_ms')!=r.get('origin_ms') or se.get('plan_route')!='recovery:'+str(r.get('route'))):
            raise ValueError('persisted recovery invalid')
    if f.get('exit_geometry') is not None and exit_geometry_reason(sig):
        raise ValueError('persisted exit geometry invalid')
    if sig.get('strategy') in ENTRY_CONFIRM_STRATEGIES and f.get('direction_version'):
        r=frozen_entry_setup(sig)
        if not isinstance(r,dict) or not breakout_entry_allowed(sig,sig['entry']):
            raise ValueError('legacy watch needs confirmed entry zone')
        if sig['strategy'] in ('squeeze_breakout','bounce') and r.get('kind')!=('squeeze' if sig['strategy']=='squeeze_breakout' else 'bounce'):
            raise ValueError('legacy watch needs confirmed setup')
    if f['quality_flags'].get('adaptive_space') is not True and f['smart_entry'].get('planned_space') is not True:
        raise ValueError('missing persisted space validation')
    return dict(id=int(row['id']),owner=int(row['owner']),created_ms=int(row['created_ms']),
                deadline_ms=int(row['deadline_ms']),sig=sig,claimed_slot=int(row.get('claimed_slot',-1)),
                delivery_retries=int(row.get('delivery_retries',0)),last_status=row.get('reason') or 'ожидание')

def restore_smart_entries():
    now=int(time.time()*1000)
    # A claim is never retried after uncertain sending. Keep all existing active
    # signals untouched. Pending watches are restored, but require fresh quotes/history.
    db.execute(f"UPDATE {SMART_TABLE} SET status='expired',reason='deadline' WHERE engine=? AND status='waiting' AND deadline_ms<=?",
               (ENGINE_VERSION,now),strict=True)
    rows=db_all(f"SELECT * FROM {SMART_TABLE} WHERE engine=? AND status='waiting' AND deadline_ms>? ORDER BY id LIMIT ?",
                (ENGINE_VERSION,now,SMART_MAX_PENDING),strict=True)
    loaded={}
    for row in rows:
        try:
            q=_smart_decode(row); loaded[q['id']]=q
        except Exception as e:
            # Old plans have no new target snapshot. Cancel only waiting plans, not active positions.
            db.execute(f"UPDATE {SMART_TABLE} SET status='cancelled',reason='quality_upgrade' WHERE id=? AND engine=? AND status='waiting'",(int(row['id']),ENGINE_VERSION),strict=True)
            log_error('smart_restore',e)
    with _smart_lock:
        _smart_pending.update(loaded)

def enqueue_smart_entry(sig,owner=0):
    planned=smart_entry_plan(sig)
    if planned is None:
        return None
    now=int(time.time()*1000)
    origin=int(sig['decision_ms'])
    if not 0<=now-origin<=EVENT_FRESH_SEC*1000:
        return None
    deadline=now+SMART_WAIT_MIN.get(sig.get('_tf'),20)*60000
    if sig['strategy'] in ('meme_reversal','pump_dump','early_impulse'):
        # The post-impulse confirmation has a short validity window.
        deadline=min(deadline,origin+10*60000)
    if deadline<=now:return None
    planned={k:v for k,v in planned.items() if k!='_klines'}
    payload=json.dumps(planned,ensure_ascii=False,allow_nan=False)
    owner=int(owner)
    with _smart_lock:
        # Atomic DB dedup: one original close per owner and one pending per
        # auto symbol/direction or per explicit manual user.
        rows=db.execute(f"""INSERT INTO {SMART_TABLE}(engine,origin_ms,owner,symbol,direction,created_ms,deadline_ms,status,payload)
            SELECT ?,?,?,?,?,?,?,'waiting',?
            WHERE (SELECT COUNT(*) FROM {SMART_TABLE} WHERE engine=? AND status='waiting' AND deadline_ms>?)<?
              AND NOT EXISTS (SELECT 1 FROM {SMART_TABLE} WHERE engine=? AND status='waiting' AND deadline_ms>?
                AND owner=? AND (?<>0 OR symbol=?))
            ON CONFLICT(engine,origin_ms,owner) DO NOTHING RETURNING id""",
            (ENGINE_VERSION,origin,owner,sig['symbol'],sig['direction'],now,deadline,payload,
             ENGINE_VERSION,now,SMART_MAX_PENDING,ENGINE_VERSION,now,owner,owner,sig['symbol']),strict=True)
        if not rows or rows[0].get('id') is None:return None
        q=dict(id=int(rows[0]['id']),owner=owner,created_ms=now,deadline_ms=deadline,sig=planned,claimed_slot=-1,delivery_retries=0)
        _smart_pending[q['id']]=q
        return q

def smart_transition(q,status,reason):
    # Atomic, single attempt; on uncertain DB writes never dispatch from RAM.
    why=str(reason)
    if status in ('expired','cancelled') and q.get('last_status') not in (None,'','ожидание',reason):
        why+=':'+str(q['last_status'])
    rows=db.execute(f"UPDATE {SMART_TABLE} SET status=?,reason=? WHERE id=? AND engine=? AND status='waiting' AND delivery_retries=? RETURNING id",
                    (status,why[:100],q['id'],ENGINE_VERSION,q.get('delivery_retries',0)),strict=True)
    changed=bool(rows and rows[0].get('id')==q['id'])
    with _smart_lock:
        current=_smart_pending.get(q['id'])
        if current is q or (current and current.get('delivery_retries',0)==q.get('delivery_retries',0)):
            _smart_pending.pop(q['id'],None)
        if changed:_smart_counts[reason]=_smart_counts.get(reason,0)+1
    if changed and not q.get('owner'):
        sig=q.get('sig') or {};origin=(sig.get('features',{}).get('smart_entry') or {}).get('origin_ms')
        with _broadcast_pending_lock:
            if _selection_last.get('stamp')==origin and _selection_last.get('winner')==sig.get('symbol'):
                _selection_last.update(reason=status+':'+why,sent=0)
    return changed

def smart_claim(q,slot):
    # Fence by retry generation; an old copy cannot claim a requeued watch.
    retries=int(q.get('delivery_retries',0))
    rows=db.execute(f"""UPDATE {SMART_TABLE} SET status='claimed',reason='entry_confirmed',claimed_slot=?
        WHERE id=? AND engine=? AND status='waiting' AND delivery_retries=? AND deadline_ms>?
        AND (owner<>0 OR EXISTS (SELECT 1 FROM settings WHERE key=? AND value=?)) RETURNING id""",
        (slot,q['id'],ENGINE_VERSION,retries,int(time.time()*1000),
         'top1_auto_window_'+str(ENGINE_VERSION),str(slot)),strict=True)
    if not rows or rows[0].get('id')!=q['id']:return False
    q['claimed_slot']=slot
    with _smart_lock:
        _smart_pending.pop(q['id'],None)
        _smart_counts['entry_confirmed']=_smart_counts.get('entry_confirmed',0)+1
    return True


def smart_owns_auto_slot(q,slot):
    if not (q.get('delivery_retries',0)>0 and q.get('claimed_slot')==slot):return False
    row=db_one('SELECT value FROM settings WHERE key=?',('top1_auto_window_'+str(ENGINE_VERSION),),strict=True)
    return bool(row and str(row.get('value'))==str(slot))


def smart_retry_after_no_send(q,report):
    if (report.get('sent',0) or report.get('send_attempts')!=0 or not report.get('retryable')
            or q.get('delivery_retries',0)>=SMART_DELIVERY_RETRIES or _stop_event.is_set()):return False
    now=int(time.time()*1000)
    if now+8000>=q['deadline_ms']:return False
    prev=int(q.get('delivery_retries',0));slot=int(q.get('claimed_slot',-1))
    reason='retry:'+str(report.get('guard_reason') or report.get('reason') or 'guard')[:90]
    rows=db.execute(f"""UPDATE {SMART_TABLE} SET status='waiting',reason=?,delivery_retries=delivery_retries+1
        WHERE id=? AND engine=? AND status='claimed' AND delivery_retries=? AND claimed_slot=?
        AND deadline_ms>? RETURNING id,delivery_retries""",
        (reason,q['id'],ENGINE_VERSION,prev,slot,now+8000),strict=True)
    if not rows or rows[0].get('id')!=q['id'] or rows[0].get('delivery_retries')!=prev+1:return False
    q.update(delivery_retries=prev+1,next_check_ms=now+8000,last_status=reason)
    with _smart_lock:
        _smart_pending[q['id']]=q
        _smart_counts['delivery_retry']=_smart_counts.get('delivery_retry',0)+1
    return True


def smart_touch(q,quote,now,bars):
    """Pure trigger: observed, fresh directional price in entry zone only."""
    s=q['sig']; sign=1 if s['direction']=='LONG' else -1
    if now>=q['deadline_ms']:return 'expired',None
    if quote:
        price,stamp,_=quote
        if q['created_ms']<=stamp<=now and now-stamp<=SMART_QUOTE_MAX_AGE*1000:
            if not (s['stop_loss']<price<s['take_profit1'] if sign==1 else s['take_profit1']<price<s['stop_loss']):
                return 'invalidated',None
    # If complete 5m candles cover the wait, refuse a setup that already
    # touched the original invalidation/first target. First partial candle
    # is intentionally conservative; there is no invented intrabar ordering.
    step=300000
    first=q['created_ms']//step*step
    end=now//step*step
    by={int(b['timestamp']):b for b in bars if b.get('closed') is True}
    for t in range(first,end,step):
        b=by.get(t)
        if b is None:return 'history_gap',None
        lo=_safe_num(b.get('low')); hi=_safe_num(b.get('high'))
        if lo is None or hi is None:return 'history_gap',None
        if (lo<=s['stop_loss'] or hi>=s['take_profit1']) if sign==1 else (hi>=s['stop_loss'] or lo<=s['take_profit1']):
            return 'invalidated',None
    # A cached current candle can also reveal prior invalidation even if no
    # live quote at that extreme was captured. Conservative before creation.
    for b in bars:
        if int(b['timestamp'])!=end or b.get('closed') is True:continue
        lo=_safe_num(b.get('low')); hi=_safe_num(b.get('high'))
        if lo is None or hi is None:continue
        if (lo<=s['stop_loss'] or hi>=s['take_profit1']) if sign==1 else (hi>=s['stop_loss'] or lo<=s['take_profit1']):
            return 'invalidated',None
    if s['strategy']=='early_impulse':
        setup=s.get('features',{}).get('early_impulse',{})
        lo=_safe_num(setup.get('band_low'));hi=_safe_num(setup.get('band_high'))
        if lo is None or hi is None:return 'invalidated',None
        # Even if the quote has returned, do not claim a pre-breakout entry
        # after a CLOSED candle left the band during the waiting period.
        ref=_safe_num(setup.get('ref_atr'),0.)
        for b in bars:
            if int(b['timestamp'])<first:continue
            blo=_safe_num(b.get('low'));bhi=_safe_num(b.get('high'))
            if blo is None or bhi is None:return 'history_gap',None
            if blo<lo-.08*ref or bhi>hi+.08*ref:return 'invalidated',None
            if b.get('closed') is True:
                close=_safe_num(b.get('close'))
                if close is None or not lo<close<hi:return 'invalidated',None
        if quote and q['created_ms']<=quote[1]<=now and now-quote[1]<=SMART_QUOTE_MAX_AGE*1000 and not lo<float(quote[0])<hi:return 'invalidated',None
    if not quote:return 'waiting_quote',None
    price,stamp,_=quote
    if not q['created_ms']<=stamp<=now or now-stamp>SMART_QUOTE_MAX_AGE*1000:
        return 'waiting_quote',None
    if not (s['stop_loss']<price<s['take_profit1'] if sign==1 else s['take_profit1']<price<s['stop_loss']):
        return 'invalidated',None
    e=s['entry']; drift=min(e*SMART_ENTRY_MAX_DRIFT,abs(e-s['stop_loss'])*.10)
    if 0<=sign*(e-price)<=drift:
        if s.get('strategy') in ENTRY_CONFIRM_STRATEGIES and isinstance(frozen_entry_setup(s),dict) and not breakout_entry_allowed(s,price):
            return 'waiting_entry',None
        return 'touch',(float(price),int(stamp))
    # Do not chase either side of the zone. Wait or expire.
    return 'waiting_entry',None

def smart_recheck(q,price,stamp):
    # Use current CLOSED cached frames and fresh market data; never send based
    # solely on a stored Score. No REST request for the entry confirmation.
    q['recheck_reason']='not_passed'
    old=q['sig']; sym=old['symbol']; now=int(time.time()*1000)
    if now>=q['deadline_ms'] or not 0<=now-stamp<=SMART_QUOTE_MAX_AGE*1000:
        q['recheck_reason']='quote_or_deadline'; return None
    book_reason=entry_book_guard(old)
    if book_reason:q['recheck_reason']=book_reason;return None
    if SHADOW_ONLY or not is_strategy_live(old['strategy']):
        q['recheck_reason']='strategy_disabled'; return None
    if rate_limiter.blocks_live_signals():
        q['recheck_reason']='hard_api_pause'; return None
    if is_news_blackout():
        q['recheck_reason']='news_or_db_guard'; return None
    news=public_news_snapshot(sym)
    if news['block']:
        q['recheck_reason']=news['block'];return None
    frames={tf:kline_ws.get_klines(sym,tf,150) for tf in ('5m','15m','1h','4h')}
    dfs={tf:klines_to_df(contiguous_closed_bars(b,tf,now)) for tf,b in frames.items()}
    tf=old['_tf']; frame=dfs[tf]
    if min(len(dfs['5m']),len(dfs['15m']),len(frame))<50:q['recheck_reason']='history_not_ready';return None
    p=adaptive_profile(sym,market_regime(dfs['1h'],dfs['4h'],dfs['15m'],dfs['5m']),old['strategy'],frame)
    f=old['features']
    # Preserve geometry and the original detector confidence, not old computed
    # CVD/quality snapshots. Recompute the rest from the current market.
    feats={k:f[k] for k in ('meme_reversal','smart_money','early_impulse','breakout_retest','bounce_structure','ob_fvg_zone','plan_targets_shortened','timeframe','setup_confidence','selection','smart_entry','exit_geometry','entry_recovery','entry_recovery_debug','barrier_watch') if k in f}
    feats['smart_entry']=dict(feats['smart_entry'],trigger_price=price,trigger_ms=stamp,wait_sec=round((stamp-q['created_ms'])/1000,1))
    if old['strategy']=='early_impulse':
        setup=early_impulse_setup(frame)
        prev=feats.get('early_impulse',{})
        if not setup or setup['direction']!=old['direction'] or not prev.get('band_low',0)<price<prev.get('band_high',0) or not setup['band_low']<price<setup['band_high']:
            q['recheck_reason']='early_expired';return None
        feats['early_impulse']=setup
    if old['strategy'] in ('meme_reversal','pump_dump'):
        setup=dict(feats['meme_reversal'])
        steps=max(0,(int(frame['timestamp'].iloc[-1])+INTERVAL_MS[tf]-f['smart_entry']['origin_ms'])//INTERVAL_MS[tf])
        # Do not extend the validity of the original reversal geometry.
        if steps>0 and setup['post_bars']+steps>5:return None
        setup['post_bars']+=steps
        if steps and setup.get('pattern')=='exhaustion':return None
        feats['meme_reversal']=setup
    c=dict(old,entry=price,decision_ms=stamp,confidence=float(f.get('setup_confidence',65)),
           regime=market_regime(dfs['1h'],dfs['4h'],dfs['15m'],dfs['5m']),features=feats,status='rejected',_klines=frames[tf])
    if not validate_signal_levels(c) or weighted_rr(c)<float(old.get('_min_rr',0)):return None
    # Original risk bounds are not widened by a later volatility regime.
    p['min_risk_pct']=max(float(old.get('_min_risk',0)),p['min_risk_pct'])
    p['max_risk_pct']=min(float(old.get('_max_risk',100)),p['max_risk_pct'])
    if EXCHANGE=='bybit':
        flow_tf='1h' if tf=='4h' else tf
        cvd_live_frame(sym,flow_tf,dfs[flow_tf],now)
    ticker=ticker_for(sym)
    if not ticker or ticker.get('source')!='ws':q['recheck_reason']='ticker_ws_missing';return None
    av=_safe_num(atr(frame['high'],frame['low'],frame['close']).iloc[-1],0)
    if (av<=0 or av/price*100<p.get('min_atr_pct',.025)
            or ticker['volume']<max(get_dynamic_min_volume(p),get_dynamic_min_volume(get_coin_profile(sym)))):return None
    ctx=dict(volume24=ticker['volume'],funding_pct=fetch_funding_ws(sym),
             oi_change=candidate_oi(sym,request=False),news_blocked=False,public_news=news,no_oi_request=True,
             btc=klines_to_df(contiguous_closed_bars(kline_ws.get_klines('BTCUSDT','15m',150),'15m',now)))
    reason=liquidity_at_touch(c,q,av)
    if reason:q['recheck_reason']=reason;return None
    original=f.get('core_v17') or {}
    ctx.update(core_original_pattern=original.get('pattern'),core_original_symbol=sym)
    reason=engine._evaluate(c,p,frame,av,dfs['15m'],dfs['1h'],dfs['4h'],ctx,price,False)
    if reason!='passed':q['recheck_reason']=reason;return None
    changed=direction_recheck(c,old,frame,now)
    if changed:q['recheck_reason']='dir:'+changed;return None
    gate=selection_gate(c)
    if gate:q['recheck_reason']='gate:'+gate;return None
    if not selection_preflight(c):q['recheck_reason']='delivery_preflight';return None
    if q['owner']:c['leverage']=min(c['leverage'],5)
    return c

def smart_observe(q,reason):
    reason=str(reason)[:100]
    with _smart_lock:
        if q.get('last_status')!=reason:
            q['last_status']=reason
            key='watch:'+reason
            _smart_counts[key]=_smart_counts.get(key,0)+1

def smart_entry_tick():
    global _smart_last_auto_slot
    now=int(time.time()*1000)
    with _smart_lock:
        pending=list(_smart_pending.values())
    ready=[]
    for q in pending:
        try:
            sig=q['sig']
            if now>=q['deadline_ms']:
                smart_transition(q,'expired','deadline')
                continue
            saved_direction=sig['features'].get('direction_check')
            if saved_direction and saved_direction.get('mode')!=direction_mode(sig['strategy']):
                smart_transition(q,'cancelled','direction_mode_changed')
                continue
            if not is_strategy_live(sig['strategy']) or not is_symbol_enabled(sig['symbol']):
                smart_transition(q,'cancelled','disabled')
                continue
            quote=smart_entry_quote(sig)
            bars=kline_ws.get_klines(sig['symbol'],'5m',SMART_WAIT_MIN.get(sig.get('_tf'),20)//5+4,closed_only=False,contiguous=False)
            status,touch=smart_touch(q,quote,int(time.time()*1000),bars)
            if status!='touch':smart_observe(q,status)
            if status=='invalidated':
                smart_transition(q,'cancelled','invalidated_before_entry')
            elif status=='touch' and now>=q.get('next_check_ms',0):
                book_reason=entry_book_guard(sig)
                if book_reason:smart_observe(q,book_reason)
                else:ready.append((q,touch,quote[2]))
        except Exception as e:
            log_error('smart_watch',e)
    # Compare simultaneously reached auto entries; still max ONE auto signal in
    # actual dispatch 5m window, not merely one per historical setup window.
    ready.sort(key=lambda x:(-float(x[0]['sig'].get('features',{}).get('selection',{}).get('rank',0)),x[0]['id']))
    for q,(price,stamp),quote_source in ready:
        try:
            slot=int(time.time()*1000)//300000*300000
            if not q['owner'] and slot==_smart_last_auto_slot and not smart_owns_auto_slot(q,slot):continue
            q['next_check_ms']=int(time.time()*1000)+8000
            sig=smart_recheck(q,price,stamp)
            if not sig:
                smart_observe(q,'recheck:'+str(q.get('recheck_reason','not_passed')))
                # A failed fresh check never authorizes a signal. It can become
                # valid later only on another fresh in-zone quote before expiry.
                continue
            sig['features']['smart_entry']['quote_source']=quote_source
            # Re-observe price after evaluating; avoid stale zone after a slow DB call.
            fresh=smart_entry_quote(sig)
            state,new=smart_touch(q,fresh,int(time.time()*1000),
                                  kline_ws.get_klines(sig['symbol'],'5m',SMART_WAIT_MIN.get(sig.get('_tf'),20)//5+4,closed_only=False,contiguous=False))
            if state!='touch' or abs(new[0]-sig['entry'])/sig['entry']>.0005:
                smart_observe(q,'price_left_zone')
                continue
            book_reason=entry_book_guard(sig,final=True)
            if book_reason:
                smart_observe(q,book_reason)
                continue
            liquidity_reason=liquidity_delivery_reason(sig)
            if liquidity_reason:smart_observe(q,liquidity_reason);continue
            if rate_limiter.blocks_live_signals() or is_news_blackout():
                smart_observe(q,'hard_api_or_news_guard')
                continue
            public_reason=public_news_block_reason(sig['symbol'])
            if public_reason:
                smart_observe(q,public_reason)
                continue
            if not q['owner']:
                slot=int(time.time()*1000)//300000*300000
                same_watch=smart_owns_auto_slot(q,slot)
                if not same_watch:
                    if slot==_smart_last_auto_slot:continue
                    if not claim_auto_window(slot):
                        _smart_last_auto_slot=slot
                        continue
                _smart_last_auto_slot=slot
            else:
                slot=-1
            if not smart_claim(q,slot):continue
            # At-most-once after atomic claim (including timeout/uncertain result).
            scanner.mark(sig['symbol'],'queued')
            report=broadcast(sig,ttl_hours=SIGNAL_TTL_HOURS,requester_id=q['owner'] or None)
            retried=smart_retry_after_no_send(q,report)
            detail=str(report.get('reason') or 'delivered')
            if report.get('guard_reason'):detail+=':'+str(report['guard_reason'])
            if retried:
                detail='waiting_retry:'+detail
                _selection_count('smart_retry_queued')
            else:
                db.execute(f"UPDATE {SMART_TABLE} SET status=?,reason=? WHERE id=? AND engine=? AND status='claimed' AND delivery_retries=?",
                           ('sent' if report.get('sent',0)>0 else 'failed',detail[:100],q['id'],ENGINE_VERSION,q.get('delivery_retries',0)),strict=True)
                _selection_count('smart_delivered' if report.get('sent',0)>0 else 'smart_delivery_failed')
            if not q['owner']:
                origin=q['sig']['features']['smart_entry']['origin_ms']
                with _broadcast_pending_lock:
                    if _selection_last.get('stamp')==origin:
                        _selection_last.update(reason=detail,sent=int(report.get('sent',0)))
            # Do not block auto processing with many manual requests per tick.
            break
        except Exception as e:
            log_error('smart_activate',e)

def smart_watch_symbols():
    with _smart_lock:
        return list(dict.fromkeys(q['sig']['symbol'] for q in _smart_pending.values()
                                  if q['deadline_ms']>int(time.time()*1000)))

def smart_status():
    with _smart_lock:
        return dict(pending=len(_smart_pending),counts=dict(_smart_counts))

def cmd_pending(chat_id):
    if chat_id not in ADMIN_IDS:return
    with _smart_lock:
        rows=sorted(_smart_pending.values(),key=lambda q:q['deadline_ms'])
        counts=dict(_smart_counts)
    now=int(time.time()*1000)
    lines=[f'⏳ <b>ОЖИДАЮТ ТВХ ({len(rows)})</b>']
    for q in rows[:10]:
        s=q['sig']
        e=html.escape(ChartGenerator._fmt(s['entry'],s['symbol']))
        lines.append(f"#{html.escape(s['symbol'])} {s['direction']} · {e} · {max(0,(q['deadline_ms']-now)//60000)}м · {'AUTO' if not q['owner'] else 'MANUAL'} · повтор {q.get('delivery_retries',0)}/{SMART_DELIVERY_RETRIES} · {html.escape(str(q.get('last_status','ожидание')))}")
        if EXCHANGE=='bybit' and BYBIT_ENTRY_BOOK_ENABLED:
            lines.append(html.escape(bybit_entry_book.diagnostics(s['symbol'])))
        quote=smart_entry_quote(s)
        if quote:
            lines.append(html.escape(f"Цена для ТВХ: {quote[0]:.8g} · {quote[2]} · {max(0,(now-quote[1])/1000):.1f}с"))
        else:lines.append('Цена для ТВХ: нет свежей')
    if len(rows)>10:lines.append(f'Ещё {len(rows)-10}')
    if not rows:lines.append('Нет ожиданий.')
    if counts:lines.append('\n'+html.escape(', '.join(f'{k}: {v}' for k,v in sorted(counts.items()))[:650]))
    lines.append('/pending_history — завершённые ожидания · /barrier_watch — наблюдения пробоя')
    for chunk in report_line_chunks(lines):tg_send(chat_id,chunk,main_menu(True))


# ==================== SCANNER ====================
class Scanner:
    def __init__(self,workers=SCAN_WORKERS):
        self.workers=workers
        self._pool=ThreadPoolExecutor(max_workers=workers,thread_name_prefix='event_scan')
        self._inflight=set()
        self.last=0
        self._stats_lock=threading.Lock()
        self._scan_lock=threading.Lock()
        self._done_events={}
        self._done_lock=threading.Lock()
        self._coverage={}
        self._coverage_lock=threading.Lock()
        self._setup_lock=threading.Lock()
        self._setup_results=OrderedDict()

    def remember_setups(self,symbol,diagnostics):
        now=time.time()
        with self._setup_lock:
            for name,(stamp,stage,reason) in diagnostics.items():
                key=(symbol,name,stamp)
                self._setup_results[key]=(now,stage,reason)
                self._setup_results.move_to_end(key)
            while self._setup_results:
                first=next(iter(self._setup_results))
                if len(self._setup_results)<=20000 and now-self._setup_results[first][0]<=900:break
                self._setup_results.popitem(last=False)

    def setup_summary(self,seconds=900):
        cutoff=time.time()-seconds
        out={}
        with self._setup_lock:
            for (symbol,name,stamp),(ts,stage,reason) in self._setup_results.items():
                if ts<cutoff:continue
                row=out.setdefault(name,{})
                key=(stage,reason)
                row[key]=row.get(key,0)+1
        return out

    @property
    def symbols(self):
        return scan_universe()

    def mark(self,sym,stage):
        with self._coverage_lock:
            self._coverage.setdefault(sym,{})[stage]=time.time()

    def coverage(self,seconds=300):
        now=time.time()
        allowed=set(self.symbols)
        with self._coverage_lock:
            result={stage:sum(sym in allowed and 0<=now-v.get(stage,0)<=seconds
                              for sym,v in self._coverage.items()) for stage in
                    ('processed','volume','history','analyze','candidate','eligible','queued','ticker_missing','stale','expired','volume_low')}
            result['no_setup']=sum(sym in allowed and 0<=now-v.get('no_setup',0)<=seconds
                                   and now-v.get('candidate',0)>seconds for sym,v in self._coverage.items())
            return result

    def seed(self,force=False):
        now_ms=int(time.time()*1000)
        tickers=fetch_all_tickers_24h()
        for sym in sorted(self.symbols,key=lambda s:tickers.get(s,{}).get('volume',0),reverse=True):
            for tf in sorted(LIVE_SIGNAL_TFS,key=INTERVAL_MS.get):
                bars=kline_ws.get_klines(sym,tf,1)
                if bars and 0<=now_ms-(bars[-1]['close_time']+1)<SELECTION_COLLECT_SEC*1000:
                    candle_events.push(sym,tf,bars[-1]['close_time']+1,force)

    def scan_once(self,force=False):
        if not self._scan_lock.acquire(blocking=False):
            return False
        try:
            self._inflight={f for f in self._inflight if not f.done()}
            if self._inflight:
                return False
            if force or time.time()-self.last>=60:
                self.last=time.time()
                self.seed(force)
            tasks=candle_events.drain()
            if not tasks:
                return False
            allowed=set(self.symbols)
            stats={'total':0,'passed_volume':0,'passed_analyze':0,'signals':0,'ts':time.time()}
            chosen=[(sym,events) for sym,events in tasks.items() if sym in allowed]
            stats['total']=len(chosen)
            futs={self._pool.submit(self._one,sym,stats,events,True):sym for sym,events in chosen}
            self._inflight=set(futs)
            stats['timed_out']=0
            try:
                for f in as_completed(futs, timeout=SCAN_TIMEOUT_SEC):
                    try:
                        results=f.result()
                        for result in results or ():
                            queue_broadcast(result)
                    except Exception as e:
                        log_error('event_scan',e)
            except TimeoutError:
                stats['timed_out']=sum(not f.done() for f in futs)
                for f in futs:
                    f.cancel()
                log_error('event_scan','Batch timed out; no overlapping batch while running workers finish')
            with self._stats_lock:
                stats['elapsed_sec']=round(time.time()-stats['ts'],2)
                snapshot=dict(stats)
            with _scan_stats_lock:
                scan_stats.update(snapshot)
            return True
        finally:
            self._scan_lock.release()

    def _one(self,symbol,stats=None,events=None,all_candidates=False):
        def mark(stage):
            if stats is not None:
                self.mark(symbol,stage)
        try:
            if not is_symbol_enabled(symbol):
                return None
            mark('processed')
            now=int(time.time()*1000)
            if events is not None:
                events={tf:e for tf,e in events.items() if tf in LIVE_SIGNAL_TFS and 0<=now-e[0]<SELECTION_COLLECT_SEC*1000}
                if not events:
                    mark('expired')
                    _reject('expired_event',symbol)
                    return None
            d24=ticker_for(symbol)
            if d24 is None:
                mark('ticker_missing')
                _reject('ticker_missing_or_stale',symbol)
                if stats is not None: candle_events.defer(symbol,events)
                return None
            if d24['volume']<get_dynamic_min_volume(get_coin_profile(symbol)):
                mark('volume_low')
                _reject('actual_volume_low',symbol)
                return None
            mark('volume')
            news=public_news_snapshot(symbol,track=True)
            if stats is not None:
                with self._stats_lock: stats['passed_volume']+=1
            if not all(kline_ws.history_ready(symbol,tf) for tf in ('5m','15m')):
                _reject('history_not_ready',symbol)
                if stats is not None: candle_events.defer(symbol,events)
                return None
            mark('history')
            price=kline_ws.get_analysis_price(symbol)
            if price<=0:
                mark('stale')
                _reject('stale_ws_price',symbol)
                if stats is not None: candle_events.defer(symbol,events)
                return None
            frames={tf:kline_ws.get_klines(symbol,tf,150)
                    if kline_ws.history_ready(symbol,tf) else [] for tf in ('5m','15m','1h','4h')}
            now=int(time.time()*1000)
            chosen=set()
            for tf in sorted(LIVE_SIGNAL_TFS,key=INTERVAL_MS.get):
                data=frames[tf]
                if not data:
                    continue
                stamp=int(data[-1]['close_time'])+1
                if not 0<=now-stamp<=EVENT_FRESH_SEC*1000:
                    continue
                if events is not None:
                    event=events.get(tf)
                    if not event or stamp<event[0]:
                        continue
                    key=(symbol,tf)
                    with self._done_lock:
                        if stamp<=self._done_events.get(key,0) and not event[1]:
                            continue
                chosen.add(tf)
            if not chosen:
                return None
            mark('analyze')
            if stats is not None:
                with self._stats_lock: stats['passed_analyze']+=1
            diagnostics={} if stats is not None else None
            candidates=engine.analyze_all(symbol,frames['5m'],frames['15m'],frames['1h'],frames['4h'],price,
                               timeframes=chosen,volume24=d24['volume'],decision_ms=now,diagnostics=diagnostics,
                               market_context={'public_news':news,'barrier_watch_live':bool(stats is not None and events is not None and all_candidates)})
            if diagnostics is not None:self.remember_setups(symbol,diagnostics)
            deferred=set()
            if events is not None and stats is not None:
                pending={c['_tf'] for c in candidates if c.get('reason') in ('quality_oi_pending','watch_cvd_missing','watch_oi_missing')}
                # Last publicTrade / funding / ticker may arrive just after the kline.
                # Retry missing evidence (never opposing CVD), even if another strategy passed.
                if EXCHANGE=='bybit' and not rate_limiter.blocks_live_signals():
                    for c in candidates:
                        f=c.get('features') or {}
                        reason=c.get('reason')
                        missing=(reason in ('early_cvd_missing','ticker_ws_missing','funding_missing')
                                 or (reason=='chop_breakout_unconfirmed' and f.get('cvd')=='unavailable')
                                 or (reason=='breakout_single_spike' and (f.get('entry_quality',{}).get('breakout') or {}).get('cvd3')=='unavailable')
                                 or (f.get('cvd')=='unavailable' and
                                     (reason=='quality_blocked' or (c['status']=='eligible' and selection_gate(c,planning=True)=='direction_missing'))))
                        if missing:pending.add(c['_tf'])
                if pending:deferred=candle_events.defer(symbol,{tf:events[tf] for tf in pending if tf in events})
            if events is not None:
                with self._done_lock:
                    for tf in chosen-deferred:
                        key=(symbol,tf)
                        self._done_events[key]=int(frames[tf][-1]['close_time'])+1
                    while len(self._done_events)>5000:
                        self._done_events.pop(next(iter(self._done_events)))
            if candidates:
                mark('candidate')
            else:
                mark('no_setup')
            eligible=sorted((c for c in candidates if c['status']=='eligible'),key=lambda c:(c['confidence'],target_reach(c)),reverse=True)
            if eligible:
                mark('eligible')
            available=[]
            cooldown_cache={}
            for sig in eligible:
                # The TOP-1 selector will check cooldown only for ranked
                # finalists, instead of requesting the DB for every strategy.
                if not all_candidates:
                    direction=sig['direction']
                    if direction not in cooldown_cache:
                        cooldown_cache[direction]=check_cooldown(sig['symbol'],direction)
                    if not cooldown_cache[direction]:
                        _reject('cooldown',symbol)
                        continue
                sig['_klines']=frames[sig['_tf']]
                available.append(sig)
            if available and stats is not None:
                with self._stats_lock: stats['signals']+=len(available)
            if all_candidates:
                return available
            return available[0] if available else None
        except Exception as e:
            log_error('scan_one',f'{symbol}: {e}')
            return None


scanner=Scanner(workers=SCAN_WORKERS)
manual_scan_pool=ThreadPoolExecutor(max_workers=2,thread_name_prefix='manual_scan')


# ==================== SIGNAL ENGINE ====================
def contiguous_closed_bars(bars, tf, now_ms):
    step=INTERVAL_MS[tf]
    clean={}
    for bar in bars:
        try:
            ts=int(bar['timestamp'])
            if (bar.get('closed',True) and ts+step<=now_ms
                and KlineStreamManager._valid_timed_bar(bar,tf,now_ms)):
                clean[ts]=bar
        except (ValueError, TypeError, KeyError, OverflowError):
            continue
    ordered=[clean[k] for k in sorted(clean)]
    if not ordered or ordered[-1]['timestamp']+step != now_ms//step*step:
        return []
    i=len(ordered)-1
    while i and ordered[i]['timestamp']-ordered[i-1]['timestamp']==step:
        i-=1
    return ordered[i:]


def bounce_direction_from_close(support,resistance,open_price,close_price):
    try:
        sup,res,co,cc=map(float,(support,resistance,open_price,close_price))
        if not all(math.isfinite(x) and x>0 for x in (sup,res,co,cc)) or sup>=res:
            return None
        if sup<=cc<res and (cc-sup)/sup*100<3.0 and cc>co:
            return 'LONG'
        if sup<cc<=res and (res-cc)/cc*100<3.0 and cc<co:
            return 'SHORT'
    except (ValueError,TypeError,ZeroDivisionError):
        pass
    return None


def quality_alternative_score(strategy,points):
    kind='trend' if strategy in ('trend','trend_4h') else 'oi' if strategy=='oi_divergence' else 'breakout' if strategy in QUALITY_BREAKOUT|{'meme_momentum','pump_dump','early_impulse'} else 'reversal'
    total=0.
    for key,weight in QUALITY_BASE_WEIGHTS.items():
        value=_safe_num(points.get(key))
        if value is None or not 0<=value<=weight:return None
        total+=QUALITY_WEIGHTS[kind][key]*value/weight
    return round(min(100,max(0,total)),1)


def quality_confirmations(c,frame,df15,df1h):
    # All frames came from contiguous closed bars, no intrabar/future levels.
    sign=1 if c['direction']=='LONG' else -1
    want='БЫЧИЙ' if sign==1 else 'МЕДВЕЖИЙ'
    t15=detect_trend(df15['close']) if len(df15)>=50 else None
    t1h=detect_trend(df1h['close']) if len(df1h)>=50 else None
    trend=bool(t15==want and t1h==want) if t15 is not None and t1h is not None else None
    against='МЕДВЕЖИЙ' if sign==1 else 'БЫЧИЙ'
    # A neutral/missing second timeframe never counts as a second confirmation.
    # An explicitly opposing timeframe prevents adaptive trend credit.
    adaptive_trend=(None if t15 is None and t1h is None else
                    bool(want in (t15,t1h) and against not in (t15,t1h)))
    f=c['features'];cvd=f.get('cvd')
    oi=_safe_num(f.get('oi_change'))
    bars=frame.tail(100).to_dict('records')
    last=bars[-1];price=float(c['entry']);atr_v=max(price*float(f.get('atr_pct',0))/100,price*1e-8)
    retest=fakeout=True;level=None
    applies=c['strategy'] in QUALITY_BREAKOUT
    if applies:
        retest=False
        squeeze=c['strategy']=='squeeze_breakout'
        window=12 if squeeze else 20
        widths=bollinger(frame['close'])[3].tail(100).reset_index(drop=True) if squeeze else None
        volumes=volume_surge(frame['volume']).tail(100).reset_index(drop=True) if squeeze else None
        def squeeze_release(j):
            if not squeeze:return True
            if j<2:return False
            hist=widths.iloc[:j-1].tail(80).dropna()
            prior=_safe_num(widths.iloc[j-1]);current=_safe_num(widths.iloc[j])
            return bool(len(hist)>=20 and prior is not None and current is not None
                        and prior<=hist.quantile(.2) and current>prior and _safe_num(volumes.iloc[j],0)>=1.2)
        for j in range(len(bars)-2,max(window-1,len(bars)-6),-1):
            history=bars[j-window:j]
            if len(history)<window or not squeeze_release(j):continue
            lev=max(x['high'] for x in history) if sign==1 else min(x['low'] for x in history)
            if sign*(bars[j]['close']-lev)<=.1*atr_v:continue
            touched=(last['low']<=lev+.25*atr_v and last['low']>=lev-.5*atr_v) if sign==1 else (last['high']>=lev-.25*atr_v and last['high']<=lev+.5*atr_v)
            if touched and sign*(last['close']-lev)>0 and sign*(last['close']-last['open'])>0:
                retest=True;level=lev;break
        if level is None:
            history=bars[-(window+1):-1]
            level=max(x['high'] for x in history) if sign==1 else min(x['low'] for x in history)
        body=sign*(last['close']-last['open'])/max(last['high']-last['low'],1e-12)
        fakeout=bool(squeeze_release(len(bars)-1) and sign*(last['close']-level)>=.1*atr_v and body>=.5 and float(f.get('volume_ratio') or 0)>=1.2)
        if squeeze and retest:fakeout=False  # same structural event, not two confirmations
        if c['strategy'] in BREAKOUT_RETEST_STRATEGIES and isinstance(f.get('breakout_retest'),dict):
            retest=breakout_frozen_check(c,frame) is None
            # A genuine retest is one structural confirm; do not double count it.
            fakeout=False
    levels=[]
    for i in range(2,len(bars)-2):
        v=bars[i]['high'] if sign==1 else bars[i]['low']
        others=[bars[k]['high' if sign==1 else 'low'] for k in (i-2,i-1,i+1,i+2)]
        if all(sign*(v-x)>0 for x in others) and sign*(v-price)>0:levels.append(v)
    raw_nearest=(min(levels) if sign==1 else max(levels)) if levels else None
    structural=_snapshot_structure_levels(c)
    if structural is not None:
        geom=f['exit_geometry']
        context=[float(v) for v in geom.get('context_levels',[]) if _safe_num(v) is not None and float(v)>0]
        all_forward=[v for v in structural+context if sign*(v-price)>price*1e-10]
        # Context retains the old conservative full-clearance flag; it is
        # not a second hard veto in adaptive mode. Explicit space profiles
        # still require it, and TOP-1 prefers unobstructed paths.
        raw_nearest=min(all_forward,key=lambda v:sign*(v-price),default=None)
        levels=[v for v in structural if sign*(v-price)>price*1e-10]
    nearest=(min(levels) if sign==1 else max(levels)) if levels else None
    space=raw_nearest is None or sign*(raw_nearest-c['take_profit1'])>=0
    risk=abs(price-float(c.get('stop_loss',price)))
    goal=abs(float(c['take_profit1'])-price)
    factor=.6 if c['strategy'] in QUALITY_BREAKOUT|{'trend','trend_4h','meme_momentum','pump_dump'} else .4
    minimum_space=min(goal,max(.5*atr_v,factor*risk))
    clearance=sign*(nearest-price) if nearest is not None else None
    adaptive_space=nearest is None or clearance>=minimum_space
    return dict(trend=trend,cvd=None if cvd not in ('aligned','against','neutral') else cvd=='aligned',
                oi=None if oi is None else bool(oi>=.5),retest=bool(retest),fakeout=bool(fakeout),
                space=bool(space),breakout_applicable=bool(applies),nearest_level=float(nearest) if nearest is not None else None,
                raw_nearest_level=float(raw_nearest) if raw_nearest is not None else None,
                barrier_model='structural' if structural is not None else 'legacy',
                trend_15m=t15,trend_1h=t1h,adaptive_trend=adaptive_trend,adaptive_space=bool(adaptive_space),
                minimum_space_pct=100*minimum_space/price,clearance_pct=100*clearance/price if clearance is not None else None)


# ==================== PRE-IMPULSE / REALISTIC TARGETS ====================
# All detector inputs are closed, contiguous candles supplied by analyze_all.
# Limits are conservative heuristics, not fitted probabilities or guarantees.
TARGET_LIMITS = {
    # TF: max risk %, TP1/2/3 max %, TP1/2/3 reference true-range multiples
    '5m': (5., (6., 9., 12.), (4., 6., 8.)),
    '15m': (7., (9., 13., 18.), (4.5, 6.5, 8.5)),
    '1h': (9., (13., 19., 25.), (4.5, 6.5, 8.5)),
    '4h': (12., (18., 26., 35.), (4., 5.5, 7.)),
}

def reference_range(frame):
    """Robust pre-move TR. Exclude the last six bars and use price units."""
    if len(frame)<35:return None
    h,l,c=(pd.to_numeric(frame[k],errors='coerce') for k in ('high','low','close'))
    tr=pd.concat((h-l,(h-c.shift()).abs(),(l-c.shift()).abs()),axis=1).max(axis=1)
    ref=_safe_num(tr.iloc[-36:-6].median())
    return ref if ref is not None and ref>0 else None


def target_caps(sig,ref,extension=0.):
    tf=sig.get('_tf') or STRATEGY_TF.get(sig['strategy'])
    e=float(sig['entry'])
    _,pcts,mults=TARGET_LIMITS[tf]
    normal=[min(e*pct/100,ref*mult) for pct,mult in zip(pcts,mults)]
    # Only later targets may use an actual previously traded structural range.
    # TP1 remains local. This is not a forecast and doesn't raise the score.
    if sig['strategy'] in ('liquidity_sweep','sweep_1h','meme_reversal','pump_dump','smart_money','trend','trend_4h'):
        return [normal[0],max(normal[1],extension*.62),max(normal[2],extension)],normal
    return normal,normal


def target_guard(sig,frame,av):
    """Preserve supported distant TP2/3; shorten unsupported levels only."""
    tf=sig.get('_tf') or STRATEGY_TF.get(sig['strategy'])
    if tf not in TARGET_LIMITS:return 'target_tf_unknown'
    e=float(sig['entry']); sign=1 if sig['direction']=='LONG' else -1
    risk=abs(e-float(sig['stop_loss']))
    ref=reference_range(frame)
    if ref is None:return 'target_history_missing'
    ref=min(ref*1.35,float(av))
    if not math.isfinite(ref) or ref<=0:return 'target_history_missing'
    max_risk,_,_=TARGET_LIMITS[tf]
    if risk/e*100>max_risk+1e-8:return 'target_risk_excessive'
    raw=[sign*(float(sig[f'take_profit{i}'])-e) for i in (1,2,3)]
    # Real traded range, excluding the last three candles. Distant targets
    # are eligible only within the earlier range in the trade direction.
    history=frame.iloc[-min(len(frame),int(86400000/INTERVAL_MS[tf])+3):-3]
    barrier=float(history['high'].max() if sign==1 else history['low'].min())
    extension=max(0.,sign*(barrier-e))
    caps,normal=target_caps(sig,ref,extension)
    distances=[min(x,y) for x,y in zip(raw,caps)]
    gap=exit_target_gap(sig,ref,risk)
    # Backward pass only SHORTENS targets when a cap compresses neighboring TPs.
    # No minimum RR or first-target distance is waived.
    for i in (1,0):
        distances[i]=min(distances[i],distances[i+1]-gap)
    tol=max(1e-15,e*1e-10)
    for i,d in enumerate(distances,1):
        sig[f'take_profit{i}']=e+sign*d
    if not align_exit_levels(sig,adjust_stop=False):
        return 'tick_geometry'
    distances=[sign*(float(sig[f'take_profit{i}'])-e) for i in (1,2,3)]
    if distances[0]+tol<max(gap,1.05*risk) or any(b-a+tol<gap for a,b in zip(distances,distances[1:])):
        return 'target_geometry'
    # Weighted bounded reward: distant TP2/3 cannot rescue a poor local setup.
    conservative_rr=sum(w*min(d,n) for w,d,n in zip(TP_WEIGHTS,distances,normal))/risk
    utilization=max(min(2.,d/n) for d,n in zip(distances,normal))
    snapshot=dict(version=1,tf=tf,ref=ref,caps=caps,barrier=barrier,original_entry=e,
                  conservative_rr=float(conservative_rr),
                  raw_pct=[100*d/e for d in raw],reach=round(max(0.,1.-.4*utilization),4),
                  clipped=any(d+1e-10<x for d,x in zip(distances,raw)))
    sig['features']['target_guard']=snapshot
    return None if validate_signal_levels(sig) else 'target_geometry'


def target_guard_valid(sig):
    f=sig.get('features',{}).get('target_guard')
    if not isinstance(f,dict) or f.get('version')!=1 or not validate_signal_levels(sig):return False
    tf=sig.get('_tf') or STRATEGY_TF.get(sig['strategy'])
    if tf not in TARGET_LIMITS or f.get('tf')!=tf:return False
    ref=_safe_num(f.get('ref')); e=float(sig['entry'])
    if ref is None or ref<=0:return False
    max_risk,_,_=TARGET_LIMITS[tf]
    risk=abs(e-float(sig['stop_loss']))
    if risk/e*100>max_risk+1e-8:return False
    sign=1 if sig['direction']=='LONG' else -1
    barrier=_safe_num(f.get('barrier'),e)
    extension=max(0.,sign*(barrier-e))
    distances=[abs(float(sig[f'take_profit{i}'])-e) for i in (1,2,3)]
    caps,normal=target_caps(sig,ref,extension)
    gap=exit_target_gap(sig,ref,risk)
    tol=max(1e-15,e*1e-9)
    return (distances[0]+tol>=max(gap,1.05*risk)
            and all(b-a+tol>=gap for a,b in zip(distances,distances[1:]))
            and all(d<=cap+tol for d,cap in zip(distances,caps)))



# ==================== ENTRY QUALITY V16.4 ====================
# Guarded defaults are hypotheses; "observe" records exactly the same reasons
# without a second trade/shadow position. Replay compares both on identical CSV.
ENTRY_GUARD_MODE=os.getenv('ENTRY_GUARD_MODE','guarded').strip().lower()
if ENTRY_GUARD_MODE not in ('guarded','observe'):
    ENTRY_GUARD_MODE='guarded'
try:
    ENTRY_MODEL_COST_PCT=float(os.getenv('ENTRY_MODEL_COST_PCT',str(SELECTION_COST_PCT)))
    if not math.isfinite(ENTRY_MODEL_COST_PCT) or not 0<=ENTRY_MODEL_COST_PCT<=2:raise ValueError()
except ValueError:ENTRY_MODEL_COST_PCT=SELECTION_COST_PCT
ENTRY_MIN_NET_RR=1.0

def entry_cost_snapshot(sig,cost=ENTRY_MODEL_COST_PCT):
    e=float(sig['entry'])
    risk=100*abs(e-float(sig['stop_loss']))/e
    weighted=100*sum(w*abs(e-float(sig[f'take_profit{i}'])) for i,w in enumerate(TP_WEIGHTS,1))/e
    first=100*abs(e-float(sig['take_profit1']))/e
    net_rr=(weighted-cost)/(risk+cost) if risk+cost>0 else 0
    return dict(cost_pct=cost,gross_risk_pct=risk,gross_reward_pct=weighted,
                tp1_pct=first,net_reward_pct=weighted-cost,net_rr=net_rr)

def entry_cost_reason(snapshot):
    if snapshot['net_rr']+1e-8<ENTRY_MIN_NET_RR:return 'entry_net_rr_low'
    if snapshot['tp1_pct']<=snapshot['cost_pct']:return 'entry_tp1_cost_low'
    return ''

# ==================== STRUCTURAL EXIT GEOMETRY V16.4.2 ====================
# Fixed, testable hypotheses, not a calibrated probability or optimal settings.
# Higher timeframes use their own wider geometry when explicitly enabled.
# Already delivered positions are unchanged.
EXIT_MIN_ATR={'5m':1.20,'15m':1.50,'1h':1.50,'4h':1.80}
EXIT_MIN_PCT={'5m':.45,'15m':.60,'1h':.90,'4h':1.40}
EXIT_MEME_MIN_PCT={'5m':.75,'15m':1.00,'1h':1.20,'4h':2.00}
EXIT_MIN_TP1_R=1.20
EXIT_MIN_TP1_COST_MULT=3.0
EXIT_MIN_NET_RR=1.30
EXIT_MIN_GAP_R=.25
EXIT_MIN_GAP_ATR=.20
EXIT_SWING_BUFFER_ATR=.20
EXIT_TARGET_BUFFER_ATR=.10
# Only these strategies originally project risk-multiple targets. Fixed objectives
# of VWAP, range, bounce, sweep and post-impulse reversals must not be extended.
EXIT_DYNAMIC_TARGETS=frozenset(('breakout','bos_choch','orderblock_fvg','squeeze_breakout',
                                'oi_divergence','smart_money','meme_momentum','early_impulse',
                                'breakout_1h','breakout_4h','trend','trend_4h'))

def exit_target_gap(sig,ref,risk):
    base=max(ref*.12,risk*.12)
    f=(sig.get('features') or {}).get('exit_geometry')
    if isinstance(f,dict) and f.get('version')==1:
        return max(base,EXIT_MIN_GAP_R*risk,EXIT_MIN_GAP_ATR*_safe_num(f.get('atr'),0))
    return base

def exit_geometry_tf(sig):
    return sig.get('_tf') or STRATEGY_TF.get(sig.get('strategy'))

def exit_geometry_pivots(frame,key,sign,max_bars):
    """Confirmed two-sided pivots from already closed bars only."""
    if not isinstance(frame,pd.DataFrame) or key not in frame or len(frame)<5:return []
    buf=frame[key].tail(max_bars).to_numpy(dtype=float)
    if not np.isfinite(buf).all() or (buf<=0).any():return []
    return [float(buf[i]) for i in range(2,len(buf)-2)
            if all(sign*(buf[i]-buf[j])>0 for j in (i-2,i-1,i+1,i+2))]

# Keep prior policies available for replay and already persisted watches.
# Existing deployments with EXIT_BARRIER_MODE=significant use structural v2
# for NEW setups. Explicit significant_v1 restores the old behavior.
_barrier_config=os.getenv('EXIT_BARRIER_MODE','lifecycle').strip().lower()
EXIT_BARRIER_MODE=({'significant':'lifecycle','structural':'lifecycle','lifecycle':'lifecycle',
                    'structural_v2':'structural','significant_v1':'significant','strict':'strict'}.get(_barrier_config,'strict'))
EXIT_BARRIER_MODES=('strict','significant','structural','lifecycle')
STRUCTURAL_BARRIER_MODES=('structural','lifecycle')

def exit_significant_pivots(frame,key,sign,max_bars,ref_atr,threshold):
    raw=exit_geometry_pivots(frame,key,sign,max_bars)
    if not raw or not math.isfinite(ref_atr) or ref_atr<=0:return raw
    buf=sign*frame[key].tail(max_bars).to_numpy(dtype=float)
    points=[(i,float(sign*buf[i])) for i in range(2,len(buf)-2)
            if all(buf[i]>buf[j] for j in (i-2,i-1,i+1,i+2))]
    kept=[]
    for i,price in points:
        prominence=min(buf[i]-min(buf[max(0,i-3):i]),
                       buf[i]-min(buf[i+1:i+4]))
        repeated=any(abs(i-j)>=4 and abs(price-other)<=.20*ref_atr
                     for j,other in points)
        if prominence>=threshold*ref_atr or repeated:
            kept.append(price)
    return kept


def exit_structural_pivots(frame,key,sign,max_bars,ref_atr,higher=False):
    """Classify genuine rejection, not every local extremum, using closed bars.

    A single swing requires both two-sided wick prominence and a confirmed
    move away in closes. Repeated prices need independent tests separated by
    a meaningful retracement; tiny oscillations in one price zone are not
    independent structure. Conservative fallback if reference is invalid.
    Returns {exact price: justification}; never invents or moves a level.
    """
    raw=exit_geometry_pivots(frame,key,sign,max_bars)
    if not raw:return {}
    if not math.isfinite(ref_atr) or ref_atr<=0 or 'close' not in frame:
        return {p:'unverified_strict' for p in raw}
    part=frame.tail(max_bars)
    w=sign*part[key].to_numpy(dtype=float)
    c=sign*part['close'].to_numpy(dtype=float)
    if len(c)!=len(w) or not np.isfinite(c).all() or (sign*c<=0).any():
        return {p:'unverified_strict' for p in raw}
    points=[]
    for i in range(2,len(w)-2):
        peak=float(w[i])
        if not all(peak>w[j] for j in (i-2,i-1,i+1,i+2)):continue
        # Both flanks of the wick and a real move in closed prices.
        prominence=min(peak-float(min(w[max(0,i-3):i])),
                       peak-float(min(w[i+1:i+4])))
        approach=peak-float(min(c[max(0,i-3):i]))
        departure=peak-float(min(c[i:i+4]))
        points.append((i,peak,prominence,min(approach,departure)))
    hard={}
    wick_min=(.70 if higher else .80)*ref_atr
    close_min=(.70 if higher else .80)*ref_atr
    for i,peak,prom,react in points:
        if prom>=wick_min and react>=close_min:
            hard[sign*peak]='confirmed_swing'
        elif react>=.40*ref_atr:
            for j,other,_,other_react in points:
                if abs(j-i)<6 or abs(peak-other)>.20*ref_atr or other_react<.40*ref_atr:
                    continue
                left,right=sorted((i,j))
                valley=float(min(c[left+1:right]))
                # Two similar highs/lows separated by a genuine retreat.
                if min(peak,other)-valley>=.80*ref_atr:
                    hard[sign*peak]='repeated_rejection'
                    break
    return hard


def exit_lifecycle_pivots(frame,key,sign,max_bars,ref_atr,higher=False):
    """Retire a historical barrier ONLY after confirmed two-way acceptance.

    Old rejection must be traversed in both directions, with two closed
    candles beyond a meaningful margin on each side. A new rejection or
    recent touch restores/retains the barrier. No extrapolation or future bars.
    Higher-timeframe levels require wider acceptance and remain conservative.
    """
    hard=exit_structural_pivots(frame,key,sign,max_bars,ref_atr,higher)
    if not hard or not math.isfinite(ref_atr) or ref_atr<=0:return hard,{}
    part=frame.tail(max_bars)
    w=sign*part[key].to_numpy(dtype=float)
    c=sign*part['close'].to_numpy(dtype=float)
    if not np.isfinite(w).all() or not np.isfinite(c).all():return hard,{}
    margin=(.50 if higher else .35)*ref_atr
    recent=10 if higher else 8
    retired={}
    for price,why in list(hard.items()):
        if why=='unverified_strict':continue
        level=sign*price
        # Any newer local rejection near the price resets its lifecycle,
        # including a weak pivot not individually strong enough for hard[].
        pivots=[i for i in range(2,len(w)-2) if abs(w[i]-level)<=.20*ref_atr
                and all(w[i]>w[j] for j in (i-2,i-1,i+1,i+2))]
        if not pivots:continue
        origin=max(pivots)
        if len(c)-1-origin<recent+5:continue
        above=None;below=None
        for i in range(origin+2,len(c)-1):
            if c[i]>level+margin and c[i+1]>level+margin:
                above=i+1
            elif above is not None and i>above and c[i]<level-margin and c[i+1]<level-margin:
                below=i+1
                break
        if below is None or len(c)-1-below<recent:continue
        # Fresh touch from below is potential resistance, not a retired level.
        if any(x>=level-.20*ref_atr for x in w[-recent:]):continue
        retired[price]='two_way_acceptance';del hard[price]
    return hard,retired


def _snapshot_structure_levels(sig):
    """Use the SAME frozen level list in TP, quality and Smart Entry."""
    geom=(sig.get('features') or {}).get('exit_geometry')
    if not isinstance(geom,dict) or geom.get('barrier_model') not in STRUCTURAL_BARRIER_MODES:
        return None
    levels=geom.get('pivot_levels')
    context=geom.get('context_levels')
    if not isinstance(context,list) or any(_safe_num(x) is None or float(x)<=0 for x in context):return None
    if not isinstance(levels,list) or any(_safe_num(x) is None or float(x)<=0 for x in levels):
        return None
    return [float(x) for x in levels]


def exit_geometry_levels(frame,df15,df1h,sign,tf="5m",df4h=None,av=None,mode=None,diagnostic=None):
    """Confirmed closed-bar barriers; weak isolated fluctuations are contextual."""
    mode=mode or EXIT_BARRIER_MODE
    key='high' if sign==1 else 'low'
    frames=[(tf,frame,100)]
    for context_tf,extra in (('15m',df15),('1h',df1h),('4h',df4h)):
        if INTERVAL_MS[context_tf]>INTERVAL_MS[tf] and extra is not frame and isinstance(extra,pd.DataFrame) and len(extra)>=50:
            frames.append((context_tf,extra,70))
    prices=[];raw_prices=[];counts={};sources={};justifications={};retired_sources={}
    for context_tf,bars,n in frames:
        raw=exit_geometry_pivots(bars,key,sign,n)
        ref=_safe_num(av,0) if context_tf==tf else 0.
        if context_tf!=tf or ref<=0:
            try:ref=_safe_num(atr(bars['high'],bars['low'],bars['close']).iloc[-1],0)
            except (KeyError,IndexError,TypeError,ValueError):ref=0.
        if mode=='lifecycle':
            why,retired=exit_lifecycle_pivots(bars,key,sign,n,ref,higher=context_tf!=tf)
            kept=list(why)
            for price in retired:retired_sources.setdefault(price,[]).append(context_tf)
        elif mode=='structural':
            why=exit_structural_pivots(bars,key,sign,n,ref,higher=context_tf!=tf)
            kept=list(why)
        elif mode=='significant':
            kept=exit_significant_pivots(bars,key,sign,n,ref,.35 if context_tf==tf else .25)
            why={p:'significant_v1' for p in kept}
        else:
            kept=raw;why={p:'all_pivots' for p in kept}
        prices.extend(kept);raw_prices.extend(raw)
        for price in kept:
            sources.setdefault(price,[]).append(context_tf)
            justifications.setdefault(price,[]).append(why[price])
        counts[context_tf]={'raw':len(raw),'kept':len(kept)}
    if diagnostic is not None:
        diagnostic.update(mode=mode,by_tf=counts,raw_count=len(set(raw_prices)),
                          significant_count=len(set(prices)),raw_levels=sorted(set(raw_prices)),level_sources=sources,
                          level_reasons=justifications,retired_count=len(set(retired_sources)-set(prices)),
                          retired_levels={str(p):tfs for p,tfs in retired_sources.items() if p not in prices})
    return sorted(set(prices))


def exit_geometry_first_barrier(levels,entry,sign,buffer):
    distances=[sign*(float(x)-entry)-buffer for x in levels
               if _safe_num(x) is not None and sign*(float(x)-entry)>entry*1e-10]
    return min(distances) if distances else None

def exit_geometry_metrics(sig,cost=None):
    if not validate_signal_levels(sig):return None
    f=(sig.get('features') or {}).get('exit_geometry')
    if not isinstance(f,dict) or f.get('version')!=1:return None
    cost=_safe_num(cost,_safe_num(f.get('cost_pct'),ENTRY_MODEL_COST_PCT))
    cost=entry_cost_snapshot(sig,cost)
    av=_safe_num(f.get('atr'),0)
    entry=float(sig['entry']); risk=abs(entry-float(sig['stop_loss']))
    ds=[abs(float(sig[f'take_profit{i}'])-entry) for i in (1,2,3)]
    return dict(**cost,risk_atr=risk/av if av>0 else 0.,tp1_r=ds[0]/risk,
                gap_r=min(b-a for a,b in zip(ds,ds[1:]))/risk)

def exit_geometry_reason(sig,cost=None):
    """Enforce frozen stop/target bounds and recompute for each alternative TVH.
    Does not mutate levels, including after Smart Entry or at delivery.
    """
    f=(sig.get('features') or {}).get('exit_geometry')
    if f is None:return ''  # Legacy snapshots and explicitly offline old geometry.
    if not isinstance(f,dict) or f.get('version')!=1 or not validate_signal_levels(sig):return 'exit_geometry_missing'
    tf=exit_geometry_tf(sig)
    if tf not in EXIT_MIN_ATR or f.get('tf')!=tf:return 'exit_geometry_missing'
    av=_safe_num(f.get('atr'),0); e=float(sig['entry']);sl=float(sig['stop_loss'])
    sign=1 if sig['direction']=='LONG' else -1
    protected=_safe_num(f.get('protected_stop'))
    fixed=_safe_num(f.get('fixed_stop'))
    if av<=0 or protected is None or fixed is None:return 'exit_geometry_missing'
    tol=max(1e-12,e*1e-9)
    if abs(sl-fixed)>tol or sign*(protected-sl)<-tol:return 'exit_structure_stop'
    m=exit_geometry_metrics(sig,cost)
    if m is None:return 'exit_geometry_missing'
    floor=EXIT_MEME_MIN_PCT[tf] if is_meme_symbol(sig.get('symbol','')) else EXIT_MIN_PCT[tf]
    if m['risk_atr']+1e-8<EXIT_MIN_ATR[tf]:return 'exit_stop_atr_low'
    if m['gross_risk_pct']+1e-8<max(floor,_safe_num(f.get('profile_min_pct'),0)):return 'exit_stop_pct_low'
    if m['gross_risk_pct']>_safe_num(f.get('max_risk_pct'),0)+1e-8:return 'exit_risk_excessive'
    ds=[sign*(float(sig[f'take_profit{i}'])-e) for i in (1,2,3)]
    risk=abs(e-sl)
    bounds=f.get('target_bounds')
    if not isinstance(bounds,list) or len(bounds)!=3 or any(_safe_num(x) is None for x in bounds):return 'exit_geometry_missing'
    if any(sign*(float(sig[f'take_profit{i}'])-float(bound))>tol for i,bound in enumerate(bounds,1)):
        return 'exit_target_extended'
    levels=f.get('pivot_levels')
    if not isinstance(levels,list):return 'exit_geometry_missing'
    barrier=exit_geometry_first_barrier(levels,e,sign,EXIT_TARGET_BUFFER_ATR*av)
    if barrier is not None and ds[0]>barrier+tol:return 'exit_first_barrier'
    if m['tp1_r']+1e-8<EXIT_MIN_TP1_R:return 'exit_tp1_r_low'
    if m['tp1_pct']+1e-8<EXIT_MIN_TP1_COST_MULT*m['cost_pct']:return 'exit_tp1_cost_low'
    if min(b-a for a,b in zip(ds,ds[1:]))+tol<max(EXIT_MIN_GAP_R*risk,EXIT_MIN_GAP_ATR*av):
        return 'exit_tp_gap_low'
    if m['net_rr']+1e-8<EXIT_MIN_NET_RR:return 'exit_net_rr_low'
    return ''

def prepare_exit_geometry(sig,profile,frame,df15,df1h,av,cost=None,df4h=None,barrier_mode=None):
    """Create on a new closed-bar setup only; reject, never resize on TVH.
    Targets use confirmed pivots and limited risk/TR projections; a known
    nearest barrier is not bypassed to manufacture a larger reward.
    """
    tf=exit_geometry_tf(sig)
    if tf not in EXIT_MIN_ATR:return ''
    if not validate_signal_levels(sig) or len(frame)<35 or not math.isfinite(av) or av<=0:
        return 'exit_geometry_missing'
    e=float(sig['entry']);sign=1 if sig['direction']=='LONG' else -1
    old_stop=float(sig['stop_loss'])
    old_targets=[float(sig[f'take_profit{i}']) for i in (1,2,3)]
    feat=sig.setdefault('features',{})
    original=feat.get('exit_geometry')
    recheck=isinstance(feat.get('smart_entry'),dict)
    key='low' if sign==1 else 'high'
    recent=frame[key].tail(3).to_numpy(dtype=float)
    if not np.isfinite(recent).all() or (recent<=0).any():return 'exit_geometry_missing'
    swing=sign*min(sign*float(x) for x in recent)
    pivots=exit_geometry_pivots(frame,key,-sign,14)
    if pivots:
        recent_pivot=pivots[-1]
        if sign*(e-recent_pivot)>0:swing=sign*min(sign*swing,sign*recent_pivot)
    protected=sign*min(sign*old_stop,sign*(swing-sign*EXIT_SWING_BUFFER_ATR*av))
    if isinstance(original,dict):
        previous=_safe_num(original.get('protected_stop'))
        if previous is not None:protected=sign*min(sign*protected,sign*previous)
    floor=EXIT_MEME_MIN_PCT[tf] if is_meme_symbol(sig.get('symbol','')) else EXIT_MIN_PCT[tf]
    min_pct=max(floor,float(profile['min_risk_pct']))
    max_pct=min(float(profile['max_risk_pct']),TARGET_LIMITS[tf][0])
    risk=max(sign*(e-protected),e*min_pct/100,av*EXIT_MIN_ATR[tf])
    cost=_safe_num(cost,ENTRY_MODEL_COST_PCT)
    mode=barrier_mode or EXIT_BARRIER_MODE
    if mode not in EXIT_BARRIER_MODES:mode='strict'
    # Preserve the exact old model on touch. An explicit stricter mode can
    # only add barriers; no saved strong level is ever removed.
    if recheck:
        saved=original.get('barrier_model') if isinstance(original,dict) else None
        if saved not in EXIT_BARRIER_MODES or saved=='strict' or mode=='strict':
            mode='strict'
        elif saved=='significant' or mode=='significant':
            mode='significant'
        elif saved=='structural' or mode=='structural':
            mode='structural'
        else:
            mode='lifecycle'
    details={}
    levels=exit_geometry_levels(frame,df15,df1h,sign,tf,df4h,av=av,mode=mode,diagnostic=details)
    buffer=EXIT_TARGET_BUFFER_ATR*av
    raw_levels=details.pop('raw_levels')
    level_sources=details.pop('level_sources',{})
    level_reasons=details.pop('level_reasons',{})
    if recheck and isinstance(original,dict):
        levels=sorted(set(levels+list(original.get('pivot_levels') or [])))
        raw_levels=sorted(set(raw_levels+list(original.get('context_levels') or [])+levels))
    raw_barrier=exit_geometry_first_barrier(raw_levels,e,sign,buffer)
    context_levels=sorted(set(raw_levels)-set(levels))
    contextual=exit_geometry_first_barrier(context_levels,e,sign,buffer)
    closest=exit_geometry_first_barrier(levels,e,sign,buffer)
    needed=max(EXIT_MIN_TP1_R*risk,e*EXIT_MIN_TP1_COST_MULT*cost/100)
    details.update(ignored_count=details['raw_count']-details['significant_count'],
                   frozen_kept=len(levels),risk_pct=risk/e*100,risk_abs=risk,protected_stop=float(protected),
                   forward_raw=sum(sign*(v-e)>e*1e-10 for v in raw_levels),
                   forward_hard=sum(sign*(v-e)>e*1e-10 for v in levels),
                   context_space_r=contextual/risk if contextual is not None else None,
                   model_stop=float(e-sign*risk),required_tp1_r=needed/risk,
                   raw_space_r=raw_barrier/risk if raw_barrier is not None else None,
                   kept_space_r=closest/risk if closest is not None else None,
                   first_barrier_price=e+sign*(closest+buffer) if closest is not None else None)
    if closest is not None:
        nearest=min((v for v in levels if sign*(v-e)>e*1e-10),key=lambda v:sign*(v-e),default=None)
        if nearest is not None:
            details['first_barrier_price']=float(nearest)
            details['first_barrier_tf']=list(dict.fromkeys(level_sources.get(nearest,[]))) or ['saved']
            details['first_barrier_reason']=list(dict.fromkeys(level_reasons.get(nearest,[]))) or ['frozen']
    details.update(required_tp1_price=e+sign*needed,buffer_pct=buffer/e*100,
                   space_pct=closest/e*100 if closest is not None else None,required_tp1_pct=needed/e*100)
    feat['exit_barrier_debug']=details
    if recheck:
        # Keep absolute stop and targets; additional levels can invalidate them.
        if risk>abs(e-old_stop)+max(e*1e-9,1e-12):return 'exit_touch_stop_distance'
        if closest is not None and sign*(old_targets[0]-e)>closest+max(e*1e-9,1e-12):
            return 'exit_first_barrier'
        if isinstance(original,dict):
            fixed=_safe_num(original.get('fixed_stop'))
            if fixed is None or abs(fixed-old_stop)>max(e*1e-9,1e-12):return 'exit_structure_stop'
            bounds=original.get('target_bounds')
            if not isinstance(bounds,list) or len(bounds)!=3:return 'exit_geometry_missing'
        else:
            bounds=old_targets  # an old pending signal is requalified, not repriced
        source=list(original.get('target_source') or ['frozen']*3) if isinstance(original,dict) else ['frozen']*3
        stop=old_stop
        chosen=old_targets
    else:
        if risk/e*100>max_pct+1e-8:return 'exit_risk_excessive'
        stop=e-sign*risk
        if stop<=0:return 'exit_risk_excessive'
        raw=[sign*(x-e) for x in old_targets]
        # Risk multiples are a bound, not a promise. Only projection strategies
        # can rebuild TPs; a range/VWAP/sweep/bounce may not extend old TPs.
        if sig['strategy'] in EXIT_DYNAMIC_TARGETS:
            base_strategy={'breakout_1h':'breakout','breakout_4h':'breakout','trend_4h':'trend'}.get(sig['strategy'],sig['strategy'])
            mults=profile['tp_mults'].get(base_strategy,[1.5,2.5,3.5])
            if sig['strategy']=='early_impulse':mults=[1.55,2.50,3.55]
            raw=[risk*float(m) for m in mults]
        recovery=feat.get('entry_recovery')
        if isinstance(recovery,dict):
            caps=recovery.get('base_target_caps')
            if not isinstance(caps,list) or len(caps)!=3 or any(_safe_num(x) is None for x in caps):
                return 'exit_recovery_bounds'
            # No extension compared with the original unadvertised objectives.
            raw=[min(d,sign*(float(cap)-e)) for d,cap in zip(raw,caps)]
        details.update(raw_tp1_r=raw[0]/risk,raw_tp1_price=e+sign*raw[0],
                       target_caps_abs=[e+sign*d for d in raw])
        gap=max(EXIT_MIN_GAP_R*risk,EXIT_MIN_GAP_ATR*av)
        forward=sorted(sign*(v-e)-buffer for v in levels if sign*(v-e)>e*1e-10)
        values=[];source=[]
        for i,d in enumerate(raw):
            if i==0:
                available=forward
            else:
                available=[x for x in forward if x>=values[-1]+gap]
            if available and available[0]<=d:
                d=available[0];source.append('pivot')
            else:
                source.append('bounded_projection' if sig['strategy'] in EXIT_DYNAMIC_TARGETS else 'strategy_target')
            values.append(d)
        details.update(tp1_after_barrier_r=values[0]/risk,tp1_after_barrier_price=e+sign*values[0])
        # A known obstacle is not skipped to make the setup look profitable.
        if values[0]<=0 or values[0]+e*1e-10<max(EXIT_MIN_TP1_R*risk,e*EXIT_MIN_TP1_COST_MULT*cost/100):
            return 'exit_first_barrier' if closest is not None and closest<=raw[0] else 'exit_tp1_too_close'
        if any(b-a+e*1e-10<gap for a,b in zip(values,values[1:])):return 'exit_tp_gap_low'
        chosen=[e+sign*d for d in values]
        bounds=chosen
    candidate=dict(sig,stop_loss=stop)
    for i,x in enumerate(chosen,1):candidate[f'take_profit{i}']=x
    if not align_exit_levels(candidate,adjust_stop=not recheck):return 'exit_tick_geometry'
    # Stop alignment can only increase risk. Validate all constraints after it.
    if abs(e-candidate['stop_loss'])/e*100>max_pct+1e-8:return 'exit_risk_excessive'
    if not recheck:bounds=[float(candidate[f'take_profit{i}']) for i in (1,2,3)]
    snapshot=dict(version=1,tf=tf,atr=float(av),protected_stop=float(protected),
                  fixed_stop=float(candidate['stop_loss']),
                  detector_stop=_safe_num(original.get('detector_stop'),old_stop) if isinstance(original,dict) else float(old_stop),
                  swing=float(swing),profile_min_pct=float(min_pct),max_risk_pct=float(max_pct),
                  cost_pct=float(cost),pivot_levels=levels,barrier_model=mode,
                  context_levels=context_levels if mode in STRUCTURAL_BARRIER_MODES else [],
                  target_bounds=[float(x) for x in bounds],target_source=source,
                  original_entry=_safe_num(original.get('original_entry'),e) if isinstance(original,dict) else float(e),
                  recheck=bool(recheck))
    candidate['features']=dict(feat,exit_geometry=snapshot)
    why=exit_geometry_reason(candidate,cost)
    # Later target_guard clips to its original percent / reference TR caps;
    # economics and spacing are repeated on those final rounded levels.
    sig.update(stop_loss=candidate['stop_loss'],features=candidate['features'])
    for i in (1,2,3):sig[f'take_profit{i}']=candidate[f'take_profit{i}']
    return why


# New setups only. Leave mandatory FVG, early-band and fast post-impulse
# entries in their dedicated algorithms. No strategy is disabled.
ENTRY_RECOVERY_ENABLED=os.getenv('ENTRY_RECOVERY_ENABLED','1')=='1'
ENTRY_RECOVERY_REASONS=frozenset(('exit_first_barrier','exit_tp1_too_close',
                                'exit_tp1_r_low','exit_tp1_cost_low','exit_tp_gap_low',
                                'exit_net_rr_low'))
ENTRY_RECOVERY_STRATEGIES=frozenset(('breakout','bounce','trend','range_trade','vwap_reversion',
                                    'liquidity_sweep','bos_choch','orderblock_fvg','squeeze_breakout',
                                    'breakout_1h','sweep_1h','breakout_4h','trend_4h'))
ENTRY_RECOVERY_MAX_TRIES=5


def entry_recovery_choices(sig,frame,av,risk):
    """Only observed closed-candle anchors; max 0.45 original R and 1 ATR.
    All candidates are still screened by the same direction/geometry filters.
    """
    if sig.get('strategy') not in ENTRY_RECOVERY_STRATEGIES or not direction_bars(frame,sig['_tf'],sig['decision_ms']):return []
    if not math.isfinite(av) or av<=0 or not math.isfinite(risk) or risk<=0:return []
    st=sig['strategy']; sign=1 if sig['direction']=='LONG' else -1
    e=float(sig['entry']); last=frame.iloc[-1]; prev=frame.iloc[-2]
    op=float(last['open']); cl=float(last['close'])
    lo=float(last['low']);hi=float(last['high'])
    median=_safe_num(frame['volume'].iloc[-21:-1].median(),0.)
    # Do not manufacture a pullback on a weak or opposite confirming close.
    if abs(cl-e)>max(1e-10,e*1e-8) or sign*(cl-op)<=0 or median<=0 or float(last['volume'])<.8*median:return []
    choices=[]
    ret=frozen_entry_setup(sig)
    if st in ENTRY_CONFIRM_STRATEGIES:
        if not isinstance(ret,dict):return []
        near=_safe_num(ret.get('entry_near'));far=_safe_num(ret.get('entry_far'))
        if near is None or far is None:return []
        choices=[('retest_mid',(near+far)/2),('retest_far',far),('retest_near',near)]
    else:
        front='high' if sign==1 else 'low'; back='low' if sign==1 else 'high'
        if st in ('trend','trend_4h'):
            choices.append(('ema20',_safe_num(ema(frame['close'],20).iloc[-1])))
        elif st in ('breakout_1h','breakout_4h','bos_choch','squeeze_breakout'):
            window=frame.iloc[-22:-2] if st in ('breakout_1h','breakout_4h') else frame.iloc[-21:-1] if st=='bos_choch' else frame.iloc[-13:-1]
            choices.append(('reclaimed_level',float(window[front].max() if sign==1 else window[front].min())))
        elif st in ('liquidity_sweep','sweep_1h'):
            window=frame.iloc[-26:-6]
            choices.append(('sweep_reclaim',float(window[back].min() if sign==1 else window[back].max())))
        elif st=='orderblock_fvg':
            # Only actual overlap, matching direction_pattern. Never use a
            # fabricated FVG or an arbitrary deep midpoint outside the zone.
            frozen=sig['features'].get('ob_fvg_zone')
            if isinstance(frozen,dict):
                lower=_safe_num(frozen.get('low'));upper=_safe_num(frozen.get('high'))
                if (lower is not None and upper is not None and lower<upper and lo<=upper and hi>=lower
                        and sign*(cl-(upper if sign==1 else lower))>0):
                    choices.extend([('ob_edge',upper if sign==1 else lower),('ob_mid',(lower+upper)/2)])
            else:
                past=frame.iloc[:-1];gaps=find_fvg(past,sig['direction'])
                for block in reversed(find_order_blocks(past,sig['direction'])):
                    for gap in reversed(gaps):
                        lower=max(block['low'],gap['low']);upper=min(block['high'],gap['high'])
                        if lower<upper and lo<=upper and hi>=lower and sign*(cl-(upper if sign==1 else lower))>0:
                            choices.extend([('ob_edge',upper if sign==1 else lower),('ob_mid',(lower+upper)/2)])
                            break
                    if choices:break
            if not choices:return []
        if st!='orderblock_fvg':
            pattern=direction_pattern(sig,frame,av)
            if pattern.get('ok') is True:
                level=_safe_num(pattern.get('level'))
                if level is not None:choices.append(('pattern_level',level))
            # Prior candle body edge is a real observed pullback anchor.
            choices.append(('prior_body_mid',(float(prev['open'])+float(prev['close']))/2))
            choices.extend([('body_mid',(op+cl)/2),('candle_open',op),('prior_close',float(prev['close']))])
    bound=min(.45*risk,av);seen=set();out=[]
    for route,value in choices:
        val=_safe_num(value)
        if val is None or val<=0:continue
        val=model_price_tick(val,sig['symbol'],ROUND_FLOOR if sign==1 else ROUND_CEILING)
        if val in seen or not lo<=val<=hi or not 0<sign*(e-val)<=bound+e*1e-10:continue
        if st in ENTRY_CONFIRM_STRATEGIES and not breakout_entry_allowed(sig,val):continue
        seen.add(val);out.append((route,float(val)))
        if len(out)>=ENTRY_RECOVERY_MAX_TRIES:break
    return out


def entry_recovery_preview_valid(sig,price):
    """The quote is *not* passed off as the alternative TVH.
    Require the original setup price to be fresh and both prices to be before TP1.
    """
    r=sig.get('features',{}).get('entry_recovery')
    if not isinstance(r,dict) or r.get('version')!=1:return False
    old=_safe_num(r.get('original_entry'),0);base=_safe_num(r.get('base_risk_abs'),0)
    e=_safe_num(sig.get('entry'),0); q=_safe_num(price,0)
    sl=_safe_num(sig.get('stop_loss'),0);tp=_safe_num(sig.get('take_profit1'),0)
    if min(old,base,e,q,sl,tp)<=0:return False
    sign=1 if sig['direction']=='LONG' else -1
    # Same original drift limit as regular candidates, but explicitly measured
    # from the real signal close, not the unfilled alternative price.
    return (abs(q-old)<=min(old*PRICE_DRIFT_MAX,.25*base)+old*1e-10
            and sign*(q-e)>=0 and sign*(q-sl)>0 and sign*(tp-q)>0
            and sign*(tp-old)>0)


def entry_recovery_plan_valid(sig):
    f=sig.get('features',{});r=f.get('entry_recovery')
    if not isinstance(r,dict) or r.get('version')!=1 or sig.get('strategy') not in ENTRY_RECOVERY_STRATEGIES:return False
    old=_safe_num(r.get('original_entry'),0);e=_safe_num(sig.get('entry'),0)
    plan=_safe_num(r.get('planned_entry'),0);base=_safe_num(r.get('base_risk_abs'),0)
    av=_safe_num(r.get('base_atr'),0)
    if min(old,e,plan,base,av)<=0 or type(r.get('origin_ms')) is not int or r.get('origin_ms')!=sig.get('decision_ms'):return False
    if r.get('initial_reason') not in ENTRY_RECOVERY_REASONS or r.get('route') not in (
        'retest_mid','retest_far','retest_near','ema20','reclaimed_level','sweep_reclaim','ob_edge','ob_mid','body_mid','candle_open','prior_close','pattern_level','prior_body_mid'):return False
    sign=1 if sig['direction']=='LONG' else -1
    if abs(e-plan)>e*1e-10 or not 0<sign*(old-e)<=min(.45*base,av)+old*1e-10:return False
    if not validate_signal_levels(sig) or sign*(float(sig['take_profit1'])-old)<=0:return False
    report=f.get('direction_check')
    if (not isinstance(report,dict) or report.get('mode') not in ('guarded','individual') or report.get('ok') is not True
            or report.get('strategy')!=sig.get('strategy') or report.get('side')!=sig.get('direction')
            or report.get('origin')!=r['origin_ms']):return False
    if not direction_inside(report,e,at_touch=True):return False
    if f.get('quality_flags',{}).get('adaptive_space') is not True or not f.get('exit_geometry') or exit_geometry_reason(sig):return False
    # Risk may not exceed the initial hypothetical model; neither SL structure
    # nor the original objective bounds can be relaxed during the search.
    protected=_safe_num(r.get('protected_stop'));caps=r.get('base_target_caps')
    if protected is None or not isinstance(caps,list) or len(caps)!=3 or any(_safe_num(v) is None for v in caps):return False
    risk=abs(e-float(sig['stop_loss']))
    if risk>base+max(old*1e-9,1e-12) or sign*(protected-float(sig['stop_loss']))<-e*1e-9:return False
    if any(sign*(float(sig[f'take_profit{i}'])-float(cap))>e*1e-9 for i,cap in enumerate(caps,1)):return False
    return True


def entry_recovery_touch_ready(sig):
    """No recovered setup is reservable/deliverable before Smart Entry recheck."""
    f=sig.get('features') or {};r=f.get('entry_recovery')
    if r is None:return True
    if not isinstance(r,dict) or r.get('version')!=1:return False
    se=f.get('smart_entry');d=f.get('direction_check')
    if not isinstance(se,dict) or not isinstance(d,dict):return False
    stamp=se.get('trigger_ms');origin=r.get('origin_ms');price=_safe_num(se.get('trigger_price'));e=_safe_num(sig.get('entry'))
    return (type(stamp) is int and type(origin) is int and stamp==sig.get('decision_ms') and stamp>=origin
            and se.get('origin_ms')==r.get('origin_ms') and se.get('planned_entry')==r.get('planned_entry')
            and price is not None and e is not None and e>0 and abs(price-e)<=e*1e-10
            and d.get('mode') in ('guarded','individual') and d.get('ok') is True and d.get('origin')==r.get('origin_ms')
            and d.get('side')==sig.get('direction') and d.get('strategy')==sig.get('strategy')
            and type(d.get('rechecked_ms')) is int and d['rechecked_ms']>=r['origin_ms']
            and direction_inside(d,e,at_touch=True))


def try_entry_recovery(engine,raw,rejected,reason,p,frame,av,df15,df1h,df4h,ctx,price,offline):
    """Evaluate bounded alternatives in preference order; first fully valid wins.
    No alternative is used to override non-geometry rejection, and no retry on touch.
    """
    if (reason not in ENTRY_RECOVERY_REASONS or raw.get('strategy') not in ENTRY_RECOVERY_STRATEGIES
            or raw.get('features',{}).get('smart_entry') or rejected.get('status')!='rejected'
            or direction_mode(raw['strategy'])=='legacy' or (not offline and not is_strategy_live(raw['strategy']))
            or not (ctx.get('entry_recovery_enabled',ENTRY_RECOVERY_ENABLED) if offline else ENTRY_RECOVERY_ENABLED)):
        return None
    d=rejected.get('features',{}).get('exit_barrier_debug') or {}
    risk=_safe_num(d.get('risk_abs'),0);protected=_safe_num(d.get('protected_stop'))
    caps=d.get('target_caps_abs');old=float(raw['entry'])
    debug=dict(version=1,initial_reason=reason,original_entry=old,initial_geometry=deepcopy(d),attempts=[],result='no_anchor')
    rejected['features']['entry_recovery_debug']=debug
    if risk<=0 or protected is None or not isinstance(caps,list) or len(caps)!=3:return None
    for route,entry in entry_recovery_choices(raw,frame,av,risk):
        alt=deepcopy(raw)
        alt.update(entry=entry,stop_loss=float(protected),status='rejected')
        # All absolute detector objectives remain available as upper bounds.
        alt['features']['entry_recovery']=dict(version=1,route=route,original_entry=old,planned_entry=entry,
                origin_ms=raw['decision_ms'],base_risk_abs=risk,base_atr=float(av),protected_stop=float(protected),
                base_target_caps=list(caps),detector_stop=float(raw['stop_loss']),initial_reason=reason)
        if not validate_signal_levels(alt):
            why='invalid_levels'
        else:
            local=dict(ctx,_entry_recovery_preview=True,no_oi_request=True)
            why=engine._evaluate(alt,p,frame,av,df15,df1h,df4h,local,price,offline)
        alt['reason']=why
        details=alt['features'].get('exit_barrier_debug') or {}
        item=dict(route=route,entry=entry,reason=why,risk_pct=details.get('risk_pct'),
                  raw_tp1_r=details.get('raw_tp1_r'),space_r=details.get('kept_space_r'),
                  tp1_r=details.get('final_tp1_r',details.get('tp1_after_barrier_r')),
                  barrier_price=details.get('first_barrier_price'),barrier_tf=details.get('first_barrier_tf'),required_r=details.get('required_tp1_r'))
        debug['attempts'].append(item)
        if why!='passed' or alt.get('status')!='eligible':
            debug['result']=why;continue
        alt['features']['direction_version']=1
        direction_snapshot(alt,frame,av)
        why=selection_gate(alt,planning=True)
        if not why and not entry_recovery_plan_valid(alt):why='recovery_plan_invalid'
        if not why and not entry_recovery_preview_valid(alt,price):why='recovery_quote_or_target'
        if not why and smart_entry_plan(alt) is None:why='recovery_smart_plan'
        if why:
            item['reason']=why;debug['result']=why;continue
        item['reason']='passed';debug['result']='planned';debug['chosen']=route
        alt['features']['entry_recovery_debug']=debug
        return alt
    return None


def breakout_entry_evidence(sig,frame,av):
    """Use frozen 20-bar breakout + confirmed retest; do not require a future bar."""
    setup=sig.get('features',{}).get('breakout_retest')
    if not isinstance(setup,dict):return None
    ref=_safe_num(setup.get('ref'));level=_safe_num(setup.get('level'))
    if ref is None or level is None or ref<=0:return None
    stamps=frame['timestamp'].astype('int64').to_numpy()
    idx=np.flatnonzero(stamps==setup.get('break_ms'))
    confirmed=np.flatnonzero(stamps==setup.get('confirmed_ms'))
    if len(idx)!=1 or len(confirmed)!=1:return None
    i,j=int(idx[0]),int(confirmed[0])
    if i<20 or j<=i:return None
    baseline=_safe_num(frame['volume'].iloc[i-20:i].median())
    if not baseline or baseline<=0:return None
    last=frame.iloc[j];current=frame.iloc[-1];breaker=frame.iloc[i]
    sign=1 if sig['direction']=='LONG' else -1
    confirm_ratio=float(last['volume'])/baseline
    break_ratio=float(breaker['volume'])/baseline
    current_ratio=float(current['volume'])/baseline
    margin=sign*(float(last['close'])-level)/ref
    current_margin=sign*(float(current['close'])-level)/ref
    body=sign*(float(last['close'])-float(last['open']))/ref
    flow3=cvd_direction(frame,sig['direction'],lookback=3)
    flow10=cvd_direction(frame,sig['direction'],lookback=10)
    return dict(level=level,ref=ref,atr=av,break_volume_ratio=break_ratio,
                confirm_volume_ratio=confirm_ratio,current_volume_ratio=current_ratio,
                confirm_margin_ref=margin,current_margin_ref=current_margin,
                confirm_body_ref=body,cvd3=flow3,cvd10=flow10,
                falling_volume=(break_ratio>=2.0 and confirm_ratio<1.0 and confirm_ratio<.4*break_ratio))

def entry_guard_snapshot(sig,frame,av,mode,cost_pct=None):
    """New entry-quality evidence shared by live and offline candidates."""
    mode=mode if mode in ('guarded','observe') else ENTRY_GUARD_MODE
    cost=entry_cost_snapshot(sig,ENTRY_MODEL_COST_PCT if cost_pct is None else cost_pct)
    risk_atr=abs(float(sig['entry'])-float(sig['stop_loss']))/av if av>0 else 0.
    reasons=[]
    c_reason=entry_cost_reason(cost)
    if c_reason:reasons.append(c_reason)
    # Keep structural stop unchanged. Reject only anomalously narrow
    # risk relative to the closed-candle volatility.
    if risk_atr<.80:reasons.append('entry_stop_atr_low')
    evidence=None
    if sig['strategy'] in BREAKOUT_RETEST_STRATEGIES:
        evidence=breakout_entry_evidence(sig,frame,av)
        if evidence is None:
            reasons.append('breakout_evidence_missing')
        else:
            c=evidence
            aligned=c['cvd3']=='aligned' or (c['cvd3'] in ('neutral','unavailable') and c['cvd10']=='aligned')
            opposing=c['cvd3']=='against' and c['cvd10']!='aligned'
            weak_close=c['confirm_margin_ref']<.16 or c['current_margin_ref']<.10
            weak_volume=c['confirm_volume_ratio']<.90
            # A large single print followed by below-normal confirmation is
            # insufficient without actual supporting trade flow.
            if c['falling_volume'] and not aligned:
                reasons.append('breakout_single_spike')
            elif opposing and (weak_close or weak_volume):
                reasons.append('breakout_flow_against')
            elif sig.get('regime')=='ranging' and weak_close and weak_volume and not aligned:
                reasons.append('breakout_range_weak')
            elif weak_close and c['confirm_body_ref']<.20 and not aligned:
                reasons.append('breakout_weak_hold')
    snapshot=dict(version=1,mode=mode,cost=cost,risk_atr=risk_atr,atr=av,breakout=evidence,
                  regime=sig.get('regime'),reasons=reasons)
    sig.setdefault('features',{})['entry_quality']=snapshot
    return reasons[0] if reasons and mode=='guarded' else ''

def entry_plan_quality_reason(sig):
    why=exit_geometry_reason(sig)
    if why:return why
    if sig.get('strategy') in ENTRY_CONFIRM_STRATEGIES and isinstance(frozen_entry_setup(sig),dict) and (sig.get('features') or {}).get('smart_entry'):
        if not breakout_entry_allowed(sig,sig['entry']):return 'frozen_entry_zone_lost'
    f=(sig.get('features') or {}).get('entry_quality')
    if not isinstance(f,dict) or f.get('mode')!='guarded':return ''
    if f.get('reasons'):return str(f['reasons'][0])
    cost=entry_cost_snapshot(sig,_safe_num((f.get('cost') or {}).get('cost_pct'),ENTRY_MODEL_COST_PCT))
    why=entry_cost_reason(cost)
    if why:return why
    av=_safe_num(f.get('atr'),0)
    if av<=0 or abs(sig['entry']-sig['stop_loss'])/av<.80:return 'entry_stop_atr_low'
    return ''


def target_reach(sig):
    v=_safe_num(sig.get('features',{}).get('target_guard',{}).get('reach'),.5)
    return max(0.,min(1.,v))


def breakout_retest_setup(frame,direction,av,min_volume=1.2,squeeze=False,max_wait=4):
    """Prior boundary, real expansion volume on break, separate retest within 4 bars.
    For squeeze use its original 12-bar boundary and pre-break Bollinger width.
    """
    window=12 if squeeze else 20
    widths=bollinger(frame['close'])[3] if squeeze else None
    if len(frame)<40 or av<=0 or direction not in ('LONG','SHORT'):return None
    sign=1 if direction=='LONG' else -1
    front_key,back_key=('high','low') if sign==1 else ('low','high')
    last=frame.iloc[-1]; end=len(frame)-1
    close=sign*float(last['close']); op=sign*float(last['open'])
    span=float(last['high']-last['low'])
    if span<=0 or close<=op or (close-sign*float(last[back_key]))/span<.55:return None
    # Earliest genuine break in the short window; later highs cannot move its level.
    for j in range(end-min(4,max(1,int(max_wait))),end):
        prior=frame.iloc[j-window:j]
        lev=max(sign*float(x) for x in prior[front_key])
        breaker=frame.iloc[j]
        # Robust pre-break reference: exclude the impulse itself from the baseline.
        ref=reference_range(frame.iloc[:j])
        if ref is None:continue
        ref=min(float(av),1.35*ref)
        if ref<=0 or close-op<.10*ref:continue
        break_close=sign*float(breaker['close'])
        break_open=sign*float(breaker['open'])
        break_span=float(breaker['high']-breaker['low'])
        if (break_close<lev+.12*ref or break_close-break_open<.15*ref or break_span<=0
                or (break_close-sign*float(breaker[back_key]))/break_span<.60):continue
        if squeeze:
            hist=widths.iloc[:j-1].tail(80).dropna()
            prev=_safe_num(widths.iloc[j-1]); released=_safe_num(widths.iloc[j])
            if len(hist)<20 or prev is None or released is None or prev>hist.quantile(.2) or released<=prev:continue
        later=frame.iloc[j+1:]
        if any(sign*float(v)<=lev for v in later['close']):continue
        if any(sign*float(v)<lev-.45*ref for v in later[back_key]):continue
        # The last or penultimate post-break candle must actually trade in the retest zone.
        touched=[]
        for k in range(max(j+1,end-1),end+1):
            wick=sign*float(frame.iloc[k][back_key])
            if -.45*ref<=wick-lev<=.30*ref:touched.append(k)
        if not touched:continue
        k=touched[-1]
        if k<end and close<=sign*float(frame.iloc[k]['close']):continue
        if not .16*ref<=close-lev<=.95*ref:continue
        # Independently validate the break and the confirming retest. Never
        # let an impressive retest candle retrospectively certify a weak break.
        basevol=_safe_num(frame['volume'].iloc[j-20:j].median(),0.)
        if basevol<=0:continue
        break_v=float(breaker['volume'])/basevol
        confirm_v=float(last['volume'])/basevol
        if break_v<max(1.2,float(min_volume)) or confirm_v<.90:continue
        if squeeze and _safe_num(volume_surge(frame['volume']).iloc[j],0.)<max(1.2,float(min_volume)):continue
        vr=break_v
        swing=min(sign*float(v) for v in later[back_key])
        return dict(version=1,side=direction,level=sign*lev,ref=ref,
                    swing=sign*swing,protect=sign*(swing-.20*ref),
                    entry_near=sign*(lev+.03*ref),entry_far=sign*(lev+.60*ref),
                    break_ms=int(breaker['timestamp']),touch_ms=int(frame.iloc[k]['timestamp']),
                    confirmed_ms=int(last['timestamp']),volume_ratio=vr,break_volume_ratio=break_v,
                    confirm_volume_ratio=confirm_v,window=window,kind='squeeze' if squeeze else 'breakout')
    return None


BREAKOUT_RETEST_STRATEGIES=frozenset(('breakout','squeeze_breakout','breakout_1h','breakout_4h'))
ENTRY_CONFIRM_STRATEGIES=BREAKOUT_RETEST_STRATEGIES|{'bounce'}

def frozen_entry_setup(sig):
    f=sig.get('features',{})
    return f.get('bounce_structure') if sig.get('strategy')=='bounce' else f.get('breakout_retest')

def breakout_entry_allowed(sig,entry):
    """The planned/touched price must stay in the original confirmed zone."""
    r=frozen_entry_setup(sig)
    if not isinstance(r,dict) or r.get('version')!=1 or r.get('side')!=sig.get('direction'):return False
    near=_safe_num(r.get('entry_near')); far=_safe_num(r.get('entry_far'))
    e=_safe_num(entry); protect=_safe_num(r.get('protect'))
    sl=_safe_num(sig.get('stop_loss'))
    if None in (near,far,e,protect,sl) or min(near,far,e,protect,sl)<=0:return False
    sign=1 if sig['direction']=='LONG' else -1
    return sign*(far-near)>0 and sign*(e-near)>=-e*1e-10 and sign*(far-e)>=-e*1e-10 and sign*(protect-sl)>=-e*1e-10


def breakout_frozen_check(sig,frame):
    r=sig['features'].get('breakout_retest')
    if not isinstance(r,dict) or r.get('version')!=1:return 'breakout_retest_missing'
    if sig.get('strategy')=='squeeze_breakout' and r.get('kind')!='squeeze':return 'squeeze_retest_missing'
    sign=1 if sig['direction']=='LONG' else -1
    origin=r.get('confirmed_ms')
    lev=_safe_num(r.get('level')); ref=_safe_num(r.get('ref'))
    if type(origin) is not int or lev is None or ref is None or ref<=0 or lev<=0:return 'breakout_retest_missing'
    if r.get('side')!=sig['direction'] or origin not in set(frame['timestamp']):return 'breakout_history'
    after=frame[frame['timestamp']>origin]
    if len(after)>4:return 'breakout_retest_expired'
    if any(sign*(float(x)-lev)<=0 for x in after['close']):return 'breakout_level_lost'
    if any(sign*(float(x)-lev)<-.45*ref for x in after['low' if sign==1 else 'high']):return 'breakout_level_lost'
    if sig['features'].get('smart_entry') and not breakout_entry_allowed(sig,sig['entry']):return 'breakout_entry_zone'
    return None


def bounce_reversal_setup(frame,direction,av,min_body_pct=0.):
    """Range edge touch on previous closed bar, THEN a directional local break.
    Reject deep sweep-like tests; use the existing sweep strategy for those.
    """
    if len(frame)<50 or av<=0 or direction not in ('LONG','SHORT'):return None
    sign=1 if direction=='LONG' else -1
    front,back=('high','low') if sign==1 else ('low','high')
    last=frame.iloc[-1];end=len(frame)-1
    close=sign*float(last['close']);op=sign*float(last['open'])
    span=float(last['high']-last['low'])
    if span<=0 or close<=op or (close-sign*float(last[back]))/span<.60:return None
    if 100*(close-op)/float(last['open'])<min_body_pct:return None
    for j in range(end-3,end):
        prior=frame.iloc[j-38:j]
        if len(prior)<38:continue
        ref=reference_range(frame.iloc[:j])
        if ref is None:continue
        ref=min(float(av),1.35*ref)
        support=min(sign*float(x) for x in prior[back])
        opposite=max(sign*float(x) for x in prior[front])
        touch=frame.iloc[j]
        extreme=sign*float(touch[back])
        if not -.35*ref<=extreme-support<=.35*ref:continue
        if sign*float(touch['close'])<=support:continue
        # The turn must cross a level which was known BEFORE its confirmation.
        trigger=max(sign*float(frame.iloc[k][front]) for k in (j-1,j))
        post=frame.iloc[j+1:]
        if any(sign*float(x)<=support for x in post['close']):continue
        if any(sign*float(x)<extreme-.10*ref for x in post[back]):continue
        if sign*float(frame.iloc[-2]['close'])>trigger:continue
        if not .12*ref<=close-trigger<=.75*ref or close-op<.15*ref:continue
        if close>=opposite or close-support>1.8*ref:continue
        basevol=_safe_num(frame['volume'].iloc[j-20:j].median(),0.)
        if basevol<=0 or float(last['volume'])<basevol:continue
        swing=min(extreme,*(sign*float(x) for x in post[back]))
        return dict(version=1,kind='bounce',side=direction,level=sign*support,trigger=sign*trigger,ref=ref,
                    swing=sign*swing,protect=sign*(swing-.25*ref),barrier=sign*(opposite-.10*ref),
                    entry_near=sign*(trigger+.03*ref),entry_far=sign*(trigger+.60*ref),
                    touch_ms=int(touch['timestamp']),confirmed_ms=int(last['timestamp']),
                    volume_ratio=float(last['volume'])/basevol)
    return None

def bounce_frozen_check(sig,frame):
    r=frozen_entry_setup(sig)
    if not isinstance(r,dict) or r.get('version')!=1 or r.get('kind')!='bounce' or r.get('side')!=sig['direction']:return 'bounce_structure_missing'
    origin=r.get('confirmed_ms'); trigger=_safe_num(r.get('trigger')); swing=_safe_num(r.get('swing'));ref=_safe_num(r.get('ref'))
    if type(origin) is not int or None in (trigger,swing,ref) or min(trigger,swing,ref)<=0 or origin not in set(frame['timestamp']):return 'bounce_history'
    sign=1 if sig['direction']=='LONG' else -1
    after=frame[frame['timestamp']>origin]
    if len(after)>3:return 'bounce_setup_expired'
    if any(sign*(float(x)-trigger)<=0 for x in after['close']):return 'bounce_trigger_lost'
    if any(sign*(float(x)-swing)<-.10*ref for x in after['low' if sign==1 else 'high']):return 'bounce_swing_lost'
    if sig.get('features',{}).get('smart_entry') and not breakout_entry_allowed(sig,sig['entry']):return 'bounce_entry_zone'
    return None

def btc_impulse_conflict(sig,coin,btc):
    """Reject only a strong synchronous opposite BTC impulse for correlated continuations."""
    if sig.get('symbol')=='BTCUSDT' or sig['strategy'] not in (
       'breakout','breakout_1h','breakout_4h','trend','trend_4h','meme_momentum','bos_choch','squeeze_breakout'):
        return None
    if not isinstance(btc,pd.DataFrame) or len(btc)<50 or len(coin)<50:return None
    if int(btc['timestamp'].iloc[-1])!=int(coin['timestamp'].iloc[-1]):return None
    a=pd.merge(coin[['timestamp','close']],btc[['timestamp','close']],on='timestamp',suffixes=('_coin','_btc')).tail(65)
    if len(a)<32 or not (a['timestamp'].diff().iloc[1:]==900000).all():return None
    corr=_safe_num(a[['close_coin','close_btc']].pct_change().corr().iloc[0,1])
    ref=reference_range(btc)
    if corr is None or abs(corr)<.65 or ref is None:return None
    sign=1 if sig['direction']=='LONG' else -1
    btc_now=float(a['close_btc'].iloc[-1]); move=float(btc_now-a['close_btc'].iloc[-4])
    bsign=1 if corr>0 else -1
    expected=sign*bsign
    trend=detect_trend(a['close_btc'])
    opposed=trend==('МЕДВЕЖИЙ' if expected==1 else 'БЫЧИЙ')
    if opposed and expected*move<=-max(1.7*ref,.008*btc_now):
        return dict(corr=round(corr,4),btc_move_pct=round(100*move/btc_now,4),trend=trend)
    return None


def confirmed_structure_turn(frame,direction,ref,after_index=None):
    """Directional close through a prior local swing, then actual hold/retest."""
    if len(frame)<12 or ref<=0:return False
    sign=1 if direction=='LONG' else -1
    key='high' if sign==1 else 'low'
    bars=frame.iloc[-12:]
    last=bars.iloc[-1]
    if sign*float(last['close']-last['open'])<.08*ref:return False
    for j in (8,9,10):
        if after_index is not None and len(frame)-12+j<=after_index:continue
        prior=bars.iloc[j-5:j]
        lev=float(prior[key].max() if sign==1 else prior[key].min())
        breaker=bars.iloc[j]
        if sign*float(breaker['close']-lev)<.12*ref:continue
        later=bars.iloc[j+1:]
        if len(later)<1 or (sign*(later['close']-lev)<0).any():continue
        touch=float(later['low'].min() if sign==1 else later['high'].max())
        if -.35*ref<=sign*(touch-lev)<=.40*ref and sign*float(last['close']-lev)>=.10*ref:
            return True
    return False


def trend_resume_evidence(frame,direction,ref):
    # A mere close on the trending side of EMA20 is not an actual pullback.
    if len(frame)<50 or not math.isfinite(ref) or ref<=0:return False
    sign=1 if direction=='LONG' else -1
    e20=sign*ema(frame['close'],20).to_numpy(dtype=float)
    e50=sign*float(ema(frame['close'],50).iloc[-1])
    c=sign*frame['close'].to_numpy(dtype=float)
    op=sign*float(frame['open'].iloc[-1])
    back=sign*frame['low' if sign==1 else 'high'].to_numpy(dtype=float)
    front=sign*frame['high' if sign==1 else 'low'].to_numpy(dtype=float)
    touch=back[-3:]-e20[-3:]
    return bool(e20[-1]>e50 and e20[-1]>e20[-3] and
                ((touch>=-.65*ref)&(touch<=.25*ref)).any() and
                .08*ref<=c[-1]-e20[-1]<=1.2*ref and c[-1]-op>=.12*ref and
                c[-1]>c[-2] and (c[-1]-back[-1])/max(1e-12,front[-1]-back[-1])>=.60)


def liquidity_sweep_evidence(frame,direction,reclaim,ref):
    """Only use a structural confirmation that follows the latest actual sweep/reclaim."""
    sign=1 if direction=='LONG' else -1
    key='low' if sign==1 else 'high'
    if len(frame)<12 or not math.isfinite(ref) or ref<=0:return 'reference_range'
    recent=frame.iloc[-6:];values=recent[key].to_numpy(dtype=float)
    ext=float(min(values) if sign==1 else max(values))
    idx=len(frame)-6+max(j for j,v in enumerate(values) if v==ext)
    if sign*(float(reclaim)-ext)<.08*ref:return 'sweep_too_shallow'
    if idx>=len(frame)-1:return 'sweep_wait_closed_confirmation'
    reclaim_idx=next((j for j in range(idx,min(len(frame),idx+3))
                      if sign*(float(frame['close'].iloc[j])-reclaim)>0),None)
    if reclaim_idx is None or reclaim_idx>=len(frame)-1:return 'sweep_wait_closed_confirmation'
    if (sign*(frame['close'].iloc[reclaim_idx:]-reclaim)<=0).any():return 'sweep_reclaim_not_held'
    prior=frame.iloc[idx-4:idx]
    front=float(prior['high'].max() if sign==1 else prior['low'].min())
    cc=float(frame['close'].iloc[-1])
    if sign*(cc-front)>=.12*ref or confirmed_structure_turn(frame,direction,ref,after_index=reclaim_idx):
        return ''
    return 'sweep_needs_structure_hold'


def movement_guard(sig,frame,context_frame):
    """Avoid chasing completed moves and catching a falling knife without confirmation."""
    ref=reference_range(frame)
    if ref is None:return 'movement_history_missing'
    sign=1 if sig['direction']=='LONG' else -1
    c=frame['close']; e=float(c.iloc[-1])
    move3=sign*float(e-c.iloc[-4]);move6=sign*float(e-c.iloc[-7]);move12=sign*float(e-c.iloc[-13])
    tail=frame.iloc[-6:]
    extreme=float(tail['high'].max() if sign==1 else tail['low'].min())
    pullback=sign*(extreme-e)
    # A mere large wick isn't a retest. Require a break + actual hold/pullback.
    turn=confirmed_structure_turn(frame,sig['direction'],ref)
    if (move3>=max(2.5*ref,.018*e) or move6>=max(3.5*ref,.028*e)) and not (turn and pullback>=.25*ref):
        return 'impulse_chase'
    adverse=move6<=-max(2.3*ref,.018*e) or move12<=-max(3.2*ref,.035*e)
    if adverse and not turn:return 'countertrend_unconfirmed'
    if adverse and sig['strategy'] in ('liquidity_sweep','sweep_1h','bounce','vwap_reversion','range_trade') and cvd_direction(frame,sig['direction'],lookback=3)!='aligned':
        return 'countertrend_cvd_missing_or_weak'
    if len(context_frame)>=35:
        r=reference_range(context_frame)
        x=context_frame['close']
        if r and sign*float(x.iloc[-1]-x.iloc[-7])<=-max(2.5*r,.025*float(x.iloc[-1])):
            if not turn:return 'countertrend_unconfirmed'
            if sig['strategy'] in ('liquidity_sweep','sweep_1h','bounce','vwap_reversion','range_trade') and cvd_direction(frame,sig['direction'],lookback=3)!='aligned':
                return 'countertrend_cvd_missing_or_weak'
    return None


def early_impulse_setup(frame,diagnostic=None):
    """Compression and directional pressure BEFORE the price leaves the band.

    No future bars, no use of post-breakout return, no predicted probability.
    """
    def miss(label):
        if diagnostic is not None:diagnostic['reason']=label
        return None
    if len(frame)<55:return miss('history')
    try:
        o,h,l,c,v=(frame[k].to_numpy(dtype=float) for k in ('open','high','low','close','volume'))
        if not all(np.isfinite(a[-55:]).all() for a in (o,h,l,c,v)):return miss('invalid')
        if min(o[-55:].min(),h[-55:].min(),l[-55:].min(),c[-55:].min())<=0 or v[-55:].min()<0:return miss('invalid')
        tr=np.maximum(h-l,np.maximum(np.abs(h-np.roll(c,1)),np.abs(l-np.roll(c,1))))
        ref=float(np.median(tr[-45:-11]))
        if ref<=0:return miss('invalid')
        # The band is fixed before the latest 3 pressure candles.
        top=float(h[-11:-3].max()); bottom=float(l[-11:-3].min()); width=top-bottom
        old_widths=[float(h[i:i+8].max()-l[i:i+8].min()) for i in range(len(c)-43,len(c)-18,4)]
        typical=float(np.median(old_widths))
        normal=float(np.median(v[-31:-3]))
        if normal<=0 or typical<=0 or not .55*ref<=width<=min(3.0*ref,.82*typical):return miss('compression')
        vr=float(v[-3:].mean()/normal)
        if not 1.30<=vr<=3.5 or v[-1]<1.05*normal or v[-3:].max()>4.5*normal:return miss('volume')
        e=float(c[-1])
        if not bottom<e<top or (h[-3:]>top+.08*ref).any() or (l[-3:]<bottom-.08*ref).any():return miss('outside')
        if tr[-3:].max()>1.45*ref or abs(float(e-c[-4]))>1.45*ref or abs(float(e-c[-12]))>2.2*ref:return miss('moved')
        for sign in (1,-1):
            location=(e-bottom)/width if sign==1 else (top-e)/width
            if not .67<=location<=.94:continue
            if sign*(e-c[-4])<.20*ref or sign*(e-o[-1])<.08*ref:continue
            if sum(sign*(c[-3:]-o[-3:])>0)<2:continue
            levels=l if sign==1 else h
            if sign*(float(np.median(levels[-3:]))-float(np.median(levels[-6:-3])))<.08*ref:continue
            # The near edge is a trigger (not a guaranteed breakout).
            return dict(direction='LONG' if sign==1 else 'SHORT',band_low=bottom,band_high=top,
                        ref_atr=ref,compression=float(width/typical),volume_ratio=vr,
                        location=float(location),pressure=float(sign*(e-c[-4])/ref),
                        anchor=float(l[-3:].min() if sign==1 else h[-3:].max()))
    except (ValueError,TypeError,KeyError,IndexError):
        return miss('invalid')
    return miss('pressure')


def early_flow_confirmation(setup,frame):
    sign=1 if setup['direction']=='LONG' else -1
    # Validated exchange taker flow only: data gaps/volume mismatches stay unknown.
    m=cvd_measure(frame,3)
    if not m or m['volume']<=0:return None
    ratio=sign*m['delta']/m['volume']
    # At least 2 closes must show the same signed aggressive volume.
    parts=[cvd_measure(frame.iloc[:len(frame)-i],1) for i in (2,1,0)]
    if any(x is None or x['volume']<=0 for x in parts):return None
    aligned=sum(sign*x['delta']>0 for x in parts)
    return dict(imbalance=float(ratio),aligned_bars=int(aligned),confirmed=bool(ratio>=.10 and aligned>=2))


def early_failure(sig):
    if sig.get('strategy')!='early_impulse':return None
    f=sig.get('features',{})
    s=f.get('early_impulse')
    if not isinstance(s,dict) or s.get('direction')!=sig.get('direction'):return 'early_missing'
    flow=s.get('flow')
    if not isinstance(flow,dict):return 'early_cvd_missing'
    imbalance=_safe_num(flow.get('imbalance'))
    if flow.get('confirmed') is not True or imbalance is None or imbalance<.10 or flow.get('aligned_bars',0)<2 or f.get('cvd')!='aligned':
        return 'early_flow_weak'
    lo=_safe_num(s.get('band_low'));hi=_safe_num(s.get('band_high')); e=_safe_num(sig.get('entry'))
    if None in (lo,hi,e) or not 0<lo<e<hi:return 'early_band_broken'
    sign=1 if sig['direction']=='LONG' else -1
    if sign*(float(sig['take_profit1'])-(hi if sign==1 else lo))<=0:return 'early_target_inside_band'
    return None


def early_band_clearance(sig,frame,setup):
    """Room beyond the intended compression boundary; don't ignore old pivots."""
    sign=1 if sig['direction']=='LONG' else -1
    edge=setup['band_high'] if sign==1 else setup['band_low']
    key='high' if sign==1 else 'low'
    values=frame[key].tail(100).tolist()
    pivots=[x for i,x in enumerate(values) if 2<=i<len(values)-13
            and sign*(x-edge)>.08*setup['ref_atr']
            and all(sign*(x-values[j])>0 for j in (i-2,i-1,i+1,i+2))]
    nearest=(min(pivots) if sign==1 else max(pivots)) if pivots else None
    return nearest, nearest is None or sign*(nearest-float(sig['take_profit1']))>=0


_early_watch_lock=threading.Lock()
_early_watch={}
_early_checks=OrderedDict()


def early_check_summary(now):
    with _early_watch_lock:
        recent=[r for r in _early_checks.values() if 0<=now-r[0]<300000]
    if not recent:return 'EARLY за 5м · нет проверок после фильтров данных и объёма.'
    counts={}
    for stamp,reason in recent:counts[reason]=counts.get(reason,0)+1
    labels={'compression':'нет сжатия','volume':'объём вне диапазона','outside':'уже вышли',
            'moved':'резкое движение','pressure':'нет давления','history':'история','invalid':'данные','shape':'есть формация'}
    return f'EARLY за 5м · проверено {len(recent)} пар · '+', '.join(
        f'{labels.get(k,k)} {v}' for k,v in sorted(counts.items(),key=lambda x:-x[1]))

def remember_early(symbol,stamp,setup,reason):
    with _early_watch_lock:
        if symbol in _early_checks and _early_checks[symbol][0]>stamp:return
        _early_checks[symbol]=(stamp,'shape' if setup else reason)
        _early_checks.move_to_end(symbol)
        while len(_early_checks)>600:_early_checks.popitem(last=False)
        prev=_early_watch.get(symbol)
        if prev and prev['stamp']>stamp:return
        if setup is None:
            _early_watch.pop(symbol,None);return
        _early_watch[symbol]=dict(stamp=stamp,setup=setup,reason=reason)
        for key,row in list(_early_watch.items()):
            if row['stamp']<stamp-15*60000:_early_watch.pop(key,None)
        while len(_early_watch)>300:_early_watch.pop(next(iter(_early_watch)))

def cmd_early(chat_id):
    if chat_id not in ADMIN_IDS:return
    now=int(time.time()*1000)
    with _early_watch_lock:
        rows=[(k,v) for k,v in _early_watch.items() if 0<=now-v['stamp']<=15*60000]
    rows.sort(key=lambda x:(x[1]['reason']=='passed',x[1]['setup']['volume_ratio']),reverse=True)
    lines=['🔍 <b>РАННИЕ ИМПУЛЬСЫ</b>','Сжатие + давление до пробоя. Только TOP-1 с проверенной ТВХ рассылается.']
    if EXCHANGE=='bybit':lines.append(cvd_verified_summary())
    lines.append(early_check_summary(now))
    for symbol,row in rows[:20]:
        s=row['setup'];flow=s.get('flow') or {};imbalance=_safe_num(flow.get('imbalance'))
        cvd=f'{imbalance*100:+.0f}%' if imbalance is not None else 'н/д'
        lines.append(f"#{html.escape(symbol)} {'ПАМП ↑' if s['direction']=='LONG' else 'ДАМП ↓'} · объём x{s['volume_ratio']:.1f} · CVD {cvd} · {html.escape(row['reason'])}")
    if not rows:lines.append('Нет свежих предпосылок.')
    tg_send(chat_id,'\n'.join(lines),main_menu(True))



# ==================== BARRIER BREAKOUT WATCH (17.0.3) ====================
BARRIER_WATCH_ENABLED=os.getenv('BARRIER_WATCH_ENABLED','1')=='1'
BARRIER_WATCH_MAX=256
BARRIER_WATCH_MIN={'5m':30,'15m':60,'1h':120,'4h':240}
_barrier_watch_lock=threading.RLock()
_barrier_watches={}
_barrier_seen=OrderedDict()
_barrier_watch_log=deque(maxlen=150)
_barrier_watch_counts={}


def _barrier_log(q,status,reason,now):
    # Called under the watch lock. No network or database work.
    _barrier_watch_counts[reason]=_barrier_watch_counts.get(reason,0)+1
    _barrier_watch_log.append(dict(symbol=q['symbol'],side=q['side'],strategy=q['strategy'],
        level=q['level'],tf=q['tf'],origin=q['origin'],at=now,status=status,reason=str(reason)[:100]))


def _barrier_prune(now):
    for key,q in list(_barrier_watches.items()):
        if now>=q['deadline']:
            _barrier_watches.pop(key,None);_barrier_log(q,'expired','deadline',now)
    while _barrier_seen and (len(_barrier_seen)>1024 or next(iter(_barrier_seen.values()))<now-8*3600000):
        _barrier_seen.popitem(last=False)


def barrier_watch_add(sig,now=None):
    """A rejected detector may seed a watch, never an approved trade.
    One fixed level per symbol/side. Repeated rejects cannot extend its TTL.
    """
    if not BARRIER_WATCH_ENABLED or sig.get('reason')!='exit_first_barrier' or sig.get('status')!='rejected':return False
    if sig.get('features',{}).get('barrier_watch'):return False  # no recursive rescue
    sym=sig.get('symbol');side=sig.get('direction');tf=sig.get('_tf');origin=sig.get('decision_ms');st=sig.get('strategy')
    if (not isinstance(sym,str) or side not in ('LONG','SHORT') or tf not in BARRIER_WATCH_MIN or
            type(origin) is not int or origin%INTERVAL_MS[tf] or st not in STRATEGY_TF or is_meme_symbol(sym)):
        return False
    now=int(time.time()*1000) if now is None else int(now)
    if not 0<=now-origin<=EVENT_FRESH_SEC*1000:return False
    if not is_strategy_live(st) or not is_strategy_live('breakout') or not is_symbol_enabled(sym):return False
    d=sig.get('features',{}).get('exit_barrier_debug') or {}
    e,level,stop,risk=(_safe_num(v,0) for v in (sig.get('entry'),d.get('first_barrier_price'),d.get('model_stop'),d.get('risk_abs')))
    sign=1 if side=='LONG' else -1
    if min(e,level,stop,risk)<=0 or not 0<sign*(level-e)<=1.25*risk or not sign*(e-stop)>0:return False
    key=(sym,side);seen=(sym,side,origin)
    q=dict(symbol=sym,side=side,strategy=st,tf=tf,origin=origin,deadline=origin+BARRIER_WATCH_MIN[tf]*60000,
           level=level,stop=stop,entry=e,status='waiting_break',last_stamp=0)
    with _barrier_watch_lock:
        _barrier_prune(now)
        if key in _barrier_watches or seen in _barrier_seen:return False
        if len(_barrier_watches)>=BARRIER_WATCH_MAX:return False
        _barrier_watches[key]=q;_barrier_seen[seen]=now;_barrier_log(q,'waiting_break','created',now)
    return True


def barrier_watch_result(q,status,reason,stamp,now=None):
    now=int(time.time()*1000) if now is None else int(now)
    key=(q['symbol'],q['side'])
    with _barrier_watch_lock:
        resident=_barrier_watches.get(key)
        if resident is not q:return False
        if stamp<q['last_stamp']:return False
        q['last_stamp']=stamp
        if q['status']!=status or q.get('reason')!=reason:
            _barrier_log(q,status,reason,now)
        q.update(status=status,reason=reason)
        if status in ('cancelled','expired','qualified','rejected'):_barrier_watches.pop(key,None)
        return True


def barrier_watch_rows(symbol=None,now=None):
    now=int(time.time()*1000) if now is None else int(now)
    with _barrier_watch_lock:
        _barrier_prune(now)
        return [q for q in _barrier_watches.values() if symbol is None or q['symbol']==symbol]


def watched_breakout_setup(frame,q,av,profile):
    """Replay the fixed watch against actual consecutive closed 5m candles.
    A later close through the barrier, then separate retest, never same-candle
    wick inference. No relabelling a rejected old orderblock as an active one.
    """
    step=INTERVAL_MS['5m'];sign=1 if q['side']=='LONG' else -1
    if len(frame)<50 or not math.isfinite(av) or av<=0:return 'history_gap',None
    ts=frame['timestamp'].astype('int64').to_numpy();end=int(ts[-1])+step
    origin=q['origin'];level=sign*q['level'];stop=sign*q['stop']
    if end<=origin:return 'waiting_break',None
    if end>=q['deadline']:return 'expired',None
    indices=np.flatnonzero(ts>=origin)
    if len(indices)==0 or int(ts[indices[0]])!=origin or any(np.diff(ts[indices])!=step):return 'history_gap',None
    first=int(indices[0]);last_idx=len(frame)-1
    if first<20:return 'history_gap',None
    back='low' if sign==1 else 'high'
    x=sign*frame['close'].to_numpy(dtype=float);w=sign*frame[back].to_numpy(dtype=float)
    if not np.isfinite(x).all() or not np.isfinite(w).all():return 'history_gap',None
    # An invalidated originating setup cannot be resurrected by a later spike.
    if any(w[first:]<=stop):return 'origin_invalidated',None
    for j in range(first,last_idx+1):
        if x[j-1]>level or x[j]<=level or sign*float(frame.iloc[j]['close']-frame.iloc[j]['open'])<=0:continue
        ref=reference_range(frame.iloc[:j])
        if ref is None:continue
        prior=frame.iloc[:j]
        pre_atr=_safe_num(atr(prior['high'],prior['low'],prior['close']).iloc[-1],0)
        ref=min(pre_atr,1.35*ref)
        if ref<=0:continue
        body=sign*float(frame.iloc[j]['close']-frame.iloc[j]['open'])
        span_break=float(frame.iloc[j]['high']-frame.iloc[j]['low'])
        if (x[j-1]>level or x[j]<level+.12*ref or body<.15*ref
                or span_break<=0 or (x[j]-w[j])/span_break<.60):continue
        baseline=_safe_num(frame['volume'].iloc[j-20:j].median(),0)
        if baseline<=0 or float(frame.iloc[j]['volume'])<max(1.30,profile['min_volume_surge'])*baseline:
            # Unconfirmed pass; no later retest can qualify this break.
            return 'break_volume_low',None
        if j==last_idx:return 'waiting_retest',None
        if last_idx-j>4:return 'retest_timeout',None
        if any(x[j+1:]<=level) or any(w[j+1:]<level-.45*ref):return 'break_failed',None
        last=frame.iloc[-1];span=float(last['high']-last['low'])
        # Qualifying retest must occur in the final candle itself. Strictly
        # above the reclaimed boundary on close and directionally strong.
        margin=x[-1]-level
        if (not -.45*ref<=w[-1]-level<=.30*ref or not .16*ref<=margin<=.60*ref
                or span<=0 or sign*float(last['close']-last['open'])<.10*ref
                or (x[-1]-w[-1])/span<.55 or float(last['volume'])<baseline):
            return 'waiting_retest',None
        swing=min(w[j+1:]);ratio=float(frame.iloc[j]['volume'])/baseline
        return 'retest_confirmed',dict(version=1,side=q['side'],level=q['level'],ref=float(ref),
            swing=float(sign*swing),protect=float(sign*(swing-.20*ref)),entry_near=float(sign*(level+.03*ref)),
            entry_far=float(sign*(level+.60*ref)),break_ms=int(ts[j]),touch_ms=int(ts[-1]),confirmed_ms=int(ts[-1]),volume_ratio=float(ratio))
    return 'waiting_break',None


def barrier_watch_inputs(engine,symbol,frames,now,volume24,regime):
    """Produce ordinary breakout candidates only; they still go through _evaluate.
    Live 5m event path only. No extra REST, no special delivery route.
    """
    if not BARRIER_WATCH_ENABLED:return []
    watches=barrier_watch_rows(symbol,now)
    if not watches:return []
    frame=frames['5m'];stamp=now//INTERVAL_MS['5m']*INTERVAL_MS['5m']
    if any(len(frames[tf])<50 for tf in ('5m','15m','1h','4h')):return []
    if int(frame['timestamp'].iloc[-1])+INTERVAL_MS['5m']!=stamp or not 0<=now-stamp<SELECTION_COLLECT_SEC*1000:return []
    out=[]
    for q in watches:
        if q['last_stamp']>=stamp:continue
        if not is_strategy_live(q['strategy']) or not is_strategy_live('breakout') or not is_symbol_enabled(symbol):
            barrier_watch_result(q,'cancelled','disabled',stamp,now);continue
        p=adaptive_profile(symbol,regime,'breakout',frame)
        if volume24 is None or volume24<get_dynamic_min_volume(p):continue
        av=_safe_num(atr(frame['high'],frame['low'],frame['close']).iloc[-1],0)
        state,r=watched_breakout_setup(frame,q,av,p)
        if state!='retest_confirmed':
            terminal=state in ('origin_invalidated','break_volume_low','break_failed','retest_timeout','expired')
            barrier_watch_result(q,'cancelled' if terminal else state,state,stamp,now);continue
        side=q['side'];against='МЕДВЕЖИЙ' if side=='LONG' else 'БЫЧИЙ'
        e=float(frame['close'].iloc[-1]);rv=_safe_num(rsi(frame['close']).iloc[-1])
        if (detect_trend(frames['15m']['close'])==against or rv is None or (side=='LONG' and rv>75) or (side=='SHORT' and rv<25)):
            barrier_watch_result(q,'rejected','retest_trend_or_rsi',stamp,now);continue
        c=engine._new_candidate(frame,e,'5m',p,symbol,side,r['protect'],'breakout','Пробой сохранённого уровня + подтверждённый ретест')
        if c is None:
            barrier_watch_result(q,'rejected','retest_risk',stamp,now);continue
        c['features']={'breakout_retest':r,'barrier_watch':dict(origin_ms=q['origin'],origin_strategy=q['strategy'],origin_tf=q['tf'],level=q['level'],source='closed_retest')}
        c.update(symbol=symbol,strategy='breakout',_tf='5m',timeframe='5m',bar_ts=int(frame['timestamp'].iloc[-1]),decision_ms=stamp,regime=regime,
                 _min_rr=get_dynamic_min_rr(p),_min_risk=p['min_risk_pct'],_max_risk=p['max_risk_pct'],profile=get_profile_name(symbol,regime),_ttl=get_dynamic_ttl(p),
                 status='rejected',tier='—')
        c['features'].update(timeframe='5m',setup_confidence=float(c.get('confidence',70)))
        out.append((c,p,frame,av,q))
    return out


class SignalEngine:
    def analyze(self, symbol, k5, k15, k1h, k4h, price, **kwargs):
        candidates = self.analyze_all(symbol,k5,k15,k1h,k4h,price,**kwargs)
        return max((c for c in candidates if c['status']=='eligible'),
                   key=lambda c:(c['confidence'],target_reach(c)),default=None)

    def analyze_all(self,symbol,k5,k15,k1h,k4h,price,*,timeframes=None,
                    volume24=None,decision_ms=None,offline=False,market_context=None,record=True,diagnostics=None):
        now = int(time.time()*1000) if decision_ms is None else int(decision_ms)
        frames = {tf:klines_to_df(contiguous_closed_bars(bars,tf,now))
                  for tf,bars in zip(('5m','15m','1h','4h'),(k5,k15,k1h,k4h))}
        df5,df15,df1h,df4h=(frames[t] for t in ('5m','15m','1h','4h'))
        if min(len(df5),len(df15))<50 or not _safe_num(price,0)>0:
            return []
        if volume24 is not None and volume24<get_dynamic_min_volume(get_coin_profile(symbol)):
            return []
        if not offline and not is_symbol_enabled(symbol):
            return []
        regime=market_regime(df1h,df4h,df15,df5)
        is_meme=is_meme_symbol(symbol)
        specs={
            'breakout':(self._breakout,not is_meme),
            'bounce':(self._bounce,not is_meme and regime!='trending'),
            'trend':(self._trend_pullback,not is_meme and regime in ('trending','mixed','unknown')),
            'meme_momentum':(self._meme_momentum,is_meme),
            'pump_dump':(self._pump_dump,True),
            'meme_reversal':(self._meme_reversal,is_meme),
            'early_impulse':(self._early_impulse,True),
            'smart_money':(self._smart_money,not is_meme),
            'range_trade':(self._range_trade,not is_meme and regime in ('ranging','mixed','unknown')),
            'vwap_reversion':(self._vwap_reversion,not is_meme),
            'liquidity_sweep':(self._liquidity_sweep,not is_meme),
            'bos_choch':(self._bos_choch,True),
            'orderblock_fvg':(self._orderblock_fvg,True),
            'squeeze_breakout':(self._squeeze_breakout,True),
            'oi_divergence':(self._oi_divergence,True),
            'breakout_1h':(self._higher_tf_candidate,not is_meme),
            'sweep_1h':(self._higher_tf_candidate,not is_meme),
            'breakout_4h':(self._higher_tf_candidate,not is_meme),
            'trend_4h':(self._higher_tf_candidate,not is_meme),
        }
        candidates=[]
        def report(name,stamp,stage,reason):
            if diagnostics is not None:
                diagnostics[name]=(int(stamp),stage,str(reason))
        context=dict(market_context or {})
        profile_cache={};atr_cache={}
        for strategy,(fn,allowed) in specs.items():
            tf=STRATEGY_TF[strategy]
            frame=frames[tf]
            if timeframes is not None and tf not in timeframes:continue
            stamp=now//INTERVAL_MS[tf]*INTERVAL_MS[tf]
            if not offline and not is_strategy_enabled(strategy):
                report(strategy,stamp,'skipped','off');continue
            if not allowed:
                report(strategy,stamp,'skipped','regime_or_symbol');continue
            if len(frame)<50:
                report(strategy,stamp,'skipped','history');continue
            stamp=int(frame['timestamp'].iloc[-1])+INTERVAL_MS[tf]
            if not 0<=now-stamp<= (0 if offline else EVENT_FRESH_SEC*1000):
                report(strategy,stamp,'skipped','no_fresh_close');continue
            # adaptive_profile has exactly two volume-multiplier families.
            family=(tf,strategy in ('breakout','meme_momentum','pump_dump','squeeze_breakout'),strategy=='bounce')
            if family not in profile_cache:profile_cache[family]=adaptive_profile(symbol,regime,strategy,frame)
            p=dict(profile_cache[family])
            entry=float(frame['close'].iloc[-1])
            if tf not in atr_cache:atr_cache[tf]=_safe_num(atr(frame['high'],frame['low'],frame['close']).iloc[-1],0)
            av=atr_cache[tf]
            if entry<=0 or av<=0 or av/entry*100<p.get('min_atr_pct',0.025):
                report(strategy,stamp,'skipped','atr_low');continue
            if volume24 is not None and volume24<get_dynamic_min_volume(p):
                report(strategy,stamp,'skipped','volume_low');continue
            try:
                if strategy in HIGHER_TF_STRATEGIES:
                    args=(frame,entry,tf,p,symbol,strategy,df1h,df4h)
                elif strategy=='breakout':
                    args=(df5,df15,entry,tf,p,symbol)
                elif strategy=='trend':
                    args=(df1h,df4h,entry,tf,p,symbol)
                elif strategy=='meme_momentum':
                    args=(df5,df15,df1h,df4h,entry,symbol,p)
                elif strategy=='pump_dump':
                    args=(df5,df15,entry,symbol,p)
                else:
                    args=(frame,entry,tf,p,symbol)
                diagnostic={}
                if strategy=='early_impulse':
                    setup=early_impulse_setup(frame,diagnostic)
                    c=fn(*args,setup=setup) if setup else None
                    if setup and not c:diagnostic['reason']='geometry_not_ready'
                    if not offline and record:
                        remember_early(symbol,stamp,setup,'await_confirm' if c else diagnostic.get('reason','geometry_not_ready'))
                elif diagnostics is not None and strategy in ('breakout','bounce','vwap_reversion','range_trade','liquidity_sweep'):
                    c=fn(*args,diagnostic=diagnostic)
                else:
                    c=fn(*args)
                if not c:report(strategy,stamp,'no_setup',diagnostic.get('reason','pattern_or_geometry'))
                if c:
                    c.update(symbol=symbol,strategy=strategy,_tf=tf,timeframe=tf,
                             bar_ts=int(frame['timestamp'].iloc[-1]),decision_ms=stamp,regime=regime,
                             _min_rr=get_dynamic_min_rr(p),_min_risk=p['min_risk_pct'],_max_risk=p['max_risk_pct'],
                             profile=get_profile_name(symbol,regime),_ttl=get_dynamic_ttl(p),
                             status='rejected',tier='—',features={**c.get('features',{}),'timeframe':tf,
                                                               'setup_confidence':float(c.get('confidence',70))})
                    candidates.append((c,p,frame,av))
            except Exception as e:
                report(strategy,stamp,'error','detector_exception')
                log_error('strategy',f'{symbol} {strategy}: {e}')
        if not offline and is_strategy_enabled('oi_divergence') and (timeframes is None or '5m' in timeframes or '15m' in timeframes):
            av15=_safe_num(atr(df15['high'],df15['low'],df15['close']).iloc[-1],0)
            earlier=df15.iloc[-4:]
            if av15>0 and abs(float(earlier['close'].iloc[-1]-earlier['open'].iloc[0]))>1.5*av15:
                candidate_oi(symbol,request=True)
        watch_map={}
        watch_live=not offline and record and context.get('barrier_watch_live') is True
        if watch_live and (timeframes is None or '5m' in timeframes) and is_strategy_live('breakout'):
            for c,p,frame,av,q in barrier_watch_inputs(self,symbol,frames,now,volume24,regime):
                # Keep the native strategy intact. It takes precedence if it
                # already found a breakout of the same symbol/side/window.
                same=next((k for k in candidates if k[0]['strategy']=='breakout' and k[0]['direction']==c['direction']),None)
                if same:
                    barrier_watch_result(q,'cancelled','native_breakout_present',c['decision_ms'],now)
                    continue
                candidates.append((c,p,frame,av));watch_map[id(c)]=q
        if not candidates:
            return []
        if not offline:
            context['news_blocked']=is_news_blackout()
            context['public_news']=public_news_snapshot(symbol)
            context.update(funding_pct=fetch_funding(symbol),oi_change=candidate_oi(symbol,request=any(c['strategy']=='oi_divergence' for c,_,_,_ in candidates)),
                           btc=klines_to_df(contiguous_closed_bars(kline_ws.get_klines('BTCUSDT','15m',150),'15m',now)))
        context['volume24']=volume24
        if not offline and EXCHANGE=='bybit':
            # Only enrich the candidate frames, once per timeframe, using closed
            # trades no later than their candle end; never leak live data into replay.
            seen_frames=set()
            for c,_,frame,_ in candidates:
                flow_tf='1h' if c['_tf']=='4h' else c['_tf']
                if flow_tf not in seen_frames:
                    cvd_live_frame(symbol,flow_tf,frames[flow_tf],now)
                    seen_frames.add(flow_tf)
        out=[]
        for c,p,frame,av in candidates:
            try:
                raw=deepcopy(c) if c['strategy'] in ENTRY_RECOVERY_STRATEGIES else None
                reason=self._evaluate(c,p,frame,av,df15,df1h,df4h,context,price,offline)
                if raw is not None and reason in ENTRY_RECOVERY_REASONS:
                    recovered=try_entry_recovery(self,raw,c,reason,p,frame,av,df15,df1h,df4h,context,price,offline)
                    if recovered is not None:c=recovered;reason='passed'
                c['reason']=reason
                if reason in ('passed','shadow_strategy','shadow_global'):
                    c['features']['direction_version']=1
                    direction_snapshot(c,frame,av)
            except Exception as e:
                c.update(status='rejected',reason='evaluation_error')
                log_error('candidate',f"{symbol} {c['strategy']}: {e}")
            if watch_live:
                if c.get('features',{}).get('barrier_watch'):
                    w=next((q for q in watch_map.values() if q['side']==c['direction']),None)
                    if w:
                        # Candidate must still pass direction and planning before
                        # claiming it qualified. Not a claim of delivery.
                        if c['reason'] in ('watch_cvd_missing','watch_oi_missing','quality_oi_pending','ticker_ws_missing','funding_missing'):
                            # Bounded by existing candle-event retry/deadline. Same
                            # close can be checked again when late trades arrive.
                            barrier_watch_result(w,'waiting_flow',c['reason'],c['decision_ms']-1,now)
                        else:
                            gate=selection_gate(c,planning=True) if c['status']=='eligible' else None
                            passed=c.get('status')=='eligible' and not gate and smart_entry_plan(dict(c,_klines=k5)) is not None
                            why=c['reason'] if c.get('status')!='eligible' else ('retest_qualified' if passed else 'retest_gate:'+str(gate or 'plan'))
                            updated=barrier_watch_result(w,'qualified' if passed else 'rejected',why,c['decision_ms'],now)
                            if c['status']=='eligible' and (not updated or not passed):
                                c.update(status='rejected',reason=why if updated else 'watch_expired_or_replaced')
                else:
                    barrier_watch_add(c,now)
            report(c['strategy'],c['decision_ms'],c['status'],c['reason'])
            if not offline:
                _outcome(_candidate_outcomes,f"{c['status']}: {c['reason']}")
                if c['status']=='rejected':
                    _reject(c['reason'],symbol)
            if record and not offline:
                if c['strategy']=='early_impulse':
                    remember_early(symbol,c['decision_ms'],c['features'].get('early_impulse'),c['reason'])
                record_candidate(c)
                # New higher-TF LIVE variants are not automatically duplicated
                # as SHADOW positions. Explicit SHADOW/OFF or global safety mode still honored.
                if c['strategy']=='early_impulse' or ((c['strategy'] in HIGHER_TF_STRATEGIES or c['strategy'] in ('meme_reversal','smart_money')) and strategy_mode(c['strategy'])=='live'):
                    out.append(c)
                    continue
                if c.get('features',{}).get('quality_comparison_ready') is True:
                    reason=c['reason']
                    ordinary=reason in ('shadow_strategy','shadow_global') or (reason in QUALITY_SHADOW_REASONS and c['features'].get('baseline_eligible') is True)
                    observation=dict(c,status='observation',reason=reason if ordinary else 'quality_compare')
                    queue_shadow(observation)
                elif c['reason'] in ('shadow_strategy','shadow_global') or (c['reason'] in QUALITY_SHADOW_REASONS and c.get('features',{}).get('baseline_eligible') is True):
                    queue_shadow(c)
            out.append(c)
        return out

    def _higher_tf_candidate(self,frame,price,tf,profile,symbol,strategy,df1h,df4h):
        # Actual closed 1h/4h candles, ATR-normalized retest/pullback/sweep.
        # No last price pretending to be a candle close; no future candles.
        if len(frame)<50 or len(df1h)<50 or len(df4h)<50:
            return None
        high,low,close,op,vol=(frame[k] for k in ('high','low','close','open','volume'))
        av=_safe_num(atr(high,low,close).iloc[-1],0)
        if av<=0 or price<=0:
            return None
        last=frame.iloc[-1];prev=frame.iloc[-2]
        t4=detect_trend(df4h['close']);t1=detect_trend(df1h['close'])
        if t4 not in ('БЫЧИЙ','МЕДВЕЖИЙ') or t1 not in (t4,'НЕЙТРАЛЬНО'):
            return None
        sign=1 if t4=='БЫЧИЙ' else -1
        direction='LONG' if sign==1 else 'SHORT'
        strength=_safe_num(volume_surge(vol).iloc[-1],0)
        span=max(float(last['high']-last['low']),1e-12)
        body=sign*float(last['close']-last['open'])
        placement=sign*(float(last['close'])-float(last['low'] if sign==1 else last['high']))/span
        if body<=0 or placement<.60:
            return None
        if strategy in ('breakout_1h','breakout_4h'):
            # The break itself must carry volume, not merely its retest.
            retest=breakout_retest_setup(frame,direction,av,profile['min_volume_surge'],max_wait=1)
            if not retest or body<.15*av or strength<max(1.0,profile['min_volume_surge']*.8):
                return None
            if strategy=='breakout_4h' and sign*(price-float(ema(close,20).iloc[-1]))<=0:return None
            sl=retest['protect']
            base='breakout';reason=f'Пробой с объёмом + закрытый ретест {tf}'
        elif strategy=='sweep_1h':
            # Liquidity sweep of previous 20 bars, back inside the range.
            history=frame.iloc[-26:-6]
            level=float(history['low'].min() if sign==1 else history['high'].max())
            touch=float(low.iloc[-6:].min() if sign==1 else high.iloc[-6:].max())
            ref=reference_range(frame)
            opposite=float(history['high'].max() if sign==1 else history['low'].min())
            far=float(high.iloc[-6:].max() if sign==1 else low.iloc[-6:].min())
            ambiguous=sign*(far-opposite)>0 and sign*(price-opposite)<0
            if (ambiguous or not ref or liquidity_sweep_evidence(frame,direction,level,ref)
                    or sign*(touch-level)>-.12*av or sign*(price-level)<.12*av
                    or body<.12*av or strength<1.0):
                return None
            sl=touch-sign*.25*av
            base='liquidity_sweep';reason='Снятие ликвидности и возврат 1h'
        elif strategy=='trend_4h':
            # 4h EMA20/50 and 1h direction; touch EMA20 with a directional close.
            e20=_safe_num(ema(close,20).iloc[-1]);e50=_safe_num(ema(close,50).iloc[-1])
            rv=_safe_num(rsi(close).iloc[-1])
            touch=float(last['low'] if sign==1 else last['high'])
            if e20 is None or e50 is None or rv is None or sign*(e20-e50)<=0 or not trend_resume_evidence(frame,direction,av):
                return None
            if (not -.6*av<=sign*(touch-e20)<=.25*av or
                    not .08*av<=sign*(price-e20)<=1.2*av or
                    not (40<=rv<=65 if sign==1 else 35<=rv<=60)
                    or body<.12*av or strength<.9):
                return None
            swing=float(low.iloc[-3:].min() if sign==1 else high.iloc[-3:].max())
            sl=swing-sign*.25*av
            base='trend';reason='Откат к EMA20 в тренде 4h'
        else:
            return None
        c=self._new_candidate(frame,price,tf,profile,symbol,direction,sl,base,reason)
        if c:
            c['strategy']=strategy
            if strategy in ('breakout_1h','breakout_4h'):c.setdefault('features',{})['breakout_retest']=retest
            c['confidence']=self._confidence(strength,direction,weighted_rr(c),
                                             abs(body)/av,base)
        return c

    def _evaluate(self,c,p,frame,av,df15,df1h,df4h,ctx,price,offline):
        if not offline:
            c['features']['public_news']=ctx.get('public_news') or public_news_snapshot(c['symbol'])
        if not validate_signal_levels(c):
            return 'invalid_levels'
        if not offline and not align_exit_levels(c):
            return 'tick_geometry'
        if c.get('features',{}).get('barrier_watch'):
            origin=c['features']['barrier_watch'].get('origin_strategy')
            if not offline and not is_strategy_live(origin):return 'watch_origin_disabled'
            if any(len(fr)<50 for fr in (frame,df15,df1h,df4h)):return 'watch_history_missing'
            against='МЕДВЕЖИЙ' if c['direction']=='LONG' else 'БЫЧИЙ'
            if detect_trend(df15['close'])==against:return 'watch_15m_against'
            flow=cvd_direction(frame,c['direction'],3);full_flow=cvd_direction(frame,c['direction'],10)
            if full_flow=='against' or flow in ('against','neutral'):return 'watch_cvd_unconfirmed'
            if flow=='unavailable':
                c['status']='observation';return 'watch_cvd_missing'
            oi_watch=_safe_num(ctx.get('oi_change'))
            if oi_watch is None:
                c['status']='observation';return 'watch_oi_missing'
            if oi_watch<-1.0:return 'watch_oi_unconfirmed'
        if c['strategy'] in BREAKOUT_RETEST_STRATEGIES:
            invalid=breakout_frozen_check(c,frame)
            if invalid:return invalid
        elif c['strategy']=='bounce':
            invalid=bounce_frozen_check(c,frame)
            if invalid:return invalid
        if ctx.get('btc') is not None:
            conflict=btc_impulse_conflict(c,df15,ctx['btc'])
            if conflict:
                c['features']['btc_impulse_conflict']=conflict
                return 'btc_impulse_against'
        if c['strategy']=='early_impulse':
            setup=c['features'].get('early_impulse')
            if not setup:return 'early_missing'
            setup['flow']=early_flow_confirmation(setup,frame)
            c['features']['cvd']=cvd_direction(frame,c['direction'],lookback=3)
        structural=exit_geometry_tf(c) in EXIT_MIN_ATR and (not offline or ctx.get('exit_geometry_mode')!='legacy')
        if structural:
            reason=prepare_exit_geometry(c,p,frame,df15,df1h,av,ctx.get('entry_model_cost_pct'),df4h=df4h,barrier_mode=ctx.get('exit_barrier_mode') if offline else None)
            if reason:return reason
        reason=target_guard(c,frame,av)
        if structural and isinstance(c['features'].get('exit_barrier_debug'),dict) and validate_signal_levels(c):
            m=exit_geometry_metrics(c,ctx.get('entry_model_cost_pct'))
            if m:
                c['features']['exit_barrier_debug'].update(final_tp1_r=m['tp1_r'],final_net_rr=m['net_rr'])
        if reason:return reason
        if structural:
            reason=exit_geometry_reason(c,ctx.get('entry_model_cost_pct'))
            if reason:return reason
            c['features']['exit_geometry']['final_metrics']=exit_geometry_metrics(c,ctx.get('entry_model_cost_pct'))
        e=float(c['entry'])
        risk=abs(e-c['stop_loss'])/e*100
        rr=weighted_rr(c)
        c.update(rr_ratio=rr,risk_pct=risk,reward_pct=rr*risk)
        c['features'].update(rr_required=get_dynamic_min_rr(p),risk_pct=risk,
                             volume24=ctx.get('volume24'),score_required=required_signal_score(p,c['strategy']))
        if not p['min_risk_pct']-1e-6<=risk<=p['max_risk_pct']+1e-6:
            return 'risk_outside_profile'
        if rr<get_dynamic_min_rr(p):
            return 'weighted_rr_low'
        conservative=c['features'].get('target_guard',{}).get('conservative_rr',rr)
        if conservative<get_dynamic_min_rr(p):
            return 'local_reward_low'
        entry_veto=entry_guard_snapshot(c,frame,av,ctx.get('entry_guard_mode',ENTRY_GUARD_MODE),
                                       ctx.get('entry_model_cost_pct'))
        if entry_veto:return entry_veto
        chop_ok=check_chop_filter(df4h if c.get('_tf')=='4h' else df1h,'breakout' if c['strategy'] in ('breakout_1h','breakout_4h') else c['strategy'],c['direction'],c['regime'])
        if c['strategy']=='breakout' and (not chop_ok or c['regime']=='ranging'):
            # A confirmed 5m breakout FROM a range must not be excluded before
            # detection simply because 1h ADX is low. Demand extra real evidence.
            ret=c['features'].get('breakout_retest',{})
            want='БЫЧИЙ' if c['direction']=='LONG' else 'МЕДВЕЖИЙ'
            if (not isinstance(ret,dict) or _safe_num(ret.get('volume_ratio'),0)<max(1.6,p['min_volume_surge'])
                    or len(df15)<50 or detect_trend(df15['close'])!=want):
                return 'chop_breakout_unconfirmed'
            flow=cvd_direction(frame,c['direction'],lookback=3)
            if flow!='aligned':
                c['features']['cvd']=flow
                return 'chop_breakout_unconfirmed'
            c['features']['range_breakout_confirmed']=True
        elif not chop_ok:
            return 'chop_filter'
        funding=_safe_num(ctx.get('funding_pct'))
        sign=1 if c['direction']=='LONG' else -1
        if funding is not None and sign*funding>p['funding_max']:
            return 'funding_against'
        oi=_safe_num(ctx.get('oi_change'))
        if c['strategy']=='oi_divergence' and (oi is None or oi<0.5):
            if oi is None and not offline:
                c['status']='observation'
                return 'quality_oi_pending'  # original hard OI guard remains; bounded retry only
            return 'oi_missing_or_weak'
        if c['strategy']=='early_impulse':
            reason=early_failure(c)
            if reason:
                c['status']='observation'
                return reason
        move=movement_guard(c,frame,df1h if c.get('_tf') in ('1h','4h') else df15)
        if move:return move
        family_score,features=self.signal_score(c,p,frame,av,df15,df1h,df4h,ctx)
        baseline=features.get('uniform_score',family_score)
        features.update(c['features'])
        c['features']=features
        context_veto=market_direction_guard(c,frame,df1h,df4h,features.get('cvd'))
        if context_veto:return context_veto
        profile=ctx.get('offline_quality_profile','baseline') if offline else quality_profile(c['strategy'])
        if c['strategy'] in ('breakout_1h','sweep_1h','breakout_4h','trend_4h'):
            flags=quality_confirmations(c,frame,df1h,df4h)
            flags['trend_4h']=flags.pop('trend_1h')
            flags['trend_1h']=flags.pop('trend_15m')
            mandatory=higher_tf_failure(c['strategy'],c['direction'],flags,features.get('cvd'))
        else:
            flags=quality_confirmations(c,frame,df15,df1h)
            mandatory=meme_reversal_failure(c['strategy'],c['direction'],features,flags)
            if c['strategy']=='early_impulse':
                nearest,room=early_band_clearance(c,frame,features['early_impulse'])
                flags.update(space=room,adaptive_space=room,nearest_level=nearest,
                             clearance_pct=abs(nearest-c['entry'])/c['entry']*100 if nearest is not None else None)
                if not room:mandatory='early_no_space'
                if features.get('cvd')!='aligned':mandatory='early_flow_weak'
        features['quality_flags']=flags
        model='16.6.0' if offline and ctx.get('offline_core_model')=='16.6.0' else CORE_VERSION
        if model==CORE_VERSION:
            core=SignalCoreV17.build(c,frame,df15,df1h,df4h,av,p,ctx,flags)
            features['core_v17']=core
            features['legacy_score_1660']=family_score
            features['score_model']=CORE_VERSION
            baseline,alternative=core['baseline'],core['score']
            if core['veto'] and not mandatory:mandatory=core['veto']
        else:
            alternative=family_score
        threshold=required_signal_score(p,c['strategy'])
        minimum=quality_minimum() if not offline else QUALITY_DEFAULT_MIN
        variants={name:quality_policy(name,flags,baseline,alternative,minimum,threshold,c['strategy'],model=model) for name in QUALITY_TEST_PROFILES}
        if mandatory:
            for v in variants.values():
                v['pass_filter']=False
                v['failed']=list(v['failed'])+[mandatory]
        policy=variants[profile]
        score=policy['score']
        if score is None:return 'quality_score_unavailable'
        failed=policy['failed']
        baseline_ok=variants['baseline']['pass_filter']
        compare_eligible=any(v['pass_filter'] for v in variants.values()) and not offline
        features.update(quality_profile=profile,quality_flags=flags,quality_failed=failed,quality_passed=False,
                        baseline_score=baseline,alternative_score=alternative,baseline_eligible=baseline_ok,score_required=threshold,
                        min_confirmations=minimum,adaptive_confirmations=list(adaptive_confirmations(flags)),
                        adaptive_score=variants['adaptive']['score'],quality_variants=variants)
        tier='S' if score>=85 else 'A' if score>=75 else 'B' if score>=65 else 'C'
        c.update(confidence=score,tier=tier,estimated_time=self._est_time(c['strategy'],risk),
                 reasons=list(c.get('reasons',[]))+[f'Signal Score {score:.1f}/100 • {tier}',f'Quality: {profile}'])
        c['leverage']=self._leverage(risk,score,p)
        if c['leverage'] is None:return 'leverage_none'
        if mandatory:
            return mandatory
        if not offline:
            if ctx.get('_entry_recovery_preview') is True and not c['features'].get('smart_entry'):
                if not entry_recovery_preview_valid(c,price):return 'recovery_quote_or_target'
            else:
                drift=min(PRICE_DRIFT_MAX,abs(e-c['stop_loss'])/e*0.25)
                if abs(price-e)/e>drift:return 'entry_drift'
        # Request OI ONLY for promising candidates with no other missing/failed confirmation.
        # Existing cache/worker enforces queue, rate budget and backoff.
        need_oi=(not offline and not ctx.get('no_oi_request') and failed==['oi'] and flags.get('oi') is None and max(baseline,score)>=threshold-5)
        score_ok=score>=max(65,threshold)
        if score<65 and not compare_eligible and not baseline_ok and not need_oi:return 'score_low'
        if not score_ok and not compare_eligible and not baseline_ok and not need_oi:
            c['status']='observation'
            return 'below_live_score'
        if not offline:
            valid,known=verified_exchange_symbols()
            ticker=ticker_for(c['symbol'])
            guards=[]
            if rate_limiter.blocks_live_signals(): guards.append('api_pause')
            elif rate_limiter.is_globally_blocked(): c['features']['ws_only_rest_pause']=True
            if not symbols_configuration_fresh(): guards.append('symbols_config_stale')
            if not known: guards.append('exchange_info_stale')
            elif c['symbol'] not in valid: guards.append('symbol_unverified')
            if funding is None: guards.append('funding_missing')
            if not ticker or ticker.get('source')!='ws': guards.append('ticker_ws_missing')
            if ctx.get('news_blocked',True): guards.append('news_or_db_guard')
            public_reason=(features.get('public_news') or {}).get('block')
            if public_reason:guards.append(public_reason)
            if guards:
                c['status']='observation'
                c['features']['guards']=guards
                return guards[0]
        mode=('shadow' if SHADOW_ONLY or (c['strategy'] in NEW_STRATEGIES and not NEW_STRATEGIES_LIVE) else 'live') if offline else strategy_mode(c['strategy'])
        if mode=='off':return 'strategy_off'
        if need_oi:
            candidate_oi(c['symbol'],request=True)
            c['status']='observation'
            return 'quality_oi_pending'
        if compare_eligible:
            features['quality_comparison_ready']=True
        if failed:
            c['status']='observation'
            return 'quality_blocked'
        if not policy['pass_filter']:
            c['status']='observation'
            return 'quality_score_below' if baseline_ok else 'below_live_score'
        features['quality_passed']=True
        if mode!='live':
            c['status']='observation'
            return 'shadow_global' if SHADOW_ONLY else 'shadow_strategy'
        c['status']='eligible'
        return 'passed' 

    def signal_score(self,c,p,frame,av,df15,df1h,df4h,ctx):
        sign=1 if c['direction']=='LONG' else -1
        # Каждый компонент ограничен. Это эвристический балл, не вероятность.
        prior=_safe_num(c.get('confidence'),50)
        structure=_clip01(0.55+0.45*(prior-30)/65)
        # No fixed 17.6 structural points just for the strategy name.
        trends=[]
        for df in (df1h,df4h):
            if len(df)>=50:
                t=detect_trend(df['close'])
                v=1 if t=='БЫЧИЙ' else -1 if t=='МЕДВЕЖИЙ' else 0
                trends.append(1.0 if v==sign else 0.65 if not v else 0.20)
        trend=sum(trends)/len(trends) if trends else 0.0
        # Both high timeframes must be present for full trend credit.
        if len(trends)==1:trend*=.8
        corr=None
        btc=ctx.get('btc')
        if c['symbol']!='BTCUSDT' and isinstance(btc,pd.DataFrame) and len(btc)>=50 and len(df15)>=50:
            aligned=pd.merge(df15[['timestamp','close']],btc[['timestamp','close']],on='timestamp',suffixes=('_coin','_btc')).tail(65)
            if len(aligned)>=31:
                corr=_safe_num(aligned[['close_coin','close_btc']].pct_change().corr().iloc[0,1])
                bt=detect_trend(aligned['close_btc'])
                bsign=1 if bt=='БЫЧИЙ' else -1 if bt=='МЕДВЕЖИЙ' else 0
                if corr is not None and abs(corr)>=0.6 and bsign:
                    trend=_clip01(trend+(0.10 if sign*bsign*corr>0 else -0.25))
        vs=_safe_num(volume_surge(frame['volume']).iloc[-1],1)
        setup=c.get('features',{}).get('meme_reversal') if c['strategy'] in ('meme_reversal','pump_dump') else None
        flow_lookback=3 if c['strategy'] in ('early_impulse','liquidity_sweep','sweep_1h') else 10
        if c['strategy']=='early_impulse':
            vs=_safe_num(c.get('features',{}).get('early_impulse',{}).get('volume_ratio'),vs)
        if isinstance(setup,dict):
            # A reversal does not have to wait for slow EMA trends to flip.
            # Keep partial credit, don't pretend HTF trend agrees.
            trend=.65 if setup.get('pattern')=='structure_break' else .55
            vs=_safe_num(setup.get('confirm_volume'),vs)
            if type(setup.get('post_bars')) is int and 1<=setup['post_bars']<=5:
                flow_lookback=setup['post_bars']
        vol=_clip01(0.45+0.55*vs/max(1.0,p['min_volume_surge']*1.35))
        volume24=_safe_num(ctx.get('volume24'))
        liq=_clip01(0.50+0.50*math.log10(max(1,volume24/max(1,p['min_volume_24h'])))) if volume24 is not None else 0.5
        flow_tf='1h' if c.get('_tf')=='4h' else c.get('_tf')
        flow_frame=df1h if flow_tf=='1h' and c.get('_tf')=='4h' else frame
        flow=cvd_direction(flow_frame,c['direction'],lookback=flow_lookback)
        flow_value={'aligned':1.0,'neutral':0.5,'unavailable':0.0,'against':0.0}[flow]
        liquidity=0.5*liq+0.5*flow_value
        candle=frame.iloc[-1]
        span=max(float(candle['high']-candle['low']),1e-12)
        placement=(float(candle['close']-candle['low'])/span if sign==1 else float(candle['high']-candle['close'])/span)
        entry=_clip01(0.4+0.6*placement)
        ret=frozen_entry_setup(c) if c.get('strategy') in ENTRY_CONFIRM_STRATEGIES else None
        if isinstance(ret,dict):
            distance=sign*(float(c['entry'])-float(ret.get('trigger',ret['level'])))/float(ret['ref'])
            # A large bullish/bearish candle does not by itself mean a good TVH.
            entry=min(entry,_clip01(1.-.45*max(0.,distance)))
        rr=_clip01(.55+.45*target_reach(c))  # realistic distance, no reward for exaggerated RR
        oi=_safe_num(ctx.get('oi_change'))
        oi_val=0.0 if oi is None else _clip01(0.55+oi/4)
        funding=_safe_num(ctx.get('funding_pct'))
        funding_val=0.0 if funding is None else _clip01(0.8-sign*funding/max(p['funding_max'],1e-9)*0.6)
        weights={'structure':20,'trend':15,'volume':15,'liquidity_cvd':15,'entry':15,'rr':10,'oi':5,'funding':5}
        values=dict(structure=structure,trend=trend,volume=vol,liquidity_cvd=liquidity,entry=entry,rr=rr,oi=oi_val,funding=funding_val)
        points={k:round(weights[k]*_clip01(v),3) for k,v in values.items()}
        # Base points retain their historical schema for audit/comparison. The
        # production score uses the existing per-strategy weight families.
        family_score=quality_alternative_score(c['strategy'],points)
        return family_score,dict(points=points,score_model='16.6.0',uniform_score=round(sum(points.values()),1),btc_corr=corr,
            volume_ratio=vs,oi_change=oi,funding_pct=funding,volume24=volume24,atr_pct=av/float(c['entry'])*100,cvd=flow,cvd_tf=flow_tf,cvd_lookback=flow_lookback,
            score_missing=[k for k,yes in (('cvd',flow=='unavailable'),('oi',oi is None),('funding',funding is None),('htf',len(trends)<2),
                ('news',not quality_news_available(ctx))) if yes])

    def _new_candidate(self,df,price,tf,profile,symbol,direction,sl,strategy,reason):
        av=_safe_num(atr(df['high'],df['low'],df['close']).iloc[-1],0)
        if av<=0:
            return None
        sign=1 if direction=='LONG' else -1
        risk=sign*(price-sl)
        if risk<=0:
            return None
        risk=max(risk,price*profile['min_risk_pct']/100,av*0.65)
        if risk/price*100>profile['max_risk_pct']+1e-8:
            return None
        sl=price-sign*risk
        tp1,tp2,tp3=self._build_dynamic_tps_adaptive(df,price,sl,direction,strategy,profile,av)
        return dict(direction=direction,entry=float(price),stop_loss=float(sl),
                    take_profit1=float(tp1),take_profit2=float(tp2),take_profit3=float(tp3),
                    strategy=strategy,timeframe=tf,confidence=70.0,
                    rsi=_safe_num(rsi(df['close']).iloc[-1],50),
                    reward_pct=sum(w*abs(t-price)/price*100 for w,t in zip(TP_WEIGHTS,(tp1,tp2,tp3))),
                    reasons=[reason])

    def _smart_money(self,df,price,tf,p,symbol):
        if tf!='15m' or len(df)<50 or is_meme_symbol(symbol):
            return None
        av=_safe_num(atr(df['high'],df['low'],df['close']).iloc[-2],0)
        if av<=0:
            return None
        last=df.iloc[-1]; older=df.iloc[-3]
        normal=_safe_num(df['volume'].iloc[-22:-2].median(),0)
        if normal<=0 or float(last['volume'])<1.4*normal:
            return None
        for sign,direction in ((1,'LONG'),(-1,'SHORT')):
            if sign*(float(last['close'])-float(last['open']))<.70*av:
                continue
            if sign==1:
                lo,hi=float(older['high']),float(last['low'])
            else:
                lo,hi=float(last['high']),float(older['low'])
            if hi-lo<.08*av:
                continue
            entry=(lo+hi)/2
            # Sweep must precede the displacement, not be inferred from its wick.
            for j in range(len(df)-3,len(df)-8,-1):
                sweep=df.iloc[j]; base=df.iloc[j-16:j]
                if len(base)!=16:
                    continue
                level=float(base['low'].min() if sign==1 else base['high'].max())
                extreme=float(sweep['low'] if sign==1 else sweep['high'])
                if sign*(extreme-level)>-.10*av or sign*(float(sweep['close'])-level)<.08*av:
                    continue
                middle=df.iloc[j+1:-1]
                if len(middle)<1 or (sign*(middle['close']-level)<=0).any():
                    continue
                if sign*(float(middle['low'].min() if sign==1 else middle['high'].max())-extreme)<=0:
                    continue
                prior=df.iloc[j-3:-1]
                bos=float(prior['high'].max() if sign==1 else prior['low'].min())
                if sign*(price-bos)<.12*av or sign*(float(df['close'].iloc[-2])-bos)>0:
                    continue
                if sign*(entry-extreme)<=.25*av:
                    continue
                sl=extreme-sign*.25*av
                c=self._new_candidate(df,price,tf,p,symbol,direction,sl,'smart_money','Sweep → CHOCH → FVG')
                if c:
                    probe=dict(c,entry=entry)
                    risk=abs(entry-c['stop_loss'])/entry*100
                    if not validate_signal_levels(probe) or not p['min_risk_pct']-1e-6<=risk<=p['max_risk_pct']+1e-6 or weighted_rr(probe)<get_dynamic_min_rr(p):
                        continue
                    c['confidence']=self._confidence(float(last['volume'])/normal,direction,weighted_rr(probe),
                                                    sign*(float(last['close'])-float(last['open']))/av,'liquidity_sweep')
                    c['features']={'smart_money':dict(confirmed=True,direction=direction,sweep=extreme,
                                   swept_level=level,choch=bos,fvg_low=lo,fvg_high=hi,entry=entry)}
                    return c
        return None

    def _bos_choch(self,df,price,tf,p,symbol):
        prev=df.iloc[-21:-1]
        res,sup=prev['high'].max(),prev['low'].min()
        av=_safe_num(atr(df['high'],df['low'],df['close']).iloc[-1],0)
        vs=_safe_num(volume_surge(df['volume']).iloc[-1],0)
        if av<=0 or vs<p['min_volume_surge']:
            return None
        if price>res and df['close'].iloc[-2]<=res:
            d,sl='LONG',min(df['low'].iloc[-4:].min(),res-av*0.4)
        elif price<sup and df['close'].iloc[-2]>=sup:
            d,sl='SHORT',max(df['high'].iloc[-4:].max(),sup+av*0.4)
        else:
            return None
        sign=1 if d=='LONG' else -1
        bar=df.iloc[-1];level=res if sign==1 else sup
        span=float(bar['high']-bar['low'])
        if (span<=0 or sign*(float(bar['close'])-level)<=.08*av
                or sign*float(bar['close']-bar['open'])<=.15*av
                or sign*(float(bar['close'])-float(bar['low' if sign==1 else 'high']))/span<.60):return None
        prior=detect_trend(df['close'].iloc[:-1])
        mode='BOS против прежнего тренда' if (d=='LONG' and prior=='МЕДВЕЖИЙ') or (d=='SHORT' and prior=='БЫЧИЙ') else 'BOS'
        return self._new_candidate(df,price,tf,p,symbol,d,sl,'bos_choch',f'{mode}: закрытие за 20-свечным уровнем')

    def _orderblock_fvg(self,df,price,tf,p,symbol):
        past=df.iloc[:-1]
        av=_safe_num(atr(df['high'],df['low'],df['close']).iloc[-1],0)
        bar=df.iloc[-1]
        if av<=0:
            return None
        for direction in ('LONG','SHORT'):
            for block in reversed(find_order_blocks(past,direction)):
                for gap in reversed(find_fvg(past,direction)):
                    lo,hi=max(block['low'],gap['low']),min(block['high'],gap['high'])
                    # Actual overlap only; do not turn a gap between zones
                    # into an artificial overlap by sorting inverted bounds.
                    if lo>=hi or gap['idx']<=block['idx'] or gap['idx']-block['idx']>5:
                        continue
                    if len(past)-gap['idx']>15:continue
                    sign=1 if direction=='LONG' else -1
                    boundary=lo if sign==1 else hi
                    subsequent=past.iloc[gap['idx']+1:]
                    if len(subsequent) and (sign*(subsequent['close']-boundary)<=0).any():continue
                    span=max(float(bar['high']-bar['low']),1e-12)
                    if sign*float(bar['close']-bar['open'])<.12*av or sign*(price-float(bar['low' if sign==1 else 'high']))/span<.6:continue
                    if direction=='LONG' and bar['low']<=hi and bar['high']>=lo and price>hi and price>bar['open']:
                        sl=min(block['low'],bar['low'])-av*0.25
                    elif direction=='SHORT' and bar['high']>=lo and bar['low']<=hi and price<lo and price<bar['open']:
                        sl=max(block['high'],bar['high'])+av*0.25
                    else:
                        continue
                    c=self._new_candidate(df,price,tf,p,symbol,direction,sl,'orderblock_fvg','Возврат из зоны OB + FVG')
                    if c:
                        c.setdefault('features',{})['ob_fvg_zone']=dict(low=float(lo),high=float(hi),
                            block_ms=int(past['timestamp'].iloc[block['idx']]),gap_ms=int(past['timestamp'].iloc[gap['idx']]))
                        return c
        return None

    def _squeeze_breakout(self,df,price,tf,p,symbol):
        if len(df)<50 or abs(float(df['close'].iloc[-1])-price)>price*.005:return None
        av=_safe_num(atr(df['high'],df['low'],df['close']).iloc[-1],0)
        if av<=0:return None
        setups=[r for d in ('LONG','SHORT') if (r:=breakout_retest_setup(df,d,av,p['min_volume_surge'],squeeze=True))]
        if len(setups)!=1:return None
        r=setups[0]
        c=self._new_candidate(df,price,tf,p,symbol,r['side'],r['protect'],'squeeze_breakout','Сжатие Bollinger, пробой с объёмом и закрытый ретест')
        if c:
            c['features']={'breakout_retest':r}
        return c

    def _oi_divergence(self,df,price,tf,p,symbol):
        av=_safe_num(atr(df['high'],df['low'],df['close']).iloc[-1],0)
        if av<=0:
            return None
        before=df.iloc[-5:-1]
        impulse=float(before['close'].iloc[-1]-before['open'].iloc[0])
        last=before.iloc[-1]
        if impulse>1.5*av and price<last['low']:
            d,sl='SHORT',max(before['high'].max(),df['high'].iloc[-1])+av*0.2
        elif impulse<-1.5*av and price>last['high']:
            d,sl='LONG',min(before['low'].min(),df['low'].iloc[-1])-av*0.2
        else:
            return None
        sign=1 if d=='LONG' else -1
        bar=df.iloc[-1];span=float(bar['high']-bar['low'])
        if (span<=0 or sign*float(bar['close']-bar['open'])<=0
                or sign*(float(bar['close'])-float(last['high' if sign==1 else 'low']))<=0
                or sign*(float(bar['close'])-float(bar['low' if sign==1 else 'high']))/span<.60):return None
        return self._new_candidate(df,price,tf,p,symbol,d,sl,'oi_divergence','Разворот импульса; требуется рост OI')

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

        sign=1 if direction=='LONG' else -1
        levels=sorted({sign*(float(x)-price)-atr_v*profile['offset_atr']
                       for x in self._find_structure_levels(df,direction)
                       if _safe_num(x) is not None})
        # Select only a forward level within the specific target's interval.
        # Old TP2 could consume a nearby level BEHIND TP1 and then be padded
        # synthetically. All three are now bounded by their original R multiples.
        distances=[sign*(tp-price) for tp in (base_tp1,base_tp2,base_tp3)]
        gap=max(.12*atr_v,.12*risk)
        result=[]
        for i,base_distance in enumerate(distances):
            lower=max(1.05*risk,gap) if i==0 else result[-1]+gap
            available=[d for d in levels if lower<=d<=base_distance]
            result.append(min(available) if available else base_distance)
        return tuple(price+sign*d for d in result)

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

        atr_stop = atr_v * profile['atr_mult']
        min_d = price * profile['min_risk_pct'] / 100
        max_d = price * profile['max_risk_pct'] / 100
        sign=1 if d=='LONG' else -1
        swing=float(lows.iloc[-3:].min() if sign==1 else highs.iloc[-3:].max())
        sl_d=max(min_d,atr_stop,sign*(price-swing)+.20*atr_v)
        if sl_d>max_d:return None
        sl=price-sign*sl_d

        tp1, tp2, tp3 = self._build_dynamic_tps_adaptive(
            df15, price, sl, d, 'meme_momentum', profile, atr_v)

        risk_pct = abs(price - sl) / price * 100
        if risk_pct > profile['max_risk_pct']+1e-8 or risk_pct < profile['min_risk_pct']-1e-8:
            return None
        reward_pct = sum(w * abs(tp - price) for w,tp in zip(TP_WEIGHTS,(tp1,tp2,tp3))) / price * 100
        rr = reward_pct / risk_pct if risk_pct > 0 else 0
        conf = self._confidence(vol, d, rr, body, 'meme_momentum')
        if not df4h.empty and len(df4h) >= 50:
            t4 = detect_trend(df4h['close'])
            if (d == 'LONG' and t4 == 'БЫЧИЙ') or (d == 'SHORT' and t4 == 'МЕДВЕЖИЙ'):
                conf += 8

        return {
            'direction': d, 'entry': float(price),
            'stop_loss': float(sl), 'take_profit1': float(tp1),
            'take_profit2': float(tp2), 'take_profit3': float(tp3),
            'risk_pct': round(risk_pct, 2), 'reward_pct': round(reward_pct, 2),
            'rr_ratio': round(rr, 1), 'confidence': round(conf, 0),
            'strategy': 'meme_momentum', 'timeframe': '5m', 'rsi': round(r, 1),
            'reasons': [
                f'Мем-импульс: объём x{vol:.1f}, тело {body:.1f}%',
                f'ATR {atr_pct:.1f}%, RSI {r:.0f}',
            ],
        }

    def _meme_reversal(self,frame,price,tf,profile,symbol,require_meme=True):
        # Detection uses only closed post-impulse data. No chasing the original pump.
        if tf!='5m' or (require_meme and not is_meme_symbol(symbol)) or len(frame)<50:
            return None
        try:
            op,hi,lo,cl,vol=(frame[k].to_numpy(dtype=float) for k in ('open','high','low','close','volume'))
            reference=atr(frame['high'],frame['low'],frame['close']).to_numpy(dtype=float)
        except (ValueError,TypeError,KeyError):
            return None
        end=len(frame)-1
        if not (math.isfinite(price) and price>0 and abs(price-cl[end])<=price*1e-8):
            return None
        if not all(np.isfinite(a[-40:]).all() for a in (op,hi,lo,cl,vol,reference)):
            return None
        if min(op[-40:].min(),hi[-40:].min(),lo[-40:].min(),cl[-40:].min())<=0 or vol[-40:].min()<0:
            return None
        results=[]
        # Peak/trough must be BEFORE confirmation; at most 25 minutes old.
        for post in range(1,6):
            peak_i=end-post
            for sign in (1,-1):  # + pump -> SHORT; - dump -> LONG
                rev=-sign
                extreme=float(hi[peak_i] if sign==1 else lo[peak_i])
                # No fresh extreme past the pivot. Failed reversal/re-acceleration isn't a signal.
                tail_extreme=float(hi[peak_i+1:end+1].max() if sign==1 else lo[peak_i+1:end+1].min())
                if sign*(tail_extreme-extreme)>=0:
                    continue
                span=float(hi[end]-lo[end])
                body=rev*float(cl[end]-op[end])
                placement=rev*(float(cl[end])-float(lo[end] if rev==1 else hi[end]))/max(span,1e-12)
                if span<=0 or body<=0 or placement<.65:
                    continue
                for length in range(1,7):
                    first=peak_i-length+1
                    if first<21:
                        continue
                    base=float(op[first])
                    ref=float(reference[first-1])
                    normal=float(np.median(vol[first-20:first]))
                    if not (ref>0 and normal>0):
                        continue
                    if sign*(extreme-float(hi[first:peak_i+1].max() if sign==1 else lo[first:peak_i+1].min()))<0:
                        continue
                    impulse=sign*(extreme-base)
                    moved=sign*(float(cl[peak_i])-base)
                    burst=float(vol[first:peak_i+1].max()/normal)
                    avg_burst=float(vol[first:peak_i+1].mean()/normal)
                    confirm=float(vol[end]/normal)
                    # Multi-candle or single-candle actual impulse, relative to PRE-pump ATR/volume.
                    if (impulse<max(.05*base,3.5*ref) or moved<max(.035*base,2.0*ref)
                            or burst<2.0 or avg_burst<1.35 or confirm<1.10
                            or body<.30*ref):
                        continue
                    retrace=sign*(extreme-price)/impulse
                    if not .18<=retrace<=.60:
                        continue
                    if post==1:
                        # Immediate fade only after a real rejection wick; then close beyond midpoint.
                        pivot_range=float(hi[peak_i]-lo[peak_i])
                        wick=float(hi[peak_i]-max(op[peak_i],cl[peak_i]) if sign==1
                                   else min(op[peak_i],cl[peak_i])-lo[peak_i])
                        trigger=float((hi[peak_i]+lo[peak_i])/2)
                        if (pivot_range<=0 or wick<.25*pivot_range
                                or rev*(price-trigger)<.08*ref
                                or rev*(float(cl[end-1])-trigger)>0
                                or confirm<1.25):
                            continue
                        anchor=extreme
                        pattern='exhaustion'
                    else:
                        # Stall/failure at a lower high or higher low, then first structure break.
                        stall=slice(peak_i+1,end)
                        trigger=float(lo[stall].min() if sign==1 else hi[stall].max())
                        anchor=float(hi[stall].max() if sign==1 else lo[stall].min())
                        if (sign*(extreme-anchor)<.12*ref
                                or rev*(price-trigger)<.08*ref
                                or rev*(float(cl[end-1])-trigger)>0):
                            continue
                        anchor=max(anchor,float(hi[end])) if sign==1 else min(anchor,float(lo[end]))
                        pattern='structure_break'
                    raw_stop=anchor+sign*.25*ref
                    risk=max(sign*(raw_stop-price),price*profile['min_risk_pct']/100,.5*ref)
                    if risk<=0 or risk/price*100>profile['max_risk_pct']+1e-8:
                        continue
                    stop=price+sign*risk
                    # TP levels are actual fractions of the original impulse, not
                    # arbitrary extensions beyond its origin. Never move a target to force R:R.
                    targets=[extreme-sign*impulse*f for f in (.65,.83,1.0)]
                    direction='SHORT' if sign==1 else 'LONG'
                    setup=dict(confirmed=True,impulse='pump' if sign==1 else 'dump',
                               impulse_pct=float(impulse/base*100),retrace=float(retrace),
                               impulse_volume=burst,confirm_volume=confirm,post_bars=post,
                               pattern=pattern,origin=base,extreme=extreme,trigger=trigger,
                               atr_before=float(ref),impulse_bars=length)
                    c=dict(symbol=symbol,strategy='meme_reversal',timeframe='5m',direction=direction,
                           entry=float(price),stop_loss=float(stop),take_profit1=float(targets[0]),
                           take_profit2=float(targets[1]),take_profit3=float(targets[2]),
                           rsi=_safe_num(rsi(frame['close']).iloc[-1],50),
                           reasons=[('После пампа: ' if sign==1 else 'После дампа: ')+
                                    ('слом структуры' if post>1 else 'отбой от экстремума')],
                           features={'meme_reversal':setup})
                    if not validate_signal_levels(c):
                        continue
                    rr=weighted_rr(c)
                    if rr<get_dynamic_min_rr(profile):
                        continue
                    # Score prior uses relative body and measured confirmation volume.
                    c['confidence']=self._confidence(confirm,direction,rr,body/ref,'pump_dump')
                    results.append((peak_i,rr,c))
        if not results:
            return None
        # The nearest confirmed impulse takes precedence; pick best viable R:R within it.
        return max(results,key=lambda x:(x[0],x[1]))[2]

    def _early_impulse(self,frame,price,tf,profile,symbol,setup=None):
        if tf!='5m':return None
        if setup is None:setup=early_impulse_setup(frame)
        if setup is None or not setup['band_low']<price<setup['band_high']:return None
        sign=1 if setup['direction']=='LONG' else -1
        ref=setup['ref_atr']
        # Stop lies beyond the actual local pressure base; never tighten to fake R:R.
        risk=max(sign*(price-setup['anchor'])+.22*ref,price*profile['min_risk_pct']/100,.65*ref)
        if not 0<risk/price*100<=profile['max_risk_pct']:return None
        sl=price-sign*risk
        targets=[price+sign*risk*m for m in (1.55,2.50,3.55)]
        if sign*(targets[0]-(setup['band_high'] if sign==1 else setup['band_low']))<=0:return None
        c=dict(direction=setup['direction'],entry=float(price),stop_loss=float(sl),
               take_profit1=float(targets[0]),take_profit2=float(targets[1]),take_profit3=float(targets[2]),
               confidence=round(min(91.,76.+5.*min(setup['volume_ratio']-1.,2.)+3.*min(setup['pressure'],1.)),1),
               strategy='early_impulse',timeframe=tf,features={'early_impulse':setup},
               rsi=_safe_num(rsi(frame['close']).iloc[-1],50.),
               reasons=['Сжатие диапазона и направленное давление до пробоя'])
        return c if validate_signal_levels(c) else None

    def _pump_dump(self,df5,df15,price,symbol,profile):
        # No immediate contrarian entry on the impulse candle. Only closed
        # post-impulse local structure break; meme symbols have their own strategy.
        if is_meme_symbol(symbol):return None
        c=self._meme_reversal(df5,price,'5m',profile,symbol,require_meme=False)
        if not c or c['features']['meme_reversal']['pattern']!='structure_break':return None
        c['strategy']='pump_dump'
        return c

    def _breakout(self, df, df15, price, tf, profile, symbol, diagnostic=None):
        def fail(reason):
            if diagnostic is not None:diagnostic['reason']=reason
            return None
        if len(df)<50 or len(df15)<50:return fail('history')
        av=_safe_num(atr(df['high'],df['low'],df['close']).iloc[-1],0.)
        if av<=0 or abs(float(df['close'].iloc[-1])-price)>price*.005:return fail('atr_or_close')
        trend=detect_trend(df15['close'])
        setups=[]
        for d in ('LONG','SHORT'):
            if trend==('МЕДВЕЖИЙ' if d=='LONG' else 'БЫЧИЙ'):continue
            r=breakout_retest_setup(df,d,av,profile['min_volume_surge'])
            if r and r['volume_ratio']>=profile['min_volume_surge']:setups.append(r)
        if len(setups)!=1:return fail('retest_volume_or_trend')
        setup=setups[0]; d=setup['side']; sign=1 if d=='LONG' else -1
        rv=_safe_num(rsi(df['close']).iloc[-1])
        if rv is None or (d=='LONG' and rv>75) or (d=='SHORT' and rv<25):return fail('rsi')
        # _new_candidate only widens to the existing minimum; it rejects a
        # structural SL which exceeds the maximum instead of clipping it.
        c=self._new_candidate(df,price,tf,profile,symbol,d,setup['protect'],'breakout',
                              'Пробой 20 свечей + фактический ретест уровня')
        if not c:return fail('structural_risk')
        body=abs(float(df['close'].iloc[-1]-df['open'].iloc[-1]))/price*100
        c['confidence']=self._confidence(setup['volume_ratio'],d,weighted_rr(c),body,'breakout')
        c['features']={'breakout_retest':setup}
        return c

    def _bounce(self, df, price, tf, profile, symbol, diagnostic=None):
        def fail(reason):
            if diagnostic is not None:diagnostic['reason']=reason
            return None
        if len(df)<50:return fail('history')
        closes,highs,lows,opens,vols=(df[k] for k in ('close','high','low','open','volume'))
        av=_safe_num(atr(highs,lows,closes).iloc[-1],0.)
        if av<=0 or abs(float(closes.iloc[-1])-price)>price*.005:return fail('atr_or_close')
        setups=[r for d in ('LONG','SHORT') if (r:=bounce_reversal_setup(df,d,av,profile['min_candle_impulse']))]
        if len(setups)!=1:return fail('bounce_structure_unconfirmed')
        r=setups[0];d=r['side'];sign=1 if d=='LONG' else -1
        rv=_safe_num(rsi(closes).iloc[-1])
        if rv is None or (d=='LONG' and rv>70) or (d=='SHORT' and rv<30):return fail('rsi')
        c=self._new_candidate(df,price,tf,profile,symbol,d,r['protect'],'bounce','Касание границы, возврат и последующий слом локальной структуры')
        if not c:return fail('structural_risk')
        full=sign*(r['barrier']-price)
        if full<=0:return fail('no_room')
        for i,fraction in enumerate((.60,.82,1.),1):
            k=f'take_profit{i}'
            c[k]=price+sign*min(sign*(c[k]-price),fraction*full)
        if not validate_signal_levels(c):return fail('target_geometry')
        body=abs(float(closes.iloc[-1]-opens.iloc[-1]))/float(opens.iloc[-1])*100
        c['confidence']=self._confidence(r['volume_ratio'],d,weighted_rr(c),body,'bounce')
        c['features']={'bounce_structure':r}
        return c

    def _trend_pullback(self, df1h, df4h, price, tf, profile, symbol):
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
            return None
        if not trend_resume_evidence(df1h,d,float(atr_v)):return None
        tp1, tp2, tp3 = self._build_dynamic_tps_adaptive(
            df1h, price, sl, d, 'trend', profile, atr_v)

        risk = abs(price - sl) / price * 100
        if risk > profile['max_risk_pct']+1e-8 or risk < profile['min_risk_pct']-1e-8:
            return None
        reward = sum(w * abs(tp - price) for w,tp in zip(TP_WEIGHTS,(tp1,tp2,tp3))) / price * 100
        rr = reward / risk if risk > 0 else 0
        vol = volume_surge(vols).iloc[-1]
        if pd.isna(vol):
            vol = 1.0
        body = abs(float(closes.iloc[-1]) - float(df1h['open'].iloc[-1])) / \
               max(float(df1h['open'].iloc[-1]), 1e-9) * 100
        conf = self._confidence(vol, d, rr, body, 'trend')
        if t4 != 'НЕЙТРАЛЬНО':
            conf += 8
        return {
            'direction': d, 'entry': float(price),
            'stop_loss': float(sl), 'take_profit1': float(tp1),
            'take_profit2': float(tp2), 'take_profit3': float(tp3),
            'risk_pct': round(risk, 2), 'reward_pct': round(reward, 2),
            'rr_ratio': round(rr, 1), 'confidence': round(conf, 0),
            'strategy': 'trend', 'timeframe': tf, 'rsi': round(r, 1),
            'reasons': [f'Тренд {t1}, откат к EMA20'],
        }

    def _range_trade(self, df15, price, tf, profile, symbol, diagnostic=None):
        def fail(reason):
            if diagnostic is not None:diagnostic['reason']=reason
            return None
        if len(df15) < 50:
            return fail('history')
        closes = df15['close']
        highs = df15['high']
        lows = df15['low']
        opens = df15['open']
        vols = df15['volume']

        look = 40
        res = highs.iloc[-look-1:-2].max()
        sup = lows.iloc[-look-1:-2].min()
        rng_pct = (res - sup) / sup * 100
        if rng_pct < min(3.0,max(0.35,3*profile.get('atr_reference_pct',0.5))) or rng_pct > 15.0:
            return fail('range_width')

        cc = closes.iloc[-1]
        co = opens.iloc[-1]
        atr_v = _safe_num(atr(highs,lows,closes).iloc[-1],0.)
        if atr_v<=0:return fail('atr')
        turns=[(d,r) for d in ('LONG','SHORT') if (r:=range_turn_evidence(df15,d,atr_v))]
        if len(turns)!=1:return fail('no_boundary_return')
        d,turn=turns[0]

        r = rsi(closes).iloc[-1]
        if d == 'LONG' and r > 45:
            return fail('rsi_long')
        if d == 'SHORT' and r < 55:
            return fail('rsi_short')

        atr_v = atr(highs, lows, closes).iloc[-1]
        if pd.isna(atr_v) or atr_v <= 0:
            return fail('atr')

        sl = min(sup,turn['swing']) - atr_v * 0.5 if d == 'LONG' else max(res,turn['swing']) + atr_v * 0.5
        risk = abs(price - sl) / price * 100
        if risk > profile['max_risk_pct']+1e-8 or risk < profile['min_risk_pct']-1e-8:
            return fail('risk_outside_profile')

        if d == 'LONG':
            tp1 = sup + (res - sup) * 0.4
            tp2 = sup + (res - sup) * 0.7
            tp3 = res
        else:
            tp1 = res - (res - sup) * 0.4
            tp2 = res - (res - sup) * 0.7
            tp3 = sup

        if d == 'LONG' and not (tp1 < tp2 < tp3):
            return fail('target_order_long')
        if d == 'SHORT' and not (tp1 > tp2 > tp3):
            return fail('target_order_short')

        reward = sum(w * abs(tp - price) for w,tp in zip(TP_WEIGHTS,(tp1,tp2,tp3))) / price * 100
        rr = reward / risk if risk > 0 else 0

        vol = volume_surge(vols).iloc[-1]
        if pd.isna(vol):
            vol = 1.0
        body = abs(cc - co) / co * 100
        conf = self._confidence(vol, d, rr, body, 'range_trade')

        return {
            'direction': d, 'entry': float(price),
            'stop_loss': float(sl), 'take_profit1': float(tp1),
            'take_profit2': float(tp2), 'take_profit3': float(tp3),
            'risk_pct': round(risk, 2), 'reward_pct': round(reward, 2),
            'rr_ratio': round(rr, 1), 'confidence': round(conf, 0),
            'strategy': 'range_trade', 'timeframe': tf, 'rsi': round(r, 1),
            'reasons': [f'Боковик {rng_pct:.1f}%, отбой от границы'],
        }

    def _vwap_reversion(self, df15, price, tf, profile, symbol, diagnostic=None):
        def fail(reason):
            if diagnostic is not None:diagnostic['reason']=reason
            return None
        if len(df15) < 50:
            return fail('history')
        closes = df15['close']
        highs = df15['high']
        lows = df15['low']
        opens = df15['open']
        vols = df15['volume']

        typical = (highs + lows + closes) / 3
        vwap = (typical * vols).rolling(20).sum() / vols.rolling(20).sum()
        if vwap.isna().iloc[-1]:
            return fail('vwap_missing')
        vwap_val = vwap.iloc[-1]

        dev_pct = (price - vwap_val) / vwap_val * 100
        dev_history=((closes-vwap)/vwap*100).iloc[:-1].tail(80).dropna()
        threshold=max(0.25,1.5*profile.get('atr_reference_pct',0.5),
                      1.5*_safe_num(dev_history.std(),0.5))

        d = None
        if dev_pct < -threshold:
            d = 'LONG'
        elif dev_pct > threshold:
            d = 'SHORT'
        if not d:
            return fail('deviation_small')

        r = rsi(closes).iloc[-1]
        if d == 'LONG' and r > 40:
            return fail('rsi_long')
        if d == 'SHORT' and r < 60:
            return fail('rsi_short')

        atr_v = atr(highs, lows, closes).iloc[-1]
        if pd.isna(atr_v) or atr_v <= 0:
            return fail('atr')

        sign=1 if d=='LONG' else -1
        prev_vwap=_safe_num(vwap.iloc[-2])
        if prev_vwap is None or prev_vwap<=0:return fail('vwap_missing')
        prev_dev=float(closes.iloc[-2]-prev_vwap)
        # Reversion requires a closed candle moving back towards VWAP.
        if sign*float(closes.iloc[-1]-closes.iloc[-2])<=0 or sign*float(closes.iloc[-1]-opens.iloc[-1])<=0:
            return fail('vwap_return_unconfirmed')
        if sign*prev_dev>=0 or abs(float(price-vwap_val))>=abs(prev_dev):return fail('vwap_deviation_expanding')
        if vwap_return_evidence(df15,d,atr_v) is None:return fail('vwap_return_unconfirmed')
        swing=float(lows.iloc[-3:].min() if sign==1 else highs.iloc[-3:].max())
        sl=price-sign*max(atr_v*1.5,sign*(price-swing)+.20*atr_v)
        risk = abs(price - sl) / price * 100
        if risk > profile['max_risk_pct']+1e-8 or risk < profile['min_risk_pct']-1e-8:
            return fail('risk_outside_profile')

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

        reward = sum(w * abs(tp - price) for w,tp in zip(TP_WEIGHTS,(tp1,tp2,tp3))) / price * 100
        rr = reward / risk if risk > 0 else 0

        vol = volume_surge(vols).iloc[-1]
        if pd.isna(vol):
            vol = 1.0
        body = abs(closes.iloc[-1] - opens.iloc[-1]) / opens.iloc[-1] * 100
        conf = self._confidence(vol, d, rr, body, 'vwap_reversion')

        return {
            'direction': d, 'entry': float(price),
            'stop_loss': float(sl), 'take_profit1': float(tp1),
            'take_profit2': float(tp2), 'take_profit3': float(tp3),
            'risk_pct': round(risk, 2), 'reward_pct': round(reward, 2),
            'rr_ratio': round(rr, 1), 'confidence': round(conf, 0),
            'strategy': 'vwap_reversion', 'timeframe': tf, 'rsi': round(r, 1),
            'reasons': [f'Отклонение от VWAP {dev_pct:+.1f}%'],
        }

    def _liquidity_sweep(self, df15, price, tf, profile, symbol, diagnostic=None):
        def fail(reason):
            if diagnostic is not None:diagnostic['reason']=reason
            return None
        if len(df15) < 50:
            return fail('history')
        closes = df15['close']
        highs = df15['high']
        lows = df15['low']
        opens = df15['open']
        vols = df15['volume']

        look = 20
        if len(df15) < look + 5:
            return fail('history')
        hi_prev = highs.iloc[-look-6:-6].max()
        lo_prev = lows.iloc[-look-6:-6].min()
        cc = closes.iloc[-1]
        co = opens.iloc[-1]

        d = None
        sweep_level = None
        recent_high = highs.iloc[-6:].max()
        recent_low = lows.iloc[-6:].min()
        up_sweep=recent_high > hi_prev and cc < hi_prev
        down_sweep=recent_low < lo_prev and cc > lo_prev
        if up_sweep and down_sweep:return fail('ambiguous_sweep')
        if up_sweep:
            d = 'SHORT'
            sweep_level = recent_high
        elif down_sweep:
            d = 'LONG'
            sweep_level = recent_low
        if not d:
            return fail('no_sweep_reclaim')

        sign=1 if d=='LONG' else -1
        span=max(float(highs.iloc[-1]-lows.iloc[-1]),1e-12)
        placement=sign*float(cc-(lows.iloc[-1] if sign==1 else highs.iloc[-1]))/span
        if sign*(cc-co)<=0 or placement<.65:return fail('weak_close')
        if sign*(cc-closes.iloc[-2])<=0:return fail('no_push')
        ref=reference_range(df15)
        if ref is None:return fail('reference_range')
        reclaim=float(lo_prev if sign==1 else hi_prev)
        evidence=liquidity_sweep_evidence(df15,d,reclaim,ref)
        if evidence:return fail(evidence)
        if _safe_num(volume_surge(vols).iloc[-1],0)<1.15:return fail('volume_low')
        body = abs(cc - co) / co * 100
        if body < max(0.05, profile['min_candle_impulse']):
            return fail('weak_body')

        r = rsi(closes).iloc[-1]
        if d == 'LONG' and r > 68:
            return fail('rsi_long')
        if d == 'SHORT' and r < 32:
            return fail('rsi_short')

        atr_v = atr(highs, lows, closes).iloc[-1]
        if pd.isna(atr_v) or atr_v <= 0:
            return fail('atr')

        if d == 'LONG':
            sl = sweep_level - atr_v * 0.5
        else:
            sl = sweep_level + atr_v * 0.5

        risk = abs(price - sl) / price * 100
        if risk > profile['max_risk_pct']+1e-8 or risk < profile['min_risk_pct']-1e-8:
            return fail('risk_outside_profile')

        # First TP is local; later TPs may retain the prior structural range.
        # The global guard retains distant levels only within real traded range.
        barrier=float(hi_prev if d=='LONG' else lo_prev)
        dist=sign*(barrier-price)
        if dist<=0:return fail('no_room')
        unit=abs(price-sl)
        tp1=price+sign*min(1.55*unit,.45*dist)
        tp2=price+sign*max(abs(tp1-price)*1.25,.62*dist)
        tp3=price+sign*dist
        if not (sign*(tp1-price)>0 and sign*(tp2-tp1)>0 and sign*(tp3-tp2)>0):return fail('target_geometry')

        reward = sum(w * abs(tp - price) for w,tp in zip(TP_WEIGHTS,(tp1,tp2,tp3))) / price * 100
        rr = reward / risk if risk > 0 else 0

        vol = volume_surge(vols).iloc[-1]
        if pd.isna(vol):
            vol = 1.0
        conf = self._confidence(vol, d, rr, body, 'liquidity_sweep')

        return {
            'direction': d, 'entry': float(price),
            'stop_loss': float(sl), 'take_profit1': float(tp1),
            'take_profit2': float(tp2), 'take_profit3': float(tp3),
            'risk_pct': round(risk, 2), 'reward_pct': round(reward, 2),
            'rr_ratio': round(rr, 1), 'confidence': round(conf, 0),
            'strategy': 'liquidity_sweep', 'timeframe': tf, 'rsi': round(r, 1),
            'reasons': [f'Liquidity sweep: уровень {sweep_level:.4f} снят'],
        }

    def _confidence(self, vol, d, rr, body, strategy='breakout'):
        c_vol = min(1.0, vol / 3.0)
        c_body = min(1.0, body / 1.0)
        c_rr = .75  # RR is a hard eligibility check; no inflated-target score bonus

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
        max_safe = int(MAX_MODEL_MARGIN_LOSS_PCT / risk)
        if max_safe < 1:
            return None
        base = 15 if conf >= 85 else (12 if conf >= 75 else 10)
        return max(1, min(base, max_safe, profile['leverage_max']))

    def _est_time(self, strategy, risk):
        if strategy=='early_impulse':
            return '1–4ч'
        if strategy=='meme_reversal':
            return '1–4ч'
        if strategy in ('breakout_1h','sweep_1h'):
            return '6–12ч'
        if strategy in ('breakout_4h','trend_4h'):
            return '12–24ч'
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


def check_oi(symbol, direction, confidence, reasons):
    oi_change = fetch_oi_change(symbol)
    if oi_change is None:
        return confidence
    if oi_change > 1.0:
        return confidence + 8
    return confidence


def check_funding(symbol, direction, confidence, reasons, profile):
    fr = fetch_funding(symbol)
    if fr is None:
        return confidence
    if direction == 'LONG' and fr > profile['funding_max']:
        return -1
    if direction == 'SHORT' and fr < -profile['funding_max']:
        return -1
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


def check_chop_filter(df1h, strategy, direction, regime):
    if len(df1h) < 30:
        return True
    if strategy == 'breakout':
        try:
            a = adx(df1h['high'], df1h['low'], df1h['close']).iloc[-1]
            if pd.isna(a):
                return True
            if a < ADX_CHOP_THRESHOLD:
                return False
        except Exception:
            return True
    if strategy == 'bounce':
        if not df1h.empty and detect_trend(df1h['close']) == 'БЫЧИЙ' and direction == 'SHORT':
            return False
        if not df1h.empty and detect_trend(df1h['close']) == 'МЕДВЕЖИЙ' and direction == 'LONG':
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


_news_cache_lock = threading.Lock()
_news_cache = {'rows':None,'ts':0,'retry':0,'last_error':'','last_guard_log':0}
_news_refresh_lock=threading.Lock()


def refresh_news_cache():
    """Only the background worker refreshes the database; no query from hot paths."""
    if not _news_refresh_lock.acquire(blocking=False):
        return False
    try:
        now=time.monotonic()
        with _news_cache_lock:
            if now<_news_cache['retry']:
                return False
            if _news_cache['rows'] is not None and now-_news_cache['ts']<NEWS_REFRESH_INTERVAL:
                return True
        started=time.monotonic()
        # A strict successful SELECT of an empty calendar is valid. Exceptions
        # must not be interpreted as a known-empty calendar.
        rows=db.execute("SELECT event_time,impact,currency,title FROM news_blackout WHERE impact='high'",strict=True)
        if not isinstance(rows,list) or any(not isinstance(r,dict) or 'rows_affected' in r for r in rows):
            raise RuntimeError('Invalid news calendar response')
        if time.monotonic()-started>NEWS_CACHE_MAX_AGE:
            raise RuntimeError('News calendar query exceeded freshness budget')
        with _news_cache_lock:
            _news_cache.update(rows=[dict(r) for r in rows],ts=started,retry=0,last_error='')
        return True
    except Exception as e:
        with _news_cache_lock:
            _news_cache.update(retry=time.monotonic()+NEWS_REFRESH_RETRY,last_error=type(e).__name__)
        log_error('news_refresh',e)
        return False
    finally:
        _news_refresh_lock.release()


def news_refresh_loop():
    while not _stop_event.is_set():
        refresh_news_cache()
        _stop_event.wait(5)  # worker polls cheaply; SQL is due at most every 15s


def news_cache_status():
    with _news_cache_lock:
        rows=_news_cache['rows']
        age=time.monotonic()-_news_cache['ts'] if rows is not None else None
        return {'fresh': age is not None and 0<=age<=NEWS_CACHE_MAX_AGE,
                'age_sec':round(age,1) if age is not None else None,
                'rows':len(rows) if rows is not None else None,
                'retry_sec':max(0,math.ceil(_news_cache['retry']-time.monotonic())),
                'last_error':_news_cache['last_error']}


BLS_CALENDAR_URL='https://www.bls.gov/schedule/news_release/bls.ics'
BLS_CALENDAR_ENABLED=os.getenv('BLS_CALENDAR_ENABLED','1')=='1'
_BLS_LOCK=threading.Lock()
_BLS_CACHE=dict(rows=[],last_ok=0.,due=0.,error='not fetched')
_BLS_IMPORTANT=re.compile(r'\b(?:Consumer Price Index|Employment Situation|Producer Price Index|Job Openings and Labor Turnover)\b',re.I)


def parse_bls_calendar(raw,now=None):
    if isinstance(raw,bytes):raw=raw.decode('utf-8-sig',errors='strict')
    if not isinstance(raw,str) or len(raw)>2_000_000 or 'BEGIN:VCALENDAR' not in raw or 'END:VCALENDAR' not in raw:
        raise ValueError('invalid iCalendar')
    now=now or datetime.now(timezone.utc)
    lines=re.sub(r'\r?\n[ \t]','',raw).splitlines();events=[];item=None;seen_events=0
    for line in lines:
        line=line.strip()
        if line=='BEGIN:VEVENT':item={};continue
        if line=='END:VEVENT':
            if item is None:continue
            seen_events+=1
            title=item.get('SUMMARY',('', ''))[1].replace('\\,',',')[:200]
            key,val=item.get('DTSTART',('',''))
            if _BLS_IMPORTANT.search(title) and item.get('STATUS',('',''))[1].upper()!='CANCELLED':
                try:
                    if 'VALUE=DATE' in key or not re.fullmatch(r'\d{8}T\d{6}Z?',val):raise ValueError('missing release time')
                    if val.endswith('Z'):dt=datetime.strptime(val,'%Y%m%dT%H%M%SZ').replace(tzinfo=timezone.utc)
                    else:
                        tz_match=re.search(r'(?:^|;)TZID=([^;]+)',key)
                        tz=tz_match[1].strip('"') if tz_match else 'America/New_York'
                        if tz not in ('America/New_York','US/Eastern'):raise ValueError('unsupported timezone')
                        dt=datetime.strptime(val,'%Y%m%dT%H%M%S').replace(tzinfo=ZoneInfo('America/New_York'))
                    if now-timedelta(days=1)<=dt<=now+timedelta(days=180):
                        events.append(dict(event_time=dt.astimezone(MSK_TZ).isoformat(),impact='high',currency='USD',title='BLS: '+title))
                except (ValueError,TypeError):pass
            item=None;continue
        if item is not None and ':' in line:
            key,val=line.split(':',1);item[key.split(';',1)[0].upper()]=(key,val)
    if not seen_events:raise ValueError('calendar has no events')
    unique={(x['event_time'],x['title']):x for x in events}
    return sorted(unique.values(),key=lambda x:x['event_time'])


def refresh_bls_calendar():
    if not BLS_CALENDAR_ENABLED:return False
    now=time.time()
    with _BLS_LOCK:
        if now<_BLS_CACHE['due']:return False
        _BLS_CACHE['due']=now+3600
    try:
        with requests.get(BLS_CALENDAR_URL,timeout=10,stream=True,headers={'User-Agent':'TradeCenter/17.0.2 (public calendar reader)'}) as r:
            if r.status_code!=200:
                if r.status_code==429:
                    with _BLS_LOCK:_BLS_CACHE['due']=max(_BLS_CACHE['due'],time.time()+_tg_retry_after(r,3600))
                raise RuntimeError('HTTP '+str(r.status_code))
            payload=bytearray()
            for chunk in r.iter_content(16384):
                payload.extend(chunk)
                if len(payload)>2_000_000:raise ValueError('calendar exceeds size limit')
        rows=parse_bls_calendar(bytes(payload))
        with _BLS_LOCK:_BLS_CACHE.update(rows=rows,last_ok=time.time(),error='',due=time.time()+6*3600)
        return True
    except Exception as e:
        with _BLS_LOCK:_BLS_CACHE['error']=str(e)[:80]
        log_error('BLS_calendar',e);return False


def bls_calendar_status():
    with _BLS_LOCK:
        rows=list(_BLS_CACHE['rows']);last=_BLS_CACHE['last_ok'];err=_BLS_CACHE['error']
    return dict(enabled=BLS_CALENDAR_ENABLED,count=len(rows),fresh=bool(last and time.time()-last<48*3600),error=err)


def bls_calendar_loop():
    while not _stop_event.is_set():
        refresh_bls_calendar();_stop_event.wait(60)


def get_active_news_events(strict=False):
    try:
        now = msk_now()
        ws = now - timedelta(minutes=NEWS_WINDOW_BEFORE_MIN)
        we = now + timedelta(minutes=NEWS_WINDOW_AFTER_MIN)
        with _news_cache_lock:
            age=time.monotonic()-_news_cache['ts']
            if _news_cache['rows'] is None or not 0<=age<=NEWS_CACHE_MAX_AGE:
                raise RuntimeError('News cache stale / refresh pending')
            rows=list(_news_cache['rows'])
        if BLS_CALENDAR_ENABLED:
            with _BLS_LOCK:
                if _BLS_CACHE['last_ok'] and time.time()-_BLS_CACHE['last_ok']<48*3600:rows+=list(_BLS_CACHE['rows'])
        active=[]
        for r in rows:
            if not r or not isinstance(r,dict) or 'rows_affected' in r:
                continue
            ev_dt=_parse_iso(r.get('event_time'))
            if ev_dt is None:
                continue
            ev_utc=ev_dt.astimezone(timezone.utc)
            if not (ws.astimezone(timezone.utc)<=ev_utc<=we.astimezone(timezone.utc)):
                continue
            cur=str(r.get('currency') or '').strip().upper()
            if cur not in NEWS_CURRENCIES:
                continue
            active.append({'event_time':str(r.get('event_time')),
                           'currency':cur,'title':str(r.get('title') or '')[:80]})
        return active
    except Exception:
        if strict:
            raise
        return []


def is_news_blackout():
    try:
        return bool(get_active_news_events(strict=True))
    except Exception as e:
        # Keep the guard closed when freshness is unknown, but do not flood 30
        # log rows with the same transient error from simultaneous consumers.
        now=time.monotonic()
        with _news_cache_lock:
            last=_news_cache['last_guard_log']
            emit=not last or now-last>=60
            if emit:
                _news_cache['last_guard_log']=now
        if emit:
            log_error('news_blackout',e)
        return True


# ==================== PUBLIC CRYPTO NEWS (NO EXCHANGE API) ====================
# Sources are fixed, public RSS feeds. No fetching links embedded in stories.
# Russian-language original headlines; source host/date validation stays active.
PUBLIC_NEWS_FEEDS = {
    'BingX':'https://bingx.com/ru/news/altcoin',
    'ForkLog':os.getenv('PUBLIC_NEWS_FORKLOG_URL','https://forklog.com/feed/'),
    'CoinDesk':'https://www.coindesk.com/arc/outboundfeeds/rss/',
    'Cointelegraph':'https://cointelegraph.com/rss',
    'Decrypt':'https://decrypt.co/feed',
    'Federal Reserve':'https://www.federalreserve.gov/feeds/press_monetary.xml',
}
if os.getenv('PUBLIC_NEWS_BITS_URL','').strip().rstrip('/') not in ('','https://bits.media/rss'):
    PUBLIC_NEWS_FEEDS['Bits.media']=os.environ['PUBLIC_NEWS_BITS_URL'].strip()
if os.getenv('BINGX_NEWS_ENABLED','1')!='1':PUBLIC_NEWS_FEEDS.pop('BingX',None)
PUBLIC_NEWS_ENABLED=os.getenv('PUBLIC_NEWS_ENABLED','1')=='1'
PUBLIC_NEWS_REQUIRE_FRESH=os.getenv('PUBLIC_NEWS_REQUIRE_FRESH','0')=='1'
PUBLIC_NEWS_BLOCK_RISK=os.getenv('PUBLIC_NEWS_BLOCK_RISK','1')=='1'
PUBLIC_NEWS_TTL=24*3600
PUBLIC_NEWS_MAX_AGE=15*60
PUBLIC_NEWS_INTERVAL=180
BINGX_NEWS_INTERVAL=120
BINGX_NEWS_PAGES=tuple('https://bingx.com/ru/'+path for path in
                       ('news/altcoin','flash-news','news/bitcoin','flash-news/altcoin'))
BINGX_ARTICLE_FRESH_SEC=90*60
PUBLIC_NEWS_RISK_SEC=60*60
PUBLIC_NEWS_MACRO_SEC=30*60
_PUBLIC_NEWS_LOCK=threading.Lock()
_PUBLIC_NEWS_REFRESH_LOCK=threading.Lock()
_PUBLIC_NEWS_SOURCES={}
_PUBLIC_NEWS_MATCHES={}
_PUBLIC_NEWS_CHECKED={}
_PUBLIC_NEWS_GENERATION=0
# Unambiguous common names; short/general tickers require a cashtag or
# explicit token/coin/network context. 1000x derivative contracts share the token.
NEWS_COIN_ALIASES={
    'BTC':('bitcoin',),'ETH':('ethereum',),'BNB':('bnb chain','binance coin'),'SOL':('solana',),
    'XRP':('ripple',),'DOGE':('dogecoin',),'ADA':('cardano',),'AVAX':('avalanche',),
    'LINK':('chainlink',),'DOT':('polkadot',),'LTC':('litecoin',),'TON':('toncoin','the open network'),
    'UNI':('uniswap',),'ATOM':('cosmos hub',),'ETC':('ethereum classic',),'XLM':('stellar lumens','stellar development foundation'),
    'BCH':('bitcoin cash',),'NEAR':('near protocol',),'APT':('aptos',),'SUI':('sui network','sui blockchain'),
    'INJ':('injective',),'ARB':('arbitrum',),'OP':('optimism network','optimism blockchain'),'FIL':('filecoin',),
    'ICP':('internet computer',),'ALGO':('algorand',),'VET':('vechain',),'HBAR':('hedera',),
    'AAVE':('aave protocol',),'MKR':('makerdao',),'LDO':('lido dao','lido finance'),'CRV':('curve finance',),
    'SNX':('synthetix',),'COMP':('compound finance',),'SUSHI':('sushiswap',),'YFI':('yearn finance','yearn.finance'),
    '1INCH':('1inch network','1inch',),'ENJ':('enjin',),'SEI':('sei network',),'TIA':('celestia',),
    'STX':('stacks blockchain',),'IMX':('immutable x',),'RUNE':('thorchain',),'DYDX':('dydx',),
    'ENS':('ethereum name service',),'GRT':('the graph protocol',),'SAND':('the sandbox',),'MANA':('decentraland',),
    'AXS':('axie infinity',),'GALA':('gala games',),'APE':('apecoin',),'CHZ':('chiliz',),
    'ZIL':('zilliqa',),'KAVA':('kava network',),'MASK':('mask network',),'ROSE':('oasis network',),
    'BAND':('band protocol',),'ANKR':('ankr',),'STORJ':('storj',),'LPT':('livepeer',),'QTUM':('qtum',),
    'NEO':('neo blockchain',),'ONT':('ontology blockchain',),'IOTA':('iota protocol',),'EOS':('eos network',),
    'PEPE':('pepe memecoin',),'WIF':('dogwifhat',),'BONK':('bonk token','bonk memecoin'),'FLOKI':('floki inu',),
    'SHIB':('shiba inu',),'BOME':('book of meme',),'WLD':('worldcoin','world network'),
    'ENA':('ethena',),'JUP':('jupiter exchange','jupiter dex'),'ONDO':('ondo finance',),'TAO':('bittensor',),
    'FET':('fetch.ai','artificial superintelligence alliance'),'RENDER':('render network','render token'),'PYTH':('pyth network',),
    'JTO':('jito',),'STRK':('starknet',),'W':('wormhole bridge','wormhole protocol'),'NOT':('notcoin',),
    'CATI':('catizen',),'POPCAT':('popcat memecoin',),'MEW':('cat in a dogs world',),'ETHFI':('ether.fi',),
    'AEVO':('aevo',),'REZ':('renzo protocol',),'BB':('bouncebit',),'SAGA':('saga blockchain',),
    'OM':('mantra token','mantra chain'),'PRIME':('echelon prime',),'IO':('io.net',),'ZRO':('layerzero',),'ZK':('zksync',),
    'LISTA':('lista dao',),'ORDI':('ordinals token',),'SATS':('sats token',),'ZRX':('0x protocol',),
    'BAT':('basic attention token',),'KNC':('kyber network',),'BAL':('balancer protocol',),'SKL':('skale network',),
    'ILV':('illuvium',),'RPL':('rocket pool',),'UMA':('uma protocol',),'CKB':('nervos network',),
    'LRC':('loopring',),'AGLD':('adventure gold',),'CTSI':('cartesi',),'OXT':('orchid protocol',),
    'MATIC':('polygon matic','polygon network'),'WAVES':('waves blockchain',),'AGIX':('singularitynet',),
    'OCEAN':('ocean protocol',),'PNUT':('peanut the squirrel',),'MOODENG':('moo deng memecoin',),
    'NEIRO':('neiro token',),'ZEC':('zcash',),'TRX':('tron network','tron blockchain'),'AERO':('aerodrome finance',),
    'MAGMA':('magma finance',),'HYPE':('hyperliquid',),'XMR':('monero',),'S':('sonic blockchain','sonic network'),'POL':('polygon network','polygon token'),
    'PENDLE':('pendle finance',),'AIXBT':('aixbt',),'KAIA':('kaia blockchain',),'VIRTUAL':('virtuals protocol',),
}
# Tickers whose uppercase forms are common ordinary terms/acronyms.
NEWS_AMBIGUOUS={'OP','ON','ONE','IN','IT','W','S','NOT','ACT','BTC','LINK','ATOM','NEAR','DOT','GAS','MASK','FLOW','GALA',
                'IO','OM','BB','ZK','PRIME','MEME','ACT','SAGA','ROSE','SAND','APE','BAND','COMP','BAT','BAL','COTI',
                'EOS','ONT','TON','WAVES','OCEAN','DENT','UMA','LPT','CAT','RATS','BOME','STX','WLD','HOT','ICE','AI','US','SEC',
                'SOL','ETH','SEI','ARB','INJ','APT','KAVA','RUNE','ORDI','SATS','LDO','ENS','PEPE','TURBO','MEW','TST','BAN','WHY','GOAT','DOG','MOODENG'}
NEWS_SAFE_TICKER={'BTC','ETH','SOL','XRP','BNB','DOGE','ADA','AVAX','LTC','HBAR','SHIB','XLM','BCH'}
NEWS_RU_ALIASES={
    'BTC':r'биткоин[а-яё]*', 'ETH':r'эфириум[а-яё]*|эфереум[а-яё]*',
    'SOL':r'солан[а-яё]+', 'DOGE':r'догикоин[а-яё]*', 'XRP':r'риппл[а-яё]*',
    'LTC':r'лайткоин[а-яё]*', 'TON':r'тонкоин[а-яё]*',
    'BCH':r'биткоин[ -]кэш[а-яё]*', 'ETC':r'эфириум[ -]классик[а-яё]*',
    'ADA':r'кардано', 'XMR':r'монеро', 'MAGMA':r'магма финанс[а-яё]*',
    'BNB':r'бинанс[ -]коин[а-яё]*', 'AVAX':r'аваланш[а-яё]*',
}
NEWS_RU_HARD_RISK=re.compile(r'\b(?:взлом[а-яё]*|украл[а-яё]*|похитил[а-яё]*|эксплойт[а-яё]*|делистинг[а-яё]*|банкротств[а-яё]*|'
    r'приостанов[а-яё]* (?:вывод|торговл|депозит)[а-яё]*|отвязк[а-яё]* от доллара|сбой сети|остановк[а-яё]* блокчейна)\b',re.I)
NEWS_RU_MACRO=re.compile(r'\b(?:фрс|федрезерв[а-яё]*|федеральная резервная система)\b.{0,80}\b(?:снизил[а-яё]*|повысил[а-яё]*|сохранил[а-яё]*)\s+(?:ключевую |процентную )?ставк[а-яё]*\b|'
    r'\b(?:инфляци[а-яё]+|индекс потребительских цен)\b.{0,40}\bСША\b.{0,60}\b(?:вырос[а-яё]*|снизил[а-яё]*|ускорил[а-яё]*|замедлил[а-яё]*|составил[а-яё]*)\b',re.I)
NEWS_RU_GLOBAL_RISK=re.compile(r'\b(?:криптобирж[а-яё]*|стейблкоин[а-яё]*)\b.{0,80}\b(?:приостанов[а-яё]* вывод|отвязк[а-яё]* от доллара|банкротств[а-яё]*)\b',re.I)
NEWS_CONTEXT=re.compile(r'\b(?:token|coin|crypto|blockchain|network|protocol|memecoin|perpetual|futures|staking|токен[а-яё]*|криптовалют[а-яё]*|блокчейн[а-яё]*)\b',re.I)
NEWS_HARD_RISK=re.compile(r'\b(?:hack(?:ed|s|ing)?|exploit(?:ed|s)?|breach(?:ed|es)?|drain(?:ed|s)?|stolen|theft|rug[ -]?pull|security incident|'
                          r'delist(?:ed|ing|s)?|suspend(?:s|ed|ing)? (?:withdrawals?|trading|deposits?)|withdrawals? (?:suspended|halted|paused)|'
                          r'chain halt|network (?:halt|outage)|block production halt|bankrupt(?:cy)?|insolven(?:t|cy)|'
                          r'sanction(?:s|ed)?|court orders? (?:freeze|halt)|criminal charges|'
                          r'emergency upgrade|depeg(?:s|ged|ging)?)\b',re.I)
NEWS_MACRO_EVENT=re.compile(r'\bFederal Reserve issues FOMC statement\b|\b(?:federal reserve|fomc|fed)\b.{0,90}\b(?:rate decision (?:announced|released)|cut(?:s)? rates|rais(?:es|ed) rates|holds rates|'
                            r'keeps rates|interest rate decision (?:announced|released))\b|\b(?:u\.?s\.?|us)\s+(?:cpi|consumer price index|nonfarm payrolls?)\b'
                            r'.{0,80}\b(?:released|rises|falls|surges|slows|comes in|prints|beats|misses)\b',re.I)
NEWS_GLOBAL_RISK=re.compile(r'\b(?:crypto market|cryptocurrency market|major crypto exchange|stablecoin)\b.{0,90}'
                           r'\b(?:emergency halt|systemic crisis|market-wide halt|withdrawals suspended|depeg(?:s|ged)?)\b',re.I)

def news_hard_risk(title):
    return bool(NEWS_HARD_RISK.search(title) or NEWS_RU_HARD_RISK.search(title))
def news_macro(title):
    return bool(NEWS_MACRO_EVENT.search(title) or NEWS_RU_MACRO.search(title))
def news_global_risk(title):
    return bool(NEWS_GLOBAL_RISK.search(title) or NEWS_RU_GLOBAL_RISK.search(title))

def news_token_matches(symbol,title):
    base=str(symbol).upper()
    if not base.endswith('USDT'):return False
    token=re.sub(r'^1000(?=[A-Z])','',base[:-4])
    if not token:return False
    # Avoid substring hits (SOL in solution, OP in optimism, etc.).
    def whole(x):return r'(?<![A-Za-z0-9])'+re.escape(x)+r'(?![A-Za-z0-9])'
    if re.search(r'(?<![A-Za-z0-9])\$'+re.escape(token)+r'(?![A-Za-z0-9])',title,re.I):return True
    if len(token)>=3 and token not in NEWS_AMBIGUOUS and re.search(r'\('+re.escape(token)+r'\)',title):return True
    if token=='MAGMA' and re.search(whole(token),title) and re.search(r'токен|крипт|вырос|рост|памп|листинг|запуск|token|crypto|surge|rally|listing',title,re.I):return True
    if re.search(whole(base),title,re.I) or re.search(whole(token+'USDT'),title,re.I) or re.search(whole(token+'/USDT'),title,re.I):return True
    if ((token=='ETH' and re.search(r'\bethereum classic\b',title,re.I))
            or (token=='BTC' and re.search(r'\bbitcoin cash\b',title,re.I))):
        # Do not assign pure ETC names to ETH (explicit ETH ticker still works).
        names=()
    else:names=NEWS_COIN_ALIASES.get(token,())
    if any(re.search(whole(alias),title,re.I) for alias in names):return True
    ru=NEWS_RU_ALIASES.get(token)
    if token=='BTC' and re.search(r'биткоин[ -]кэш',title,re.I):ru=None
    if token=='ETH' and re.search(r'(?:эфириум|эфереум)[ -]классик',title,re.I):ru=None
    if ru and re.search(r'(?<!\w)(?:'+ru+r')(?!\w)',title,re.I):return True
    # Unlisted symbols use case-sensitive ticker + crypto context. Short tickers
    # and overloaded words require a cashtag, alias, or an adjacent token noun.
    if token in NEWS_SAFE_TICKER:
        return bool(re.search(whole(token),title))
    if len(token)<2:return False
    if re.search(whole(token)+r'\s+(?:token|coin|network|protocol|memecoin|blockchain)\b',title):return True
    if len(token)>=3 and token not in NEWS_AMBIGUOUS and NEWS_CONTEXT.search(title):
        return bool(re.search(whole(token),title))
    return False

def news_public_parse(data,source,now=None):
    """RSS/Atom title, canonical article link and verified publication time only."""
    now=time.time() if now is None else float(now)
    if not isinstance(data,(bytes,bytearray)) or len(data)>2_000_000:raise ValueError('oversized_feed')
    if b'<!DOCTYPE' in data.upper() or b'<!ENTITY' in data.upper():raise ValueError('unsafe_xml')
    root=ET.fromstring(data)
    local=lambda t:t.split('}')[-1].lower()
    if local(root.tag) not in ('rss','feed','rdf'):raise ValueError('not_feed')
    results=[]
    for node in root.iter():
        if local(node.tag) not in ('item','entry'):continue
        children={}
        for child in node:children.setdefault(local(child.tag),[]).append(child)
        def first(*keys):
            for key in keys:
                if children.get(key):
                    value=''.join(children[key][0].itertext()).strip()
                    if value:return value
            return ''
        title=' '.join(re.sub(r'<[^>]+>',' ',html.unescape(first('title'))).split())[:240]
        raw=first('pubdate','published','date')  # don't mistake a page edit for a new event
        link=''
        for child in children.get('link',[]):
            if child.get('rel','alternate')=='alternate':
                link=(child.get('href') or child.text or '').strip();break
        try:
            url=urlsplit(link)
            if url.scheme!='https' or not url.hostname or url.username or url.password or len(link)>600:continue
            if source in PUBLIC_NEWS_FEEDS and not _news_source_host(link,PUBLIC_NEWS_FEEDS[source]):continue
            try:dt=parsedate_to_datetime(raw)
            except (TypeError,ValueError,OverflowError):dt=datetime.fromisoformat(raw.replace('Z','+00:00'))
            if dt.tzinfo is None:continue
            stamp=dt.timestamp()
        except (ValueError,TypeError,OverflowError,OSError):continue
        if not title or not -120<=now-stamp<=PUBLIC_NEWS_TTL:continue
        results.append(dict(title=title,url=link,source=source,published=stamp))
    # A valid but empty feed is not proof of freshness.
    return sorted(results,key=lambda x:-x['published'])[:120]

def _news_source_host(url,original):
    try:
        u=urlsplit(url)
        origin=urlsplit(original)
        return bool(u.scheme=='https' and u.hostname and origin.hostname
                    and u.hostname.removeprefix('www.')==origin.hostname.removeprefix('www.')
                    and not u.username and not u.password and u.port in (None,443))
    except ValueError:return False

class PublicFeedRateLimit(RuntimeError):
    def __init__(self,retry_after=None):
        delay=900
        try:
            if retry_after:
                try:raw=float(retry_after)
                except (ValueError,TypeError):raw=parsedate_to_datetime(retry_after).timestamp()-time.time()
                if math.isfinite(raw):delay=max(900,math.ceil(raw))
        except (ValueError,TypeError,OverflowError,AttributeError):pass
        self.delay=delay
        super().__init__('HTTP 429; RSS pause '+str(delay)+'s')


def _fetch_public_feed(source,url):
    chunks=[];size=0;original=url;deadline=time.monotonic()+25
    for _ in range(3):
        if not _news_source_host(url,original):raise ValueError('feed_redirect_host')
        with requests.get(url,headers={'User-Agent':'TradeCenter/16.4 RSS reader','Accept':'application/rss+xml, application/atom+xml, application/xml, text/xml'},
                          timeout=(5,8),stream=True,allow_redirects=False) as response:
            if response.status_code in (301,302,303,307,308):
                location=response.headers.get('Location','')
                if not location:raise ValueError('feed_redirect_missing')
                url=urljoin(url,location)
                continue
            if response.status_code==429:raise PublicFeedRateLimit(response.headers.get('Retry-After'))
            if response.status_code!=200:raise RuntimeError('HTTP '+str(response.status_code))
            for chunk in response.iter_content(chunk_size=16384):
                if time.monotonic()>deadline:raise TimeoutError('feed_deadline')
                size+=len(chunk)
                if size>2_000_000:raise ValueError('oversized_feed')
                chunks.append(chunk)
            return news_public_parse(b''.join(chunks),source)
    raise RuntimeError('too_many_feed_redirects')

NEWS_TRANSLATE_API_KEY=os.getenv('NEWS_TRANSLATE_API_KEY','').strip()
_news_translate_until=0.
_news_translate_day=''
_news_translate_count=0

def news_is_ru(title):
    return bool(re.search(r'[А-Яа-яЁё]',str(title)))

def news_headline(item):
    title=str(item.get('title',''))
    if news_is_ru(title):return title
    ru=item.get('title_ru')
    if isinstance(ru,str) and news_is_ru(ru):return ru+' (перевод)'
    return 'Оригинал (EN): '+title

def _translate_news_batch(items):
    global _news_translate_until,_news_translate_day,_news_translate_count
    if not NEWS_TRANSLATE_API_KEY or time.time()<_news_translate_until:return
    day=msk_now().strftime('%Y-%m-%d')
    if day!=_news_translate_day:_news_translate_day=day;_news_translate_count=0
    batch=[x for x in items if not news_is_ru(x['title']) and not x.get('title_ru')][:max(0,min(15,200-_news_translate_count))]
    if not batch:return
    _news_translate_count+=len(batch)
    try:
        # Official Cloud Translation Basic; key optional, never logged.
        response=requests.post('https://translation.googleapis.com/language/translate/v2',
            headers={'X-Goog-Api-Key':NEWS_TRANSLATE_API_KEY},
            json={'q':[x['title'] for x in batch],'target':'ru','format':'text'},
            timeout=(4,8),allow_redirects=False)
        if response.status_code!=200:raise RuntimeError('translation_http')
        rows=response.json()['data']['translations']
        if len(rows)!=len(batch):raise ValueError('translation_length')
        for item,translated in zip(batch,rows):
            value=' '.join(html.unescape(str(translated['translatedText'])).split())[:300]
            if news_is_ru(value):item['title_ru']=value
    except Exception:
        _news_translate_until=time.time()+1800
        logger.warning('Public news translation temporarily unavailable (original titles retained)')

def _parse_forklog_public_channel(data,now=None):
    """Fallback for the publisher's public @forklogfeed HTML. Only use an
    explicit per-post timestamp, first text line and same-publisher article URL.
    On a changed layout, return no articles rather than inventing fields."""
    from html.parser import HTMLParser
    now=time.time() if now is None else float(now)
    if len(data)>2_000_000:raise ValueError('oversized_feed')
    class Parser(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.stack=[];self.post=None;self.items=[]
        def handle_starttag(self,tag,attrs):
            a=dict(attrs);classes=set((a.get('class') or '').split())
            if tag=='div' and 'tgme_widget_message_wrap' in classes:
                self.post={'lines':[],'url':None,'stamp':None,'text_depth':None}
            if self.post is not None:
                if tag=='div' and 'tgme_widget_message_text' in classes:
                    self.post['text_depth']=len(self.stack)
                if self.post['text_depth'] is not None:
                    if tag=='br':self.post['lines'].append('\n')
                    if tag=='a':
                        link=a.get('href','')
                        if _news_source_host(link,PUBLIC_NEWS_FEEDS['ForkLog']) and urlsplit(link).path.startswith('/news/'):
                            self.post['url']=self.post['url'] or link
                if tag=='time' and a.get('datetime'):
                    self.post['stamp']=a.get('datetime')
            if tag not in ('br','img','input','meta','link','hr','source','wbr','area','base','col','embed','param','track'):
                self.stack.append((tag,classes))
        def handle_startendtag(self,tag,attrs):
            self.handle_starttag(tag,attrs)
            if tag not in ('br','img','input','meta','link','hr','source','wbr','area','base','col','embed','param','track'):self.handle_endtag(tag)
        def handle_data(self,value):
            if self.post is not None and self.post['text_depth'] is not None:
                self.post['lines'].append(value)
        def handle_endtag(self,tag):
            idx=next((i for i in range(len(self.stack)-1,-1,-1) if self.stack[i][0]==tag),None)
            if idx is None:return
            removed=self.stack[idx:];del self.stack[idx:]
            if self.post is None:return
            if self.post['text_depth'] is not None and idx<=self.post['text_depth']:
                self.post['text_depth']=None
            if any('tgme_widget_message_wrap' in cls for _,cls in removed):
                post=self.post;self.post=None
                try:
                    dt=datetime.fromisoformat(str(post['stamp']).replace('Z','+00:00'))
                    if dt.tzinfo is None:return
                    stamp=dt.timestamp()
                    title=next((' '.join(x.split()) for x in ''.join(post['lines']).splitlines() if x.strip() and not x.strip().startswith('http')), '')[:240]
                    if post['url'] and news_is_ru(title) and -120<=now-stamp<=PUBLIC_NEWS_TTL:
                        self.items.append(dict(title=title,url=post['url'],source='ForkLog',published=stamp))
                except (ValueError,TypeError,OverflowError,OSError):pass
    parser=Parser();parser.feed(data.decode('utf-8',errors='replace'))
    return sorted(parser.items,key=lambda x:-x['published'])[:120]

def _fetch_forklog_public_channel():
    # Fixed official publisher channel; no login, no private chats.
    chunks=[];size=0;deadline=time.monotonic()+15
    with requests.get('https://t.me/s/forklogfeed',headers={'User-Agent':'TradeCenter/17.0.5 public news reader'},
                      timeout=(4,6),stream=True,allow_redirects=False) as response:
        if response.status_code==429:raise PublicFeedRateLimit(response.headers.get('Retry-After'))
        if response.status_code!=200:raise RuntimeError('ForkLog public channel HTTP '+str(response.status_code))
        for chunk in response.iter_content(chunk_size=16384):
            if time.monotonic()>deadline:raise TimeoutError('channel_deadline')
            size+=len(chunk)
            if size>2_000_000:raise ValueError('oversized_feed')
            chunks.append(chunk)
    return _parse_forklog_public_channel(b''.join(chunks))

def parse_bingx_news(data,now=None,page_url=BINGX_NEWS_PAGES[0]):
    """Parse only the public SSR Nuxt data actually provided by BingX.
    No execution of JS; no relative-time guessing; no private endpoint."""
    from html.parser import HTMLParser
    now=time.time() if now is None else float(now)
    if not isinstance(data,(bytes,bytearray)) or len(data)>2_000_000:raise ValueError('oversized_feed')
    class Parser(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=False);self.active=False;self.parts=[];self.links={}
        def handle_starttag(self,tag,attrs):
            if tag=='a':
                href=dict(attrs).get('href') or ''
                m=re.fullmatch(r'(?:https://(?:www\.)?bingx\.com)?(/ru/(?:flash-news|news)/post/([A-Za-z0-9_-]{1,460}))/?',href)
                if m:self.links[m[2]]='https://bingx.com'+m[1]
            if tag=='script' and dict(attrs).get('id')=='__NUXT_DATA__' and dict(attrs).get('type')=='application/json':
                self.active=True
        def handle_endtag(self,tag):
            if tag=='script':self.active=False
        def handle_data(self,value):
            if self.active:self.parts.append(value)
    reader=Parser();reader.feed(data.decode('utf-8',errors='strict'))
    if not reader.parts:raise ValueError('BingX news payload missing')
    seq=json.loads(''.join(reader.parts))
    if not isinstance(seq,list) or not seq or len(seq)>100_000:raise ValueError('BingX invalid payload')
    def deref(n):
        return seq[n] if type(n)==int and 0<=n<len(seq) else None
    # Flattened devalue records, including dictionary and null-prototype object.
    # Require titleKey/publishTime/title to be real exact fields, not guessed text.
    result={}
    recognized=0
    for raw in seq:
        if isinstance(raw,dict):r=raw
        elif isinstance(raw,list) and raw and raw[0]=='null' and len(raw)%2==1:
            r=dict(zip(raw[1::2],raw[2::2])) if all(isinstance(k,str) for k in raw[1::2]) else {}
        else:continue
        if not {'feedId','titleKey','publishTime','title'}<=r.keys():continue
        title=deref(r['title']);slug=deref(r['titleKey']);stamp=_safe_num(deref(r['publishTime']))
        if not isinstance(title,str) or not isinstance(slug,str) or stamp is None:continue
        # Require milliseconds; don't accept createTime, relative timestamps, or page dates.
        if not 1e12<=stamp<=4e12:continue
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,460}',slug):continue
        title=' '.join(html.unescape(title).split())[:240]
        if not title:continue
        recognized+=1
        stamp/=1000.
        if not -120<=now-stamp<=PUBLIC_NEWS_TTL:continue
        section='flash-news' if '/flash-news' in page_url else 'news'
        url=reader.links.get(slug,'https://bingx.com/ru/'+section+'/post/'+slug)
        item=dict(title=title,url=url,source='BingX',published=stamp)
        # Prefer the source's native Russian title; keep originals if EN.
        if not result.get(url) or result[url]['published']<stamp:result[url]=item
    if not recognized:raise ValueError('BingX news layout changed')
    return sorted(result.values(),key=lambda x:-x['published'])[:120]


def _fetch_bingx_news(url):
    if url not in BINGX_NEWS_PAGES:raise ValueError('unapproved BingX news page')
    chunks=[];size=0;deadline=time.monotonic()+15
    with requests.get(url,headers={'User-Agent':f'TradeCenter/{APP_VERSION} public news reader','Accept':'text/html',
                                  'Accept-Language':'ru-RU,ru;q=0.9'},timeout=(5,7),stream=True,allow_redirects=False) as response:
        if response.status_code==429:raise PublicFeedRateLimit(response.headers.get('Retry-After'))
        if response.status_code!=200:raise RuntimeError('BingX news HTTP '+str(response.status_code))
        for chunk in response.iter_content(chunk_size=16384):
            if time.monotonic()>deadline:raise TimeoutError('BingX news deadline')
            size+=len(chunk)
            if size>2_000_000:raise ValueError('oversized_feed')
            chunks.append(chunk)
    return parse_bingx_news(b''.join(chunks),page_url=url)


def _fetch_news_source(source,url):
    if source=='BingX':return _fetch_bingx_news(url)
    try:
        items=_fetch_public_feed(source,url)
        if items or source!='ForkLog':return items
    except PublicFeedRateLimit:
        raise  # do not bypass the publisher's rate limit
    except Exception:
        if source!='ForkLog':raise
    return _fetch_forklog_public_channel()

def refresh_public_news(force=False):
    global _PUBLIC_NEWS_GENERATION
    if not PUBLIC_NEWS_ENABLED or not _PUBLIC_NEWS_REFRESH_LOCK.acquire(blocking=False):return False
    try:
        for source,url in PUBLIC_NEWS_FEEDS.items():
            if _stop_event.is_set():break
            now=time.time()
            with _PUBLIC_NEWS_LOCK:
                prev=dict(_PUBLIC_NEWS_SOURCES.get(source,{}))
                if now<prev.get('rate_until',0) or (not force and now<prev.get('due',0)):continue
            page_index=int(prev.get('page_index',0))%len(BINGX_NEWS_PAGES)
            if source=='BingX':url=BINGX_NEWS_PAGES[page_index]
            try:
                fresh=_fetch_news_source(source,url)
                now=time.time()
                found={x['url']:x for x in prev.get('items',[]) if 0<=now-x['published']<=PUBLIC_NEWS_TTL}
                for x in fresh:
                    old=found.get(x['url'],{})
                    if old.get('title')==x['title'] and old.get('title_ru'):x['title_ru']=old['title_ru']
                    found[x['url']]=x
                items=sorted(found.values(),key=lambda x:-x['published'])
                if source=='BingX':
                    unique={}
                    for item in items:
                        key=(item['url'].rstrip('/').rsplit('/',1)[-1],item['title'])
                        if key not in unique:unique[key]=item
                    items=list(unique.values())
                items=items[:150]
                _translate_news_batch(items)
                record=dict(items=items,last_ok=now if fresh else prev.get('last_ok',0),last_fetch=now,
                            due=now+(BINGX_NEWS_INTERVAL if source=='BingX' else PUBLIC_NEWS_INTERVAL if fresh else 600),
                            error='' if fresh else 'нет новых датированных статей',failures=0,rate_until=0)
                if source=='BingX':
                    record.update(page_index=(page_index+1)%len(BINGX_NEWS_PAGES),page=url,
                                  page_count=len(fresh))
            except Exception as exc:
                fails=int(prev.get('failures',0))+1
                delay=min(1800,PUBLIC_NEWS_INTERVAL*2**min(3,fails-1))
                if isinstance(exc,PublicFeedRateLimit):delay=max(delay,exc.delay)
                due=time.time()+delay
                record=dict(prev,failures=fails,due=due,rate_until=due if isinstance(exc,PublicFeedRateLimit) else 0,
                            error=(type(exc).__name__+': '+str(exc))[:90])
                record['last_fetch']=time.time()
                if source=='BingX':
                    record.update(page_index=page_index if isinstance(exc,PublicFeedRateLimit) else (page_index+1)%len(BINGX_NEWS_PAGES),page=url,page_count=0)
                if fails==1:logger.warning('Public news %s: %s',source,record['error'])
            with _PUBLIC_NEWS_LOCK:
                _PUBLIC_NEWS_SOURCES[source]=record
                _PUBLIC_NEWS_GENERATION+=1
                _PUBLIC_NEWS_MATCHES.clear()
        return True
    finally:_PUBLIC_NEWS_REFRESH_LOCK.release()

def public_news_loop():
    while not _stop_event.is_set():
        refresh_public_news()
        _stop_event.wait(15)

def public_news_snapshot(symbol,track=False,now=None):
    """Local source matching, NEVER a network request. track only after volume."""
    now=time.time() if now is None else float(now)
    symbol=str(symbol).upper()
    if not PUBLIC_NEWS_ENABLED:
        return dict(state='disabled',fresh_sources=0,source_count=len(PUBLIC_NEWS_FEEDS),matches=0,risks=0,items=[],block='')
    with _PUBLIC_NEWS_LOCK:
        gen=_PUBLIC_NEWS_GENERATION
        cached=_PUBLIC_NEWS_MATCHES.get(symbol)
        if cached and cached[0]==gen and 0<=now-cached[1]<15:
            result=dict(cached[2])
            if track:_PUBLIC_NEWS_CHECKED[symbol]=(now,result['matches'],result['risks'],result['state'])
            return result
        entries=[]
        fresh_sources=0
        for source,info in _PUBLIC_NEWS_SOURCES.items():
            items=info.get('items',[])
            live=info.get('last_ok') and 0<=now-info['last_ok']<=PUBLIC_NEWS_MAX_AGE
            if source=='BingX':
                live=live and any(-120<=now-x['published']<=BINGX_ARTICLE_FRESH_SEC for x in items)
            if live:fresh_sources+=1
            entries.extend(items)
    matching=[];seen=set()
    for item in sorted(entries,key=lambda x:-x['published']):
        age=now-item['published']
        if not -120<=age<=PUBLIC_NEWS_TTL:continue
        title=item['title']
        macro=bool(news_macro(title) or news_global_risk(title))
        coin=news_token_matches(symbol,title)
        if not coin and not macro:continue
        key=re.sub(r'[^\w]+',' ',title.lower()).strip()
        if key in seen:continue
        seen.add(key)
        risk=bool((macro and age<=PUBLIC_NEWS_MACRO_SEC) or
                  (coin and news_hard_risk(title) and age<=PUBLIC_NEWS_RISK_SEC))
        matching.append(dict(item,scope='market' if macro else 'coin',risk=risk,topic='macro_event' if macro else 'risk_event' if news_hard_risk(title) else 'coin_update'))
    matching.sort(key=lambda x:(not x['risk'],-x['published']))
    risks=sum(x['risk'] for x in matching)
    state='fresh' if fresh_sources==len(PUBLIC_NEWS_FEEDS) else 'partial' if fresh_sources else 'unavailable'
    block='public_news_risk' if risks and PUBLIC_NEWS_BLOCK_RISK else 'public_news_unavailable' if not fresh_sources and PUBLIC_NEWS_REQUIRE_FRESH else ''
    result=dict(state=state,fresh_sources=fresh_sources,source_count=len(PUBLIC_NEWS_FEEDS),
                matches=len(matching),risks=risks,items=matching[:4],block=block)
    with _PUBLIC_NEWS_LOCK:
        if gen==_PUBLIC_NEWS_GENERATION:
            _PUBLIC_NEWS_MATCHES[symbol]=(gen,now,result)
            if len(_PUBLIC_NEWS_MATCHES)>1024:
                _PUBLIC_NEWS_MATCHES.pop(next(iter(_PUBLIC_NEWS_MATCHES)),None)
        if track:
            _PUBLIC_NEWS_CHECKED[symbol]=(now,result['matches'],result['risks'],state)
            for key,value in list(_PUBLIC_NEWS_CHECKED.items()):
                if now-value[0]>900:_PUBLIC_NEWS_CHECKED.pop(key,None)
    return dict(result)

RADAR_CATALYST=re.compile(
    r'\b(?:lists?|listed|listing|launch(?:es|ed)|partnership|partners with|integrat(?:es|ed|ion)|mainnet launch|'
    r'approved|approval|buybacks?|token burn|листинг[а-яё]*|залистил[а-яё]*|запустил[а-яё]*|запуск[а-яё]*|'
    r'партн[её]рств[а-яё]*|интеграц[а-яё]*|одобрил[а-яё]*|одобрени[а-яё]*|выкуп[а-яё]*|сжигани[а-яё]*)\b',re.I)
RADAR_SPECULATION=re.compile(r'\b(?:rumou?r|might|could|may|forecast|prediction|слух[а-яё]*|возможно|может|прогноз[а-яё]*|ожидается)\b',re.I)


def radar_news_candidates(now=None):
    now=time.time() if now is None else float(now)
    with _PUBLIC_NEWS_LOCK:
        items=[dict(x) for r in _PUBLIC_NEWS_SOURCES.values()
               if r.get('last_ok') and 0<=now-r['last_ok']<=PUBLIC_NEWS_MAX_AGE
               for x in r.get('items',[]) if 0<=now-x.get('published',0)<=IMPULSE_RADAR_NEWS_SEC]
    return [x for x in items if RADAR_CATALYST.search(x.get('title',''))
            and not RADAR_SPECULATION.search(x['title']) and not news_hard_risk(x['title'])
            and not news_macro(x['title']) and not news_global_risk(x['title'])][:80]


def impulse_radar_loop():
    last_news=0.
    while not _stop_event.is_set():
        try:
            valid,known=verified_exchange_symbols()
            if known and AUTO_UNIVERSE_TOP_N:
                now=time.time()
                ticks=_fresh_tickers(now)
                impulse_radar.observe({s:r for s,r in ticks.items() if r['source']=='ws'},valid,'ws',now)
                with _auto_excluded_lock:excluded=set(_auto_excluded)
                allowed={sym for sym in valid if sym not in excluded and is_symbol_enabled(sym)}
                if PUBLIC_NEWS_ENABLED and now-last_news>=120:
                    last_news=now
                    items=radar_news_candidates(now)
                    for sym,row in ticks.items():
                        if sym not in allowed or row['volume']<get_dynamic_min_volume(get_coin_profile(sym)):continue
                        hit=next((x for x in items if news_token_matches(sym,x['title'])),None)
                        if hit:impulse_radar.news(sym,hit,now)
                # Silent radar: discovery works normally; no Telegram send here.
        except Exception as exc:log_error('impulse_radar',exc)
        _stop_event.wait(10)


def cmd_radar(chat_id,arg=''):
    if chat_id not in ADMIN_IDS:return
    sym=arg.strip().upper()
    if sym and not sym.endswith('USDT'):sym+='USDT'
    if sym and not re.fullmatch(r'[A-Z0-9]{1,30}USDT',sym):
        tg_send(chat_id,'Формат: /radar MAGMAUSDT');return
    now=time.time();state=impulse_radar.snapshot()
    valid,known=verified_exchange_symbols();selected=set(scan_universe())
    age=int(now-state['at']) if state['at'] else None
    labels={'price_impulse':'импульс цены','day_move':'изменение за 24ч','news_catalyst':'новостное событие'}
    lines=['⚡ <b>РАДАР ИМПУЛЬСОВ</b> · v'+APP_VERSION,
           f"Режим: {'включён' if IMPULSE_RADAR_ENABLED and AUTO_UNIVERSE_TOP_N else 'выключен'} · доп. слоты {len(state['watch'])}/{IMPULSE_RADAR_MAX_EXTRA}",
           f"Последний снимок всего рынка: {state['count']}/{len(valid)} · возраст {age if age is not None else 'нет'}с",
           f"Каталог контрактов: {'актуален' if known else 'не подтверждён'} · REST интервал {radar_rest_interval()}с (при доступности)",
           'Уведомления: выключены · радар работает в фоне.',
           'Радар ≠ торговый сигнал.']
    if sym:
        r=state['latest'].get(sym);hot=state['hot'].get(sym)
        lines.append(f'\n<b>#{sym}</b> · контракт: '+('проверен' if known and sym in valid else 'нет в актуальном каталоге' if known else 'не подтверждён'))
        with _auto_excluded_lock:excluded=sym in _auto_excluded
        lines.append('Скан: '+('да' if sym in selected else 'нет')+' · '+('отключена' if excluded or not is_symbol_enabled(sym) else 'разрешена'))
        if r:
            lines.append(f"Цена наблюдения: {r['price']:.8g} · {r['source'].upper()} · {max(0,int(now-r['stamp']))}с\n24ч {r['change']:+.1f}% · оборот ${r['volume']:,.0f}")
        else:lines.append('Нет свежего независимого наблюдения.')
        if hot:
            lines.append('Радар: '+labels[hot['reason']]+(f" · {hot['move']:+.2f}% / {hot['seconds']/60:.1f}м" if hot['reason']=='price_impulse' else ''))
        lines.append('История: '+', '.join(tf+(' ✓' if kline_ws.history_ready(sym,tf) else ' —') for tf in HISTORY_TFS))
        with scanner._coverage_lock:coverage=dict(scanner._coverage.get(sym,{}))
        stages=[(stamp,stage) for stage,stamp in coverage.items() if 0<=now-stamp<=300]
        if stages:lines.append('Последний этап 5м: '+html.escape(max(stages)[1]))
        with _analyze_reject_lock:rejected=_recent_symbol_rejects.get(sym)
        if rejected and 0<=now-rejected[0]<=1800:
            lines.append(f'Последний отказ ({int(now-rejected[0])}с): '+html.escape(rejected[1]))
        news=public_news_snapshot(sym)
        lines.append(f"Новости: {news['matches']} · источники {news['fresh_sources']}/{news['source_count']}")
        for item in news['items'][:2]:
            lines.append(f'<a href="{html.escape(item["url"],quote=True)}">{html.escape(news_headline(item))}</a>')
    else:
        for r in sorted(state['hot'].values(),key=lambda x:-x['score'])[:12]:
            tag='скан' if r['symbol'] in selected else 'наблюдение'
            detail=f"{r['move']:+.2f}% / {r['seconds']/60:.1f}м" if r['reason']=='price_impulse' else f"24ч {r['change']:+.1f}%"
            lines.append(f"• {r['symbol']} · {labels[r['reason']]} · {detail} · {tag}")
        if not state['hot']:lines.append('Нет обнаруженных событий по доступным данным.')
        lines.append('/radar MAGMAUSDT — цена, история, новости, статус скана.')
    tg_send(chat_id,'\n'.join(lines),main_menu(True))


def public_news_block_reason(symbol):
    return public_news_snapshot(symbol).get('block','')

def public_news_status():
    now=time.time()
    with _PUBLIC_NEWS_LOCK:
        source_status=[]
        for source in PUBLIC_NEWS_FEEDS:
            item=_PUBLIC_NEWS_SOURCES.get(source,{})
            age=int(max(0,now-item['last_ok'])) if item.get('last_ok') else None
            retained=[x for x in item.get('items',[]) if -120<=now-x['published']<=PUBLIC_NEWS_TTL]
            latest=max((x['published'] for x in retained),default=0)
            article_age=int(max(0,now-latest)) if latest else None
            source_status.append(dict(source=source,age=age,article_age=article_age,error=item.get('error',''),items=len(retained),
                                      fresh=age is not None and age<=PUBLIC_NEWS_MAX_AGE,
                                      page=item.get('page',''),page_count=item.get('page_count',0),
                                      next_in=max(0,int(item.get('due',0)-now)),
                                      article_fresh=article_age is not None and article_age<=BINGX_ARTICLE_FRESH_SEC))
        checked={k:v for k,v in _PUBLIC_NEWS_CHECKED.items() if 0<=now-v[0]<=300}
    return dict(enabled=PUBLIC_NEWS_ENABLED,sources=source_status,checked=len(checked),
                with_news=sum(v[1]>0 for v in checked.values()),with_risk=sum(v[2]>0 for v in checked.values()),
                coins=sorted(checked,key=lambda k:(-checked[k][2],-checked[k][1],k)),strict=PUBLIC_NEWS_REQUIRE_FRESH)

def cmd_public_news(chat_id,arg=''):
    if chat_id not in ADMIN_IDS:return
    symbol=arg.strip().upper()
    status=public_news_status()
    if not symbol:
        lines=['📰 <b>ОТКРЫТЫЕ НОВОСТИ</b>',
               f"Монеты после объёма · 5м: {status['checked']} | с новостями {status['with_news']} | риск {status['with_risk']}",
               f"Режим: {'включён' if status['enabled'] else 'выключен'} | {'строгий' if status['strict'] else 'допускает недоступность источников'}"]
        for item in status['sources']:
            # A recently fetched page is not necessarily a recent news feed.
            lines.append(f"{'✅' if item['fresh'] and item['article_fresh'] else '⚠️'} {item['source']} · {item['items']} · возраст {item['age'] if item['age'] is not None else 'н/д'}с"
                         +(f" · новейшая статья {item['article_age']//60}м назад" if item.get('article_age') is not None else '')
                         +(' · публикации старше 90м' if item['fresh'] and item['article_age'] is not None and not item['article_fresh'] else '')
                         +(f" · {html.escape(item['error'])}" if item['error'] else ''))
            if item['source']=='BingX' and item['page']:
                lines.append(f"  Раздел: {html.escape(item['page'].split('/ru/')[-1])} · статей {item['page_count']} · следующий запрос через {item['next_in']}с")
        if 'Bits.media' not in PUBLIC_NEWS_FEEDS:lines.append('Bits.media: старый RSS (404) отключён; нужен подтверждённый новый адрес.')
        lines+=['', 'Перевод EN → RU: '+('подключён (проверяйте доступность)' if NEWS_TRANSLATE_API_KEY else 'нет ключа; оригиналы EN, русские ленты без перевода'),
                'Монеты: '+(', '.join(status['coins'][:20]) or 'ещё нет'),'/news SOLUSDT — заголовки и ссылки за 24ч. · /news BingX — лента биржи.',
                'Не полный поиск интернета. Нет новостей ≠ нет риска.']
        tg_send(chat_id,'\n'.join(lines),main_menu(True));return
    if symbol=='BINGX':
        with _PUBLIC_NEWS_LOCK:
            recent=list(_PUBLIC_NEWS_SOURCES.get('BingX',{}).get('items',[]))
        now=time.time()
        rows=sorted((x for x in recent if -120<=now-x['published']<=PUBLIC_NEWS_TTL),key=lambda x:-x['published'])[:8]
        lines=['📰 <b>BingX · публикации за 24ч</b>']
        for item in rows:
            ago=max(0,int(now-item['published'])//60)
            lines.append(f'• {ago}м назад · <a href="{html.escape(item["url"],quote=True)}">{html.escape(news_headline(item))}</a>')
        if not rows:lines.append('Нет датированных публикаций. Состояние источника: /news.')
        lines.append('Время публикации на сайте; не время начала движения цены.')
        tg_send(chat_id,'\n'.join(lines),main_menu(True));return
    if not re.fullmatch(r'[A-Z0-9]{2,26}USDT',symbol):
        tg_send(chat_id,'Формат: /news SOLUSDT',main_menu(True));return
    snapshot=public_news_snapshot(symbol)
    lines=[f'📰 <b>#{symbol} · 24ч</b>',f"Источники: {snapshot['fresh_sources']}/{snapshot['source_count']} · {snapshot['state']}",
           f"Совпадений: {snapshot['matches']} | риск: {snapshot['risks']} | guard: {snapshot['block'] or 'нет известной блокировки'}",
           f"Объём / последние 5м: {'проверен' if symbol in status['coins'] else 'не проверен'}"]
    for item in snapshot['items']:
        ago=max(0,int(time.time()-item['published'])//60)
        lines.append(('⚠️ ' if item['risk'] else '• ')+f"{html.escape(item['source'])} · {ago}м · {item['scope']}\n"
                     f'<a href="{html.escape(item["url"],quote=True)}">{html.escape(news_headline(item))}</a>')
    if not snapshot['items']:lines.append('Нет сопоставленных заголовков в доступных лентах.')
    tg_send(chat_id,'\n'.join(lines),main_menu(True))


# ==================== DAILY IMPORTANT NEWS ====================
# Separate preference and queue; digest never consumes a trading-signal quota.
DAILY_NEWS_ENABLED=os.getenv('DAILY_NEWS_ENABLED','1')=='1'
DAILY_NEWS_TIME=os.getenv('DAILY_NEWS_TIME','20:30').strip()
if not re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d',DAILY_NEWS_TIME):
    DAILY_NEWS_TIME='20:30'
try:
    DAILY_NEWS_MIN_MOVE=float(os.getenv('DAILY_NEWS_MIN_MOVE_PCT','0.75'))
    if not math.isfinite(DAILY_NEWS_MIN_MOVE) or not 0<=DAILY_NEWS_MIN_MOVE<=10:raise ValueError()
except ValueError:DAILY_NEWS_MIN_MOVE=.75
DAILY_NEWS_TABLE='daily_news_v1641'
DAILY_NEWS_OUTBOX='daily_news_delivery_v1641'
DAILY_NEWS_IMPACT_MIN=60
DAILY_NEWS_BATCH=12
DAILY_NEWS_MAX_ATTEMPTS=5
_daily_news_lock=threading.Lock()

# Conservative topical screening: no forecast, rumour or market-price prediction
# can itself be the day's very important event.
NEWS_SPECULATION=re.compile(r'\b(?:rumou?r(?:s|ed)?|could|might|may|expected to|prediction|forecast|odds|bets on|set to|what if|anticipat(?:es|ed)|'
                            r'probability|speculation|analysts expect)\b',re.I)
NEWS_MAJOR_ETF=re.compile(r'\b(?:SEC|U\.?S\.? regulators?)\b.{0,100}\b(?:approv(?:es|ed)|reject(?:s|ed)|denies|'
                          r'denied|authoriz(?:es|ed))\b.{0,100}\b(?:spot|bitcoin|ethereum|crypto)\b.{0,35}\bETF\b',re.I)
NEWS_MAJOR_RISK_ENTITY=re.compile(r'\b(?:major crypto exchange|binance|coinbase|bybit|kraken|okx|tether|usdt|usdc|circle|'
                                  r'bitcoin network|ethereum network|systemically important stablecoin)\b',re.I)
NEWS_SIGNAL_TOPIC=re.compile(r'\b(?:launch(?:es|ed)?|upgrade(?:s|d)?|listing|listed|ETF|unlock(?:s|ed)?|integrat(?:es|ed|ion)|'
                             r'adoption|partnership|regulat(?:ion|ory)|lawsuit|court|approval|approve[sd]|reject[sd]|'
                             r'governance|mainnet|funding round)\b',re.I)

def daily_news_category(title):
    if not isinstance(title,str) or not title or NEWS_SPECULATION.search(title) or re.search(r'\b(?:прогноз[а-яё]*|ожида[а-яё]*|может|слух[а-яё]*|предполож[а-яё]*|вероятност[а-яё]*)\b',title,re.I):return None
    if news_macro(title):return (3,'Макроэкономика / решение или опубликованные данные')
    if news_global_risk(title) or ((NEWS_MAJOR_RISK_ENTITY.search(title) or re.search(r'\b(?:бинанс|байбит|тезер|коинбейс|биткоин[а-яё]*|эфириум[а-яё]*)\b',title,re.I)) and news_hard_risk(title)):
        # Non-actionable prevention/reporting stories are not standalone alerts.
        if re.search(r'\b(?:avoided|prevented|simulation|testnet|what is|how to)\b',title,re.I):return None
        return (3,'Существенный инфраструктурный или регуляторный риск')
    if NEWS_MAJOR_ETF.search(title) or re.search(r'\bSEC\b.{0,80}\b(?:одобрила|отклонила|одобрил|отклонил)\b.{0,80}\bETF\b',title,re.I):return (2,'Решение по криптовалютному ETF')
    return None

def valid_public_news_item(item):
    if not isinstance(item,dict):return False
    source=item.get('source')
    if source not in PUBLIC_NEWS_FEEDS:return False
    if not isinstance(item.get('title'),str) or not item['title'].strip():return False
    url=item.get('url')
    if not isinstance(url,str) or len(url)>600:return False
    if not _news_source_host(url,PUBLIC_NEWS_FEEDS[source]):return False
    return _safe_num(item.get('published')) is not None

def signal_news_item(sig):
    news=(sig.get('features') or {}).get('public_news') or {}
    items=[x for x in news.get('items',[]) if valid_public_news_item(x)]
    now=time.time()
    items=[x for x in items if -120<=now-float(x['published'])<=PUBLIC_NEWS_TTL]
    if not items:return None
    def key(item):
        title=item['title']
        category=daily_news_category(title)
        impact=3 if news_hard_risk(title) else 2 if category else 1 if NEWS_SIGNAL_TOPIC.search(title) else 0
        # Focus on the actual signal coin, then topical significance/recency.
        coin=int(news_token_matches(sig.get('symbol',''),title))
        return (coin,int(now-float(item['published'])<=BINGX_ARTICLE_FRESH_SEC),impact,int(news_is_ru(title) or bool(item.get('title_ru'))),float(item['published']))
    return max(items,key=key)

def signal_news_caption(sig,budget=350):
    item=signal_news_item(sig)
    if budget<60:return ''
    if not item:
        news=(sig.get('features') or {}).get('public_news') or {}
        if 'fresh_sources' not in news:return ''
        line=('\n📰 Новости: совпадений нет' if news['fresh_sources'] else '\n📰 Новости: источники недоступны')
        line+=f" ({news['fresh_sources']}/{news.get('source_count','?')})"
        return line if len(line)<=budget else ''
    text=' '.join(news_headline(item).split())
    limit=min(145,len(text))
    icon='⚠️' if item.get('risk') else '📰'
    while limit>10:
        title=text[:limit].rstrip()+('…' if limit<len(text) else '')
        age=max(0,int(time.time()-float(item['published']))//60)
        line=f'\n{icon} {html.escape(title)}\nИсточник: {html.escape(item["source"])} · {age}м назад'
        if len(line)<=budget:return line
        limit-=10
    return ''

def market_impact_after_news(published,now=None):
    """Fixed 60-minute window from last closed 5m before publication.
    BTC/ETH are market proxies, not evidence of causation. No REST request.
    """
    now=time.time() if now is None else float(now)
    stamp=_safe_num(published)
    if stamp is None or stamp<0 or now<stamp:return None
    step=INTERVAL_MS['5m']
    first_end=int(stamp*1000)//step*step
    last_end=first_end+DAILY_NEWS_IMPACT_MIN*60000
    if last_end>int(now*1000):return None
    answer={}
    for sym in ('BTCUSDT','ETHUSDT'):
        # Require the baseline candle plus all twelve following closed bars.
        start=first_end-step
        bars=kline_ws.get_klines(sym,'5m',WS_HISTORY_LIMIT,closed_only=True,contiguous=False)
        found={}
        for bar in bars:
            ts=int(bar.get('timestamp',-1))
            if start<=ts<last_end and bar.get('closed') is True and kline_ws._valid_timed_bar(bar,'5m',int(now*1000)):
                found[ts]=bar
        wanted=range(start,last_end,step)
        if any(ts not in found for ts in wanted):return None
        baseline=_safe_num(found[start]['close']);end=_safe_num(found[last_end-step]['close'])
        if baseline is None or baseline<=0 or end is None or end<=0:return None
        move=(end/baseline-1)*100
        if not math.isfinite(move):return None
        answer[sym[:-4]]=move
    answer.update(first_ms=first_end,last_ms=last_end)
    return answer

def select_daily_important_news(now=None,diagnostics=None):
    """Pick only a fresh-sourced same-MSK-day headline + observed large move."""
    now=time.time() if now is None else float(now)
    today=datetime.fromtimestamp(now,MSK_TZ).date()
    with _PUBLIC_NEWS_LOCK:
        sources=[dict(x) for x in _PUBLIC_NEWS_SOURCES.values()
                 if x.get('last_ok') and 0<=now-x['last_ok']<=PUBLIC_NEWS_MAX_AGE]
    candidates=[];seen=set()
    counts=dict(fresh_sources=len(sources),today=0,important=0,missing_impact=0,below_move=0,eligible=0)
    for source in sources:
        for item in source.get('items',[]):
            if not valid_public_news_item(item):continue
            stamp=float(item['published'])
            if stamp>now or datetime.fromtimestamp(stamp,MSK_TZ).date()!=today:continue
            counts['today']+=1
            category=daily_news_category(item['title'])
            if not category:continue
            canonical=re.sub(r'[^\w]+',' ',item['title'].lower()).strip()
            if canonical in seen:continue
            seen.add(canonical)
            counts['important']+=1
            impact=market_impact_after_news(stamp,now)
            if impact is None:
                counts['missing_impact']+=1;continue
            movement=max(abs(impact['BTC']),abs(impact['ETH']))
            # A market-moving headline candidate and measured movement, not a
            # price prediction. Quiet days may have no digest.
            if movement+1e-10<DAILY_NEWS_MIN_MOVE:
                counts['below_move']+=1;continue
            counts['eligible']+=1
            candidates.append((category[0],movement,stamp,dict(item,category=category[1],impact=impact)))
    if diagnostics is not None:diagnostics.update(counts)
    if not candidates:return None
    return max(candidates,key=lambda x:(x[0],x[1],x[2]))[-1]

def daily_news_message(item):
    impact=item['impact']
    btc,eth=impact['BTC'],impact['ETH']
    direction=('BTC и ETH выросли' if btc>0 and eth>0 else 'BTC и ETH снизились'
               if btc<0 and eth<0 else 'Реакция BTC и ETH разнонаправленная/смешанная')
    pub=datetime.fromtimestamp(item['published'],MSK_TZ).strftime('%d.%m %H:%M')
    begin=datetime.fromtimestamp(impact['first_ms']/1000,MSK_TZ).strftime('%H:%M')
    end=datetime.fromtimestamp(impact['last_ms']/1000,MSK_TZ).strftime('%H:%M')
    title=html.escape(news_headline(item)[:320]);source=html.escape(item['source']);url=html.escape(item['url'],quote=True)
    return (f'🚨 <b>ВАЖНАЯ НОВОСТЬ ДНЯ</b>\n\n'
            f'{title}\n<a href="{url}">{source} · {pub} МСК · оригинал</a>\n'
            f'Категория: {html.escape(item["category"])}\n\n'
            f'📊 <b>Наблюдаемая реакция рынка</b>\n'
            f'BTC: {btc:+.2f}% | ETH: {eth:+.2f}%\n'
            f'{direction}. Окно {begin}–{end} МСК (5m, около публикации).\n'
            'Это изменение цен, не доказанная причина движения и не прогноз.\n\n'
            'Отключить новости: /news_off')

def init_daily_news_schema():
    db.execute('ALTER TABLE users ADD COLUMN daily_news INTEGER NOT NULL DEFAULT 1',
               ignore_errors=('duplicate column name','already exists'),strict=True)
    if 'daily_news' not in {r.get('name') for r in db_all('PRAGMA table_info(users)',strict=True)}:
        raise RuntimeError('daily_news preference migration failed')
    db.execute(f"""CREATE TABLE IF NOT EXISTS {DAILY_NEWS_TABLE} (
        day TEXT PRIMARY KEY, source TEXT NOT NULL, url TEXT NOT NULL,
        published REAL NOT NULL, message TEXT NOT NULL,
        created_at INTEGER NOT NULL, expires_at INTEGER NOT NULL,
        populated INTEGER NOT NULL DEFAULT 0)""",strict=True)
    db.execute(f"""CREATE TABLE IF NOT EXISTS {DAILY_NEWS_OUTBOX} (
        day TEXT NOT NULL, user_id INTEGER NOT NULL, status TEXT NOT NULL,
        attempts INTEGER NOT NULL DEFAULT 0, next_try INTEGER NOT NULL,
        updated_at INTEGER NOT NULL, last_error TEXT NOT NULL DEFAULT '',
        PRIMARY KEY(day,user_id))""",strict=True)
    db.execute(f'CREATE INDEX IF NOT EXISTS idx_daily_news_due ON {DAILY_NEWS_OUTBOX}(day,status,next_try)',strict=True)

def user_news_headlines(symbol=None,limit=5):
    now=time.time()
    with _PUBLIC_NEWS_LOCK:
        sources=[dict(row) for row in _PUBLIC_NEWS_SOURCES.values()]
        coins=[k for k,v in _PUBLIC_NEWS_CHECKED.items() if 0<=now-v[0]<=300 and v[1]>0][:20]
    if not PUBLIC_NEWS_ENABLED:return 'Ленты новостей отключены.'
    if symbol:
        items=public_news_snapshot(symbol)['items']
    else:
        items=[x for row in sources for x in row.get('items',[]) if valid_public_news_item(x)]
    items=[x for x in items if valid_public_news_item(x) and -120<=now-float(x['published'])<=PUBLIC_NEWS_TTL]
    items.sort(key=lambda x:(any(news_token_matches(sym,x['title']) for sym in coins) if not symbol else True,int(news_is_ru(x['title']) or bool(x.get('title_ru'))),x['published']),reverse=True)
    label=f'Новости #{symbol}' if symbol else 'Последние заголовки за 24ч'
    fresh=sum(1 for row in sources if row.get('last_ok') and 0<=now-row['last_ok']<=PUBLIC_NEWS_MAX_AGE)
    lines=[f'<b>{label}</b> · источники {fresh}/{len(PUBLIC_NEWS_FEEDS)}']
    seen=set()
    for x in items:
        key=re.sub(r'[^\w]+',' ',x['title'].lower()).strip()
        if key in seen:continue
        seen.add(key)
        stamp=datetime.fromtimestamp(float(x['published']),MSK_TZ).strftime('%d.%m %H:%M')
        line=f'• <a href="{html.escape(x["url"],quote=True)}">{html.escape(news_headline(x)[:175])}</a>\n  {html.escape(x["source"])} · {stamp} МСК'
        if sum(map(len,lines))+len(line)>2800:break
        lines.append(line)
        if len(seen)>=limit:break
    if not seen:lines.append('Нет подходящих заголовков в доступных лентах.')
    return '\n'.join(lines)+'\n<i>Заголовки, не прогноз рынка. Данные могут быть неполными.</i>'

def cmd_daily_news_preference(chat_id,enabled=None):
    """Update only the current private user's own notification preference."""
    try:
        if enabled is not None:
            if enabled not in (0,1):return
            result=db.execute('UPDATE users SET daily_news=? WHERE user_id=?',
                              (int(bool(enabled)),chat_id),strict=True)
            if not result or 'rows_affected' not in result[0]:
                raise RuntimeError('news preference update failed')
        row=db_one('SELECT daily_news FROM users WHERE user_id=?',(chat_id,),strict=True)
        if not row:
            tg_send(chat_id,'Сначала отправьте /start.');return
        on=row.get('daily_news')==1
        if enabled is not None and on!=bool(enabled):raise RuntimeError('preference not persisted')
        keyboard={'inline_keyboard':[[{'text':('✅ ' if on else '')+'Включить','callback_data':'tc_news:1'},
                                      {'text':('✅ ' if not on else '')+'Выключить','callback_data':'tc_news:0'}]]}
        note='' if DAILY_NEWS_ENABLED and PUBLIC_NEWS_ENABLED else '\nРассылка новостей сейчас отключена на стороне бота.'
        tg_send(chat_id,
                f'<b>📰 НОВОСТИ РЫНКА</b>\n\n'
                f'Рассылка: <b>{"включена" if on else "выключена"}</b>\n'
                'Не более одной действительно важной новости в день, если она найдена. '
                'Доступно бесплатно и в Premium. Настройка не влияет на торговые сигналы.'
                +note+'\n\n'+user_news_headlines(),keyboard)
    except Exception as exc:
        log_error('daily_news_preference',exc)
        tg_send(chat_id,'⚠️ Не удалось подтвердить настройку новостей. Попробуйте позже.')

def daily_news_job(now=None):
    """At most one immutable digest per Moscow date, committed before enqueue."""
    now=msk_now() if now is None else now.astimezone(MSK_TZ)
    if not DAILY_NEWS_ENABLED or not PUBLIC_NEWS_ENABLED:return None
    hh,mm=map(int,DAILY_NEWS_TIME.split(':'))
    if (now.hour,now.minute)<(hh,mm):return None
    day=now.strftime('%Y-%m-%d')
    row=db_one(f'SELECT * FROM {DAILY_NEWS_TABLE} WHERE day=?',(day,),strict=True)
    if row:return row
    item=select_daily_important_news(now.timestamp())
    if not item:return None
    expiry=int((now.replace(hour=0,minute=0,second=0,microsecond=0)+timedelta(days=1)).timestamp())
    if not valid_public_news_item(item):return None
    db.execute(f"""INSERT OR IGNORE INTO {DAILY_NEWS_TABLE}
                   (day,source,url,published,message,created_at,expires_at)
                   VALUES (?,?,?,?,?,?,?)""",
               (day,item['source'],item['url'],item['published'],daily_news_message(item),int(now.timestamp()),expiry),strict=True)
    row=db_one(f'SELECT * FROM {DAILY_NEWS_TABLE} WHERE day=?',(day,),strict=True)
    if row:
        cutoff=(now-timedelta(days=30)).strftime('%Y-%m-%d')
        try:
            db.execute(f'DELETE FROM {DAILY_NEWS_OUTBOX} WHERE day<?',(cutoff,),strict=True)
            db.execute(f'DELETE FROM {DAILY_NEWS_TABLE} WHERE day<?',(cutoff,),strict=True)
        except Exception as exc:log_error('daily_news_cleanup',exc)
    return row

def enqueue_daily_news(job,now,table=DAILY_NEWS_TABLE,outbox=DAILY_NEWS_OUTBOX,pref='daily_news'):
    if job.get('populated') or int(job['expires_at'])<=now:return
    day=job['day']
    # Snapshot all opted-in positive chat IDs (Free and Premium, independent of
    # auto_signals). Safe to repeat if a restart occurs between the two writes.
    db.execute(f"""INSERT OR IGNORE INTO {outbox}
                  (day,user_id,status,next_try,updated_at)
                  SELECT ?,user_id,'pending',?,? FROM users
                  WHERE user_id>0 AND {pref}=1""",(day,now,now),strict=True)
    db.execute(f'UPDATE {table} SET populated=1 WHERE day=?',(day,),strict=True)

def _daily_news_finish(day,uid,attempt,status,reason='',next_try=0,now=None,outbox=DAILY_NEWS_OUTBOX):
    now=int(time.time()) if now is None else int(now)
    db.execute(f"""UPDATE {outbox} SET status=?,last_error=?,next_try=?,updated_at=?
                    WHERE day=? AND user_id=? AND status='sending' AND attempts=?""",
                (status,reason[:100],next_try,now,day,uid,attempt),strict=True)

def deliver_daily_news_batch(job,now=None,outbox=DAILY_NEWS_OUTBOX,pref='daily_news'):
    if _stop_event.is_set() or _tg_pause_active() or _delivery_serial_lock.locked():return 0
    now=int(time.time()) if now is None else int(now)
    if int(job['expires_at'])<=now:return 0
    day=job['day']
    # Never reclaim uncertain 'sending'. A lost DB response or process crash may
    # have delivered the message. Mark unknown after 5 minutes, not send twice.
    db.execute(f"""UPDATE {outbox} SET status='unknown',last_error='interrupted_or_unacknowledged'
                  WHERE day=? AND status='sending' AND updated_at<=?""",(day,now-300),strict=True)
    rows=db_all(f"""SELECT q.user_id,u.{pref} FROM {outbox} q
                    LEFT JOIN users u ON u.user_id=q.user_id
                    WHERE q.day=? AND q.status='pending' AND q.next_try<=? ORDER BY q.user_id LIMIT ?""",
                (day,now,DAILY_NEWS_BATCH),strict=True)
    count=0
    for row in rows:
        if _stop_event.is_set() or _tg_pause_active() or _delivery_serial_lock.locked():break
        stamp=int(time.time())
        if int(job['expires_at'])<=stamp:break
        uid=int(row['user_id'])
        claim=db_one(f"""UPDATE {outbox} SET status='sending',attempts=attempts+1,updated_at=?
                        WHERE day=? AND user_id=? AND status='pending' AND next_try<=?
                        RETURNING attempts""",(stamp,day,uid,stamp),strict=True)
        if not claim:continue
        attempt=int(claim['attempts'])
        current=db_one(f'SELECT {pref} FROM users WHERE user_id=?',(uid,),strict=True)
        if not current or current.get(pref)!=1:
            _daily_news_finish(day,uid,attempt,'skipped','opt_out',outbox=outbox);continue
        receipt={}
        try:sent=tg_send(uid,job['message'],receipt=receipt)
        except Exception:
            sent=None;receipt={'reason':'uncertain_transport'}
        http=receipt.get('status')
        if sent is not None:
            _daily_news_finish(day,uid,attempt,'sent',outbox=outbox)
        elif http==403:
            _daily_news_finish(day,uid,attempt,'blocked','Telegram 403',outbox=outbox)
            # Respect the block on subsequent days. /news_on can opt back in.
            db.execute(f'UPDATE users SET {pref}=0 WHERE user_id=?',(uid,),strict=True)
        elif http==400:
            _daily_news_finish(day,uid,attempt,'failed','Telegram 400',outbox=outbox)
        elif (http==429 or receipt.get('reason')=='paused_or_shutdown') and attempt<DAILY_NEWS_MAX_ATTEMPTS:
            wait=max(5,int(receipt.get('retry_after') or 30))
            _daily_news_finish(day,uid,attempt,'pending','confirmed_not_sent',stamp+wait,outbox=outbox)
        elif http==429 or receipt.get('reason')=='paused_or_shutdown':
            _daily_news_finish(day,uid,attempt,'failed','confirmed_not_sent_retry_limit',outbox=outbox)
        else:
            _daily_news_finish(day,uid,attempt,'unknown','uncertain_delivery_no_retry',outbox=outbox)
        count+=1
        if _stop_event.wait(.2):break
    return count

def daily_news_tick():
    if not _daily_news_lock.acquire(blocking=False):return 0
    try:
        job=daily_news_job()
        if job is None:return 0
        enqueue_daily_news(job,int(time.time()))
        return deliver_daily_news_batch(job)
    finally:_daily_news_lock.release()

def daily_news_loop():
    while not _stop_event.is_set():
        try:count=daily_news_tick()
        except Exception as exc:
            log_error('daily_news',exc);count=0
        _stop_event.wait(5 if count else 60)

def cmd_daily_news_status(chat_id):
    if chat_id not in ADMIN_IDS:return
    try:
        day=msk_now().strftime('%Y-%m-%d')
        job=db_one(f'SELECT * FROM {DAILY_NEWS_TABLE} WHERE day=?',(day,),strict=True)
        n=_count(db_one('SELECT COUNT(*) AS n FROM users WHERE daily_news=1 AND user_id>0',strict=True),'n')
        text=f'📰 <b>РАССЫЛКА НОВОСТИ ДНЯ</b>\n{day} · {DAILY_NEWS_TIME} МСК | включена: {"да" if DAILY_NEWS_ENABLED else "нет"}\nПодписано: {n}\n'
        if not job:
            d={}
            select_daily_important_news(diagnostics=d)
            text+=('Сегодня ещё нет отправленной важной новости.\n'
                   f"Свежих источников: {d.get('fresh_sources',0)} | заголовков сегодня: {d.get('today',0)}\n"
                   f"Важных событий: {d.get('important',0)} | нет полного окна реакции: {d.get('missing_impact',0)}\n"
                   f"Движение ниже {DAILY_NEWS_MIN_MOVE:.2f}%: {d.get('below_move',0)} | подходит: {d.get('eligible',0)}\n"
                   'Рассылка не подменяется случайным заголовком.')
        else:
            rows=db_all(f'SELECT status,COUNT(*) AS n FROM {DAILY_NEWS_OUTBOX} WHERE day=? GROUP BY status',(day,),strict=True)
            text+=f'Источник: {html.escape(job["source"])}\n'
            text+=' · '.join(f'{html.escape(r["status"])}: {r["n"]}' for r in rows) or 'Очередь готовится'
            text+='\n\n'+job['message']
        tg_send(chat_id,text,main_menu(True))
    except Exception as exc:
        log_error('daily_news_status',exc)
        tg_send(chat_id,'Не удалось получить статус рассылки.')


# ==================== COMMANDS ====================
def main_menu(premium=False):
    first_row = [{'text': '🚀 СИГНАЛ'}]
    if premium:
        first_row.append({'text': '📊 СИГНАЛЫ'})
    return {'keyboard': [
        first_row,
        [{'text': '📋 МОИ СИГНАЛЫ'}, {'text': '📜 ИСТОРИЯ'}],
        [{'text': '📈 СТАТИСТИКА'}, {'text': '📅 СЕГОДНЯ'}],
        [{'text': '🔔 АВТОСИГНАЛЫ'}, {'text': '📰 НОВОСТИ'}],
        [{'text': '💎 ПРЕМИУМ'}, {'text': 'ℹ️ О НАС'}],
        [{'text': '👥 РЕФЕРАЛЫ'}, {'text': '❓ ПОМОЩЬ'}],
    ], 'resize_keyboard': True}


def cmd_auto_signals(chat_id, enabled=None):
    """Only the calling private-chat user's preference is changed."""
    try:
        if enabled is not None:
            if enabled not in (0,1):
                return
            # Verify persisted state; a failed write cannot be shown as successful.
            changed=db.execute("UPDATE users SET auto_signals=? WHERE user_id=?",
                               (int(enabled),chat_id),strict=True)
            if not changed or 'rows_affected' not in changed[0]:
                raise RuntimeError('auto preference update failed')
        row=db_one("SELECT auto_signals FROM users WHERE user_id=?",(chat_id,),strict=True)
        if not row:
            tg_send(chat_id,'Сначала отправьте /start.')
            return
        on=row.get('auto_signals')==1
        if enabled is not None and on!=bool(enabled):
            raise RuntimeError('auto preference not persisted')
        keyboard={'inline_keyboard':[[{'text':('✅ ' if on else '')+'Включить','callback_data':'tc_auto:1'},
                                      {'text':('✅ ' if not on else '')+'Выключить','callback_data':'tc_auto:0'}]]}
        tg_send(chat_id,
                f"<b>🔔 АВТОСИГНАЛЫ</b>\n\nСтатус: <b>{'ВКЛЮЧЕНЫ' if on else 'ВЫКЛЮЧЕНЫ'}</b>\n"
                "Настройка действует на новые автоматические рассылки. "
                "Ручной поиск и обновления ранее полученных сигналов остаются доступны. "
                "Условия тарифа сохраняются.",keyboard)
    except Exception as e:
        log_error('auto_signals',e)
        tg_send(chat_id,'⚠️ Не удалось подтвердить настройку автосигналов. Попробуйте позже.')


def cmd_start(chat_id, first_name='', args=''):
    if not BOT_USERNAME:
        resolve_bot_username()
    # /start restores the menu; registration/credit is atomic in ensure_user.
    prem = is_premium(chat_id)
    used = free_used_today(chat_id)
    limit = '∞' if prem else str(FREE_SIGNALS_PER_DAY)
    ref_link = (f"https://t.me/{BOT_USERNAME}?start=ref_{chat_id}"
                if BOT_USERNAME else "(задайте BOT_USERNAME)")
    tg_send(chat_id,
            f"🦊 <b>TRADE CENTER</b>\n\n"
            f"Привет, <b>{html.escape(first_name or 'трейдер')}</b>!\n\n"
            f"🎯 R:R по 3 целям | Статистика в меню\n"
            f"⚡ Плечо: расчётное, зависит от стопа\n"
            f"📊 Лимит: {used}/{limit}\n"
            f"🌙 Ночью (23:00–05:00) бот работает только с Premium\n\n"
            f"<b>Нажми СИГНАЛ для входа!</b>\n"
            f"💬 {SUPPORT_USERNAME}\n\n"
            f"🔗 <b>Твоя реф. ссылка:</b>\n<code>{ref_link}</code>\n"
            f"<i>За каждого нового друга +{REFERRAL_BONUS_DAYS} день Premium. Подробности — РЕФЕРАЛЫ.</i>",
            main_menu(prem))


def cmd_referrals(chat_id):
    try:
        if not BOT_USERNAME:resolve_bot_username()
        count=_count(db_one('SELECT COUNT(*) AS c FROM users WHERE referred_by=?',(chat_id,),strict=True),'c')
        credit=db_one(f'SELECT COUNT(*) AS n,COALESCE(SUM(days),0) AS days FROM {REFERRAL_LEDGER} WHERE referrer_id=?',(chat_id,),strict=True)
        link=f'https://t.me/{BOT_USERNAME}?start=ref_{chat_id}' if BOT_USERNAME else 'Пока недоступна'
        old=max(0,count-int(credit['n']))
        tg_send(chat_id,f"👥 <b>РЕФЕРАЛЫ</b>\n\nПриглашено: <b>{count}</b>\n"
                f"Подтверждённых дней Premium с v17.0.1: <b>{int(credit['days'])}</b>\n"
                +(f"Приглашения прежних версий: {old} (начисления не пересчитываются).\n" if old else '')
                +f"\nВаша ссылка:\n<code>{html.escape(link)}</code>\n\n"
                f"+{REFERRAL_BONUS_DAYS} день только за нового пользователя при первой регистрации.",main_menu(is_premium(chat_id)))
    except Exception as e:
        log_error('referrals',e);tg_send(chat_id,'⚠️ Не удалось подтвердить реферальную статистику. Попробуйте позже.')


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
    if rate_limiter.blocks_live_signals():
        left = rate_limiter.status().get('blocked_sec_left', 0)
        tg_send(chat_id,
                f"⏳ {EXCHANGE_NAME} временно ограничил запросы (осталось ~{left//60}м). "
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
    ex = manual_scan_pool
    try:
        futs = {ex.submit(scanner._one, sym, all_candidates=True): sym for sym in sample}
        try:
            for f in as_completed(futs, timeout=60):
                if _stop_event.is_set():
                    break
                try:
                    results = f.result()
                    if results:
                        found.extend(results)
                except Exception:
                    pass
        except TimeoutError:
            logger.info('Ручной поиск: истёк timeout 60с')
        finally:
            for f in futs:
                f.cancel()
    finally:
        pass
    if not found:
        tg_send(chat_id, '❌ Нет сигналов. Попробуй через минуту.', main_menu(prem))
        return
    try:
        # Compare all completed candidates in the manual scan sample, using
        # only historical results already closed at the common candle cutoff.
        cutoff=min(c['decision_ms'] for c in found)
        sig,_=select_best_signal(found,load_selection_history(cutoff),lambda c:smart_plan_preflight(c,owner=chat_id),plan_aware=True)
    except Exception as e:
        log_error('manual_selection',e)
        sig=None
    if not sig:
        tg_send(chat_id,'❌ Нет актуального сигнала, прошедшего строгий отбор.',main_menu(prem))
        return
    sig['leverage']=min(sig['leverage'],5)
    try:
        pending=enqueue_smart_entry(sig,owner=chat_id)
    except Exception as e:
        log_error('manual_entry',e)
        pending=None
    tg_send(chat_id,'⏳ Сетап найден. Сигнал придёт только при подтверждённом входе.' if pending else
            '❌ Нет нового ожидающего сетапа. Возможно, один уже ожидает входа.',main_menu(prem))


# ==================== ACTIVE / HISTORY DISPLAY ====================
ACTIVE_PAGE_SIZE=7
HISTORY_PAGE_SIZE=15


def signal_result_label(result,s=None):
    if result=='sl' and s:
        reached=max([0]+[i for i in (1,2,3) if s.get(f'hit_tp{i}')==1])
        if reached:
            e=_safe_num(s.get('entry')); p=_safe_num(s.get('close_price'))
            if e is not None and p is not None and abs(p-e)<=max(1e-12,e*1e-8):
                return f'TP{reached} ✅ · остаток в безубытке'
            return f'TP{reached} ✅ · остаток закрыт по стопу'
    return {'tp1':'TP1 — цель 1','tp2':'TP2 — цель 2','tp3':'TP3 — финальная цель',
            'sl':'СТОП-ЛОСС','expired':'ИСТЁК СРОК','cancelled':'СНЯТ ВРУЧНУЮ'}.get(str(result),'НЕИЗВЕСТНЫЙ РЕЗУЛЬТАТ')


def _age_display(seconds):
    sec=max(0,int(seconds))
    if sec<60:
        return f'{sec}с'
    if sec<3600:
        return f'{sec//60}м {sec%60}с'
    if sec<86400:
        return f'{sec//3600}ч {(sec%3600)//60}м'
    return f'{sec//86400}д {(sec%86400)//3600}ч'


def active_quote(s,now_ms=None):
    """Display-only quote. Never used as signal entry, execution or stop evidence."""
    now=int(time.time()*1000) if now_ms is None else int(now_ms)
    sym=s.get('symbol')
    created=_parse_iso(s.get('created_at'))
    after=int(created.timestamp()*1000) if created else 0
    sources=[]
    def add(price,stamp,source,is_ws=False):
        p=_safe_num(price)
        t=_safe_num(stamp)
        if p is not None and p>0 and t is not None and after<=t<=now+MAX_CLOCK_SKEW_MS and t>0:
            sources.append((p,int(t),source,is_ws))
    for manager,tf in ((kline_ws,'5m'),(tracking_ws,'1m')):
        for p,stamp,source in manager.price_sources(sym,now):
            name='тикер WS' if source=='ticker' else 'сделка WS' if source=='trade' else f'{tf} WS'
            add(p,stamp,name,True)
        # No REST: cached, explicitly closed candles only.
        bars=manager.get_klines(sym,tf,1)
        if bars:
            bar=bars[-1]
            if bar.get('closed') and _safe_num(bar.get('close_time')) is not None:
                close_stamp=int(bar['close_time'])+1
                if close_stamp<=now:
                    add(bar.get('close'),close_stamp,f'закрытая {tf}')
    stamp=_safe_num(s.get('last_processed_ms'))
    if stamp is not None and stamp<=now:
        add(s.get('last_market_price'),stamp,'сопровождение БД')
    live=[x for x in sources if x[3] and now-x[1]<=WS_MAX_PRICE_AGE_SEC*1000]
    q=max(live or sources,key=lambda x:(x[1],x[3]),default=None)
    if q is None:
        return None
    return dict(price=q[0],age_sec=max(0,(now-q[1])//1000),
                source=q[2],fresh=bool(q in live))


def _fmt_active_row(s, tickers=None, now_ms=None):
    now=int(time.time()*1000) if now_ms is None else int(now_ms)
    sym=str(s.get('symbol') or '?')[:35]
    symbol=html.escape(sym)
    d=s.get('direction'); direction='ЛОНГ' if d=='LONG' else 'ШОРТ' if d=='SHORT' else '?'
    entry=_safe_num(s.get('entry'))
    fmt=lambda price:html.escape(ChartGenerator._fmt(price,sym)) if _safe_num(price,0)>0 else 'н/д'
    if entry is None or entry<=0 or d not in ('LONG','SHORT'):
        return f"⚪ <b>#{symbol} {direction}</b> · данные н/д\n\n"
    current=s.get('lifecycle_version')==LIFECYCLE_VERSION
    hits=[bool(s.get(f'hit_tp{i}')) if current else False for i in (1,2,3)]
    realized=_safe_num(s.get('realized_pnl')) if current else None
    q=active_quote(s,now)
    pnl=None
    if q and q['fresh'] and realized is not None:
        remaining=max(0.,1-sum(w for h,w in zip(hits,TP_WEIGHTS) if h))
        pnl=realized+remaining*_signed_pnl(entry,q['price'],d)
    marker='🟢' if pnl is not None and pnl>1e-8 else '🔴' if pnl is not None and pnl<-1e-8 else '⚪'
    pnl_text=(f'{pnl:+.2f}%' if pnl is not None else 'н/д')
    phase=max([0]+[i for i,hit in enumerate(hits,1) if hit])
    next_i=next((i for i,hit in enumerate(hits,1) if not hit),None)
    target=(f"🎯 TP{next_i}: {fmt(s.get(f'tp{next_i}'))}" if next_i else '🎯 Все цели')
    achieved=(f'TP{phase} ✅ · ' if phase else '')
    stop=s.get('tracking_stop') if current and _safe_num(s.get('tracking_stop'),0)>0 else s.get('stop_loss')
    expires=_parse_iso(s.get('expires_at'))
    if expires is None: ttl='срок н/д'
    elif expires.timestamp()*1000<=now:ttl='срок истёк; проверяем закрытие'
    else:
        mins=math.ceil((expires.timestamp()*1000-now)/60000)
        ttl=f'{mins//60}ч {mins%60}м'
    if q and q['fresh']: price=f"Цена {fmt(q['price'])}"
    elif q: price=f"Цена устарела ({_age_display(q['age_sec'])})"
    else: price='Цена н/д'
    muted=' · 🔕' if s.get('muted') else ''
    if s.get('delivery_uncertain'):muted+=' · доставка не подтверждена'
    return (f"{marker} <b>#{symbol} {direction} · {pnl_text}</b>{muted}\n"
            f"{achieved}{target} | 🛑 {fmt(stop)}\n"
            f"Вход {fmt(entry)} · {price} · ⏳ {ttl}\n\n")


def _valid_row(s):
    return isinstance(s, dict) and 'rows_affected' not in s


def _signal_page_query(chat_id, mode, page):
    """One bounded SELECT with a window count, avoiding duplicated sent rows."""
    is_history=mode in ('h','r')
    size=HISTORY_PAGE_SIZE if is_history else ACTIVE_PAGE_SIZE
    filters=["a.is_active=0 AND a.closed_at IS NOT NULL" if is_history else "a.is_active=1"]
    params=[chat_id,chat_id] # muted and uncertain delivery projections
    if mode!='a':
        filters.append("EXISTS (SELECT 1 FROM sent_signals s WHERE s.signal_id=a.id AND s.user_id=?)")
        params.append(chat_id)
    if mode=='h':
        filters.append("COALESCE(a.engine_version,0)=?")
        params.append(ENGINE_VERSION)
    elif mode=='r':
        filters.append("COALESCE(a.engine_version,0)<>?")
        params.append(ENGINE_VERSION)
    order="a.closed_at DESC,a.id DESC" if is_history else "a.created_at DESC,a.id DESC"
    fields=("a.id,a.symbol,a.direction,a.entry,a.stop_loss,a.tp1,a.tp2,a.tp3,"
            "a.created_at,a.expires_at,a.strategy,a.confidence,a.leverage,"
            "a.hit_tp1,a.hit_tp2,a.hit_tp3,a.tracking_stop,a.last_market_price,a.last_processed_ms,a.realized_pnl,"
            "a.result,a.pnl_pct,a.close_price,a.closed_at,a.lifecycle_version,a.engine_version")
    sql=(f"SELECT {fields},COUNT(*) OVER() AS total,"
         "EXISTS (SELECT 1 FROM muted_signals m WHERE m.signal_id=a.id AND m.user_id=?) AS muted, "
         "EXISTS (SELECT 1 FROM sent_signals r WHERE r.signal_id=a.id AND r.user_id=? AND r.delivery_state='uncertain') AS delivery_uncertain "
         "FROM active_signals a WHERE "+" AND ".join(filters)+f" ORDER BY {order} LIMIT ? OFFSET ?")
    return db_all(sql,tuple(params+[size,page*size]),strict=True)


def _fmt_history_row(s):
    result=signal_result_label(s.get('result'),s)
    pnl=_safe_num(s.get('pnl_pct'))
    emoji='🟢' if pnl is not None and pnl>1e-8 else '🔴' if pnl is not None and pnl<-1e-8 else '⚪'
    pnl_label=f'{pnl:+.2f}%' if pnl is not None else 'н/д'
    d='ЛОНГ' if s.get('direction')=='LONG' else 'ШОРТ' if s.get('direction')=='SHORT' else '?'
    symbol=html.escape(str(s.get('symbol') or '?')[:35])
    sid=html.escape(str(s.get('id') or '?'))
    dt=_parse_iso(s.get('closed_at'))
    date=dt.astimezone(MSK_TZ).strftime('%d.%m.%Y %H:%M МСК') if dt else 'время н/д'
    eng=s.get('engine_version')
    exchange='BYBIT' if eng==159 else 'BINANCE' if eng==158 else 'АРХИВ'
    return (f"{emoji} <b>#{symbol}</b> {d} · {result} · <b>{pnl_label}</b>\n"
            f"   ID {sid} | {exchange} | {date}\n\n")


def signal_list_keyboard(mode,page,total,size):
    nav=[]
    if page:
        nav.append({'text':'‹ Назад','callback_data':f'tc_list:{mode}:{page-1}'})
    if (page+1)*size<total:
        nav.append({'text':'Далее ›','callback_data':f'tc_list:{mode}:{page+1}'})
    keys=[nav] if nav else []
    keys.append([{'text':'🔄 Обновить','callback_data':f'tc_list:{mode}:{page}'}])
    if mode in ('h','r'):
        other='r' if mode=='h' else 'h'
        keys.append([{'text':'📂 Архив предыдущих версий' if other=='r' else f'📜 История {EXCHANGE_NAME}',
                      'callback_data':f'tc_list:{other}:0'}])
    else:
        if mode=='a':
            keys.append([{'text':'📋 Мои сигналы','callback_data':'tc_list:m:0'}])
        keys.append([{'text':'📜 История','callback_data':'tc_list:h:0'}])
    return {'inline_keyboard':keys}


def cmd_signal_list(chat_id,mode,page=0):
    if mode not in ('a','m','h','r'):
        return
    prem=is_premium(chat_id)
    # Recheck the existing membership rule on every callback (cached premium status).
    if mode=='a' and not (prem or chat_id in ADMIN_IDS):
        tg_send(chat_id,'📊 Все сигналы доступны Premium. Показываю только ваши сигналы.')
        mode='m'
    page=max(0,min(99999,int(page)))
    is_history=mode in ('h','r')
    size=HISTORY_PAGE_SIZE if is_history else ACTIVE_PAGE_SIZE
    try:
        rows=_signal_page_query(chat_id,mode,page)
        if any(not _valid_row(r) or 'total' not in r for r in rows):
            raise RuntimeError('invalid signal page response')
        if not rows and page:
            # Records may have closed while the user was paging.
            page=0
            rows=_signal_page_query(chat_id,mode,page)
        if any(not _valid_row(r) or 'total' not in r for r in rows):
            raise RuntimeError('invalid signal page response')
        total=int(rows[0]['total']) if rows else 0
        titles={'a':'📊 АКТИВНЫЕ','m':'📋 МОИ АКТИВНЫЕ','h':f'📜 ИСТОРИЯ {EXCHANGE_NAME}',
                'r':'📂 АРХИВ ПРЕДЫДУЩИХ ВЕРСИЙ'}
        msg=f'<b>{titles[mode]} ({total})</b>\n'
        if total>size:msg+=f'Страница {page+1}/{(total+size-1)//size}\n'
        msg+='\n'
        now=int(time.time()*1000)
        if not rows:
            msg+='История пуста.' if is_history else 'Нет активных сигналов.'
        for row in rows:
            msg+=_fmt_history_row(row) if is_history else _fmt_active_row(row,now_ms=now)
        if not is_history and rows:
            msg+='Модельный PnL до расходов.'
            if any(row.get('muted') for row in rows):
                msg+=' 🔕 — без уведомлений.'
        # Rows are bounded at the SQL level, not silently discarded after formatting.
        tg_send(chat_id,msg,signal_list_keyboard(mode,page,total,size))
    except Exception as e:
        log_error('signal_list',e)
        tg_send(chat_id,'⚠️ Не удалось загрузить список: ошибка базы или данных. Это не означает, что сигналы закрыты.',
                signal_list_keyboard(mode,page,0,size))


def cmd_active(chat_id,page=0):
    cmd_signal_list(chat_id,'a',page)


def cmd_my_signals(chat_id,page=0):
    cmd_signal_list(chat_id,'m',page)


def cmd_history(chat_id,page=0,archive=False):
    cmd_signal_list(chat_id,'r' if archive else 'h',page)



def _stats_values(rows):
    vals=[_safe_num(r.get('pnl_pct')) for r in rows]
    vals=[v for v in vals if v is not None]
    wins=sum(v>1e-8 for v in vals)
    losses=sum(v< -1e-8 for v in vals)
    neutral=len(vals)-wins-losses
    expired=sum(r.get('result')=='expired' and _safe_num(r.get('pnl_pct')) is not None for r in rows)
    return wins,losses,neutral,expired,len(vals),wins/len(vals)*100 if vals else 0,sum(vals)


def _stats_rows(since, version=None):
    sql=("SELECT id,symbol,direction,result,pnl_pct,strategy,confidence,closed_at,release_version,score_features FROM signal_history "
         "WHERE closed_at>=? AND lifecycle_version=154 AND engine_version=? AND pnl_pct IS NOT NULL")
    params=[since.isoformat(),ENGINE_VERSION]
    if version=='legacy':
        sql+=" AND release_version IS NULL"
    elif version:
        sql+=" AND release_version=?"
        params.append(version)
    return db_all(sql,tuple(params),strict=True)


def _stats_line(rows):
    w,l,n,e,total,wr,pnl=_stats_values(rows)
    vals=[v for r in rows if (v:=_safe_num(r.get('pnl_pct'))) is not None]
    gp=sum(v for v in vals if v>1e-8)
    gl=-sum(v for v in vals if v< -1e-8)
    pf=f'{gp/gl:.2f}' if gl else ('∞ (без убытков)' if gp else 'н/д')
    avg=f'{pnl/total:+.2f}%' if total else 'н/д'
    return f'N={total} | W/L/BE={w}/{l}/{n} | WR={wr:.1f}% | Σ {pnl:+.2f}% | сред. {avg} | PF {pf} | TTL {e}' if total else 'N=0 | н/д'


def _group_stats(rows,key):
    groups={}
    for r in rows:
        groups.setdefault(str(key(r)),[]).append(r)
    return '\n'.join(f'{html.escape(name)}: {_stats_line(group)}' for name,group in sorted(groups.items())) or 'Нет закрытых наблюдений.'


def _version_label(row):
    return row.get('release_version') or 'до v15.9.4 (точная версия не записана)'

def _stats_text(rows,label):
    w,l,n,e,total,wr,pnl = _stats_values(rows)
    ratio = f'{wr:.1f}%' if total else 'н/д'
    return (f"📊 <b>{label} (engine {ENGINE_VERSION}, {EXCHANGE_NAME})</b>\n\n"
            f"Закрыто: {total} | TP/SL/TTL\n"
            f"🟢 Прибыльных: {w} | 🔴 Убыточных: {l} | ⚪ Нулевых: {n}\n"
            f"⏰ Из них TTL: {e}\n"
            f"Win Rate: <b>{ratio}</b>\n"
            f"Сумма модельных PnL: <b>{pnl:+.2f}%</b>\n"
            "<i>Движение цены с частичными TP, до расходов; не доходность депозита.</i>")


def cmd_stats(chat_id):
    prem = is_premium(chat_id)
    try:
        rows = _stats_rows(msk_now()-timedelta(days=30))
        msg = _stats_text(rows,'СТАТИСТИКА ЗА 30 ДНЕЙ')
    except Exception:
        msg = '⚠️ База статистики недоступна.'
    tg_send(chat_id,msg+f"\nСегодня: {free_used_today(chat_id)}/{'∞' if prem else FREE_SIGNALS_PER_DAY}",main_menu(prem))


def cmd_stats_today(chat_id):
    prem = is_premium(chat_id)
    try:
        msg = _stats_text(_stats_rows(msk_now().replace(hour=0,minute=0,second=0,microsecond=0)),'СЕГОДНЯ')
    except Exception:
        msg = '⚠️ База статистики недоступна.'
    tg_send(chat_id,msg,main_menu(prem))

def cmd_symbol(chat_id, arg):
    sym = arg.strip().upper()
    if not sym:
        tg_send(chat_id, "❌ Формат: /symbol BTCUSDT", main_menu(True))
        return
    k15 = kline_ws.get_klines(sym, '15m', 100)
    if not k15:
        tg_send(chat_id, f"❌ Нет данных для {sym}", main_menu(True))
        return
    df = cvd_live_frame(sym,'15m',klines_to_df(k15))
    price = float(df['close'].iloc[-1])
    r = rsi(df['close']).iloc[-1]
    atr_v = atr(df['high'], df['low'], df['close']).iloc[-1]
    atr_pct = atr_v / price * 100
    cvd_status = cvd_direction(df, 'LONG', lookback=10)
    funding = fetch_funding(sym)
    oi_change = candidate_oi(sym,request=True)
    profile = get_profile_name(sym)
    trend = detect_trend(df['close'])
    d24 = fetch_24h(sym)
    vol_24h = d24['volume']
    change_24h = d24['change']
    msg = (f"📊 <b>{sym}</b> ({profile})\n"
           f"───────────────────────\n"
           f"💰 Цена: <b>{ChartGenerator._fmt(price,sym)}</b>\n"
           f"📈 24ч: <b>{change_24h:+.2f}%</b>\n"
           f"📊 Объём 24ч: ${vol_24h:,.0f}\n"
           f"📉 Тренд: <b>{trend}</b>\n\n"
           f"<b>Индикаторы:</b>\n"
           f"  RSI(15m): <b>{r:.1f}</b>\n"
           f"  ATR(15m): <b>{atr_pct:.2f}%</b>\n"
           f"  CVD: <b>{'н/д (история/объём)' if cvd_status=='unavailable' else cvd_status}</b>\n")
    if funding is not None:
        msg += f"  Funding: <b>{funding:+.4f}%</b>\n"
    else:
        msg += "  Funding: <i>н/д</i>\n"
    if oi_change is not None:
        msg += f"  OI 5m: <b>{oi_change:+.2f}%</b>\n"
    else:
        msg += "  OI 5m: <i>н/д</i>\n"
    tg_send(chat_id, msg[:3900], main_menu(True))


def cmd_market(chat_id):
    msg = "🌍 <b>ОБЗОР РЫНКА</b>\n"
    msg += "───────────────────────\n"
    k_btc = kline_ws.get_klines('BTCUSDT', '1h', 50)
    k_btc_15 = kline_ws.get_klines('BTCUSDT', '15m', 50)
    if k_btc:
        df_btc = klines_to_df(k_btc)
        price = float(df_btc['close'].iloc[-1])
        trend = detect_trend(df_btc['close'])
        r = rsi(df_btc['close']).iloc[-1]
        msg += f"<b>BTC:</b> {ChartGenerator._fmt(price,'BTCUSDT')} | {trend} | RSI {r:.0f}\n"
        f_btc = fetch_funding('BTCUSDT')
        if f_btc is not None:
            msg += f"  Funding: {f_btc:+.4f}%\n"
        oi = candidate_oi('BTCUSDT',request=True)
        if oi is not None:
            msg += f"  OI 5m: {oi:+.2f}%\n"
    k_eth = kline_ws.get_klines('ETHUSDT', '1h', 50)
    if k_eth:
        df_eth = klines_to_df(k_eth)
        price = float(df_eth['close'].iloc[-1])
        trend = detect_trend(df_eth['close'])
        r = rsi(df_eth['close']).iloc[-1]
        msg += f"\n<b>ETH:</b> {ChartGenerator._fmt(price,'ETHUSDT')} | {trend} | RSI {r:.0f}\n"
    k1h = kline_ws.get_klines('BTCUSDT', '1h', 50)
    k4h = kline_ws.get_klines('BTCUSDT', '4h', 50)
    if k1h and k4h:
        df1h_btc = klines_to_df(k1h)
        df15_btc = klines_to_df(k_btc_15) if k_btc_15 else None
        regime = market_regime(df1h_btc, klines_to_df(k4h), df15_btc)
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
    msg += "<b>Глобальные:</b>\n"
    msg += f"  Signal Score: {live_score_label()}\n"
    msg += f"  MIN_RR: 1:{MIN_RR}\n"
    msg += f"  MODEL_MARGIN_LOSS_CAP (без комиссий): {MAX_MODEL_MARGIN_LOSS_PCT}%\n"
    msg += f"  SIGNAL_TTL: {SIGNAL_TTL_HOURS}ч\n"
    msg += f"  NIGHT: {NIGHT_START_HOUR}:00-{NIGHT_END_HOUR}:00 МСК\n"
    msg += f"  FREE_SIGNALS/DAY: {FREE_SIGNALS_PER_DAY}\n\n"
    msg += "<b>Профили:</b>\n"
    for name, prof in [('SCALP', PROFILE_SCALP), ('MAJOR', PROFILE_MAJOR),
                       ('ALT', PROFILE_ALT), ('MEME', PROFILE_MEME)]:
        msg += (f"  <b>{name}:</b>\n"
                f"    volume: ${prof['min_volume_24h']:,}\n"
                f"    risk: {prof['min_risk_pct']}-{prof['max_risk_pct']}%\n"
                f"    rr: 1:{prof['min_rr']}\n"
                f"    vol_surge: {prof['min_volume_surge']}x\n"
                f"    impulse: {prof['min_candle_impulse']}%\n"
                f"    мин. балл: {prof['min_confidence']}/100\n"
                f"    ttl: {prof['ttl_hours']}ч\n"
                f"    lev_max: {prof['leverage_max']}x\n")
    msg += "\n<b>Rate limiter:</b>\n"
    msg += f"  MAX_WEIGHT: {rate_limiter.MAX_WEIGHT}\n"
    msg += f"  SAFE_MARGIN: {rate_limiter.SAFE_MARGIN}\n"
    msg += f"  INTERVAL: {rate_limiter.MIN_INTERVAL_BASE}с\n\n"
    msg += "<b>Динамические настройки:</b>\n"
    with _dynamic_settings_lock:
        msg += f"  min_conf_override: {_dynamic_settings['min_confidence_override']}\n"
        msg += f"  TTL фиксирован: {SIGNAL_TTL_HOURS}ч (новые сигналы)\n"
        msg += f"  min_rr_override: {_dynamic_settings['min_rr_override']}\n"
        msg += f"  min_volume_override: {_dynamic_settings['min_volume_override']}\n"
        msg += f"  disabled_strategies: {', '.join(_dynamic_settings['disabled_strategies']) or 'нет'}\n"
        msg += f"  disabled_symbols: {len(_dynamic_settings['disabled_symbols'])} шт\n"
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
            f"• По закрытию свечей 24/7\n"
            f"• Резервный поиск событий: 60с",
            main_menu(True))


def ticker_coverage(symbols):
    selected=set(symbols)
    now=time.time()
    with _tickers_lock:
        rows=[_tickers_24h_cache['data'].get(sym,{}) for sym in selected]
    ages=[now-r['event_ts'] for r in rows if r.get('source')=='ws' and r.get('event_ts') is not None]
    explicit=sum(r.get('source')=='ws' and 0<=now-r.get('price_ts',r.get('event_ts',0))<=WS_MAX_PRICE_AGE_SEC for r in rows)
    context=sum(ticker_context_snapshot(sym) is not None for sym in selected)
    return dict(total=len(selected),price=sum(-5<=a<=WS_MAX_PRICE_AGE_SEC for a in ages),
                volume=sum(-5<=a<=TICKER_WS_MAX_AGE for a in ages),explicit_price=explicit,confirmed_context=context)


def cmd_ticker_debug(chat_id):
    if chat_id not in ADMIN_IDS:
        return
    data=_fresh_tickers()
    with _feed_lock:
        h=dict(_feed_health)
    now=time.time()
    age=lambda stamp:f'{max(0,int(now-stamp))}с' if stamp else 'н/д'
    cov=ticker_coverage(scan_universe())
    msg=(f"🔍 <b>TICKER DEBUG v{APP_VERSION} / {EXCHANGE_NAME}</b>\n"
         f"WS-пакеты ≤{WS_MAX_PRICE_AGE_SEC}с: {cov['price']}/{cov['total']} | ≤{TICKER_WS_MAX_AGE}с: {cov['volume']}/{cov['total']}\n"
         f"Явная цена: {cov['explicit_price']}/{cov['total']} | подтверждённый контекст: {cov['confirmed_context']}/{cov['total']}\n"
         f"Соединения с ACK: {h.get('connections',int(h['connected']))}\n"
         f"WS: {'ON' if h['connected'] else 'OFF'} | общая активность {age(h.get('last_message'))}\n"
         f"Последний принятый тикер: {age(h.get('last_ticker'))} | funding: {age(h.get('last_funding'))}\n"
         f"Тикеров WS в кэше (до {TICKER_WS_MAX_AGE}с): {sum(r['source']=='ws' for r in data.values())}\n"
         f"REST-резерв: {sum(r['source']=='rest' for r in data.values())}\n"
         f"Переподключений: {h['reconnects']}\n"
         f"REST blocked: {rate_limiter.is_globally_blocked()}\n")
    if EXCHANGE=='bybit':
        msg+='Группы тикеров (пакет / принятая котировка):\n'
        for i,row in enumerate(bybit_ticker_ws.diagnostics(),1):
            if not row['symbols']:continue
            local=ticker_coverage(row['symbols'])
            event=row.get('last_event')
            delta=f' | время биржи {now-event:+.1f}с' if event is not None else ''
            msg+=(f"{i}: {'ACK' if row['ack'] else 'ожидание'} · {local['price']}/{local['total']} ≤15с · "
                  f"{age(row['last_raw'])} / {age(row['last_valid'])}{delta}\n")
    for sym in ('BTCUSDT','ETHUSDT','SOLUSDT'):
        r=data.get(sym)
        msg+=(f"{sym}: ${r['volume']:,.0f} ({r['source']})\n" if r else f"{sym}: данных нет\n")
    tg_send(chat_id,msg,main_menu(True))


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
           f"💰 Цена: <b>{ChartGenerator._fmt(price,sym)}</b>\n\n"
           f"<b>Ключевые уровни:</b>\n"
           f"  POC: <b>{ChartGenerator._fmt(vp['poc'],sym)}</b>\n"
           f"  VAH: <b>{ChartGenerator._fmt(vp['vah'],sym)}</b>\n"
           f"  VAL: <b>{ChartGenerator._fmt(vp['val'],sym)}</b>\n\n")
    if vp['hvn']:
        msg += "<b>HVN (высокий объём):</b>\n"
        for lvl in vp['hvn']:
            msg += f"  • {ChartGenerator._fmt(lvl,sym)}\n"
    if vp['lvn']:
        msg += "<b>LVN (низкий объём):</b>\n"
        for lvl in vp['lvn']:
            msg += f"  • {ChartGenerator._fmt(lvl,sym)}\n"
    tg_send(chat_id, msg[:3900], main_menu(True))


def cmd_liquidity(chat_id,arg=''):
    if chat_id not in ADMIN_IDS:return
    if not _liquidity_enabled():
        tg_send(chat_id,'💧 Liquidity Guard выключен или биржа не Bybit.',main_menu(True));return
    sym=arg.strip().upper()
    if not sym:
        with bybit_entry_book._lock:syms=list(bybit_entry_book._symbols)
        ready=sum(bool((bybit_entry_book.depth_view(x) or {}).get('warm')) for x in syms)
        with _liquidity_lock:
            decisions=list(_liquidity_decisions.items())[-5:]
        lines=[f'💧 <b>КОНТРОЛЬ ЛИКВИДНОСТИ · v{APP_VERSION}</b>',
               f'Стакан (200 уровней): готово {ready}/{len(syms)} · до {ENTRY_BOOK_MAX_SYMBOLS} пар',
               'Нет активных подписок на стакан; они включаются для ТВХ и ручного наблюдения.' if not syms else 'Наблюдение активных пар.',
               'Режим: '+('обязательная глубина' if LIQUIDITY_REQUIRE_DEPTH else 'резервный расчёт по структурным уровням'),
               '/liquidity LINKUSDT — наблюдать стакан и ликвидации.']
        for k,(stamp,reason,plan) in decisions:
            lines.append(f'{html.escape(k)}: {html.escape(reason)} · {max(0,int(time.time())-stamp)}с назад')
        tg_send(chat_id,'\n'.join(lines),main_menu(True));return
    valid,known=verified_exchange_symbols()
    if not re.fullmatch(r'[A-Z0-9]{2,30}USDT',sym) or not known or sym not in valid:
        tg_send(chat_id,'Неизвестная или неподтверждённая торговая пара Bybit.',main_menu(True));return
    with _liquidity_lock:
        _liquidity_manual[sym]=int(time.time()*1000)+120000
        while len(_liquidity_manual)>ENTRY_BOOK_MAX_SYMBOLS:_liquidity_manual.pop(next(iter(_liquidity_manual)))
        latest=_liquidity_decisions.get(sym)
    view=bybit_entry_book.depth_view(sym)
    liq=bybit_entry_book.liquidation_view(sym)
    lines=[f'💧 <b>{sym} · ЛИКВИДНОСТЬ BYBIT</b>',bybit_entry_book.diagnostics(sym)]
    if not view or not view['warm']:
        lines.append('Стакан: ждём свежие 200 уровней. Запрошено наблюдение на 2м (приоритет у ТВХ). Повторите через 20с.')
    else:
        lines.append(f'Заявки на покупку: {view["bid_low"]:.8g}–{view["bid_high"]:.8g}')
        lines.append(f'Заявки на продажу: {view["ask_low"]:.8g}–{view["ask_high"]:.8g}')
        lines.append('Устойчивые видимые стены (≥3с):')
        for w in sorted(view['walls'],key=lambda x:-x['usd'])[:8]:
            side='🟢 ПОКУПКА' if w['side']=='bid' else '🔴 ПРОДАЖА'
            lines.append(f'{side} {w["low"]:.8g}–{w["high"]:.8g} · {w["usd"]:,.0f} USDT')
        if not view['walls']:lines.append('Нет по текущему порогу в видимой глубине.')
    if liq is not None:
        lines.append(f'Наблюдалось за последние 5м в текущей подписке: {liq["count"]} ликв. | ЛОНГИ ≈{liq["long_usd"]:,.0f} USDT | ШОРТЫ ≈{liq["short_usd"]:,.0f} USDT')
    else:lines.append('Фактические ликвидации: нет подтверждённой подписки.')
    if latest:
        stamp,reason,plan=latest
        lines.append(f'Последняя проверка {max(0,int(time.time())-stamp)}с назад: {html.escape(reason)}')
        if plan.get('new_stop') is not None:
            lines.append(f'Стоп {plan["base_stop"]:.8g} → {plan["new_stop"]:.8g}')
    lines.append('Заявки могут исчезать; ликвидации — уже произошедшие (оценка по цене банкротства). Не карта будущих ликвидаций.')
    tg_send(chat_id,'\n'.join(lines)[:3900],main_menu(True))


def cmd_liq(chat_id, arg):
    if EXCHANGE=='bybit':return cmd_liquidity(chat_id,arg)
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
           f"Наблюдаемый объём: <b>${stats['total_usd']:,.0f}</b>\n"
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
                f"✅ Расчётное плечо по профилю и дистанции стопа\n\n"
                f"Подключить: {SUPPORT_USERNAME}",
                {'inline_keyboard': [[
                    {'text': '💎 ПОДКЛЮЧИТЬ',
                     'url': f'https://t.me/{SUPPORT_USERNAME.replace("@", "")}'}
                ]]})


def cmd_help(chat_id):
    prem = is_premium(chat_id)
    tg_send(chat_id,
        "<b>❓ ПОМОЩЬ | TRADE CENTER</b>\n\n"
        "<b>🚀 Как получить сигнал</b>\n"
        "• СИГНАЛ — ручной поиск подходящей сделки.\n"
        "• АВТОСИГНАЛЫ — автоматическая рассылка, которую можно включить или отключить.\n"
        "Сигнал придёт только при подтверждённом входе. Нет сигнала — нет подходящей сделки, данных или цены входа.\n\n"
        "<b>🎯 Как читать сигнал</b>\n"
        "• LONG / SHORT — направление: рост / падение.\n"
        "• ТВХ — цена входа; SL — стоп-лосс.\n"
        "• TP1 / TP2 / TP3 — цели: 40% / 35% / 25% позиции.\n"
        "Для новых сигналов: после TP1 стоп без изменений, после TP2 стоп остатка на ТВХ со следующей минутной свечи. "
        f"Новые сигналы действуют до {SIGNAL_TTL_HOURS}ч.\n"
        "• R:R — отношение расчётной прибыли к риску; Score — оценка качества, не вероятность.\n\n"
        "<b>📲 Остальные разделы</b>\n"
        "• МОИ СИГНАЛЫ — полученные активные сигналы.\n"
        "• ИСТОРИЯ — результаты закрытых сигналов.\n"
        "• СТАТИСТИКА / СЕГОДНЯ — результаты за 30 дней / текущий день.\n"
        "• НОВОСТИ — включить или отключить важную новость дня.\n"
        "• /winrate — отчёт за вчера; /winrate_settings, /winrate_on, /winrate_off — настройки.\n"
        "• РЕФЕРАЛЫ — ссылка, приглашения и бонусы.\n"
        "• ПРЕМИУМ — условия подписки; О НАС — о проекте.\n\n"
        "<b>💎 Тарифы</b>\n"
        f"Free: до {FREE_SIGNALS_PER_DAY} сигналов в день, без новых сигналов с {NIGHT_START_HOUR:02d}:00 до {NIGHT_END_HOUR:02d}:00 МСК.\n"
        "Premium: без дневной квоты, круглосуточное получение при наличии сетапов и список всех активных сигналов.\n\n"
        "<i>Бот не открывает сделки за вас. Плечо расчётное, результаты модельные, до расходов.</i>\n"
        f"💬 Поддержка: {html.escape(SUPPORT_USERNAME)}",
        main_menu(prem))


# ==================== ADMIN ====================
def score_keyboard():
    with _dynamic_settings_lock:
        selected=_dynamic_settings['live_score_override']
    def button(n):
        return {'text':f'{"✅ " if selected==n else ""}{n}', 'callback_data':f'tc_score:{n}'}
    return {'inline_keyboard':[[button(70),button(75),button(80)],
                               [button(85),button(90),button(95)],
                               [{'text':'Авто (по умолчанию)','callback_data':'tc_score:reset'}],
                               [{'text':'👥 Последние 30 пользователей','callback_data':'tc_users:0'},
                                {'text':'📤 Рассылка','callback_data':'tc_delivery'}],
                               [{'text':'⚙️ Стратегии','callback_data':'tc_strategies'},
                                {'text':'🧪 Shadow','callback_data':'tc_shadow'}],
                               [{'text':'📊 Конфирмы','callback_data':'tc_confirms'},
                                {'text':'📈 Версии','callback_data':'tc_versions'}],
                               [{'text':'🎛 Quality','callback_data':'tc_quality'},
                                {'text':'📊 Quality stats','callback_data':'tc_qstats'}]]}


def cmd_set_score(chat_id,arg=''):
    if chat_id not in ADMIN_IDS:
        return
    val=arg.strip().lower()
    if not val:
        tg_send(chat_id,f'🎯 Минимальный Signal Score: <b>{live_score_label()}</b>\nВыбери порог или /set_score 83.',score_keyboard())
        return
    if val=='reset':
        n=None
    elif re.fullmatch(r'[0-9]{2}',val) and 70<=int(val)<=95:
        n=int(val)
    else:
        tg_send(chat_id,'❌ /set_score 70–95 или /set_score reset',score_keyboard())
        return
    try:
        ok=set_live_score_override(n)
    except Exception as e:
        log_error('set_score',e)
        ok=False
    if not ok:
        tg_send(chat_id,'⚠️ Не удалось сохранить настройку; текущий порог не изменён.',score_keyboard())
        return
    tg_send(chat_id,f'✅ Минимальный Signal Score: <b>{live_score_label()}</b>\nНовые сигналы проверяются перед анализом и отправкой. Действующие сигналы не изменены.',score_keyboard())


def cmd_admin(chat_id):
    if chat_id not in ADMIN_IDS:
        return
    users = _count(db_one('SELECT COUNT(*) AS c FROM users'), 'c')
    premium = _count(db_one(
        "SELECT COUNT(*) AS c FROM users WHERE julianday(premium_until) > julianday(?)",
        (msk_now().isoformat(),)), 'c')
    active = _count(db_one(
        'SELECT COUNT(*) AS c FROM active_signals WHERE is_active=1'), 'c')
    wins = _count(db_one(
        "SELECT COUNT(*) AS c FROM signal_history "
        "WHERE lifecycle_version=154 AND engine_version=? AND pnl_pct>0.00000001",(ENGINE_VERSION,)), 'c')
    losses = _count(db_one(
        "SELECT COUNT(*) AS c FROM signal_history WHERE lifecycle_version=154 AND engine_version=? AND pnl_pct< -0.00000001",(ENGINE_VERSION,)), 'c')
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
            f"📊 Монет в базе: <b>{len(get_symbols())}</b> | /coverage\n"
            f"💧 Liq WS: {liq_status}\n"
            f"🎯 Signal Score: <b>{live_score_label()}</b> | /set_score\n"
            f"🎛 Quality: <b>{quality_profile()}</b> | /quality\n" 
            f"👥 /lastusers — последние 30 | /delivery — рассылка\n"
            f"⏳ TTL {SIGNAL_TTL_HOURS}ч | /active | /close_delivery\n\n"
            f"<b>📜 Основные:</b>\n"
            f"/errors /diag /coins /addcoin /delcoin\n"
            f"/broadcast /broadcast_premium\n"
            f"/give /giveuser /revoke /revokeuser /refinfo\n\n"
            f"<b>🆕 v15.8:</b>\n"
            f"/ticker_debug — диагностика ticker/24hr\n/radar [MAGMAUSDT] — радар импульсов, новости, охват\n/adaptive /candidates /coverage — движок, журнал и охват\n/directions — анализ стратегий · /direction_stats — сравнение\n/selection — TOP-1 и отказы · /selection24 — проверка журнала\n/pending — ожидание ТВХ; /early — ранние пампы/дампы; /early_stats — их статистика\n\n"
            f"<b>🆕 v15.2:</b>\n"
            f"/set_score /set_conf /set_ttl /set_rr /set_min_vol\n"
            f"/strategies /strategy NAME live|shadow|off\n"
            f"/strategy_score NAME 70–95|reset\n/tf_score /tf_stats — Score и статистика по ТФ\n/meme_stats — статистика разворотов мемов\n"
            f"/quality /quality_min /quality_strategy /quality_stats /balanced_stats\n" 
            f"/shadow_stats /confirm_stats /versions\n"
            f"/toggle_strategy /toggle_symbol\n"
            f"/regime /setups /test_strategy /barriers /entry_recovery /reset_overrides\n\n"
            f"<b>🆕 v15:</b>\n"
            f"/vp SYMBOL /liq SYMBOL /liquidity [SYMBOL]\n\n"
            f"<b>🆕 v14:</b>\n"
            f"/symbol /market /filters /interval\n\n"
            f"<b>🆕 v13:</b>\n"
            f"/cvd SYMBOL 5m /cvd_status /atr_check /rsi /weight /rejects /scan_now\n\n"
            f"<b>🆕 v12:</b>\n"
            f"/status /users /signal_stats /quality_audit /quality_paths /core /top /bancheck /force_scan\n"
            f"/delete_signal /reload_symbols /clear_cache /profile /calibrate",
            score_keyboard())


def cmd_set_conf(chat_id, arg):
    if chat_id not in ADMIN_IDS:
        return
    val = arg.strip()
    if val.lower() in ('reset', 'none', 'off'):
        with _dynamic_settings_lock:
            _dynamic_settings['min_confidence_override'] = None
        if not persist_dynamic_settings():
            tg_send(chat_id, "⚠️ Настройка применена в памяти, но не сохранена в БД.")
        tg_send(chat_id, "✅ min_confidence override сброшен", main_menu(True))
        return
    try:
        n = float(val)
        if not (30 <= n <= 95):
            raise ValueError
    except ValueError:
        tg_send(chat_id, "❌ Формат: /set_conf 65 (число 30-95) или /set_conf reset",
                main_menu(True))
        return
    with _dynamic_settings_lock:
        _dynamic_settings['min_confidence_override'] = n
    if not persist_dynamic_settings():
        tg_send(chat_id, "⚠️ Настройка применена в памяти, но не сохранена в БД.")
    tg_send(chat_id, f"✅ min_confidence override = <b>{n}</b>\n"
                     f"<i>Авто-порог профилей. Для точного live-порога используй /set_score. Сейчас: {live_score_label()}.</i>", main_menu(True))


def cmd_set_ttl(chat_id, arg):
    if chat_id not in ADMIN_IDS:
        return
    tg_send(chat_id, f"⏳ Срок новых сигналов фиксирован: <b>{SIGNAL_TTL_HOURS}ч</b>. "
            "TP3 и стоп закрывают сигнал раньше. Старые сигналы сохраняют исходный срок.",main_menu(True))


def cmd_set_rr(chat_id, arg):
    if chat_id not in ADMIN_IDS:
        return
    val = arg.strip()
    if val.lower() in ('reset', 'none', 'off'):
        with _dynamic_settings_lock:
            _dynamic_settings['min_rr_override'] = None
        if not persist_dynamic_settings():
            tg_send(chat_id, "⚠️ Настройка применена в памяти, но не сохранена в БД.")
        tg_send(chat_id, "✅ min_rr override сброшен", main_menu(True))
        return
    try:
        n = float(val)
        if not (0.5 <= n <= 10.0):
            raise ValueError
    except ValueError:
        tg_send(chat_id, "❌ Формат: /set_rr 1.5 (0.5-10) или /set_rr reset",
                main_menu(True))
        return
    with _dynamic_settings_lock:
        _dynamic_settings['min_rr_override'] = n
    if not persist_dynamic_settings():
        tg_send(chat_id, "⚠️ Настройка применена в памяти, но не сохранена в БД.")
    tg_send(chat_id, f"✅ min_rr override = <b>1:{n}</b>", main_menu(True))


def cmd_set_min_vol(chat_id, arg):
    if chat_id not in ADMIN_IDS:
        return
    val = arg.strip()
    if val.lower() in ('reset', 'none', 'off'):
        with _dynamic_settings_lock:
            _dynamic_settings['min_volume_override'] = None
        if not persist_dynamic_settings():
            tg_send(chat_id, "⚠️ Настройка применена в памяти, но не сохранена в БД.")
        tg_send(chat_id, "✅ min_volume override сброшен", main_menu(True))
        return
    try:
        n = int(float(val))
        if n < 0:
            raise ValueError
    except ValueError:
        tg_send(chat_id, "❌ Формат: /set_min_vol 500000 или /set_min_vol reset",
                main_menu(True))
        return
    with _dynamic_settings_lock:
        _dynamic_settings['min_volume_override'] = n
    if not persist_dynamic_settings():
        tg_send(chat_id, "⚠️ Настройка применена в памяти, но не сохранена в БД.")
    tg_send(chat_id, f"✅ min_volume override = <b>${n:,}</b>", main_menu(True))


def strategy_keyboard():
    icons={'live':'🟢','shadow':'🟡','off':'🔴'}
    buttons=[[{'text':f'{icons[strategy_mode(s)]} {s}', 'callback_data':f'tc_strategy:{s}'} for s in names]
             for names in [list(STRATEGY_TF)[i:i+2] for i in range(0,len(STRATEGY_TF),2)]]
    buttons.append([{'text':'🎯 Score по ТФ','callback_data':'tc_tfscore'},{'text':'📊 Статистика ТФ','callback_data':'tc_tfstats'}])
    return {'inline_keyboard':buttons}


def cmd_strategies(chat_id):
    if chat_id not in ADMIN_IDS:
        return
    with _dynamic_settings_lock:
        scores=dict(_dynamic_settings['strategy_scores'])
    msg='⚙️ <b>СТРАТЕГИИ</b>\n'
    for name in STRATEGY_TF:
        mode=strategy_mode(name)
        msg+=f"\n{ {'live':'🟢','shadow':'🟡','off':'🔴'}[mode] } {name} · {STRATEGY_TF[name]} | Score: {scores.get(name,'общий')} | {quality_profile(name)}"
    msg+='\n\nLIVE — рассылка; SHADOW — только модель; OFF — не анализировать. Порог стратегии не ниже общего. Выбери стратегию.'
    tg_send(chat_id,msg,strategy_keyboard())


def cmd_strategy(chat_id,arg=''):
    if chat_id not in ADMIN_IDS:
        return
    parts=arg.lower().split()
    if not parts:
        return cmd_strategies(chat_id)
    name=parts[0]
    if name not in STRATEGY_TF or len(parts)>2 or (len(parts)==2 and parts[1] not in ('live','shadow','off')):
        tg_send(chat_id,'❌ /strategy NAME live|shadow|off',strategy_keyboard())
        return
    if len(parts)==2:
        try:
            ok=set_strategy_control(name,mode=parts[1])
        except Exception as e:
            log_error('strategy_control',e)
            ok=False
        if not ok:
            tg_send(chat_id,'⚠️ Настройка не сохранена. Режим не изменён.')
            return
        if parts[1] != strategy_mode(name):
            tg_send(chat_id,'⚠️ Режим сохранён, но сейчас ограничен SHADOW_TRACKING_ENABLED / SIGNAL_SHADOW_ONLY.')
    mode=strategy_mode(name)
    with _dynamic_settings_lock:
        score=_dynamic_settings['strategy_scores'].get(name)
    buttons=[[{'text':f"{'✅ ' if mode==m else ''}{m.upper()}",'callback_data':f'tc_strategy:{name}:{m}'}
              for m in ('live','shadow','off')]]
    for values in ((70,75,80),(85,90,95)):
        buttons.append([{'text':f"{'✅ ' if score==v else ''}{v}",'callback_data':f'tc_strscore:{name}:{v}'} for v in values])
    buttons.append([{'text':'🎛 Quality стратегии','callback_data':f'tc_qstr:{name}'}])
    buttons.append([{'text':'🧭 Анализ направления','callback_data':f'tc_dir:{name}'}])
    buttons.append([{'text':'Общий Score','callback_data':f'tc_strscore:{name}:reset'},
                    {'text':'Назад','callback_data':'tc_strategies'}])
    tg_send(chat_id,f"⚙️ <b>{name}</b> · {STRATEGY_TF[name]}\nРежим: {mode.upper()}\nДоп. порог: {score if score is not None else 'общий'}"
            f"\nОбщий порог: {live_score_label()}\nQuality: {quality_profile(name)}\nДействует максимум из общего, стратегии и ТФ."
            "\nLIVE ТФ: "+"/".join(sorted(LIVE_SIGNAL_TFS,key=INTERVAL_MS.get))+". Shadow: "+("ON" if SHADOW_TRACKING_ENABLED else "OFF")+"; активные сигналы не изменяются.",
            {'inline_keyboard':buttons})


def tf_score_keyboard():
    with _dynamic_settings_lock:
        scores=dict(_dynamic_settings.get('tf_scores',{}))
    return {'inline_keyboard':[[{'text':f"{tf}: {scores.get(tf,'общий')}",'callback_data':f'tc_tfscore:{tf}'} for tf in ('5m','15m')],
                               [{'text':f"{tf}: {scores.get(tf,'общий')}",'callback_data':f'tc_tfscore:{tf}'} for tf in ('1h','4h')],
                               [{'text':'📊 Статистика ТФ','callback_data':'tc_tfstats'}],
                               [{'text':'⚙️ Стратегии','callback_data':'tc_strategies'}]]}


def cmd_tf_score(chat_id,arg=''):
    if chat_id not in ADMIN_IDS:
        return
    parts=arg.lower().split()
    if not parts:
        with _dynamic_settings_lock:
            scores=dict(_dynamic_settings.get('tf_scores',{}))
        tg_send(chat_id,'🎯 <b>Score по ТФ</b>\nОбщий: '+live_score_label()+'\n'+
                '\n'.join(f"{tf}: {scores.get(tf,'общий')}" for tf in ('5m','15m','1h','4h'))+
                '\nДействует максимум из общего, стратегии и ТФ. /tf_score 1h 80',tf_score_keyboard())
        return
    tf=parts[0]
    if tf not in ('5m','15m','1h','4h') or len(parts)>2:
        tg_send(chat_id,'Формат: /tf_score 1h 70–95|reset',tf_score_keyboard())
        return
    if len(parts)==1:
        with _dynamic_settings_lock:
            current=_dynamic_settings.get('tf_scores',{}).get(tf)
        buttons=[[{'text':f"{'✅ ' if current==n else ''}{n}",'callback_data':f'tc_tfscore:{tf}:{n}'}
                  for n in group] for group in ((70,75,80),(85,90,95))]
        buttons.append([{'text':'Общий','callback_data':f'tc_tfscore:{tf}:reset'},{'text':'Назад','callback_data':'tc_tfscore'}])
        tg_send(chat_id,f'🎯 Порог {tf}: {current if current is not None else "общий"}',{'inline_keyboard':buttons})
        return
    val=parts[1]
    if val!='reset' and not (re.fullmatch(r'[0-9]{2}',val) and 70<=int(val)<=95):
        tg_send(chat_id,'Формат: /tf_score 1h 70–95|reset',tf_score_keyboard())
        return
    try:
        ok=set_tf_score(tf,None if val=='reset' else int(val))
    except Exception as e:
        log_error('tf_score',e)
        ok=False
    if not ok:
        tg_send(chat_id,'⚠️ Порог не сохранён; прежняя настройка оставлена.',tf_score_keyboard())
        return
    cmd_tf_score(chat_id,tf)


def cmd_strategy_score(chat_id,arg=''):
    if chat_id not in ADMIN_IDS:
        return
    parts=arg.lower().split()
    if len(parts)!=2 or parts[0] not in STRATEGY_TF or not (parts[1]=='reset' or re.fullmatch(r'[0-9]{2}',parts[1]) and 70<=int(parts[1])<=95):
        tg_send(chat_id,'❌ /strategy_score NAME 70–95 или /strategy_score NAME reset',strategy_keyboard())
        return
    name,value=parts
    try:
        ok=set_strategy_control(name,score=None if value=='reset' else int(value),change_score=True)
    except Exception as e:
        log_error('strategy_score',e)
        ok=False
    if not ok:
        tg_send(chat_id,'⚠️ Настройка не сохранена. Порог не изменён.')
        return
    cmd_strategy(chat_id,name)


def quality_keyboard(strategy=None):
    current=quality_profile(strategy)
    buttons=[]
    for i in range(0,len(QUALITY_PROFILES),2):
        buttons.append([{'text':('✅ ' if x==current else '')+x,
                         'callback_data':f'tc_qstr:{strategy}:{x}' if strategy else f'tc_qmode:{x}'}
                        for x in QUALITY_PROFILES[i:i+2]])
    if strategy:
        buttons.append([{'text':'Общий профиль','callback_data':f'tc_qstr:{strategy}:reset'},
                        {'text':'Назад','callback_data':f'tc_strategy:{strategy}'}])
    else:
        buttons.append([{'text':'Все: baseline','callback_data':'tc_qmode:baseline_all'},
                        {'text':'Все: adaptive','callback_data':'tc_qmode:adaptive_all'}])
        buttons.append([{'text':'Все: combined','callback_data':'tc_qmode:combined_all'}])
        buttons.append([{'text':('✅ ' if quality_minimum()==i else '')+str(i)+' конф.',
                         'callback_data':f'tc_qmin:{i}'} for i in range(1,5)])
        buttons.append([{'text':'📊 Отчёт','callback_data':'tc_qstats'},
                        {'text':'🧪 Balanced SHADOW','callback_data':'tc_balanced_stats'}])
        buttons.append([{'text':'⚙️ Стратегии','callback_data':'tc_strategies'}])
    return {'inline_keyboard':buttons}


def cmd_quality(chat_id,arg=''):
    if chat_id not in ADMIN_IDS:return
    arg=arg.strip().lower()
    if arg:
        if arg in ('balanced','balanced_all'):
            tg_send(chat_id,'🧪 balanced только в SHADOW, включён в сравнение автоматически. /balanced_stats',quality_keyboard());return
        profile=arg[:-4] if arg in ('baseline_all','combined_all','adaptive_all') else arg
        try:
            ok=set_quality_control(profile,clear_all=arg in ('baseline_all','combined_all','adaptive_all'))
        except Exception as e:
            log_error('quality_control',e);ok=False
        if not ok:
            tg_send(chat_id,'⚠️ Профиль не изменён. Выбери вариант кнопками.',quality_keyboard());return
    with _dynamic_settings_lock:
        overrides=dict(_dynamic_settings.get('strategy_quality',{}))
    text=f'🎛 <b>QUALITY</b>\nОбщий: <b>{quality_profile()}</b> | Индив. настроек: {len(overrides)}\n'
    text+='\n'.join(f'{name}: {profile}' for name,profile in sorted(overrides.items()))
    text+='\n\nbaseline — исходный движок; strategy_score — новые веса; combined — все фильтры и новые веса; combined_no_cvd — то же без CVD.'
    text+='\ntrend / cvd / oi / retest / fakeout / space — один фильтр с исходным Score. Ретест и защита пробоя применяются только к пробойным стратегиям.'
    text+=f'\nadaptive — +1 балл за каждый применимый подтверждённый конфирм, минимум {quality_minimum()}. Отсутствие данных не даёт баллов.\nВсе профили экспериментальные. Нет данных OI/CVD — строгий фильтр не проходит. Уже открытые сигналы не изменяются.'
    text+='\n🧪 balanced — только сравнительный SHADOW: два разных конфирма и направление. /balanced_stats'
    tg_send(chat_id,text,quality_keyboard())


def cmd_quality_min(chat_id,arg=''):
    if chat_id not in ADMIN_IDS:return
    arg=arg.strip()
    if arg:
        try:ok=arg in ('1','2','3','4') and set_quality_minimum(int(arg))
        except Exception as e:
            log_error('quality_min',e);ok=False
        if not ok:
            tg_send(chat_id,'⚠️ Формат: /quality_min 1–4. Настройка не изменена.',quality_keyboard());return
    cmd_quality(chat_id)


def cmd_quality_strategy(chat_id,arg=''):
    if chat_id not in ADMIN_IDS:return
    parts=arg.lower().split()
    if len(parts) not in (1,2) or parts[0] not in STRATEGY_TF:
        tg_send(chat_id,'Формат: /quality_strategy NAME [PROFILE|reset]',strategy_keyboard());return
    name=parts[0]
    if len(parts)==2:
        try:ok=set_quality_control(parts[1],strategy=name)
        except Exception as e:
            log_error('quality_strategy',e);ok=False
        if not ok:
            tg_send(chat_id,'⚠️ Профиль стратегии не изменён.',quality_keyboard(name));return
    tg_send(chat_id,f'🎛 <b>{name}</b>\nQuality: {quality_profile(name)} | общий: {quality_profile()}\nИзменяется только фильтрация новых сигналов.',
            quality_keyboard(name))


def cmd_toggle_strategy(chat_id,arg):
    if chat_id not in ADMIN_IDS:
        return
    name=arg.strip().lower()
    if not name:
        return cmd_strategies(chat_id)
    if name not in STRATEGY_TF:
        tg_send(chat_id,'❌ Неизвестная стратегия.',strategy_keyboard())
        return
    mode='live' if strategy_mode(name)=='off' else 'off'
    cmd_strategy(chat_id,f'{name} {mode}')

def cmd_toggle_symbol(chat_id, arg):
    if chat_id not in ADMIN_IDS:
        return
    sym = arg.strip().upper()
    if not sym:
        with _dynamic_settings_lock:
            n = len(_dynamic_settings['disabled_symbols'])
        tg_send(chat_id, f"🔴 Отключено монет: <b>{n}</b>\n"
                         f"<i>/toggle_symbol SYMBOL</i>", main_menu(True))
        return
    with _dynamic_settings_lock:
        if sym in _dynamic_settings['disabled_symbols']:
            _dynamic_settings['disabled_symbols'].discard(sym)
            status = '🟢 ON'
        else:
            _dynamic_settings['disabled_symbols'].add(sym)
            status = '🔴 OFF'
    if not persist_dynamic_settings():
        tg_send(chat_id, "⚠️ Настройка применена в памяти, но не сохранена в БД.")
    tg_send(chat_id, f"✅ {sym} → <b>{status}</b>", main_menu(True))


def cmd_regime(chat_id, arg):
    if chat_id not in ADMIN_IDS:
        return
    sym = arg.strip().upper()
    if not sym:
        tg_send(chat_id, "❌ Формат: /regime BTCUSDT", main_menu(True))
        return
    k1h = kline_ws.get_klines(sym, '1h', 50)
    k4h = kline_ws.get_klines(sym, '4h', 50)
    k15 = kline_ws.get_klines(sym, '15m', 50)
    if not k15:
        tg_send(chat_id, f"❌ Нет данных для {sym}", main_menu(True))
        return
    df15 = klines_to_df(k15)
    df1h = klines_to_df(k1h) if k1h else pd.DataFrame()
    df4h = klines_to_df(k4h) if k4h else pd.DataFrame()
    regime = market_regime(df1h, df4h, df15, klines_to_df(kline_ws.get_klines(sym,'5m',50)))
    try:
        a = adx(df15['high'], df15['low'], df15['close']).iloc[-1]
    except Exception:
        a = 0
    if pd.isna(a):
        a = 0
    t1 = detect_trend(df1h['close']) if not df1h.empty else 'НЕТ ДАННЫХ'
    t15 = detect_trend(df15['close'])
    msg = (f"📊 <b>{sym} REGIME</b>\n"
           f"───────────────────────\n"
           f"Regime: <b>{regime}</b>\n"
           f"ADX(15m): <b>{a:.1f}</b>\n"
           f"Тренд 4h: <b>{(market_tf_state(df4h) or {}).get('trend','НЕТ ДАННЫХ')}</b>\n"
           f"Тренд 1h: <b>{t1}</b>\n"
           f"Тренд 15m: <b>{t15}</b>\n"
           f"1h свечей: {len(df1h)}\n"
           f"4h свечей: {len(df4h)}\n"
           f"15m свечей: {len(df15)}\n\n"
           f"<i>Режим определяет какие стратегии запускаются</i>")
    tg_send(chat_id, msg, main_menu(True))


def cmd_adaptive(chat_id):
    if chat_id not in ADMIN_IDS:
        return
    pending,dropped=candle_events.status()
    with _journal_lock:
        journal=len(_journal)
        lost=_journal_dropped
        flushed=_journal_flushed
    with _broadcast_pending_lock:
        broadcasts=len(_broadcast_pending)
    tg_send(chat_id,
        f"⚙️ <b>ADAPTIVE ENGINE {ENGINE_VERSION} / {EXCHANGE_NAME}</b>\n"
        f"Стратегий: {sum(is_strategy_enabled(x) for x in STRATEGY_TF)}/{len(STRATEGY_TF)}\n"
        f"Shadow: {'ON' if SHADOW_TRACKING_ENABLED else 'OFF'}\n"
        f"LIVE ТФ: {'/'.join(sorted(LIVE_SIGNAL_TFS,key=INTERVAL_MS.get))}\n"
        f"Новые LIVE: {sum(is_strategy_live(s) for s in NEW_STRATEGIES)}/{len(NEW_STRATEGIES)}\n"
        f"Классы: S 85+, A 75+, B 65–74.9\n"
        f"Минимум для рассылки: {live_score_label()}\n"
        f"События: {pending}, вытеснено: {dropped}\n"
        f"Очередь рассылки: {broadcasts}\n"
        f"Журнал: {journal}, сохранено: {flushed}, потеряно: {lost}\n"
        f"Балл — не вероятность. /candidates — статистика кандидатов.",
        main_menu(True))


def cmd_selection(chat_id):
    if chat_id not in ADMIN_IDS:
        return
    status=selection_status()
    last=status['last']
    lines=['🎯 <b>TOP-1 LIVE</b>',
           f"Один сетап на закрытие 5m • конкурс {SELECTION_COLLECT_SEC}с",
           f"LIVE: {'/'.join(sorted(LIVE_SIGNAL_TFS,key=INTERVAL_MS.get))} | workers={SCAN_WORKERS} | партия={EVENT_BATCH}",
           f"Последняя партия: {scan_stats.get('elapsed_sec',0):.2f}с | просрочено: {candle_events.expired} | переполнение: {candle_events.status()[1]}",
           "Рассылка на ТВХ: не более 1 авто за 5m",
           f"Кандидатов в конкурсе: {status['pending']}",
           f"Ожидают ТВХ: {smart_status()['pending']}",
           f"Ожидают пробоя: {len(barrier_watch_rows())} · /barrier_watch · /pending_history"]
    if last:
        lines.append('Последнее окно: '+datetime.fromtimestamp(last['stamp']/1000,MSK_TZ).strftime('%d.%m %H:%M МСК'))
        lines.append(f"Кандидаты: {last['candidates']} | ранжировано: {last['ranked']}")
        lines.append(f"Результат: {html.escape(str(last.get('reason','—')))}")
        if last.get('winner'):
            lines.append(f"Победитель: #{html.escape(last['winner'])} {last['direction']} / {html.escape(last['strategy'])}")
            lines.append(f"Score {last['score']:.1f} | R:R {last['rr']:.2f} | Rank {last['rank']:.2f}")
            if last.get('planned_entry') is not None:
                lines.append(f"План ТВХ: {float(last['planned_entry']):.8g} · {html.escape(str(last.get('plan_route','—')))}")
            lines.append(f"История: N={last['historical_n']} текущих + {last.get('historical_previous_n',0)} прежних | сглаженный net R {last['historical_shrunk_r']:+.3f} | {last['historical_scope']}")
            if 'history_adjustment' in last:lines.append(f"Поправка истории: {last['history_adjustment']:+.2f} | направление R {last.get('side_shrunk_r',0):+.3f}")
            if 'regime_n' in last:lines.append(f"Контекст: N={last['regime_n']} + {last.get('regime_previous_n',0)} прежних")
            if 'tf_n' in last:lines.append(f"Тот же ТФ: N={last['tf_n']} + {last.get('tf_previous_n',0)} прежних")
            if 'same_side_setups' in last:lines.append(f"Сетапы одной стороны: {last['same_side_setups']} (не суммируются) · конфликты {last.get('conflict_symbols',0)}")
            lines.append(f"Доставлено пользователям: {last.get('sent',0)}")
    if status['counts']:
        lines.append('С начала запуска:')
        lines.extend(f"• {html.escape(k)}: {v}" for k,v in sorted(status['counts'].items(),key=lambda x:-x[1])[:15])
    with _broadcast_pending_lock:
        recent=list(reversed(_gate_rejections))
    if recent:
        lines.append('\n<b>Последние отказы до конкурса · МСК</b>')
        for item in recent:
            if sum(len(line)+1 for line in lines)+len(item)>3550:break
            lines.append(item)
    lines.append('Проверка по журналу за 24ч · /selection24')
    lines.append('Rank — эвристика, не вероятность. Модель расходов 0.16%, не фактические комиссии.')
    tg_send(chat_id,'\n'.join(lines),main_menu(True))


def _report_page(arg):
    arg=str(arg).strip() or '1'
    return int(arg) if arg.isascii() and arg.isdigit() and len(arg)<=5 and int(arg)>0 else None


def _gate_evidence(f):
    flags=f.get('quality_flags') or {}
    flow={'aligned':'по сигналу','neutral':'нейтральный','unavailable':'нет данных',
          'against':'против'}.get(f.get('cvd'),'н/д')
    period=f"{f['cvd_lookback']}×{f['cvd_tf']}" if f.get('cvd_tf') and f.get('cvd_lookback') else ''
    trends=[]
    for tf in ('15m','1h','4h'):
        key='trend_'+tf
        if key in flags:
            trends.append(tf+{'БЫЧИЙ':'↑','МЕДВЕЖИЙ':'↓','НЕЙТРАЛЬНО':'→'}.get(flags[key],'?'))
    return f"{' '.join(trends) or 'тренд н/д'} · CVD {period} {flow}".replace('CVD  ','CVD ')


def _remember_gate_rejection(sig,why,plan_debug=None):
    # Diagnostics must never alter the candidate or interfere with a scan.
    try:
        f=sig.get('features') or {}
        flags=f.get('quality_flags') or {}
        detail=_gate_evidence(f)
        d=f.get('direction_check')
        if isinstance(d,dict):
            detail+=f" · {d.get('mode')} / {d.get('reason')}"
            if why=='direction_missing' and d.get('individual')=='ok':detail+=' · individual прошёл'
            if why.startswith('dir_') and _safe_num(d.get('level')) is not None:
                detail+=f" · уровень {float(d['level']):.7g}"
        if why=='space_missing':
            room=_safe_num(flags.get('clearance_pct'))
            need=_safe_num(flags.get('minimum_space_pct'))
            if room is not None and need is not None:
                detail=f'От исходного входа {room:.2f}% · минимум {need:.2f}%'
        attempts=(plan_debug or {}).get('attempts',[])
        if attempts:
            parts=[]
            for a in attempts[:3]:
                p=_safe_num(a.get('entry'))
                parts.append(f"{a['route']} {p:.8g}: {a['reason']}" if p is not None else f"{a['route']}: {a['reason']}")
            detail+='\nТВХ: '+'; '.join(parts)
        score=_safe_num(sig.get('confidence'))
        label=f" · {score:.1f}" if score is not None else ''
        line=(f"{msk_now():%H:%M:%S} {sig['symbol']} {sig['direction']} · {sig['strategy']} "
              f"{sig.get('_tf','')}{label}\n{why} · {detail}")
        with _broadcast_pending_lock:
            _gate_rejections.append(html.escape(line))
    except Exception as exc:
        log_error('gate_report',exc)


def _journal_gate(row):
    # Replay only the deterministic pre-plan check. No candle body, clock,
    # scan source, TOP-1 ranking or delivery status can be inferred here.
    try:
        f=json.loads(row.get('features') or '{}')
        flags=f.get('quality_flags')
        expected_cvd={'aligned':True,'neutral':False,'against':False,'unavailable':None}
        if (row['strategy'] not in STRATEGY_TF or not isinstance(flags,dict)
                or not {'adaptive_trend','cvd','breakout_applicable'}<=flags.keys()
                or f.get('cvd') not in expected_cvd
                or (flags['adaptive_trend'] is not None and type(flags['adaptive_trend']) is not bool)
                or type(flags['breakout_applicable']) is not bool
                or flags['breakout_applicable']!=(row['strategy'] in QUALITY_BREAKOUT)
                or flags['cvd'] is not expected_cvd[f['cvd']]):
            return 'incomplete',None
        if flags['breakout_applicable'] and (not all(type(flags.get(k)) is bool for k in ('retest','fakeout'))
                or not {'trend_15m','trend_1h'}<=flags.keys() and 'trend_4h' not in flags):
            return 'incomplete',None
        sig=dict(symbol=row['symbol'],strategy=row['strategy'],direction=row['direction'],
                 status=row['status'],entry=row['entry'],stop_loss=row['stop_loss'],
                 take_profit1=row['tp1'],take_profit2=row['tp2'],take_profit3=row['tp3'],features=f)
        if not validate_signal_levels(sig):return 'incomplete',None
        if 'direction_check' in f:
            sig['decision_ms']=int(row['bar_ts'])+INTERVAL_MS[STRATEGY_TF[row['strategy']]]
        return selection_gate(sig,planning=True,historical=True) or 'ok',f['cvd']
    except (AttributeError,KeyError,TypeError,ValueError,OverflowError,RecursionError):
        return 'incomplete',None


def cmd_selection24(chat_id,arg=''):
    if chat_id not in ADMIN_IDS:return
    page=_report_page(arg)
    if not page:
        tg_send(chat_id,'Укажите номер страницы, например /selection24 2',main_menu(True))
        return
    size=150
    try:
        now=msk_now()
        rows=db_all(f"""SELECT symbol,strategy,direction,status,entry,stop_loss,tp1,tp2,tp3,features,bar_ts
            FROM {JOURNAL_TABLE} WHERE observed_at>=? AND observed_at<=? AND status='eligible' AND reason='passed'
            ORDER BY observed_at DESC, symbol,strategy,direction,bar_ts DESC LIMIT ? OFFSET ?""",
            ((now-timedelta(days=1)).isoformat(),now.isoformat(),size+1,(page-1)*size),strict=True)
        if not rows:
            tg_send(chat_id,'В журнале за 24ч нет записей eligible/passed на этой странице.',main_menu(True))
            return
        more=len(rows)>size
        rows=rows[:size]
        buckets={}
        reasons={}
        flow_counts={'unavailable':0,'neutral':0}
        for row in rows:
            result,flow=_journal_gate(row)
            name=row['strategy'] if row.get('strategy') in STRATEGY_TF else 'архив'
            stats=buckets.setdefault(name,[0,0,0,0])
            stats[{'ok':0,'direction_missing':1,'incomplete':3}.get(result,2)]+=1
            if result=='direction_missing' and flow in flow_counts:flow_counts[flow]+=1
            reasons[result]=reasons.get(result,0)+1
        lines=[f'🔍 <b>Проверка по журналу за 24ч · стр. {page}</b>',
               f'Записей eligible / passed на странице · {len(rows)}. Возможны ручные проверки.',
               'До расчёта ТВХ, с режимом из снимка. Для старых записей действует прежний фильтр. Реальные отказы в /selection.',
               '', 'Прошли / нет направления / другой отказ / неполные данные']
        for name,stats in sorted(buckets.items(),key=lambda kv:(-sum(kv[1]),kv[0])):
            lines.append(html.escape(name)+' · '+' / '.join(map(str,stats)))
        lines.extend(['','По странице · '+', '.join(f'{html.escape(k)} {n}' for k,n in sorted(reasons.items()))])
        if reasons.get('direction_missing'):
            lines.append(f"При direction_missing · CVD недоступен {flow_counts['unavailable']}, нейтрален {flow_counts['neutral']}")
        lines.append('Эта проверка не восстанавливает план входа, конкурс и рассылку.')
        if more:lines.append(f'Следующая страница /selection24 {page+1}')
        tg_send(chat_id,'\n'.join(lines),main_menu(True))
    except Exception as exc:
        log_error('selection24',exc)
        tg_send(chat_id,'⚠️ Не удалось прочитать журнал для /selection24.',main_menu(True))


def cmd_candidates(chat_id,arg=''):
    if chat_id not in ADMIN_IDS:return
    page=_report_page(arg)
    if not page:
        tg_send(chat_id,'Укажите номер страницы, например /candidates 2',main_menu(True))
        return
    try:
        now=msk_now()
        rows=db_all(f"""SELECT strategy,status,tier,reason,COUNT(*) AS n
            FROM {JOURNAL_TABLE} WHERE observed_at>=? AND observed_at<=?
            GROUP BY strategy,status,tier,reason ORDER BY n DESC,strategy,status,tier,reason""",
            ((now-timedelta(days=1)).isoformat(),now.isoformat()),strict=True)
        if not rows:
            tg_send(chat_id,'📋 За последние 24ч в журнале нет записей.',main_menu(True))
            return
        total=passed=shadow=0
        pages=[[]]
        length=0
        for r in rows:
            n=int(r['n'])
            total+=n
            if r['status']=='eligible' and r['reason']=='passed':passed+=n
            if r['reason']=='shadow_strategy':shadow+=n
            line=html.escape(f"{r['strategy']} | {r['status']} {r['tier']} | {r['reason']} · {n}")
            if pages[-1] and (length+len(line)+1>3150 or len(pages[-1])>=36):
                pages.append([])
                length=0
            pages[-1].append(line)
            length+=len(line)+1
        if page>len(pages):
            tg_send(chat_id,f'Страниц всего {len(pages)}. Начало /candidates',main_menu(True))
            return
        lines=[f'📋 <b>КАНДИДАТЫ · 24ч · стр. {page}/{len(pages)}</b>',
               f'Во всём журнале за 24ч · {total} записей, passed {passed}, shadow_strategy {shadow}.',
               'passed означает прохождение базовых фильтров. Проверка перед TOP-1 в /selection24.',
               '']+pages[page-1]
        if page<len(pages):lines.append(f'\nСледующая страница /candidates {page+1}')
        tg_send(chat_id,'\n'.join(lines),main_menu(True))
    except Exception as e:
        log_error('cmd_candidates',e)
        tg_send(chat_id,'⚠️ Журнал временно недоступен.',main_menu(True))


def cmd_setups(chat_id):
    if chat_id not in ADMIN_IDS:return
    stats=scanner.setup_summary()
    lines=['🔎 <b>СЕТАПЫ · 15 минут</b>', 'Уникальные монета × стратегия × закрытие. Повторы заменяют прошлый результат.','Проверки / сетапы / базовый допуск (до TOP-1).',f'Score: {live_score_label()}','']
    for name,tf in STRATEGY_TF.items():
        row=stats.get(name,{})
        attempted=sum(v for (stage,reason),v in row.items() if stage not in ('skipped',))
        formed=sum(v for (stage,reason),v in row.items() if stage not in ('skipped','no_setup','error'))
        passed=sum(v for (stage,reason),v in row.items() if stage=='eligible')
        failures=sorted(((v,k[1]) for k,v in row.items() if k[0]!='eligible'),reverse=True)[:2]
        detail=', '.join(f'{html.escape(k)}:{v}' for v,k in failures)
        lines.append(f'{name} {tf} {strategy_mode(name).upper()}: {attempted}/{formed}/{passed}'+(f' · {detail}' if detail else ''))
    lines.append('TOP-1/ТВХ: /selection · /pending. Разбор одной монеты: /test_strategy BTCUSDT')
    tg_send(chat_id,'\n'.join(lines)[:3900],main_menu(True))


def cmd_signal_debug(chat_id,arg):
    if chat_id not in ADMIN_IDS:return
    symbol=arg.strip().upper()
    if not re.fullmatch(r'[A-Z0-9]{2,26}USDT',symbol):
        tg_send(chat_id,'Формат: /signal_debug SOLUSDT',main_menu(True));return
    try:
        row=db_one("SELECT id,symbol,strategy,direction,entry,stop_loss,tp1,tp2,tp3,created_at,result,pnl_pct,confidence,release_version,score_features FROM active_signals WHERE symbol=? ORDER BY id DESC LIMIT 1",(symbol,),strict=True)
        if not row:
            tg_send(chat_id,'Нет созданного сигнала по этой монете.',main_menu(True));return
        f=json.loads(row.get('score_features') or '{}')
        core=f.get('core_v17') or {}
        eq=f.get('entry_quality') or {};cost=eq.get('cost') or {};br=eq.get('breakout') or {};news=f.get('public_news') or {}
        fmt=lambda x,n=3: (f'{float(x):.{n}f}' if _safe_num(x) is not None else 'н/д')
        esc=lambda x:html.escape(str(x if x is not None else 'н/д'))
        lines=[f"🔬 <b>#{symbol} · сигнал {row['id']}</b>",
               f"{esc(row['strategy'])} {esc(row['direction'])} · {esc(row['release_version'])} · Score {fmt(row['confidence'],1)}",
               f"Создан: {esc(row['created_at'])} | итог {esc(row['result'])} · {fmt(row['pnl_pct'],3)}%",
               f"ТВХ {fmt(row['entry'],8)} | SL {fmt(row['stop_loss'],8)}",
               f"TP1/2/3: {fmt(row['tp1'],8)} / {fmt(row['tp2'],8)} / {fmt(row['tp3'],8)}",
               f"Режим {esc(eq.get('regime'))} · ATR {fmt(eq.get('atr'),8)} · SL/ATR {fmt(eq.get('risk_atr'),2)}",
               f"Модель расходов {fmt(cost.get('cost_pct'))}% | net R:R {fmt(cost.get('net_rr'),2)}",
               f"CVD {esc(f.get('cvd'))} · OI {fmt(f.get('oi_change'))}%",
               f"Пробой: уровень {fmt(br.get('level'),8)} · объём {fmt(br.get('break_volume_ratio'),2)}× / подтверждение {fmt(br.get('confirm_volume_ratio'),2)}×",
               f"Закрепление {fmt(br.get('confirm_margin_ref'),2)} TR · CVD3/10 {esc(br.get('cvd3'))}/{esc(br.get('cvd10'))}",
               f"Entry guard: {esc(eq.get('mode'))} · {esc(', '.join(eq.get('reasons',[])) or 'нет зарегистрированных причин')}",
               f"News: {esc(news.get('state'))} | {esc(news.get('matches'))} совп. | риск {esc(news.get('risks'))}"]
        for item in news.get('items',[])[:2]:
            lines.append(f"{esc(item.get('source'))}: {esc(item.get('title'))}")
        geometry=f.get('exit_geometry') or {}
        if geometry:
            meters=geometry.get('final_metrics') or {}
            lines.append(f"Структура: swing {fmt(geometry.get('swing'),8)} · SL/ATR {fmt(meters.get('risk_atr'),2)} · TP1/R {fmt(meters.get('tp1_r'),2)}")
            lines.append(f"Исходные цели: {esc('/'.join(geometry.get('target_source') or []))} · net R:R {fmt(meters.get('net_rr'),2)}")
        if f.get('entry_recovery'):
            r=f['entry_recovery'];lines.append(f"Альт. ТВХ: {fmt(r.get('original_entry'),8)} → {fmt(r.get('planned_entry'),8)} · {esc(r.get('route'))}")
        if core.get('version')==CORE_VERSION:
            lines.insert(2,'Core: '+esc(core.get('family'))+' · '+esc(core.get('regime'))+' · HTF '+str(core.get('htf_known')))
            lines.insert(3,'Баллы: '+', '.join(f'{esc(k)} {fmt(v,1)}/{core.get("weights",{}).get(k,"—")}' for k,v in (core.get('points') or {}).items()))
            lines.insert(4,'v16.6 сравнительный Score: '+fmt(f.get('legacy_score_1660'),1))
        if not eq:lines.append('Старая версия: новых снимков нет; не реконструируются.')
        tg_send(chat_id,'\n'.join(lines)[:3850],main_menu(True))
    except Exception as exc:
        log_error('signal_debug',exc)
        tg_send(chat_id,'Не удалось получить снимок сигнала.',main_menu(True))


def barrier_debug_line(features):
    d=features.get('exit_barrier_debug') if isinstance(features,dict) else None
    if not isinstance(d,dict):return 'нет снимка уровней'
    def fmt(x):
        val=_safe_num(x)
        return f'{val:.4f}R' if val is not None else 'нет уровня'
    return (f"{d.get('mode','—')} · уровни {d.get('significant_count',0)}/{d.get('raw_count',0)}"
            f" · место {fmt(d.get('raw_space_r'))} → {fmt(d.get('kept_space_r'))}"
            f" · нужно {fmt(d.get('required_tp1_r'))}"
            f" · TP1 {fmt(d.get('raw_tp1_r'))} → {fmt(d.get('final_tp1_r',d.get('tp1_after_barrier_r')))}"
            +(f" · барьер {float(d['first_barrier_price']):.8g} ({'/'.join(d.get('first_barrier_tf') or ['н/д'])})" if _safe_num(d.get('first_barrier_price')) is not None else '')
            +(f" · вперёд {d.get('forward_hard',0)}/{d.get('forward_raw',0)} · контекст {fmt(d.get('context_space_r'))}"+
              (f" · {'/'.join(d.get('first_barrier_reason') or [])}" if d.get('first_barrier_reason') else '') if d.get('mode') in STRUCTURAL_BARRIER_MODES else '')+
            (f" · снято старых: {d.get('retired_count',0)}" if d.get('mode')=='lifecycle' else ''))


def recovery_debug_line(features):
    d=features.get('entry_recovery_debug') if isinstance(features,dict) else None
    if not isinstance(d,dict):return ''
    a=d.get('attempts') or []
    return ('ТВХ: '+str(d.get('initial_reason','—'))+' → '+str(d.get('result','—'))+
            (' | '+', '.join(f"{row.get('route')}:{row.get('entry',0):.8g} {row.get('reason')}" for row in a[:ENTRY_RECOVERY_MAX_TRIES]) if a else ' | нет допустимых якорей'))


def cmd_entry_recovery(chat_id):
    if chat_id not in ADMIN_IDS:return
    try:
        rows=db_all(f"SELECT symbol,strategy,direction,timeframe,status,reason,features FROM {JOURNAL_TABLE} WHERE features LIKE ? ORDER BY observed_at DESC LIMIT 10",('%"entry_recovery_debug"%',),strict=True)
        lines=[f'🎯 <b>АЛЬТЕРНАТИВНАЯ ТВХ · {"ON" if ENTRY_RECOVERY_ENABLED else "OFF"}</b>',
               f'До {ENTRY_RECOVERY_MAX_TRIES} цен за сетап. Planned — допуск к конкурсу, не отправленный сигнал.']
        for row in rows:
            try:f=json.loads(row.get('features') or '{}')
            except (TypeError,ValueError):continue
            lines.append(html.escape(f"{row['symbol']} {row['direction']} {row['timeframe']} {row['strategy']} · {row['status']}"))
            lines.append(html.escape(recovery_debug_line(f)))
        if not rows:lines.append('Новых попыток пока нет.')
        tg_send(chat_id,'\n'.join(lines)[:3900],main_menu(True))
    except Exception as exc:
        log_error('entry_recovery',exc)
        tg_send(chat_id,'Не удалось прочитать журнал ТВХ.',main_menu(True))


def report_line_chunks(lines,limit=3500):
    current=[];length=0
    for line in lines:
        if current and length+len(line)+1>limit:
            yield '\n'.join(current);current=[];length=0
        current.append(line);length+=len(line)+1
    if current:yield '\n'.join(current)


def cmd_barrier_watch(chat_id):
    if chat_id not in ADMIN_IDS:return
    now=int(time.time()*1000);rows=barrier_watch_rows(now=now)
    with _barrier_watch_lock:
        recent=list(reversed(_barrier_watch_log))[:12];counts=dict(_barrier_watch_counts)
    lines=[f'🔭 <b>ОЖИДАНИЕ ПРОБОЯ · {"ON" if BARRIER_WATCH_ENABLED else "OFF"}</b>',
           f'В наблюдении: {len(rows)} · не являются сигналами · 5m пробой + ретест']
    for q in sorted(rows,key=lambda a:a['deadline'])[:12]:
        lines.append(html.escape(f"{q['symbol']} {q['side']} · {q['level']:.8g} · {q['strategy']} {q['tf']} · {q['status']} · {max(0,(q['deadline']-now)//60000)}м"))
    if len(rows)>12:lines.append(f'Ещё {len(rows)-12}')
    lines.append('Последние события:')
    for q in recent:
        lines.append(html.escape(datetime.fromtimestamp(q['at']/1000,MSK_TZ).strftime('%H:%M')+f" {q['symbol']} {q['side']} · {q['status']} / {q['reason']}"))
    if counts:lines.append(html.escape(' · '.join(f'{k}: {v}' for k,v in sorted(counts.items(),key=lambda x:-x[1])[:12])))
    for chunk in report_line_chunks(lines):tg_send(chat_id,chunk,main_menu(True))


def cmd_pending_history(chat_id,arg=''):
    if chat_id not in ADMIN_IDS:return
    page=_report_page(arg)
    if not page:tg_send(chat_id,'/pending_history [страница]',main_menu(True));return
    try:
        rows=db_all(f"SELECT symbol,direction,status,reason,origin_ms,owner,delivery_retries FROM {SMART_TABLE} WHERE engine=? AND status<>'waiting' ORDER BY id DESC LIMIT 16 OFFSET ?",(ENGINE_VERSION,(page-1)*15),strict=True)
        lines=[f'📋 <b>ИСТОРИЯ ТВХ · {page}</b>','Включая сохранённые ожидания прошлых версий.']
        for row in rows[:15]:
            tm=datetime.fromtimestamp(int(row['origin_ms'])/1000,MSK_TZ).strftime('%d.%m %H:%M')
            lines.append(html.escape(f"{tm} {row['symbol']} {row['direction']} · {row['status']} · {row['reason'] or '—'} · {'AUTO' if not row['owner'] else 'MANUAL'} · повтор {row['delivery_retries']}"))
        if not rows:lines.append('Нет записей.')
        if len(rows)>15:lines.append(f'Далее: /pending_history {page+1}')
        for chunk in report_line_chunks(lines):tg_send(chat_id,chunk,main_menu(True))
    except Exception as exc:
        log_error('pending_history',exc);tg_send(chat_id,'Журнал ТВХ временно недоступен.',main_menu(True))


def cmd_barriers(chat_id,arg=''):

    if chat_id not in ADMIN_IDS:return
    page=_report_page(arg)
    if not page:
        tg_send(chat_id,'/barriers [страница]',main_menu(True));return
    try:
        rows=db_all(f"SELECT symbol,strategy,direction,timeframe,observed_at,reason,features FROM {JOURNAL_TABLE} WHERE reason LIKE ? ORDER BY observed_at DESC,symbol,strategy,bar_ts DESC LIMIT 6 OFFSET ?",('exit_%',(page-1)*5),strict=True)
        lines=[f'📊 <b>УРОВНИ / TP1 · {EXIT_BARRIER_MODE}</b>','Последние отказы (включая прежние версии); R — расстояние стопа. Режим строки — модель на момент анализа.']
        lines.append(f'Страница {page} · /barriers {page+1}')
        for r in rows[:5]:
            try:feat=json.loads(r.get('features') or '{}')
            except (ValueError,TypeError):feat={}
            observed=_parse_iso(r.get('observed_at'))
            when=observed.astimezone(MSK_TZ).strftime('%H:%M')+' ' if observed else ''
            lines.append(html.escape(f"{when}{r['symbol']} {r['direction']} {r['timeframe']} {r['strategy']} · {r['reason']}"))
            lines.append(html.escape(barrier_debug_line(feat)))
            extra=recovery_debug_line(feat)
            if extra:lines.append(html.escape(extra))
        if not rows:lines.append('Отказов пока нет.')
        if len(rows)>5:lines.append(f'Далее: /barriers {page+1}')
        # Send whole lines without slicing markup or dropping a record.
        for chunk in report_line_chunks(lines):tg_send(chat_id,chunk,main_menu(True))
    except Exception as exc:
        log_error('barriers',exc)
        tg_send(chat_id,'Не удалось прочитать журнал уровней.',main_menu(True))


def cmd_test_strategy(chat_id,arg):
    if chat_id not in ADMIN_IDS:
        return
    sym=arg.strip().upper()
    if not re.fullmatch(r'[A-Z0-9]{2,30}',sym):
        tg_send(chat_id,"Формат: /test_strategy BTCUSDT",main_menu(True))
        return
    bars=[kline_ws.get_klines(sym,tf,150) for tf in ('5m','15m','1h','4h')]
    price=kline_ws.get_analysis_price(sym)
    if not price or not bars[0] or not bars[1]:
        tg_send(chat_id,"Нет свежих котировок или истории.",main_menu(True))
        return
    data=ticker_for(sym)
    if not data:
        tg_send(chat_id,'Нет актуальных данных объёма.',main_menu(True))
        return
    diagnostics={}
    cs=engine.analyze_all(sym,*bars,price,volume24=data['volume'],record=False,diagnostics=diagnostics)
    found={c['strategy']:c for c in cs}
    msg=f"🧪 <b>ТЕСТ {sym}</b> (без отправки)\n"
    msg+="Только свежие закрытия свечей.\n"
    for name in STRATEGY_TF:
        c=found.get(name)
        if c:
            score=f"{c['confidence']:.1f}/100" if c.get('features') else '—'
            report=c.get('features',{}).get('direction_check')
            note=f" · {report['mode']} / {report['effective']}" if report else ''
            msg+=f"{name}: {c['status']} {c['tier']} {score} | {c['reason']}{note}\n"
            if str(c['reason']).startswith('exit_') or c.get('features',{}).get('entry_recovery_debug'):
                msg+='  '+html.escape(barrier_debug_line(c.get('features',{})))+'\n'
                extra=recovery_debug_line(c.get('features',{}))
                if extra:msg+='  '+html.escape(extra)+'\n'
        else:
            _,stage,reason=diagnostics.get(name,(0,'skipped','not_checked'))
            msg+=f"{name}: {html.escape(stage)} / {html.escape(reason)}\n"
    tg_send(chat_id,msg[:3900],main_menu(True))


def cmd_reset_overrides(chat_id):
    if chat_id not in ADMIN_IDS:
        return
    with _dynamic_settings_lock:
        _dynamic_settings['min_confidence_override'] = None
        _dynamic_settings['live_score_override'] = None
        _dynamic_settings['ttl_override'] = None
        _dynamic_settings['min_rr_override'] = None
        _dynamic_settings['min_volume_override'] = None
        _dynamic_settings['disabled_strategies'].clear()
        _dynamic_settings['shadow_strategies']=set(DEFAULT_SHADOW_STRATEGIES)
        _dynamic_settings['live_strategies']=set()
        _dynamic_settings['strategy_scores']={}
        _dynamic_settings['tf_scores']={}
        _dynamic_settings['direction_modes']={}
        _dynamic_settings['quality_profile']=DEFAULT_QUALITY_PROFILE
        _dynamic_settings['strategy_quality']={}
        _dynamic_settings['quality_min_confirmations']=QUALITY_DEFAULT_MIN
        _dynamic_settings['disabled_symbols'].clear()
    if not persist_dynamic_settings():
        tg_send(chat_id, "⚠️ Настройка применена в памяти, но не сохранена в БД.")
    tg_send(chat_id, "✅ Все динамические overrides сброшены", main_menu(True))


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
            f"Мин. балл профиля: {profile['min_confidence']}/100 | live ≥ {required_signal_score(profile):g}\n"
            f"TTL: {profile['ttl_hours']}ч\n"
            f"Макс. плечо: {profile['leverage_max']}x\n"
            f"Funding max: {profile['funding_max']}%",
            main_menu(True))


def cmd_calibrate(chat_id,arg=''):
    if chat_id not in ADMIN_IDS:
        return
    scope=arg.lower().strip()
    if scope not in ('','current','legacy','shadow'):
        tg_send(chat_id,'/calibrate [current|legacy|shadow]',main_menu(True))
        return
    try:
        since=msk_now()-timedelta(days=30)
        rows=_shadow_rows(since) if scope=='shadow' else _stats_rows(since,RELEASE_VERSION if scope=='current' else scope or None)
        buckets={}
        for r in rows:
            score=_safe_num(r.get('confidence'))
            b=int(score//5)*5 if score is not None and 0<=score<=100 else None
            label='н/д' if b is None else '100' if b==100 else f'{b}–&lt;{b+5}'
            buckets.setdefault(label,[]).append(r)
        scope_label={'current':f'v{RELEASE_VERSION}','legacy':'до v15.9.4','shadow':'SHADOW'}.get(scope,'все версии')
        msg=f"📊 <b>КАЛИБРОВКА (30д, engine {ENGINE_VERSION}, {EXCHANGE_NAME}, {scope_label})</b>\n"
        for name,subset in sorted(buckets.items(),key=lambda item:int(item[0].split('–')[0]) if item[0]!='н/д' else 101):
            msg+=f'{name}: {_stats_line(subset)}\n'
        if not buckets: msg+='Нет завершённых наблюдений.\n'
        msg+='\n<i>Балл не вероятность. Малые выборки ненадёжны. PF и PnL до расходов.</i>'
        tg_send(chat_id,msg,main_menu(True))
    except Exception as e:
        log_error('calibrate',e)
        tg_send(chat_id,'⚠️ Не удалось получить калибровку.',main_menu(True))

def cmd_cvd_status(chat_id):
    if chat_id in ADMIN_IDS:
        tg_send(chat_id,cvd_health_text(),main_menu(True))


def cmd_cvd(chat_id, arg):
    if chat_id not in ADMIN_IDS:
        return
    parts=arg.strip().split()
    if not parts or len(parts)>2 or (len(parts)==2 and parts[1] not in ('5m','15m','1h')):
        tg_send(chat_id, "❌ Формат: /cvd BTCUSDT 5m (5m, 15m, 1h)", main_menu(True))
        return
    sym=parts[0].upper()
    if not re.fullmatch(r'[A-Z0-9]{2,30}',sym):
        tg_send(chat_id,"❌ Некорректный символ",main_menu(True))
        return
    tf=parts[1] if len(parts)==2 else '15m'
    bars=kline_ws.get_klines(sym,tf,10)
    if not bars:
        tg_send(chat_id,f"❌ Нет закрытых свечей {sym} {tf}",main_menu(True))
        return
    df=cvd_live_frame(sym,tf,klines_to_df(bars))
    step=INTERVAL_MS[tf]
    expected=int(time.time()*1000)//step*step
    if int(df['timestamp'].iloc[-1])+step != expected:
        tg_send(chat_id,f'⏳ {sym} {tf}: последняя закрытая свеча пока не актуальна.',main_menu(True))
        return
    m=cvd_measure(df)
    checked=int(df['taker_buy'].tail(10).notna().sum())
    if m is None:
        tg_send(chat_id,f"⏳ {sym} {tf}: CVD пока недоступен. Полных свечей: {checked}/10. "
                "Неполная история/расхождение объёма не считается подтверждением. /cvd_status",main_menu(True))
        return
    delta,total,buy=m['delta'],m['volume'],m['buy']
    buy_pct=buy/total*100 if total>0 else None
    direction='покупки' if delta>1e-8 else ('продажи' if delta<-1e-8 else 'нейтрально')
    side=f"Покупатели: {buy_pct:.1f}% | Продавцы: {100-buy_pct:.1f}%" if buy_pct is not None else "Нет объёма"
    msg=(f"📊 <b>{sym} CVD ({tf}, 10 закрытых свечей)</b>\n"
         f"Источник: {'Bybit publicTrade' if EXCHANGE=='bybit' else 'Binance taker buy'}\n"
         f"Δ CVD: <b>{delta:+,.6g}</b> (базовый актив)\n"
         f"Поток: <b>{direction}</b>\n{side}\nОбъём: {total:,.6g} (базовый актив)\n"
         "✅ Полные данные окна")
    tg_send(chat_id,msg,main_menu(True))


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
    tg_send(chat_id,rest_diagnostics_text(rate_limiter.status()),main_menu(True))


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
    tg_send(chat_id, "🔄 Принудительный скан...", main_menu(True))
    try:
        if not scanner.scan_once(force=True):
            tg_send(chat_id,"Нет готовой новой партии или сканер занят. /coverage — текущий охват.",main_menu(True))
            return
    except Exception as e:
        tg_send(chat_id, f"❌ Ошибка: {e}", main_menu(True))
        return
    with _scan_stats_lock:
        stats = dict(scan_stats)
    with _analyze_reject_lock:
        rejects = dict(_analyze_reject_stats)
    msg = (f"✅ <b>ПАРТИЯ ОБРАБОТАНА</b>\n"
           f"───────────────────────\n"
           f"Последняя партия: {stats.get('total', 0)}\n"
           f"Прошли объём: {stats.get('passed_volume', 0)}\n"
           f"Дошло до analyze: {stats.get('passed_analyze', 0)}\n"
           f"Прошли базовые фильтры: <b>{stats.get('signals', 0)}</b>\n\n")
    msg+=coverage_text()+"\n"
    if rejects:
        msg += "🚫 <b>Отсевы:</b>\n"
        for r, c in sorted(rejects.items(), key=lambda kv: kv[1], reverse=True)[:15]:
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
    ban = ('🟡 только REST; LIVE WS' if rl.get('ws_only_pause') else
           '🔴 REST/LIVE пауза' if rate_limiter.is_globally_blocked() else '🟢 нет')
    with _liq_lock:
        liq_count = len(_liq_events)
    with _dynamic_settings_lock:
        n_dis_strat = len(_dynamic_settings['disabled_strategies'])
        n_dis_sym = len(_dynamic_settings['disabled_symbols'])
    with _tickers_lock:
        ticker_size = len(_tickers_24h_cache.get('data', {}))
    tg_send(chat_id,
            f"📊 <b>СТАТУС</b>\n"
            f"───────────────────────\n"
            f"🔌 WS-соединений: <b>{ws_conn}</b>\n"
            f"CVD: /cvd_status\n"
            f"📡 Активных сигналов: <b>{active}</b>\n"
            f"📈 Rate: <b>{rl['weight']}/{rl['max_weight']}</b>\n"
            f"🚫 Бан: {ban}\n"
            f"⏱ Осталось: <b>{rl['blocked_sec_left']}с</b>\n"
            f"🔍 Последняя партия: {stats.get('total', 0)} "
            f"signals={stats.get('signals', 0)}\n"
            f"💎 Premium-кэш: <b>{cache_size}</b>\n"
            f"📊 Монет в базе: <b>{len(get_symbols())}</b> | /coverage\n"
            f"💵 Ticker-кэш: <b>{ticker_size}</b>\n"
            f"🕒 Интервал скана: <b>{get_scan_interval()}с</b>\n"
            f"📊 Time quality: <b>{get_time_quality()}</b>\n"
            f"💧 Liq events: <b>{liq_count}</b>\n"
            f"⏸ Отключено стратегий: <b>{n_dis_strat}</b>\n"
            f"⏸ Отключено монет: <b>{n_dis_sym}</b>",
            main_menu(True))


def cmd_users(chat_id):
    total = _count(db_one('SELECT COUNT(*) AS c FROM users'), 'c')
    prem = _count(db_one(
        "SELECT COUNT(*) AS c FROM users WHERE julianday(premium_until) > julianday(?)",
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
            {'inline_keyboard':[[{'text':'Последние 30 пользователей','callback_data':'tc_users:0'}]]})


def cmd_delivery(chat_id):
    if chat_id not in ADMIN_IDS:
        return
    with _delivery_report_lock:
        report=dict(_last_delivery_report)
    total=_count(db_one('SELECT COUNT(*) AS c FROM users'),'c')
    on=_count(db_one('SELECT COUNT(*) AS c FROM users WHERE auto_signals=1'),'c')
    msg=f'📤 <b>РАССЫЛКА</b>\n👥 Всего: {total} | авто: {on} | выкл: {max(0,total-on)}\n'
    if report:
        msg+=(f"\n#{html.escape(str(report['symbol']))} | {'ручной поиск' if report['source']=='manual' else 'авто'} | {max(0,int(time.time()-report['ts']))}с назад\n"
              f"Получатели: {report['selected']} | доставлено {report['sent']}\n"
              f"Premium: {report['premium_sent']} | Free: {report['free_sent']}\n"
              f"С графиком: {report.get('photo_sent',0)} | только текст: {report.get('text_sent',0)}\n"
              f"Ночь: {report['night']} | квота/БД: {report['quota_or_db']}\n"
              f"Бот заблокирован (403): {report['telegram_blocked']} | другие ошибки Telegram: {report['telegram_failed']}\n"
              f"Не отправлено из-за guard: {report['guard_skipped']} | паузы Telegram: {report['telegram_pause']}\n"
              f"Сбой сопровождения: {report['activation_failed']} | неопределённая доставка: {report.get('uncertain',0)} | итог: {html.escape(report['reason'])}\n"
              f"Причина guard: {html.escape(str(report.get('guard_reason') or '—'))} | попыток Telegram: {report.get('send_attempts',0)}\n"
              f"Безопасный повтор возможен: {'да' if report.get('retryable') else 'нет'}\n")
    else:
        msg+='\nПосле запуска ещё не было попыток рассылки.'
    try:
        pending=db_one(f"SELECT COUNT(*) AS c FROM {PARTIAL_OUTBOX} WHERE status='pending'",strict=True)
        uncertain=db_one(f"SELECT COUNT(*) AS c FROM {DISPATCH_TABLE} WHERE status IN ('uncertain','sending')",strict=True)
        inbox=db_one(f"SELECT COUNT(*) AS c FROM {UPDATE_INBOX} WHERE status='uncertain'",strict=True)
        queued=db_one(f"SELECT COUNT(*) AS c FROM {UPDATE_INBOX} WHERE status IN ('pending','claimed')",strict=True)
        msg+=f"\nTP в очереди: {_count(pending,'c')} | неопред. отправки в журнале: {_count(uncertain,'c')} | прерванные команды: {_count(inbox,'c')} | в обработке: {_count(queued,'c')}"
    except Exception as e:log_error('delivery_audit',e)
    tg_send(chat_id,msg,{'inline_keyboard':[[{'text':'👥 Последние пользователи','callback_data':'tc_users:0'}],[{'text':'🔄 Обновить','callback_data':'tc_delivery'}]]})


def cmd_lastusers(chat_id,page=0):
    if chat_id not in ADMIN_IDS:
        return
    page=max(0,min(2,int(page)))
    try:
        rows=db_all("SELECT user_id,username,first_name,premium_until,auto_signals,joined_at FROM users ORDER BY COALESCE(joined_at,'') DESC,user_id DESC LIMIT 30",strict=True)
        chunk=rows[page*10:(page+1)*10]
        if not chunk and page:
            return cmd_lastusers(chat_id,0)
        msg=f'👥 <b>ПОСЛЕДНИЕ {len(rows)} ПОЛЬЗОВАТЕЛЕЙ</b>\nСтраница {page+1}/{max(1,(len(rows)+9)//10)}\n\n'
        keys=[]
        for i,u in enumerate(chunk,page*10+1):
            uid=int(u['user_id'])
            name=str(u.get('first_name') or 'Без имени')[:60]
            username=str(u.get('username') or '').lstrip('@')
            uname=('@'+username) if username else str(uid)
            premium='💎' if _user_premium_at(u.get('premium_until')) else '🆓'
            auto='🔔' if u.get('auto_signals')==1 else '🔕'
            msg+=f"{i}. {premium}{auto} {html.escape(name)} | {html.escape(uname)}\n"
            keys.append([{'text':f'{i}. {name} · {uname}'[:60],'callback_data':f'tc_user:{uid}'}])
        nav=[]
        if page>0: nav.append({'text':'‹ Назад','callback_data':f'tc_users:{page-1}'})
        if (page+1)*10<len(rows): nav.append({'text':'Далее ›','callback_data':f'tc_users:{page+1}'})
        if nav: keys.append(nav)
        keys.append([{'text':'🔄 Обновить','callback_data':f'tc_users:{page}'}])
        tg_send(chat_id,msg,{'inline_keyboard':keys})
    except Exception as e:
        log_error('lastusers',e)
        tg_send(chat_id,'❌ Не удалось получить список пользователей.')


def _user_premium_at(value):
    dt=_parse_iso(value)
    return bool(dt and dt>msk_now())


def cmd_user_profile(chat_id,uid):
    if chat_id not in ADMIN_IDS:
        return
    try:
        uid=int(uid)
        u=db_one('SELECT user_id,username,first_name,premium_until,auto_signals,joined_at,last_activity,free_today,last_date,referred_by FROM users WHERE user_id=?',(uid,),strict=True)
        if not u:
            tg_send(chat_id,'❌ Пользователь не найден.')
            return
        username=str(u.get('username') or '').lstrip('@')
        prem=_user_premium_at(u.get('premium_until'))
        received=db_one('SELECT COUNT(*) AS c,MAX(sent_at) AS last FROM sent_signals WHERE user_id=?',(uid,),strict=True) or {}
        used=int(u.get('free_today') or 0) if u.get('last_date')==msk_now().strftime('%Y-%m-%d') else 0
        def esc(v): return html.escape(str(v or '—'))
        msg=(f"👤 <b>{esc(u.get('first_name'))}</b>\n"
             f"ID: <code>{uid}</code>\nUsername: {esc('@'+username if username else '')}\n"
             f"Тариф: {'💎 Premium' if prem else '🆓 Free'}\n"
             f"Premium до: {esc(u.get('premium_until'))}\n"
             f"Автосигналы: {'вкл' if u.get('auto_signals')==1 else 'выкл'}\n"
             f"Free использовано сегодня: {used}/{FREE_SIGNALS_PER_DAY}\n"
             f"Регистрация: {esc(u.get('joined_at'))}\n"
             f"Последняя активность: {esc(u.get('last_activity'))}\n"
             f"Доставлено сигналов (в хранимой истории): {int(received.get('c') or 0)}\n"
             f"Последний: {esc(received.get('last'))}\n"
             f"Реферер: {esc(u.get('referred_by'))}")
        buttons=[]
        if re.fullmatch(r'[A-Za-z0-9_]{5,32}',username):
            buttons.append([{'text':'Открыть профиль Telegram','url':'https://t.me/'+username}])
        else:
            buttons.append([{'text':'Открыть профиль по ID','url':f'tg://user?id={uid}'}])
        buttons.append([{'text':'‹ К списку','callback_data':'tc_users:0'}])
        tg_send(chat_id,msg,{'inline_keyboard':buttons})
    except Exception as e:
        log_error('user_profile',e)
        tg_send(chat_id,'❌ Не удалось открыть профиль.')


def signal_row_tf(row):
    # Historical rows of this engine may precede explicit snapshots.
    try:
        value=json.loads(row.get('score_features') or '{}').get('timeframe')
        if value in ('5m','15m','1h','4h'):
            return value
    except (ValueError,TypeError,AttributeError):
        pass
    return STRATEGY_TF.get(row.get('strategy'),'н/д')


def tf_stats_text(rows):
    groups={tf:[] for tf in ('5m','15m','1h','4h','н/д')}
    for row in rows:
        groups[signal_row_tf(row)].append(row)
    return '\n'.join(f'{tf}: {_stats_line(group)}' for tf,group in groups.items() if tf!='н/д' or group)


def cmd_meme_stats(chat_id):
    if chat_id not in ADMIN_IDS:
        return
    try:
        since=msk_now()-timedelta(days=30)
        live=[r for r in _stats_rows(since) if r.get('strategy')=='meme_reversal' or is_meme_symbol(str(r.get('symbol','')))]
        rev=[r for r in live if r.get('strategy')=='meme_reversal']
        recent=db_all(f"""SELECT direction,status,reason,COUNT(*) AS n FROM {JOURNAL_TABLE}
                          WHERE strategy='meme_reversal' AND observed_at>=?
                          GROUP BY direction,status,reason ORDER BY n DESC LIMIT 20""",
                      ((msk_now()-timedelta(days=1)).isoformat(),),strict=True)
        text='📊 <b>MEME LIVE (30д)</b>\n'+_stats_line(live)+'\n'+_group_stats(live,lambda r:r.get('strategy') or '?')
        text+='\n\n<b>После пампа/дампа:</b>\n'+_stats_line(rev)
        for d in ('SHORT','LONG'):
            text+='\n'+d+': '+_stats_line([r for r in rev if r.get('direction')==d])
        text+='\n\n<b>Кандидаты разворота (24ч):</b>'
        text+='\n'+'\n'.join(f"{r['direction']} | {r['status']} | {html.escape(str(r['reason']))}: {r['n']}" for r in recent) if recent else '\nНет подтверждённых сетапов в журнале.'
        tg_send(chat_id,text+'\n\n<i>До расходов. Допуск ≠ отправка. N=0 — нет данных.</i>',main_menu(True))
    except Exception as e:
        log_error('meme_stats',e)
        tg_send(chat_id,'⚠️ MEME статистика временно недоступна.',main_menu(True))


def cmd_early_stats(chat_id):
    if chat_id not in ADMIN_IDS:return
    try:
        rows=[r for r in _stats_rows(msk_now()-timedelta(days=30))
              if r.get('strategy')=='early_impulse' and r.get('release_version') in ('16.1.0','16.1.1',RELEASE_VERSION)]
        text='📊 <b>EARLY IMPULSE LIVE (30д, с 16.1.0)</b>\n'+_stats_line(rows)
        for direction in ('LONG','SHORT'):
            text+='\n'+direction+': '+_stats_line([r for r in rows if r.get('direction')==direction])
        recent=db_all(f"""SELECT direction,status,reason,COUNT(*) AS n FROM {JOURNAL_TABLE}
                           WHERE strategy='early_impulse' AND observed_at>=?
                           GROUP BY direction,status,reason ORDER BY n DESC LIMIT 20""",
                      ((msk_now()-timedelta(days=1)).isoformat(),),strict=True)
        text+='\n\n<b>Кандидаты (24ч)</b>\n'
        text+='\n'.join(f"{r['direction']} · {r['status']} · {html.escape(str(r['reason']))}: {r['n']}" for r in recent) if recent else 'Нет данных.'
        tg_send(chat_id,text+'\n\n<i>Только закрытые разосланные сигналы; до расходов.</i>',main_menu(True))
    except Exception as e:
        log_error('early_stats',e);tg_send(chat_id,'⚠️ Статистика временно недоступна.',main_menu(True))


def cmd_tf_stats(chat_id):
    if chat_id not in ADMIN_IDS:
        return
    try:
        since=msk_now()-timedelta(days=30)
        live=_stats_rows(since)
        active_rows=db_all('SELECT strategy,score_features FROM active_signals WHERE is_active=1 AND engine_version=?',(ENGINE_VERSION,),strict=True)
        counts={tf:sum(signal_row_tf(r)==tf for r in active_rows) for tf in ('5m','15m','1h','4h')}
        new=[r for r in live if r.get('release_version')==RELEASE_VERSION]
        recent=db_all(f'''SELECT timeframe,status,COUNT(*) AS n FROM {JOURNAL_TABLE}
                          WHERE observed_at>=? GROUP BY timeframe,status''',
                          ((msk_now()-timedelta(days=1)).isoformat(),),strict=True)
        cand={tf:[0,0] for tf in ('5m','15m','1h','4h')}
        for r in recent:
            if r.get('timeframe') in cand:
                count=int(r.get('n') or 0)
                bucket=cand[r['timeframe']]
                bucket[0]+=count
                if r.get('status')=='eligible':bucket[1]+=count
        tg_send(chat_id,'📊 <b>LIVE по таймфреймам (30д)</b>\n'+tf_stats_text(live)+
                '\n\n<b>Текущий релиз:</b>\n'+tf_stats_text(new)+
                '\n\nАктивные: '+', '.join(f'{tf}: {n}' for tf,n in counts.items())+
                '\nКандидаты/допущены за 24ч: '+', '.join(f'{tf}: {v[0]}/{v[1]}' for tf,v in cand.items())+
                '\n<i>Допуск ≠ отправка. ТФ старых записей определён по фиксированному типу стратегии. Закрытые модели до расходов; N=0 — нет данных.</i>',main_menu(True))
    except Exception as e:
        log_error('tf_stats',e)
        tg_send(chat_id,'⚠️ Статистика ТФ недоступна.',main_menu(True))


def cmd_core(chat_id,arg=''):
    if chat_id not in ADMIN_IDS:return
    try:
        symbol=arg.strip().upper()
        if symbol:
            if not re.fullmatch(r'[A-Z0-9]{2,26}USDT',symbol):
                tg_send(chat_id,'/core SOLUSDT',main_menu(True));return
            rows=db_all(f'''SELECT strategy,direction,timeframe,status,reason,features FROM {JOURNAL_TABLE}
                           WHERE symbol=? AND features LIKE ? ORDER BY observed_at DESC LIMIT 8''',
                       (symbol,'%"analysis_release": "'+RELEASE_VERSION+'"%'),strict=True)
            lines=[f'🧠 <b>{symbol} · CORE {CORE_VERSION}</b>','Последние сохранённые проверки:']
            for row in rows:
                lines.append(html.escape(f"{row['strategy']} {row['timeframe']} {row['direction']} · {row['status']} / {row['reason']}"))
                try:
                    d=json.loads(row.get('features') or '{}').get('core_v17') or {}
                    if d.get('version')==CORE_VERSION:
                        lines.append(html.escape(f"Score {d['score']:.1f} · HTF {d['htf_known']}/2 · {d['regime']} / {d.get('local_regime','unknown')} · short CVD {d.get('short_cvd','unavailable')} · "+', '.join(f'{k} {v:.1f}' for k,v in d['points'].items())))
                except (TypeError,ValueError,KeyError,AttributeError):pass
            if not rows:lines.append('Нет записей текущей модели.')
            tg_send(chat_id,'\n'.join(lines),main_menu(True));return
        now=msk_now()
        rows=db_all(f"""SELECT strategy,direction,status,reason,features FROM {JOURNAL_TABLE}
            WHERE features LIKE ? AND observed_at>=? ORDER BY observed_at DESC LIMIT 300""",
            ('%"analysis_release": "'+RELEASE_VERSION+'"%',(now-timedelta(hours=24)).isoformat()),strict=True)
        counters={};scores={};missing={};families={}
        for row in rows:
            reason=str(row.get('reason') or '?')
            counters[reason]=counters.get(reason,0)+1
            family=CORE_STRATEGY_FAMILY.get(row.get('strategy'),'unknown')
            n,ok=families.get(family,(0,0))
            families[family]=(n+1,ok+int(row.get('status')=='eligible'))
            try:
                f=json.loads(row.get('features') or '{}');c=f.get('core_v17') or {}
                if c.get('version')!=CORE_VERSION:continue
                for item in f.get('score_missing',[]):missing[str(item)]=missing.get(str(item),0)+1
                score=_safe_num(c.get('score'))
                if score is not None:
                    bucket=int(score//5)*5
                    scores[bucket]=scores.get(bucket,0)+1
            except (TypeError,ValueError,AttributeError):continue
        lines=[f'🧠 <b>SIGNAL CORE {CORE_VERSION}</b>',
               'Последние до 300 записей текущей модели за 24ч (не все сканы).',
               f'Кандидаты: {len(rows)} · направления: {CORE_CONFLICT_MARGIN:g} баллов зона конфликта', '',
               '<b>Группы · проверены / eligible</b>']
        for k in CORE_FAMILIES:
            n,ok=families.get(k,(0,0));lines.append(f'{k}: {n} / {ok}')
        lines.extend(['','<b>Причины</b>']+[f'{html.escape(k)}: {v}' for k,v in sorted(counters.items(),key=lambda x:-x[1])[:12]])
        lines.extend(['','<b>Score</b>']+[f'{k}–{min(100,k+4)}: {v}' for k,v in sorted(scores.items())])
        if missing:lines.append('Нет данных: '+', '.join(f'{html.escape(k)} {v}' for k,v in sorted(missing.items())))
        lines.append('Раздельно результаты: /quality_audit · /selection · /pending. Rank и Score не вероятности.')
        tg_send(chat_id,'\n'.join(lines),main_menu(True))
    except Exception as exc:
        log_error('core_report',exc);tg_send(chat_id,'Core: журнал временно недоступен. /errors')


def cmd_quality_paths(chat_id):
    if chat_id not in ADMIN_IDS:return
    try:
        rows=db_all("SELECT strategy,direction,result,release_version,score_features,entry,stop_loss,tp1,mfe_r,mae_r,excursion_bars,excursion_complete FROM signal_history "
                    "WHERE closed_at>=? AND engine_version=? AND lifecycle_version=? ORDER BY closed_at DESC,id DESC LIMIT 3000",
                    ((msk_now()-timedelta(days=30)).isoformat(),ENGINE_VERSION,LIFECYCLE_VERSION),strict=True)
        measured=[r for r in rows if r.get('excursion_complete') and r.get('excursion_bars') and r.get('mfe_r') is not None and r.get('mae_r') is not None]
        partial=sum(bool(r.get('excursion_bars')) and not r.get('excursion_complete') for r in rows)
        current=[r for r in measured if r.get('release_version')==RELEASE_VERSION]
        def fmt(group):
            if not group:return 'N=0'
            n=len(group)
            return f"N={n} | MFE {np.median([r['mfe_r'] for r in group]):.2f}R | MAE {np.median([r['mae_r'] for r in group]):.2f}R"+(' · мало данных' if n<20 else '')
        lines=['📊 <b>ТРАЕКТОРИЯ СИГНАЛОВ · 30д</b>',
               f'Полная история 1m: {len(measured)} | частичная: {partial} | без замеров: {len(rows)-len(measured)-partial}',
               'Текущая модель: '+fmt(current),'Все измеренные: '+fmt(measured)]
        for result in ('tp3','sl','expired'):
            lines.append({'tp3':'TP3','sl':'SL','expired':'TTL'}[result]+': '+fmt([r for r in current if r.get('result')==result]))
        for side in ('LONG','SHORT'):
            lines.append(side+': '+fmt([r for r in current if r.get('direction')==side]))
        for name in sorted({str(r.get('strategy') or '?') for r in current}):
            lines.append(html.escape(name)+': '+fmt([r for r in current if r.get('strategy')==name]))
        lines+=['','MFE — лучшее движение в сторону цели, MAE — против неё; медианы, в исходном R.',
                'Модель по закрытым минутам; экстремумы до входа и после выхода не учитываются. На свече выхода только подтверждённая цена модели. Старые сделки без измерений не реконструируются.']
        tg_send(chat_id,'\n'.join(lines),main_menu(True))
    except Exception as exc:
        log_error('quality_paths',exc);tg_send(chat_id,'Аудит траекторий недоступен. Проверьте /errors.')


def cmd_quality_audit(chat_id):
    if chat_id not in ADMIN_IDS:return
    try:
        rows=db_all("SELECT strategy,direction,entry,stop_loss,pnl_pct,confidence,release_version,score_features "
                    "FROM signal_history WHERE closed_at>=? AND engine_version=? AND lifecycle_version=? "
                    "AND pnl_pct IS NOT NULL ORDER BY closed_at DESC,id DESC LIMIT 3000",
                    ((msk_now()-timedelta(days=30)).isoformat(),ENGINE_VERSION,LIFECYCLE_VERSION),strict=True)
        def fmt(group):
            vals=[v for r in group if (v:=history_net_r(r)) is not None]
            n=len(vals)
            if not n:return 'N=0'
            wins=sum(v>0 for v in vals)
            pos=sum(max(0,v) for v in vals);neg=-sum(min(0,v) for v in vals)
            pf=f'{pos/neg:.2f}' if neg else '∞' if pos else '—'
            equity=peak=drawdown=0.
            for r in reversed(vals):
                equity+=r;peak=max(peak,equity);drawdown=max(drawdown,peak-equity)
            return f'N={n} | net WR {wins/n*100:.0f}% | сред. {sum(vals)/n:+.2f}R | PF {pf} | DD {drawdown:.1f}R'+(' · мало данных' if n<20 else '')
        live=[r for r in rows if r.get('release_version')==RELEASE_VERSION]
        old=[r for r in rows if r.get('release_version')!=RELEASE_VERSION]
        lines=['📊 <b>АУДИТ КАЧЕСТВА · 30д</b>',f'Текущая модель {RELEASE_VERSION}: '+fmt(live),'Все модели биржи: '+fmt(rows),'Предыдущие модели: '+fmt(old),'',
               '<b>Направления · текущая / прежние:</b>']
        for side in ('LONG','SHORT'):
            lines.append(side+' · '+fmt([r for r in live if r.get('direction')==side]))
            lines.append('прежние · '+fmt([r for r in old if r.get('direction')==side]))
        lines+=['','<b>Стратегии текущей модели:</b>']
        for name in sorted({str(r.get('strategy') or '?') for r in live}):
            lines.append(html.escape(name)+': '+fmt([r for r in live if r.get('strategy')==name]))
        if not live:lines.append('Нет закрытых сигналов текущей модели.')
        lines+=['','<b>По ТФ текущей модели:</b>']
        for tf in ('5m','15m','1h','4h'):
            lines.append(tf+': '+fmt([r for r in live if signal_row_tf(r)==tf]))
        lines+=['','<b>Score текущей модели:</b>']
        for low,high in ((0,75),(75,80),(80,85),(85,90),(90,101)):
            lines.append(f'{low}–{high-1}: '+fmt([r for r in live if low<=_safe_num(r.get('confidence'),-1)<high]))
        lines+=['','R — исходный риск; net — модельные расходы из снимка, для старых записей 0,16%. DD — максимальная просадка суммы net R в порядке закрытия, не просадка депозита. Меньше 20 сделок — мало данных. Не прогноз.','Движение до закрытия · /quality_paths']
        tg_send(chat_id,'\n'.join(lines),main_menu(True))
    except Exception as exc:
        log_error('quality_audit',exc);tg_send(chat_id,'Аудит недоступен: ошибка базы. Проверьте /errors.')


def cmd_signal_stats(chat_id):
    if chat_id not in ADMIN_IDS:
        return
    try:
        rows7=_stats_rows(msk_now()-timedelta(days=7))
        rows30=_stats_rows(msk_now()-timedelta(days=30))
        tg_send(chat_id,_stats_text(rows7,'7 ДНЕЙ')+'\n\n'+_stats_text(rows30,'30 ДНЕЙ'),main_menu(True))
        tg_send(chat_id,'<b>По стратегиям (30д):</b>\n'+_group_stats(rows30,lambda r:r.get('strategy') or '?')
                +'\n\n<b>По направлениям:</b>\n'+_group_stats(rows30,lambda r:r.get('direction') or '?')
                +'\n\n<i>PF = сумма положительных / модуль суммы отрицательных PnL. Без расходов.</i>',main_menu(True))
    except Exception as e:
        log_error('signal_stats',e)
        tg_send(chat_id,'⚠️ Статистика недоступна.',main_menu(True))


def cmd_top(chat_id):
    if chat_id not in ADMIN_IDS:
        return
    try:
        rows=_stats_rows(msk_now()-timedelta(days=30))
        rows=[r for r in rows if _safe_num(r.get('pnl_pct')) is not None]
        best=sorted((r for r in rows if float(r['pnl_pct'])>1e-8),key=lambda r:float(r['pnl_pct']),reverse=True)[:5]
        worst=sorted((r for r in rows if float(r['pnl_pct'])< -1e-8),key=lambda r:float(r['pnl_pct']))[:5]
        msg=f"🏆 <b>ТОП-5 (30 дней, {EXCHANGE_NAME})</b>\n"
        for title,subset in [('Лучшие',best),('Худшие',worst)]:
            msg+=f"\n<b>{title}:</b>\n"
            for r in subset:
                msg+=f"  #{html.escape(str(r['symbol']))} {html.escape(str(r['direction']))} {float(r['pnl_pct']):+.2f}%\n"
            if not subset: msg+='  (нет данных)\n'
        tg_send(chat_id,msg,main_menu(True))
    except Exception as e:
        log_error('top',e)
        tg_send(chat_id,'⚠️ Не удалось получить ТОП-5.',main_menu(True))


def _shadow_rows(since):
    return db_all(f"""SELECT symbol,strategy,direction,confidence,pnl_pct,result,release_version,score_features,reason
                      FROM {SHADOW_TABLE} WHERE engine_version=? AND is_active=0 AND pnl_pct IS NOT NULL AND closed_at>=?""",
                  (ENGINE_VERSION,since.isoformat()),strict=True)


def cmd_shadow_stats(chat_id):
    if chat_id not in ADMIN_IDS:
        return
    try:
        since=msk_now()-timedelta(days=30)
        rows=_shadow_rows(since)
        active=_count(db_one(f'SELECT COUNT(*) AS c FROM {SHADOW_TABLE} WHERE engine_version=? AND is_active=1',
                             (ENGINE_VERSION,),strict=True),'c')
        gap=_count(db_one(f"SELECT COUNT(*) AS c FROM {SHADOW_TABLE} WHERE engine_version=? AND result='data_gap' AND closed_at>=?",
                          (ENGINE_VERSION,since.isoformat()),strict=True),'c')
        tg_send(chat_id,f"🧪 <b>SHADOW (30д, {EXCHANGE_NAME})</b>\nАктивных: {active}/{SHADOW_MAX_ACTIVE} | пропуск данных: {gap}"
                f"\nМодели: {_stats_line(rows)}\n\n<b>По стратегиям:</b>\n"
                +_group_stats(rows,lambda r:r.get('strategy') or '?')
                +"\n\n<b>По причинам:</b>\n"+_group_stats(rows,lambda r:r.get('reason') or '?')
                +"\n\n<i>Не рассылались. Виртуальный вход по сигналу, 1m WS, 24ч, без расходов. Пропуски исключены из WR. Лимит активных и повторов влияет на выборку.</i>",
                main_menu(True))
    except Exception as e:
        log_error('shadow_stats',e)
        tg_send(chat_id,'⚠️ Теневая статистика недоступна.',main_menu(True))


def cmd_versions(chat_id):
    if chat_id not in ADMIN_IDS: return
    try:
        rows=_stats_rows(msk_now()-timedelta(days=30))
        tg_send(chat_id,f'📈 <b>ВЕРСИИ (30д, engine {ENGINE_VERSION}, {EXCHANGE_NAME})</b>\n'
                +_group_stats(rows,_version_label)
                +'\n\n<i>Версия фиксируется при создании сигнала. Старые сигналы без метки не приписываются новой версии.</i>',main_menu(True))
    except Exception as e:
        log_error('version_stats',e)
        tg_send(chat_id,'⚠️ Статистика версий недоступна.',main_menu(True))


def quality_stats_label(row):
    try:
        f=json.loads(row.get('score_features') or '{}')
        profile=f.get('quality_profile')
        return profile if profile in QUALITY_PROFILES else 'до Quality'
    except (ValueError,TypeError,AttributeError):return 'до Quality'


def cmd_balanced_stats(chat_id):
    if chat_id not in ADMIN_IDS:return
    try:
        shadow=_shadow_rows(msk_now()-timedelta(days=30))
        cohorts,counts,_,_=balanced_pair_summary(shadow)
        n=counts['total']
        msg=f'🧪 <b>BALANCED vs ADAPTIVE (SHADOW, 30д)</b>\nОбщих закрытых наблюдений: {n}\n'
        msg+='adaptive: '+_stats_line(cohorts['adaptive'])+'\n'
        msg+='balanced: '+_stats_line(cohorts['balanced'])+'\n'
        msg+=f"Оба: {counts['both']} | только adaptive: {counts['adaptive_only']} | только balanced: {counts['balanced_only']} | ни один: {counts['neither']}\n"
        rows=db_all(f"SELECT features FROM {JOURNAL_TABLE} WHERE observed_at>=? ORDER BY observed_at DESC LIMIT 1000",
                    ((msk_now()-timedelta(days=1)).isoformat(),),strict=True)
        _,j,reasons,groups=balanced_pair_summary(rows,'features')
        msg+=f"\n<b>Кандидаты (24ч, до 1000)</b>\nОбщих снимков: {j['total']}\n"
        msg+=f"adaptive прошли: {j['both']+j['adaptive_only']} | balanced: {j['both']+j['balanced_only']}\n"
        if groups:
            msg+='Всего / adaptive / balanced:\n'+'\n'.join(f'{name}: {v[0]} / {v[1]} / {v[2]}' for name,v in sorted(groups.items()))
        if reasons:
            labels={'min_two':'Меньше 2 подтверждений','direction_missing':'Нет направления',
                    'breakout_missing':'Пробой не подтверждён','trend_missing':'Тренд не подтверждён',
                    'score_below':'Score ниже порога','unknown_strategy':'Неизвестная стратегия'}
            msg+='\n\nОтсев (причины пересекаются):\n'+'\n'.join(f'{labels[k]}: {v}' for k,v in sorted(reasons.items()))
        msg+='\n\nТолько общие новые снимки. До расходов; SHADOW ограничен ёмкостью. balanced не рассылается.'
        tg_send(chat_id,msg,main_menu(True))
    except Exception as e:
        log_error('balanced_stats',e);tg_send(chat_id,'⚠️ Статистика Balanced недоступна.',main_menu(True))


def cmd_quality_stats(chat_id):
    if chat_id not in ADMIN_IDS:return
    try:
        since=msk_now()-timedelta(days=30)
        live=_stats_rows(since,RELEASE_VERSION)
        shadow=[r for r in _shadow_rows(since) if r.get('release_version')==RELEASE_VERSION]
        blocked=[r for r in shadow if r.get('reason') in QUALITY_SHADOW_REASONS]
        groups,observed=quality_comparison_groups(shadow)
        results='\n'.join(f'{name}: '+_stats_line(items) for name,items in groups.items()) if observed else ''
        if not results:results='Нет закрытых сравнительных наблюдений.'
        # Distinguish shadow strategies from hypothetical rejects of the installed filter.
        msg='📊 <b>QUALITY (30д)</b>\n<b>Разосланные, по профилям:</b>\n'+_group_stats(live,quality_stats_label)
        msg+='\n\n<b>Отфильтрованные базовые сетапы (SHADOW):</b>\n'+_group_stats(blocked,quality_stats_label)
        msg+='\n\n<i>Модель до расходов.</i>'
        tg_send(chat_id,msg,main_menu(True))
        tg_send(chat_id,f'📊 <b>Параллельное сравнение SHADOW (уникальных: {observed})</b>\n'+results+
                '\n\n<i>Одна виртуальная позиция на сетап. Профили пересекаются. Пороги/минимум могли различаться; сравнение ограниченное, не причинное и не полный бэктест. Balanced vs adaptive на общих новых снимках: /balanced_stats. До расходов.</i>',main_menu(True))
        rows=db_all(f"SELECT features,reason FROM {JOURNAL_TABLE} WHERE observed_at>=? ORDER BY observed_at DESC LIMIT 1000",
                    ((msk_now()-timedelta(days=1)).isoformat(),),strict=True)
        counts={key:[0,0,0] for key in QUALITY_KEYS+('adaptive_trend','adaptive_space')};scored=0
        directions={tf:{} for tf in ('trend_15m','trend_1h','trend_4h')}
        for r in rows:
            try:flags=json.loads(r.get('features') or '{}').get('quality_flags')
            except (ValueError,TypeError,AttributeError):continue
            if not isinstance(flags,dict):continue
            scored+=1
            for tf,d in directions.items():
                v=flags.get(tf) or 'н/д';d[v]=d.get(v,0)+1
            for key,nums in counts.items():
                if key in ('retest','fakeout') and not flags.get('breakout_applicable'):continue
                value=flags.get(key)
                nums[0 if value is True else 1 if value is False else 2]+=1
        counts_text='\n'.join(f'{k}: {v[0]} / {v[1]} / {v[2]}' for k,v in counts.items())
        counts_text+='\n'+'\n'.join(f'{tf}: '+', '.join(f'{v}={n}' for v,n in d.items()) for tf,d in directions.items())
        if EXCHANGE=='bybit':
            oi=ws_oi_health()
            counts_text+=(f"\nOI WS: готово {oi['ready']}/{oi['pairs']} пар; свежие образцы {oi['fresh']}; "
                          f"макс. охват истории {oi['span_min']} мин.")
        tg_send(chat_id,'🔬 <b>Конфирмы последних записей журнала (24ч, до 1000)</b>\n'
                f'Со снимком: {scored}/{len(rows)}\nПрошёл / не прошёл / нет данных\n{counts_text}\n'
                'Пробойные фильтры учитываются только для применимых сетапов.',main_menu(True))
    except Exception as e:
        log_error('quality_stats',e);tg_send(chat_id,'⚠️ Статистика Quality недоступна.',main_menu(True))


def confirm_groups(rows):
    # Descriptive groups, not causal estimates. No future-derived feature values.
    out={}
    missing=0
    for r in rows:
        try: f=json.loads(r.get('score_features') or '{}')
        except (ValueError,TypeError): f={}
        if not isinstance(f,dict) or not isinstance(f.get('points'),dict):
            missing+=1
            continue
        def add(key):
            out.setdefault(key,[]).append(r)
        flags=f.get('quality_flags',{})
        if isinstance(flags,dict) and flags:
            for key in ('trend','retest','fakeout','space'):
                if key in ('retest','fakeout') and not flags.get('breakout_applicable'):continue
                val=flags.get(key)
                add('Quality '+key+': '+('да' if val is True else 'нет' if val is False else 'н/д'))
        cvd=f.get('cvd')
        add('CVD: '+(cvd if cvd in ('aligned','against','neutral','unavailable') else 'unavailable'))
        oi=_safe_num(f.get('oi_change'))
        add('OI: '+('н/д' if oi is None else '≥0.5%' if oi>=0.5 else '&lt;0.5%'))
        vol=_safe_num(f.get('volume_ratio'))
        add('Объём: '+('н/д' if vol is None else '≥1.5x' if vol>=1.5 else '&lt;1.5x'))
        fund=_safe_num(f.get('funding_pct'))
        sign=1 if r.get('direction')=='LONG' else -1
        add('Funding: '+('н/д' if fund is None else 'против' if fund*sign>0 else 'нейтр./за'))
        for key,weight in [('trend',15),('structure',20),('entry',15),('rr',10),('liquidity_cvd',15)]:
            point=_safe_num(f['points'].get(key))
            add(key+': '+('н/д' if point is None else '≥70% веса' if point>=weight*.7 else '&lt;70% веса'))
    return out,missing


def cmd_confirm_stats(chat_id,arg=''):
    if chat_id not in ADMIN_IDS: return
    if arg not in ('','shadow'):
        tg_send(chat_id,'/confirm_stats [shadow]',main_menu(True))
        return
    try:
        since=msk_now()-timedelta(days=30)
        rows=_shadow_rows(since) if arg=='shadow' else _stats_rows(since)
        groups,missing=confirm_groups(rows)
        heading=f'📊 <b>КОНФИРМЫ (30д, {"SHADOW" if arg else "LIVE"})</b>\nN={len(rows)} | без снимка конфирмов: {missing}\n'
        lines=[f'{html.escape(k).replace("&amp;lt;","&lt;")}: {_stats_line(v)}' for k,v in sorted(groups.items())]
        if not lines: lines=['Нет новых закрытых сигналов со снимком конфирмов.']
        for i in range(0,len(lines),12):
            tg_send(chat_id,heading+'\n'.join(lines[i:i+12])
                    +'\n\n<i>Группы пересекаются; корреляция не доказывает влияние. Малые N ненадёжны.</i>',main_menu(True))
    except Exception as e:
        log_error('confirm_stats',e)
        tg_send(chat_id,'⚠️ Статистика конфирмов недоступна.',main_menu(True))

def rest_pause_title(rl):
    if rl.get('block_kind')=='http_429' and rl.get('rate_event',{}).get('source','').startswith('retCode'):
        return '⚠️ BYBIT — лимит API'
    return {'http_403':'⛔ BYBIT — HTTP 403 / access denied',
            'http_418':'🚫 API — HTTP 418',
            'http_429':'⚠️ API — HTTP 429',
            'weight_pause':'⏸ ЗАЩИТНАЯ REST-ПАУЗА (НЕ 418)',
            'restored_pause':'⏸ СОХРАНЁННАЯ API-ПАУЗА',
            'none':'✅ REST-ПАУЗЫ НЕТ'}.get(rl['block_kind'],'⏸ API-ПАУЗА')


def rest_diagnostics_text(rl,detail=True):
    age=rl['ip_weight_age']
    ip='н/д' if rl['last_ip_weight'] is None else f"{rl['last_ip_weight']} (возраст {age}с)"
    last='н/д' if rl['last_http_status'] is None else f"{rl['last_http_status']} {rl['last_http_route']} ({rl['last_http_age']}с)"
    msg=(f"<b>{rest_pause_title(rl)}</b>\n"
         f"• Биржа: {html.escape(rl.get('exchange','binance').upper())}\n"
         f"• До снятия: {rl['blocked_sec_left']}с | {html.escape(rl['block_reason'] or '—')}\n"
         f"• Учитываемый вес: {rl['weight']}/{rl['budget']} (MAX={rl['max_weight']})\n"
         f"• Вес IP: {ip}\n"
         f"• Свой резерв: {rl['own_weight_minute']}/мин | {rl['own_weight_5m']} за 5м ({rl['own_requests_5m']} запросов)\n"
         f"• HTTP 403: {rl.get('http_403_count',0)} | 418: {rl['http_418_count']} | 429: {rl['http_429_count']} | паузы веса: {rl['weight_pause_count']} (с запуска)\n"
         f"• Интервал: {rl['min_interval']}с | серия 429: {rl['consecutive_429']}\n"
         f"• Последний HTTP: {html.escape(last)}\n")
    if rl.get('exchange')=='bybit':
        msg=msg.replace(f" | 429: {rl['http_429_count']} |",f" | HTTP 429: {rl.get('bybit_http429',0)} | лимиты API: {rl.get('bybit_api_limits',0)} |")
        hdr=rl.get('bybit_headers') or {}
        if hdr:
            msg+=f"• X-Bapi-Limit: {hdr.get('remaining','н/д')}/{hdr.get('limit','н/д')} ({html.escape(hdr.get('path',''))})\n"
        ev=rl.get('rate_event')
        if ev:
            reason='Retry-After '+str(ev['header'])+'с' if ev['header'] is not None else 'без Retry-After'
            msg+=f"• Последний лимит: {html.escape(ev['source'])} {html.escape(ev['path'])} ({ev['age']}с назад, {reason})\n"
    if rl.get('ws_only_pause'):
        msg+="• REST закрыт; LIVE только по проверенному WS (все фильтры действуют)\n"
    elif rl.get('blocked_sec_left'):
        msg+="• LIVE: закрыт защитным фильтром\n"
    if detail:
        for route,counts in sorted(rl['rest_routes_5m'].items(),key=lambda x:-x[1][1])[:8]:
            msg+=f"• {html.escape(route)}: {counts[0]} запр. / резерв {counts[1]}\n"
    return msg


def cmd_bancheck(chat_id):
    tg_send(chat_id,rest_diagnostics_text(rate_limiter.status()),main_menu(True))


def cmd_force_scan(chat_id):
    if chat_id not in ADMIN_IDS:
        return
    tg_send(chat_id, "🔄 Запускаю скан...", main_menu(True))
    try:
        scanner.scan_once(force=True)
        tg_send(chat_id, "✅ Скан завершён", main_menu(True))
    except Exception as e:
        tg_send(chat_id, f"❌ Ошибка: {e}", main_menu(True))


def cmd_delete_signal(chat_id,arg):
    if chat_id not in ADMIN_IDS:return
    try:sid=int(arg.strip())
    except ValueError:
        tg_send(chat_id,'❌ Формат: /delete_signal ID',main_menu(True));return
    try:
        row=db_one("""UPDATE active_signals SET is_active=0,result='cancelled',closed_at=?,pnl_pct=NULL,close_price=NULL
            WHERE id=? AND is_active=1 RETURNING symbol""",(msk_now().isoformat(),sid),strict=True)
        if not row:tg_send(chat_id,f'❌ Активный сигнал {sid} не найден',main_menu(True));return
        tg_send(chat_id,f"✅ Сигнал {sid} (#{html.escape(str(row['symbol']))}) снят; уведомление поставлено в очередь.",main_menu(True))
    except Exception as e:
        log_error('delete_signal',e);tg_send(chat_id,'⚠️ Отмена не подтверждена БД. Проверьте /active.')


def cmd_reload_symbols(chat_id):
    invalidate_symbols_cache()
    syms = get_symbols(refresh=True)
    tg_send(chat_id, f"✅ Монеты перечитаны: {len(syms)}", main_menu(True))


def cmd_broadcast_premium(chat_id, text):
    text = text.strip()
    if not text:
        tg_send(chat_id, "❌ Формат: /broadcast_premium Текст", main_menu(True))
        return
    now_iso = msk_now().isoformat()
    users = db_all(
        'SELECT user_id FROM users WHERE julianday(premium_until) > julianday(?)',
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
    tg_send(chat_id, "✅ Все кэши очищены", main_menu(True))


def cmd_errors(chat_id):
    with _error_log_lock:
        errors = list(error_log)[-40:]
    with _scan_stats_lock:
        stats = dict(scan_stats)
    with _analyze_reject_lock:
        rejects = dict(_analyze_reject_stats)
        outcomes=dict(_candidate_outcomes)
        delivery=dict(_delivery_outcomes)
    msg = f"⚠️ <b>ОШИБКИ И СТАТИСТИКА · v{APP_VERSION}</b>\n"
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
        msg += f"• Последняя партия (не весь список): {stats.get('total',0)}\n"
        msg += f"• Прошли объём: {stats.get('passed_volume', 0)}\n"
        msg += f"• Дошло до analyze: {stats.get('passed_analyze', 0)}\n"
        msg += f"• Прошли базовые фильтры: {stats.get('signals', 0)}\n"
    else:
        msg += "<i>Скан ещё не завершался</i>\n"
    ss=selection_status()
    last=ss['last']
    msg+=f"TOP-1: в конкурсе {ss['pending']} | последнее: {html.escape(str(last.get('winner') or '—'))} / {html.escape(str(last.get('reason','—')))}\n"
    gated=sum(v for k,v in ss['counts'].items() if k.startswith('gate:'))
    msg+=f"Отказы до конкурса с запуска: {gated} | опоздали: {ss['counts'].get('late_candidate',0)} · /selection\n"
    msg+=f"Smart Entry: ожидают {smart_status()['pending']} | /pending · /early · /setups\n"
    msg += '\n'+coverage_text()+'\n'
    rl=rate_limiter.status()
    msg+='\n'+rest_diagnostics_text(rl)
    if EXCHANGE=='bybit':
        oi=ws_oi_health()
        cv=bybit_cvd_manager.status()
        msg+=(f"\nCVD: подписано {cv['subscribed']}/{cv['desired']} | по 10 свечей 5m/15m/1h "
              f"{cv['age_ready_5m']}/{cv['age_ready_15m']}/{cv['age_ready_1h']} (до сверки объёма)"
              f"\n{cvd_verified_summary()}"
              f"\nOI: готово {oi['ready']}/{oi['pairs']} | свежие {oi['fresh']} | история до {oi['span_min']}м\n")
    ns=news_cache_status()
    msg+=f"\n<b>Новости:</b> {'свежий' if ns['fresh'] else 'НЕ ГОТОВ'} | возраст {ns['age_sec']}с | записей {ns['rows']} | ошибка {html.escape(ns['last_error'] or 'нет')}\n" 
    public=public_news_status()
    cal=bls_calendar_status()
    msg+=f"BLS календарь: {'OFF' if not cal['enabled'] else 'свежий' if cal['fresh'] else 'не подтверждён'} | событий {cal['count']}"+(f" · {html.escape(cal['error'])}" if cal['enabled'] and cal['error'] else "")+"\n"
    msg+=f"RSS: {sum(x['fresh'] for x in public['sources'])}/{len(public['sources'])} | после объёма {public['checked']} | с новостями {public['with_news']} | риск {public['with_risk']} · /news\n"
    msg+=f"Entry guard: {ENTRY_GUARD_MODE} · /signal_debug SOLUSDT\n"
    msg+=f"Уровни: {EXIT_BARRIER_MODE} · /barriers\n"
    msg+=f"Liquidity Guard: {'ON' if _liquidity_enabled() else 'OFF'} · /liquidity\n"
    msg+=f"Альт. ТВХ: {'ON' if ENTRY_RECOVERY_ENABLED else 'OFF'} · /entry_recovery\n"
    msg+=f"Ожидают пробоя: {len(barrier_watch_rows())} · /barrier_watch · /pending_history\n"
    msg+=f"SL/ATR 5m≥{EXIT_MIN_ATR['5m']:.1f}, 15m/1h≥{EXIT_MIN_ATR['15m']:.1f}, 4h≥{EXIT_MIN_ATR['4h']:.1f} · net R:R≥{EXIT_MIN_NET_RR:.1f}\n"
    if outcomes:
        msg+="\n<b>Проверки кандидатов за час (включая повторы с начала окна):</b>\n"
        obs=[(k,v) for k,v in outcomes.items() if k.startswith('observation:') or k.startswith('eligible:')]
        for k,v in sorted(obs,key=lambda kv:-kv[1])[:10]:
            msg+=f"• {html.escape(k)}: {v}\n"
        msg+=f"• rejected всего: {sum(v for k,v in outcomes.items() if k.startswith('rejected:'))}\n"
    if delivery:
        msg+="\n<b>Резервирование/рассылка:</b>\n"
        for k,v in sorted(delivery.items(),key=lambda kv:-kv[1])[:8]:
            msg+=f"• {html.escape(k)}: {v}\n"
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
            line=html.escape(f"{e.get('ts','')} [{e.get('source','')}] {e.get('msg','')}")+"\n"
            if len(msg)+len(line)>3900:
                break
            msg+=line
    tg_send(chat_id, msg[:3900], main_menu(True))


def cmd_diag(chat_id):
    if chat_id not in ADMIN_IDS:
        return
    lines = ["🔬 <b>ДИАГНОСТИКА</b>\n"]
    try:
        rl = rate_limiter.status()
        lines.append(rest_diagnostics_text(rl))
    except Exception as e:
        lines.append(f"rate_limiter error: {e}\n")
    try:
        blackout = is_news_blackout()
        ns=news_cache_status()
        lines.append(f"<b>News guard:</b> {'🔴 закрыт' if blackout else '🟢 открыт'} | свежий={ns['fresh']} | возраст {ns['age_sec']}с | записей {ns['rows']} | ошибка {html.escape(ns['last_error'] or 'нет')}\n")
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
    with _tickers_lock:
        ticker_size = len(_tickers_24h_cache.get('data', {}))
        ticker_age = int(time.time() - _tickers_24h_cache.get('ts', 0)) if _tickers_24h_cache.get('ts') else -1
    lines.append(f"<b>Ticker cache:</b> {ticker_size} монет, возраст {ticker_age}с\n")
    lines.append('\n'+coverage_text())
    tg_send(chat_id, "".join(lines)[:3900], main_menu(True))


def coverage_text():
    configured=list(dict.fromkeys(get_symbols()))
    selected=scan_universe()
    valid,known=verified_exchange_symbols()
    active_count=sum(s in valid for s in configured) if known else None
    with kline_ws._lock:
        subscribed=set(kline_ws._symbols)
    ready=sum(all(kline_ws.history_ready(s,tf) for tf in ('5m','15m')) for s in selected)
    ready_1h=sum(kline_ws.history_ready(s,'1h') for s in selected)
    ready_4h=sum(kline_ws.history_ready(s,'4h') for s in selected)
    snapshots=[kline_ws.price_snapshot(s) for s in selected]
    fresh=sum(x is not None for x in snapshots)
    context_only=sum(snap is None and ticker_context_snapshot(sym) is not None for sym,snap in zip(selected,snapshots))
    bbo_ready=sum(ticker_bbo_snapshot(sym) is not None for sym in selected)
    fresh_kline=sum(x is not None and x[2]=='kline' for x in snapshots)
    fresh_ticker=sum(x is not None and x[2]=='ticker' for x in snapshots)
    fresh_trade=sum(x is not None and x[2]=='trade' for x in snapshots)
    feed=ticker_coverage(selected)
    ticker_rows={s:ticker_for(s) for s in selected}
    volume=sum(row is not None for row in ticker_rows.values())
    eligible_history=[s for s,row in ticker_rows.items() if row is not None and row['volume']>=get_dynamic_min_volume(get_coin_profile(s))]
    eligible_full=sum(all(kline_ws.history_ready(s,tf) for tf in HISTORY_TFS) for s in eligible_history)
    now_ms=time.time()*1000
    stale_ages=[]
    absent=0
    for symbol,snap in zip(selected,snapshots):
        if snap:
            continue
        sources=kline_ws.price_sources(symbol,now_ms)
        if sources:
            age=max(0,(now_ms-max(x[1] for x in sources))/1000)
            stale_ages.append((symbol,round(age)))
        else:
            absent+=1
    stale_ages.sort(key=lambda r:r[1],reverse=True)
    stale_examples=', '.join(f'{sym}:{age}с' for sym,age in stale_ages[:5]) or '—'
    cv=scanner.coverage()
    hs=history_db_status()
    history_line=(f"• Кэш свечей БД: {'ON' if hs['enabled'] else 'OFF'} | загружено {hs['loaded']} | запись {hs['age_sec'] if hs['age_sec'] is not None else '—'}с | {'ошибка' if hs['error'] else 'OK' if hs['restored'] else 'ожидание'}\n")
    pending,lost=candle_events.status()
    return (f"<b>ОХВАТ:</b>\n"
        f"• В базе (ручной список): {len(configured)}\n"
        f"• Проверенные действующие из списка: {active_count if known else 'нет актуального exchangeInfo'}\n"
        f"• Выбрано для скана (с авто): {len(selected)}\n"
        f"• Радар: доп. слоты {len(impulse_radar.watches())}/{IMPULSE_RADAR_MAX_EXTRA} · /radar\n"
        f"• Подписано: {len(subscribed.intersection(selected))} | цена для ТВХ: {fresh}\n"
        f"• Контекст анализа: {fresh+context_only}/{len(selected)} (только delta: {context_only})\n"
        f"• Свежие цены покупателей/продавцов: {bbo_ready}/{len(selected)} (до проверки разницы цен)\n"
        f"• Выбран источник: kline {fresh_kline}, ticker {fresh_ticker}, сделки {fresh_trade}\n"
        f"• WS-пакеты до {WS_MAX_PRICE_AGE_SEC}с: {feed['price']}/{feed['total']} | явная цена: {feed['explicit_price']}/{feed['total']}\n"
        f"• Старая цена сейчас: {len(stale_ages)} | нет WS-цены: {absent}\n"
        f"• Самые старые: {stale_examples}\n" 
        f"• История 5m/15m готова: {ready}, объём известен: {volume}\n"
        f"• История 1h: {ready_1h}/{len(selected)} | 4h: {ready_4h}/{len(selected)}\n"
        f"• Все 4 ТФ после объёма: {eligible_full}/{len(eligible_history)}\n"
        +history_line+
        f"<b>Последние 5 минут (уникальные пары):</b>\n"
        f"• Обработано: {cv['processed']} | объём прошли: {cv['volume']}\n"
        f"• Анализ: {cv['analyze']} | без сетапа: {cv['no_setup']} | кандидат: {cv['candidate']}\n"
        f"• Допущены: {cv['eligible']} | дошли до рассылки: {cv['queued']}\n"
        f"• Нет тикера: {cv['ticker_missing']} | низкий объём: {cv['volume_low']}\n"
        f"• Старая цена: {cv['stale']} | просрочено событие: {cv['expired']}\n"
        f"• Очередь событий: {pending}, вытеснено: {lost}\n")


def cmd_coverage(chat_id):
    if chat_id not in ADMIN_IDS:
        return
    tg_send(chat_id,coverage_text(),main_menu(True))


def cmd_coins(chat_id):
    syms=get_symbols()
    selected=scan_universe()
    explicit=set(syms)
    extra=[s for s in selected if s not in explicit]
    msg=f"📊 <b>МОНЕТЫ ({len(syms)} в базе)</b>\n"
    msg+=f"Отобрано для скана: {len(selected)}, авто-добавлено: {len(extra)}\n\n"
    msg+=', '.join(syms)
    if extra:
        msg+="\n\n<b>Автоматический список:</b> "+', '.join(extra)
    msg+="\n\n/coverage — фактический охват."
    tg_send(chat_id,msg[:3900],main_menu(True))


def cmd_addcoin(chat_id,arg):
    sym=arg.strip().upper()
    if not re.fullmatch(r'[A-Z0-9]{2,30}USDT',sym):
        tg_send(chat_id,"❌ Формат: /addcoin BTCUSDT",main_menu(True))
        return
    syms=get_symbols(refresh=True)
    if not symbols_configuration_fresh():
        tg_send(chat_id,"⚠️ Список БД не подтверждён; изменение отменено.",main_menu(True))
        return
    if sym not in syms:
        syms.append(sym)
    if set_symbols(syms) and set_auto_excluded(sym,False):
        tg_send(chat_id,f"✅ Сохранено: {sym}. Всего {len(syms)}. Проверка контракта при обновлении exchangeInfo.",main_menu(True))
    else:
        tg_send(chat_id,"⚠️ Не все настройки удалось сохранить; проверь /coins.",main_menu(True))


def cmd_delcoin(chat_id,arg):
    sym=arg.strip().upper()
    if not re.fullmatch(r'[A-Z0-9]{2,30}USDT',sym):
        tg_send(chat_id,"❌ Формат: /delcoin BTCUSDT",main_menu(True))
        return
    syms=[s for s in get_symbols(refresh=True) if s!=sym]
    if not symbols_configuration_fresh():
        tg_send(chat_id,"⚠️ Список БД не подтверждён; изменение отменено.",main_menu(True))
        return
    if set_auto_excluded(sym,True) and set_symbols(syms):
        tg_send(chat_id,f"✅ {sym} исключена из ручного и автоматического списка.",main_menu(True))
    else:
        tg_send(chat_id,"⚠️ Не все настройки удалось сохранить; проверь /coins.",main_menu(True))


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


def _grant_premium(uid, days, expected_username=None):
    days=int(days)
    if not 1<=days<=365:raise ValueError('Invalid days')
    with _premium_lock:
        try:
            sql="""UPDATE users SET premium_until=strftime('%Y-%m-%dT%H:%M:%f',
                max(julianday(?),coalesce(julianday(premium_until),0))+?, '+3 hours')||'+03:00',
                premium_notified=0 WHERE user_id=?"""
            args=(msk_now().isoformat(),days,uid)
            if expected_username is not None:
                clean=expected_username.strip().lstrip('@').lower()
                sql+=" AND (username_lower=? OR LOWER(REPLACE(username,'@',''))=?)"
                args+=(clean,clean)
            row=db_one(sql+' RETURNING premium_until',args,strict=True)
            if not row or not _parse_iso(row.get('premium_until')):raise RuntimeError('Grant not confirmed')
            return str(row['premium_until'])
        finally:invalidate_premium_cache(uid)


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
        days = int(days_raw)
        if not 1<=days<=365:raise ValueError
    except ValueError:
        tg_send(chat_id, "❌ Дни: 1–365. /giveuser @username 30; снять: /revokeuser @username", main_menu(True))
        return
    user = find_user_by_username(username_raw)
    if not user:
        tg_send(chat_id,
                f"❌ Пользователь {html.escape(username_raw)} не найден однозначно в базе. Используйте ID.\n"
                f"Возможно, он еще не нажимал /start в боте.",
                main_menu(True))
        return
    uid = int(user['user_id'])
    try:until = _grant_premium(uid, days, expected_username=username_raw)
    except Exception as e:
        log_error("premium_grant",e)
        tg_send(chat_id,"⚠️ Выдача не подтверждена БД. Проверьте срок в /refinfo по ID перед повтором.")
        return
    tg_send(chat_id,
            f"✅ Премиум {days}д выдан\n"
            f"👤 {html.escape(username_raw)} (ID: <code>{uid}</code>)\n"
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
        days = int(parts[1])
        if not 1<=days<=365:raise ValueError
    except ValueError:
        tg_send(chat_id, "❌ Формат: /give 123456 30 (1–365 дней); снять: /revoke 123456", main_menu(True))
        return
    exists = db_one('SELECT user_id FROM users WHERE user_id=?', (uid,))
    if not exists:
        tg_send(chat_id, f"❌ Пользователь {uid} не найден", main_menu(True))
        return
    try:until = _grant_premium(uid, days)
    except Exception as e:
        log_error("premium_grant",e)
        tg_send(chat_id,"⚠️ Выдача не подтверждена БД. Проверьте срок в /refinfo по ID перед повтором.")
        return
    tg_send(chat_id, f'✅ Премиум {days}д → {uid}\n📅 До: {until[:10]}', main_menu(True))
    try:
        tg_send(uid, f'🎉 Премиум на {days} дней активирован!')
    except Exception:
        pass


def _revoke_premium(uid=None,username=None):
    """Clear the expiry only. Preserve history, quotas, referral ledger and auto settings."""
    with _premium_lock:
        if username is not None:
            clean=username.strip().lstrip('@').lower()
            rows=db_all("SELECT user_id FROM users WHERE username_lower=? OR LOWER(REPLACE(username,'@',''))=? LIMIT 2",(clean,clean),strict=True)
            if len(rows)!=1:raise LookupError('Username not found uniquely')
            uid=int(rows[0]['user_id'])
        try:
            invalidate_premium_cache(uid)
            query="UPDATE users SET premium_until=NULL,premium_notified=2 WHERE user_id=?"
            args=(uid,)
            if username is not None:
                query+=" AND (username_lower=? OR LOWER(REPLACE(username,'@',''))=?)"
                args+=(clean,clean)
            row=db_one(query+" AND premium_until IS NOT NULL RETURNING user_id,premium_until",args,strict=True)
            if row is None:
                # Already Free is a no-op; do not send another revocation notice.
                check="SELECT user_id,premium_until FROM users WHERE user_id=?"
                if username is not None:check+=" AND (username_lower=? OR LOWER(REPLACE(username,'@',''))=?)"
                existing=db_one(check,args,strict=True)
                if existing is None:raise LookupError('User not found')
                if existing.get('user_id')!=uid or 'premium_until' not in existing or existing['premium_until'] is not None:
                    raise RuntimeError('Premium removal not confirmed')
                return uid,False
            if row.get('user_id')!=uid or 'premium_until' not in row or row['premium_until'] is not None:
                raise RuntimeError('Premium removal not confirmed')
            return uid,True
        finally:
            # Invalidate even after an uncertain transport result, since the
            # write could already have committed remotely.
            invalidate_premium_cache(uid)


def cmd_revoke(chat_id,arg='',by_username=False):
    if chat_id not in ADMIN_IDS:return
    target=arg.strip()
    fmt='/revokeuser @username' if by_username else '/revoke 123456'
    if by_username:
        clean=target.lstrip('@')
        if not re.fullmatch(r'[A-Za-z0-9_]{1,32}',clean):
            tg_send(chat_id,'Формат: '+fmt,main_menu(True));return
    else:
        if not re.fullmatch(r'[1-9][0-9]{0,18}',target) or int(target)>9223372036854775807:
            tg_send(chat_id,'Формат: '+fmt,main_menu(True));return
    try:
        uid,changed=_revoke_premium(username=clean) if by_username else _revoke_premium(uid=int(target))
    except LookupError:
        tg_send(chat_id,'❌ Пользователь не найден однозначно. Проверьте /refinfo или используйте ID.',main_menu(True));return
    except Exception as e:
        log_error('premium_revoke',e)
        tg_send(chat_id,'⚠️ Снятие Premium не подтверждено БД. Проверьте /refinfo по ID перед повтором.',main_menu(True));return
    if not changed:
        tg_send(chat_id,f'ℹ️ У пользователя <code>{uid}</code> уже нет Premium.',main_menu(True));return
    tg_send(chat_id,f'✅ Premium снят у пользователя <code>{uid}</code>. История и рефералы сохранены.',main_menu(True))
    # The expiry is already committed. A message failure cannot undo it.
    tg_send(uid,'ℹ️ Premium отключён администратором. Теперь действует бесплатный тариф.',main_menu(False))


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
                f'❌ Не найден: <code>{html.escape(q)}</code>\n\n'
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


# ==================== WEBHOOK ====================
_seen_updates = OrderedDict()
_seen_updates_lock = threading.Lock()
_UPDATE_TTL = 86400
_UPDATE_CACHE_MAX = 50000
_update_slots = threading.BoundedSemaphore(200)
_signal_slots = threading.BoundedSemaphore(20)
_ping_slots = threading.BoundedSemaphore(8)
_ADMIN_COMMANDS=frozenset("""/admin /active /adaptive /directions /direction /direction_stats /selection /pending
/news /news_digest /signal_debug /early /early_status /early_stats /candidates /selection24 /coverage /status /users
/lastusers /users30 /delivery /close_delivery /set_score /core /quality_audit /quality_paths /signal_stats /top /bancheck /force_scan
/reload_symbols /clear_cache /calibrate /errors /diag /coins /weight /rejects /scan_now /market /filters /interval
/ticker_debug /radar /reset_overrides /set_conf /set_ttl /set_rr /set_min_vol /quality /quality_strategy /quality_min
/quality_stats /balanced_stats /strategies /strategy /strategy_score /tf_score /tf_stats /meme_stats /shadow_stats
/confirm_stats /versions /toggle_strategy /toggle_symbol /regime /setups /barriers /barrier_watch /pending_history
/entry_recovery /test_strategy /vp /liq /liquidity /symbol /profile /cvd_status /cvd /atr_check /rsi /addcoin /delcoin
/broadcast_premium /broadcast /delete_signal /giveuser /refinfo /give /revoke /revokeuser""".split())
_PROCESS_START=time.monotonic()


def remember_update(upd_id):
    if not isinstance(upd_id,int) or isinstance(upd_id,bool):
        return False
    now = time.monotonic()
    with _seen_updates_lock:
        while _seen_updates and now-next(iter(_seen_updates.values())) > _UPDATE_TTL:
            _seen_updates.popitem(last=False)
        if upd_id in _seen_updates:
            return False
        _seen_updates[upd_id] = now
        while len(_seen_updates)>_UPDATE_CACHE_MAX:
            _seen_updates.popitem(last=False)
        return True


def process_update(update):
    try:
        # Дедупликация по точному ID, а не по максимальному ID.
        if not remember_update(update.get('update_id')):
            return

        if 'callback_query' in update:
            cq = update['callback_query']
            chat = cq.get('message',{}).get('chat',{})
            cid = chat.get('id')
            actor = cq.get('from',{}).get('id')
            if chat.get('type') != 'private' or cid is None or cid != actor:
                tg_answer_callback(cq.get('id'),'Доступно только в личном чате')
                return
            data = cq.get('data','')
            tg_answer_callback(cq.get('id'))
            if data == 'stats':
                cmd_stats(cid)
            elif isinstance(data,str) and data.startswith('tc_score:') and cid in ADMIN_IDS:
                cmd_set_score(cid,data.split(':',1)[1])
            elif data=='tc_quality' and cid in ADMIN_IDS:
                cmd_quality(cid)
            elif isinstance(data,str) and data.startswith('tc_qmode:') and cid in ADMIN_IDS:
                cmd_quality(cid,data.split(':',1)[1])
            elif isinstance(data,str) and data.startswith('tc_qstr:') and cid in ADMIN_IDS:
                cmd_quality_strategy(cid,' '.join(data.split(':')[1:]))
            elif isinstance(data,str) and data.startswith('tc_qmin:') and cid in ADMIN_IDS:
                cmd_quality_min(cid,data.split(':',1)[1])
            elif data=='tc_qstats' and cid in ADMIN_IDS:
                cmd_quality_stats(cid)
            elif data=='tc_balanced_stats' and cid in ADMIN_IDS:
                cmd_balanced_stats(cid)
            elif data=='tc_strategies' and cid in ADMIN_IDS:
                cmd_strategies(cid)
            elif isinstance(data,str) and data.startswith('tc_dir:') and cid in ADMIN_IDS:
                cmd_directions(cid,' '.join(data.split(':')[1:]))
            elif isinstance(data,str) and data.startswith('tc_dirstats:') and cid in ADMIN_IDS:
                cmd_direction_stats(cid,data.split(':',1)[1])
            elif isinstance(data,str) and data.startswith('tc_strategy:') and cid in ADMIN_IDS:
                cmd_strategy(cid,' '.join(data.split(':')[1:]))
            elif isinstance(data,str) and data.startswith('tc_strscore:') and cid in ADMIN_IDS:
                cmd_strategy_score(cid,' '.join(data.split(':')[1:]))
            elif data=='tc_tfscore' and cid in ADMIN_IDS:
                cmd_tf_score(cid)
            elif isinstance(data,str) and data.startswith('tc_tfscore:') and cid in ADMIN_IDS:
                cmd_tf_score(cid,' '.join(data.split(':')[1:]))
            elif data=='tc_tfstats' and cid in ADMIN_IDS:
                cmd_tf_stats(cid)
            elif data=='tc_shadow' and cid in ADMIN_IDS:
                cmd_shadow_stats(cid)
            elif data=='tc_confirms' and cid in ADMIN_IDS:
                cmd_confirm_stats(cid)
            elif data=='tc_versions' and cid in ADMIN_IDS:
                cmd_versions(cid)
            elif isinstance(data,str) and re.fullmatch(r'tc_users:[012]',data) and cid in ADMIN_IDS:
                cmd_lastusers(cid,int(data.rsplit(':',1)[1]))
            elif isinstance(data,str) and re.fullmatch(r'tc_user:[0-9]{1,20}',data) and cid in ADMIN_IDS:
                cmd_user_profile(cid,int(data.rsplit(':',1)[1]))
            elif data=='tc_delivery' and cid in ADMIN_IDS:
                cmd_delivery(cid)
            elif isinstance(data,str) and re.fullmatch(r'tc_auto:[01]',data):
                cmd_auto_signals(cid,int(data.rsplit(':',1)[1]))
            elif isinstance(data,str) and re.fullmatch(r'tc_news:[01]',data):
                cmd_daily_news_preference(cid,int(data.rsplit(':',1)[1]))
            elif isinstance(data,str) and re.fullmatch(r'tc_list:[amhr]:[0-9]{1,5}',data):
                _,mode,page=data.split(':')
                cmd_signal_list(cid,mode,int(page))
            elif isinstance(data,str) and data.startswith('close_'):
                try:
                    sid = int(data[6:])
                    row = db_one('SELECT a.id,a.symbol FROM active_signals a JOIN sent_signals s ON a.id=s.signal_id WHERE a.id=? AND s.user_id=? AND a.is_active=1',
                                 (sid,cid),strict=True)
                    if row and db_run('INSERT OR IGNORE INTO muted_signals(user_id,signal_id) VALUES (?,?)',(cid,sid)) is not None:
                        tg_send(cid,f"🔕 Обновления сигнала {sid} отключены только для вас.")
                    else:
                        tg_send(cid,'❌ Нет доступного активного сигнала')
                except Exception as e:
                    log_error('mute_signal',e)
            return

        if 'message' in update:
            m = update['message']
            cid = m['chat']['id']
            txt = m.get('text', '')
            u = m.get('from', {})
            if not u or m['chat'].get('type')!='private' or u.get('id')!=cid or not isinstance(txt,str):
                return
            txt=txt.strip()
            if txt.startswith('/'):
                txt=re.sub(r'^(/[^@\s]+)@[A-Za-z0-9_]+(?=\s|$)',r'\1',txt)
                if txt.lower() in ('/quality audit','/quality ahdit','/quality_ahdit','/quality_audit'):
                    txt='/quality_audit'
            if txt.strip()=='/ping':
                tg_send(cid,f'🟢 TRADE CENTER v{APP_VERSION} · на связи | аптайм {int(time.monotonic()-_PROCESS_START)//60}м')
                return
            is_admin = cid in ADMIN_IDS
            if is_admin and txt and txt.split(maxsplit=1)[0] in _ADMIN_COMMANDS:
                prem=True  # admin-only command does not need actor's user row or paid subscription
            else:
                args=txt[6:].strip() if txt=="/start" or txt.startswith("/start ") else ""
                if args:
                    ensure_user(cid,u.get("username",""),u.get("first_name",""),referral_id_from_start(args))
                else:
                    ensure_user(cid,u.get("username",""),u.get("first_name",""))
                prem = is_premium(cid)
            if txt=="/start" or txt.startswith("/start "):
                args = txt[6:].strip()
                cmd_start(cid, u.get('first_name', ''), args)
            elif txt.strip() == '🚀 СИГНАЛ':
                cmd_signal(cid)
            elif txt.strip() == '📊 СИГНАЛЫ':
                if not (prem or is_admin):
                    tg_send(cid,
                            "📊 <b>РАЗДЕЛ ДОСТУПЕН ТОЛЬКО В ПРЕМИУМ</b>\n\n"
                            f"💎 Подключить: {SUPPORT_USERNAME}",
                            main_menu(prem))
                else:
                    cmd_active(cid)
            elif txt.strip() == '🔔 АВТОСИГНАЛЫ' or txt.strip()=='/auto':
                cmd_auto_signals(cid)
            elif txt.strip() == '📋 МОИ СИГНАЛЫ':
                cmd_my_signals(cid)
            elif txt.strip() == '📈 СТАТИСТИКА':
                cmd_stats(cid)
            elif txt.strip() == '📜 ИСТОРИЯ':
                cmd_history(cid)
            elif txt.strip() == '📅 СЕГОДНЯ':
                cmd_stats_today(cid)
            elif txt.strip() == '📰 НОВОСТИ':
                cmd_daily_news_preference(cid)
            elif txt in ('👥 РЕФЕРАЛЫ','/referrals','/ref'):
                cmd_referrals(cid)
            elif txt.strip() == '💎 ПРЕМИУМ':
                cmd_premium(cid)
            elif txt.strip() == 'ℹ️ О НАС':
                cmd_about(cid)
            elif txt.strip() in ('❓ ПОМОЩЬ','/help'):
                cmd_help(cid)
            elif txt == '/active':
                cmd_active(cid)
            elif txt == '/my_signals':
                cmd_my_signals(cid)
            elif txt == '/history':
                cmd_history(cid)
            elif txt in ('/history_archive','/history archive'):
                cmd_history(cid,archive=True)
            elif txt == '/close_delivery' and is_admin:
                cmd_close_delivery(cid)
            elif txt == '/stats_today':
                cmd_stats_today(cid)
            elif txt == '/admin' and is_admin:
                cmd_admin(cid)
            elif txt == '/adaptive' and is_admin:
                cmd_adaptive(cid)
            elif txt in ('/directions','/direction') and is_admin:
                cmd_directions(cid)
            elif txt.startswith('/direction ') and is_admin:
                cmd_directions(cid,txt[len('/direction '):])
            elif is_admin and (txt=='/direction_stats' or txt.startswith('/direction_stats ')):
                cmd_direction_stats(cid,txt[len('/direction_stats'):])
            elif txt == '/selection' and is_admin:
                cmd_selection(cid)
            elif txt == '/pending' and is_admin:
                cmd_pending(cid)
            elif txt=='/winrate':
                cmd_daily_stats_previous(cid)
            elif txt=='/winrate_settings':
                cmd_daily_stats_preference(cid)
            elif txt=='/winrate_on':
                cmd_daily_stats_preference(cid,True)
            elif txt=='/winrate_off':
                cmd_daily_stats_preference(cid,False)
            elif txt=='/news_on':
                cmd_daily_news_preference(cid,True)
            elif txt=='/news_off':
                cmd_daily_news_preference(cid,False)
            elif txt=='/news_settings':
                cmd_daily_news_preference(cid)
            elif txt=='/news_digest' and is_admin:
                cmd_daily_news_status(cid)
            elif is_admin and (txt=='/news' or txt.startswith('/news ')):
                cmd_public_news(cid,txt[len('/news'):])
            elif txt=='/news':
                cmd_daily_news_preference(cid)
            elif txt.startswith('/news '):
                sym=txt[6:].strip().upper()
                if re.fullmatch(r'[A-Z0-9]{2,26}USDT',sym):
                    tg_send(cid,user_news_headlines(sym),main_menu(prem))
                else:tg_send(cid,'Формат: /news SOLUSDT',main_menu(prem))
            elif is_admin and txt.startswith('/signal_debug '):
                cmd_signal_debug(cid,txt[len('/signal_debug '):])
            elif txt in ('/early','/early_status') and is_admin:
                cmd_early(cid)
            elif txt=='/early_stats' and is_admin:
                cmd_early_stats(cid)
            elif is_admin and (txt=='/candidates' or txt.startswith('/candidates ')):
                cmd_candidates(cid,txt[len('/candidates'):])
            elif is_admin and (txt=='/selection24' or txt.startswith('/selection24 ')):
                cmd_selection24(cid,txt[len('/selection24'):])
            elif txt == '/coverage' and cid in ADMIN_IDS:
                cmd_coverage(cid)
            elif txt == '/status' and is_admin:
                cmd_status(cid)
            elif txt == '/users' and is_admin:
                cmd_users(cid)
            elif txt in ('/lastusers','/users30') and is_admin:
                cmd_lastusers(cid)
            elif txt == '/delivery' and is_admin:
                cmd_delivery(cid)
            elif (txt=='/set_score' or txt.startswith('/set_score ')) and is_admin:
                cmd_set_score(cid,txt[len('/set_score'):].strip())
            elif is_admin and (txt=='/core' or txt.startswith('/core ')):
                cmd_core(cid,txt[len('/core'):])
            elif txt=='/quality_paths':
                if is_admin:cmd_quality_paths(cid)
                else:tg_send(cid,'Команда доступна администратору.')
            elif txt=='/quality_audit':
                if is_admin:cmd_quality_audit(cid)
                else:tg_send(cid,'Команда доступна администратору.')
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
            elif (txt=='/calibrate' or txt.startswith('/calibrate ')) and is_admin:
                cmd_calibrate(cid,txt[len('/calibrate'):].strip())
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
            elif txt == '/ticker_debug' and is_admin:
                cmd_ticker_debug(cid)
            elif (txt=='/radar' or txt.startswith('/radar ')) and is_admin:
                cmd_radar(cid,txt[6:].strip())
            elif txt == '/reset_overrides' and is_admin:
                cmd_reset_overrides(cid)
            elif txt.startswith('/set_conf ') and is_admin:
                cmd_set_conf(cid, txt.replace('/set_conf', '', 1).strip())
            elif (txt=='/set_ttl' or txt.startswith('/set_ttl ')) and is_admin:
                cmd_set_ttl(cid, txt.replace('/set_ttl', '', 1).strip())
            elif txt.startswith('/set_rr ') and is_admin:
                cmd_set_rr(cid, txt.replace('/set_rr', '', 1).strip())
            elif txt.startswith('/set_min_vol ') and is_admin:
                cmd_set_min_vol(cid, txt.replace('/set_min_vol', '', 1).strip())
            elif (txt=='/quality' or txt.startswith('/quality ')) and is_admin:
                cmd_quality(cid,txt[len('/quality'):].strip())
            elif (txt=='/quality_strategy' or txt.startswith('/quality_strategy ')) and is_admin:
                cmd_quality_strategy(cid,txt[len('/quality_strategy'):].strip())
            elif (txt=='/quality_min' or txt.startswith('/quality_min ')) and is_admin:
                cmd_quality_min(cid,txt[len('/quality_min'):].strip())
            elif txt=='/quality_stats' and is_admin:
                cmd_quality_stats(cid)
            elif txt=='/balanced_stats' and is_admin:
                cmd_balanced_stats(cid)
            elif txt=='/strategies' and is_admin:
                cmd_strategies(cid)
            elif (txt=='/strategy' or txt.startswith('/strategy ')) and is_admin:
                cmd_strategy(cid,txt[len('/strategy'):].strip())
            elif (txt=='/strategy_score' or txt.startswith('/strategy_score ')) and is_admin:
                cmd_strategy_score(cid,txt[len('/strategy_score'):].strip())
            elif (txt=='/tf_score' or txt.startswith('/tf_score ')) and is_admin:
                cmd_tf_score(cid,txt[len('/tf_score'):].strip())
            elif txt=='/tf_stats' and is_admin:
                cmd_tf_stats(cid)
            elif txt=='/meme_stats' and is_admin:
                cmd_meme_stats(cid)
            elif txt=='/shadow_stats' and is_admin:
                cmd_shadow_stats(cid)
            elif (txt=='/confirm_stats' or txt.startswith('/confirm_stats ')) and is_admin:
                cmd_confirm_stats(cid,txt[len('/confirm_stats'):].strip())
            elif txt=='/versions' and is_admin:
                cmd_versions(cid)
            elif txt.startswith('/toggle_strategy') and is_admin:
                cmd_toggle_strategy(cid, txt.replace('/toggle_strategy', '', 1).strip())
            elif txt.startswith('/toggle_symbol') and is_admin:
                cmd_toggle_symbol(cid, txt.replace('/toggle_symbol', '', 1).strip())
            elif txt.startswith('/regime ') and is_admin:
                cmd_regime(cid, txt.replace('/regime', '', 1).strip())
            elif txt=='/setups' and is_admin:
                cmd_setups(cid)
            elif is_admin and (txt=='/barriers' or txt.startswith('/barriers ')):
                cmd_barriers(cid,txt[len('/barriers'):])
            elif txt=='/barrier_watch' and is_admin:
                cmd_barrier_watch(cid)
            elif is_admin and (txt=='/pending_history' or txt.startswith('/pending_history ')):
                cmd_pending_history(cid,txt[len('/pending_history'):])
            elif txt == '/entry_recovery' and is_admin:
                cmd_entry_recovery(cid)
            elif txt.startswith('/test_strategy ') and is_admin:
                cmd_test_strategy(cid, txt.replace('/test_strategy', '', 1).strip())
            elif txt.startswith('/vp ') and is_admin:
                cmd_vp(cid, txt.replace('/vp', '', 1).strip())
            elif (txt=='/liquidity' or txt.startswith('/liquidity ')) and is_admin:
                cmd_liquidity(cid,txt[len('/liquidity'):])
            elif (txt=='/liq' or txt.startswith('/liq ')) and is_admin:
                cmd_liq(cid, txt.replace('/liq', '', 1).strip())
            elif txt.startswith('/symbol ') and is_admin:
                cmd_symbol(cid, txt.replace('/symbol', '', 1).strip())
            elif txt.startswith('/profile ') and is_admin:
                cmd_profile(cid, txt.replace('/profile', '', 1).strip())
            elif txt == '/cvd_status' and is_admin:
                cmd_cvd_status(cid)
            elif (txt=='/cvd' or txt.startswith('/cvd ')) and is_admin:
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
            elif is_admin and (txt=='/revokeuser' or txt.startswith('/revokeuser ')):
                cmd_revoke(cid,txt[len('/revokeuser'):],by_username=True)
            elif is_admin and (txt=='/revoke' or txt.startswith('/revoke ')):
                cmd_revoke(cid,txt[len('/revoke'):])
            elif txt.startswith('/giveuser ') and is_admin:
                cmd_give_user(cid, txt.replace('/giveuser', '', 1).strip())
            elif txt.startswith('/refinfo ') and is_admin:
                cmd_refinfo(cid, txt.replace('/refinfo', '', 1).strip())
            elif txt.startswith('/give ') and is_admin:
                cmd_give_id(cid, txt.replace('/give', '', 1).strip())
    except Exception as e:
        tb = traceback.format_exc()
        log_error('update', f'{e} | {tb[-300:]}')
        try:
            if 'cid' in locals() and isinstance(cid,int) and 'message' in update and update['message'].get('chat',{}).get('type')=='private':
                tg_send(cid,'⚠️ Не удалось подтвердить обработку команды. Проверьте результат перед повтором.')
        except Exception:pass
        return False


update_pool = ThreadPoolExecutor(max_workers=10)
signal_pool = ThreadPoolExecutor(max_workers=2, thread_name_prefix='signal')
ping_pool = ThreadPoolExecutor(max_workers=2, thread_name_prefix='tg_ping')

_health_active_cache = {'c': None, 'ts': 0, 'attempt': 0, 'read_ok': False}
_health_lock = threading.Lock()


_inbox_enqueued=set()
_inbox_chat_busy=set()
_inbox_lock=threading.Lock()
_inbox_wake=threading.Event()


def update_lane(update):
    m=update.get('message') or {};txt=m.get('text','') if isinstance(m,dict) else ''
    return 'ping' if txt=='/ping' else 'signal' if txt=='🚀 СИГНАЛ' else 'normal'


def accept_telegram_update(update):
    uid=update.get('update_id')
    if not isinstance(uid,int) or isinstance(uid,bool) or uid<0:return False
    lane=update_lane(update)
    if lane=='ping':
        if not _ping_slots.acquire(blocking=False):return False
        try:ping_pool.submit(_run_update,update,_ping_slots)
        except RuntimeError:_ping_slots.release();return False
        return True
    payload=json.dumps(update,ensure_ascii=False,separators=(',',':'),allow_nan=False)
    if len(payload.encode('utf-8'))>512*1024:return False
    inserted=db_one(f"INSERT OR IGNORE INTO {UPDATE_INBOX}(update_id,payload,lane,created_at) VALUES (?,?,?,?) RETURNING update_id",
               (uid,payload,lane,int(time.time())),strict=True)
    # The INSERT may be ignored on a duplicate; ensure acknowledged row exists.
    if not inserted and not db_one(f'SELECT update_id FROM {UPDATE_INBOX} WHERE update_id=?',(uid,),strict=True):return False
    _inbox_wake.set();return True


def recover_update_inbox():
    # Under the documented single-instance deployment rule. Unknown execution
    # must not automatically repeat an admin grant or a signal request.
    db.execute(f"UPDATE {UPDATE_INBOX} SET status='uncertain',reason='interrupted while executing',finished_at=?,payload='' WHERE status='claimed'",(int(time.time()),),strict=True)


def inbox_chat_key(payload,uid):
    try:
        u=json.loads(payload);chat=(u.get('message') or (u.get('callback_query') or {}).get('message') or {}).get('chat') or {}
        return ('chat',chat['id']) if isinstance(chat.get('id'),int) else ('update',uid)
    except Exception:return ('update',uid)


def run_inbox_update(row,slot,chat_key=None):
    uid=int(row['update_id']);chat_key=chat_key or inbox_chat_key(row['payload'],uid)
    try:
        claim=db_one(f"UPDATE {UPDATE_INBOX} SET status='claimed' WHERE update_id=? AND status='pending' RETURNING update_id",(uid,),strict=True)
        if not claim:return
        try:
            outcome=process_update(json.loads(row['payload']))
            status,reason=('uncertain','handler error') if outcome is False else ('done','')
        except Exception as e:
            log_error('inbox_handler',e);status,reason='uncertain','handler exception'
        db.execute(f"UPDATE {UPDATE_INBOX} SET status=?,reason=?,finished_at=?,payload='' WHERE update_id=? AND status='claimed'",
                   (status,reason,int(time.time()),uid),strict=True)
    except Exception as e:log_error('telegram_inbox',e)
    finally:
        with _inbox_lock:
            _inbox_enqueued.discard(uid);_inbox_chat_busy.discard(chat_key)
        slot.release();_inbox_wake.set()


def dispatch_inbox_once():
    # Scan pending in receipt order. Older same-chat requests cannot race the
    # first /start referral. Unrelated slow scans do not block other chats.
    rows=db_all(f"SELECT update_id,payload,lane FROM {UPDATE_INBOX} WHERE status='pending' ORDER BY update_id LIMIT 250",strict=True)
    n=0;blocked=set()
    for row in rows:
        uid=int(row['update_id']);key=inbox_chat_key(row['payload'],uid)
        slot,pool=(_signal_slots,signal_pool) if row['lane']=='signal' else (_update_slots,update_pool)
        if key in blocked:continue
        with _inbox_lock:
            if uid in _inbox_enqueued or key in _inbox_chat_busy or not slot.acquire(blocking=False):
                blocked.add(key);continue
            _inbox_enqueued.add(uid);_inbox_chat_busy.add(key)
        blocked.add(key)
        try:pool.submit(run_inbox_update,row,slot,key);n+=1
        except RuntimeError:
            with _inbox_lock:_inbox_enqueued.discard(uid);_inbox_chat_busy.discard(key)
            slot.release()
    return n


def telegram_inbox_loop():
    while not _stop_event.is_set():
        _inbox_wake.clear()
        try:dispatch_inbox_once()
        except Exception as e:log_error('telegram_inbox_loop',e)
        # If a webhook/worker set the event during the query, wait returns
        # immediately. Fall back to polling for previously persisted updates.
        _inbox_wake.wait(15)


def start_polling():
    r=requests.post(f'https://api.telegram.org/bot{TOKEN}/deleteWebhook',
                    json={'drop_pending_updates':False},timeout=15)
    if r.status_code!=200 or not r.json().get('ok'):
        raise RuntimeError('Telegram deleteWebhook failed; polling not started')
    threading.Thread(target=telegram_polling_loop,daemon=True,name='telegram_polling').start()


def telegram_polling_loop():
    offset=None
    while not _stop_event.is_set():
        try:
            args={'timeout':25,'allowed_updates':['message','callback_query'],'limit':25}
            if offset is not None:
                args['offset']=offset
            r=requests.post(f'https://api.telegram.org/bot{TOKEN}/getUpdates',json=args,timeout=35)
            if r.status_code==409:
                log_error('TelegramPolling','409 conflict: another webhook or polling instance; stopped')
                return
            if r.status_code==429:
                _stop_event.wait(min(120,max(1,_tg_retry_after(r))))
                continue
            if r.status_code!=200 or not r.json().get('ok'):
                _stop_event.wait(10)
                continue
            updates=r.json().get('result',[])
            for update in sorted(updates,key=lambda x:x.get('update_id',0)):
                if _stop_event.is_set():
                    return
                if isinstance(update.get('update_id'),int):
                    if not accept_telegram_update(update):break
                    offset=update['update_id']+1
        except Exception as e:
            log_error('TelegramPolling',e)
            _stop_event.wait(10)


def _run_update(update,slot):
    try:
        process_update(update)
    finally:
        slot.release()


@app.route('/webhook', methods=['POST'])
def webhook():
    if TELEGRAM_MODE!='webhook':return jsonify({'ok':False}),409
    supplied=request.headers.get('X-Telegram-Bot-Api-Secret-Token','')
    if not WEBHOOK_SECRET or not hmac.compare_digest(supplied.encode(),WEBHOOK_SECRET.encode()):return jsonify({'ok':False}),403
    if request.content_length and request.content_length>512*1024:return jsonify({'ok':False}),413
    d=request.get_json(silent=True)
    if not isinstance(d,dict) or not isinstance(d.get('update_id'),int):return jsonify({'ok':False}),400
    try:
        if not accept_telegram_update(d):return jsonify({'ok':False}),503
    except Exception as e:
        log_error('webhook_inbox',e);return jsonify({'ok':False}),503
    return jsonify({'ok':True})


def health_active_count():
    # A transport failure is NOT an empty table. Keep the last confirmed count
    # marked stale, or None before the first successful read.
    now=time.time()
    with _health_lock:
        if now-_health_active_cache['attempt']>30:
            _health_active_cache['attempt']=now
            try:
                rows=db.execute('SELECT COUNT(*) AS c FROM active_signals WHERE is_active=1',
                                retries=0,strict=True)
                if len(rows)!=1 or rows[0].get('c') is None or int(rows[0]['c'])<0:
                    raise RuntimeError('invalid active signal count')
                _health_active_cache.update(c=int(rows[0]['c']),ts=time.time(),read_ok=True)
            except Exception as e:
                _health_active_cache['read_ok']=False
                log_error('health_active_count',e)
        stamp=_health_active_cache['ts']
        return dict(count=_health_active_cache['c'],read_ok=_health_active_cache['read_ok'],
                    age_sec=max(0,round(time.time()-stamp)) if stamp else None)


@app.route('/')
def health():
    # Public Render health probe only. No raw TOP-1, entry, direction, symbols,
    # candidates, database reads, account information or exchange internals.
    return jsonify({'status':'ok','app_version':APP_VERSION})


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
    url = f'{RENDER_URL}/webhook'
    try:
        r = requests.post(f'https://api.telegram.org/bot{TOKEN}/setWebhook',
                          json={'url': url, 'secret_token': WEBHOOK_SECRET, 'drop_pending_updates': False,
                                'allowed_updates': ['message', 'callback_query']},
                          timeout=10)
        return r.status_code == 200 and r.json().get('ok')
    except Exception as e:
        log_error('set_webhook', e)
        return False


# ==================== BACKGROUND ====================
DAILY_STATS_TABLE='daily_stats_v1705'
DAILY_STATS_OUTBOX='daily_stats_delivery_v1705'
DAILY_STATS_ENABLED=os.getenv('DAILY_STATS_ENABLED','1')=='1'
DAILY_STATS_TIME=os.getenv('DAILY_STATS_TIME','00:05').strip()
if not re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d',DAILY_STATS_TIME):DAILY_STATS_TIME='00:05'
_daily_stats_lock=threading.Lock()

def init_daily_stats_schema():
    db.execute('ALTER TABLE users ADD COLUMN daily_stats INTEGER NOT NULL DEFAULT 1',
               ignore_errors=('duplicate column name','already exists'),strict=True)
    if 'daily_stats' not in {r.get('name') for r in db_all('PRAGMA table_info(users)',strict=True)}:
        raise RuntimeError('daily_stats preference migration failed')
    db.execute(f"""CREATE TABLE IF NOT EXISTS {DAILY_STATS_TABLE} (
        day TEXT PRIMARY KEY, message TEXT NOT NULL, created_at INTEGER NOT NULL,
        expires_at INTEGER NOT NULL, populated INTEGER NOT NULL DEFAULT 0)""",strict=True)
    db.execute(f"""CREATE TABLE IF NOT EXISTS {DAILY_STATS_OUTBOX} (
        day TEXT NOT NULL, user_id INTEGER NOT NULL, status TEXT NOT NULL,
        attempts INTEGER NOT NULL DEFAULT 0, next_try INTEGER NOT NULL,
        updated_at INTEGER NOT NULL, last_error TEXT NOT NULL DEFAULT '',
        PRIMARY KEY(day,user_id))""",strict=True)
    db.execute(f'CREATE INDEX IF NOT EXISTS idx_daily_stats_due ON {DAILY_STATS_OUTBOX}(day,status,next_try)',strict=True)

def daily_stats_rows(start,end):
    # The complete previous Moscow calendar day; no future or shadow records.
    return db_all("""SELECT id,symbol,direction,result,pnl_pct,entry,stop_loss,strategy,release_version,score_features
        FROM signal_history WHERE closed_at>=? AND closed_at<? AND lifecycle_version=? AND engine_version=?
        AND pnl_pct IS NOT NULL AND result IN ('tp1','tp2','tp3','sl','expired')
        ORDER BY closed_at,id""",(start.isoformat(),end.isoformat(),LIFECYCLE_VERSION,ENGINE_VERSION),strict=True)

def daily_stats_message(rows,day):
    vals=[(r,v) for r in rows if (v:=history_net_r(r)) is not None]
    n=len(vals);w=sum(v>1e-8 for _,v in vals);l=sum(v< -1e-8 for _,v in vals)
    wr=f'{w/n*100:.1f}%' if n else 'н/д'
    pnl=sum(float(r['pnl_pct'])-history_model_cost(r) for r,_ in vals)
    ttl=sum(r.get('result')=='expired' for r,_ in vals)
    lines=[f'📊 <b>ИТОГИ ДНЯ · {day.strftime("%d.%m.%Y")}</b>',f'{EXCHANGE_NAME} · закрытия 00:00–24:00 МСК',
           '',f'Закрыто: {len(rows)} | в расчёте: {n}',f'🟢 Прибыльных: {w} | 🔴 Убыточных: {l} | ⚪ Нулевых: {n-w-l}',
           f'⏰ TTL: {ttl}',f'🎯 Win Rate (net): <b>{wr}</b>']
    if n:
        lines.extend([f'Сумма модельных net R: {sum(v for _,v in vals):+.2f}R',
                      f'Сумма модельных net PnL: {pnl:+.2f}%'])
    if len(rows)!=n:lines.append(f'Исключено из net-расчёта: {len(rows)-n} (некорректные данные риска).')
    if not n:lines.append('Нет пригодных закрытых сигналов; винрейт не рассчитывается.')
    elif n<20:lines.append('Малая выборка; не прогноз.')
    lines.extend(['','Модель частичных TP с расходами; не фактическая доходность депозита.',
                  'Все версии текущей биржи; данные на момент отчёта. Отключить: /winrate_off'])
    return '\n'.join(lines)

def daily_stats_job(now=None):
    if not DAILY_STATS_ENABLED:return None
    now=msk_now() if now is None else now.astimezone(MSK_TZ)
    hh,mm=map(int,DAILY_STATS_TIME.split(':'))
    if (now.hour,now.minute)<(hh,mm):return None
    end=now.replace(hour=0,minute=0,second=0,microsecond=0)
    start=end-timedelta(days=1);day=start.strftime('%Y-%m-%d')
    row=db_one(f'SELECT * FROM {DAILY_STATS_TABLE} WHERE day=?',(day,),strict=True)
    if row:return row
    rows=daily_stats_rows(start,end)
    message=daily_stats_message(rows,start)
    expiry=int((end+timedelta(days=1)).timestamp())
    db.execute(f"""INSERT OR IGNORE INTO {DAILY_STATS_TABLE}(day,message,created_at,expires_at)
                VALUES (?,?,?,?)""",(day,message,int(now.timestamp()),expiry),strict=True)
    row=db_one(f'SELECT * FROM {DAILY_STATS_TABLE} WHERE day=?',(day,),strict=True)
    if row:
        cutoff=(start-timedelta(days=30)).strftime('%Y-%m-%d')
        try:
            db.execute(f'DELETE FROM {DAILY_STATS_OUTBOX} WHERE day<?',(cutoff,),strict=True)
            db.execute(f'DELETE FROM {DAILY_STATS_TABLE} WHERE day<?',(cutoff,),strict=True)
        except Exception as exc:log_error('daily_stats_cleanup',exc)
    return row

def daily_stats_tick():
    if not _daily_stats_lock.acquire(blocking=False):return 0
    try:
        job=daily_stats_job()
        if job is None:return 0
        enqueue_daily_news(job,int(time.time()),DAILY_STATS_TABLE,DAILY_STATS_OUTBOX,'daily_stats')
        return deliver_daily_news_batch(job,outbox=DAILY_STATS_OUTBOX,pref='daily_stats')
    finally:_daily_stats_lock.release()

def daily_stats_loop():
    while not _stop_event.is_set():
        try:count=daily_stats_tick()
        except Exception as exc:
            log_error('daily_stats',exc);count=0
        _stop_event.wait(5 if count else 30)

def cmd_daily_stats_previous(chat_id):
    try:
        end=msk_now().replace(hour=0,minute=0,second=0,microsecond=0)
        start=end-timedelta(days=1)
        # Manual read-only fresh report; no enqueue or quota consumption.
        tg_send(chat_id,daily_stats_message(daily_stats_rows(start,end),start)+
                '\nНастройки: /winrate_settings')
    except Exception as exc:
        log_error('daily_stats_manual',exc)
        tg_send(chat_id,'⚠️ Отчёт недоступен: ошибка базы.')

def cmd_daily_stats_preference(chat_id,enabled=None):
    try:
        if enabled is not None:
            db.execute('UPDATE users SET daily_stats=? WHERE user_id=?',(int(bool(enabled)),chat_id),strict=True)
        row=db_one('SELECT daily_stats FROM users WHERE user_id=?',(chat_id,),strict=True)
        if not row:tg_send(chat_id,'Сначала отправьте /start.');return
        on=row.get('daily_stats')==1
        if enabled is not None and on!=bool(enabled):raise RuntimeError('daily stats preference not persisted')
        tg_send(chat_id,f'📊 Ежедневный винрейт: {"включён" if on else "выключен"}\n'
                f'В {DAILY_STATS_TIME} МСК за предыдущие сутки. /winrate_on · /winrate_off'
                +('\nРассылка отключена на стороне бота.' if not DAILY_STATS_ENABLED else ''))
    except Exception as exc:
        log_error('daily_stats_preference',exc)
        tg_send(chat_id,'⚠️ Не удалось подтвердить настройку винрейта.')

def lifecycle_loop():
    while not _stop_event.is_set():
        try:
            close_signals_by_klines()
        except Exception as e:
            log_error('lifecycle_loop',e)
        _stop_event.wait(PARTIAL_TP_CHECK_INTERVAL)


def sqlite_backup_loop():
    if DB_MODE!='sqlite' or not SQLITE_BACKUP_DIR or not isinstance(db,SQLiteDB):
        return
    directory=os.path.abspath(SQLITE_BACKUP_DIR)
    while not _stop_event.is_set():
        try:
            os.makedirs(directory,exist_ok=True)
            today=msk_now().strftime('%Y%m%d')
            target=os.path.join(directory,f'trade_center-{today}.db')
            if not os.path.exists(target):
                db.backup(target)
            backups=sorted(name for name in os.listdir(directory) if re.fullmatch(r'trade_center-\d{8}\.db',name))
            for name in backups[:-7]:
                os.unlink(os.path.join(directory,name))
        except Exception as e:
            log_error('sqlite_backup',e)
        _stop_event.wait(3600)


def scanner_loop():
    logger.info('🚀 Сканер запущен')
    _stop_event.wait(30)
    last_premium_check = last_cleanup = 0
    while not _stop_event.is_set():
        now = time.time()
        try:
            scanner.scan_once()
        except Exception as e:
            log_error('scan_loop',e)
        if now-last_premium_check > 3600:
            try:
                check_premium_notifications()
            except Exception as e:
                log_error('premium_loop',e)
            last_premium_check = now
        if now-last_cleanup > 86400:
            try:
                cutoff = (msk_now()-timedelta(days=SENT_SIGNALS_TTL_DAYS)).isoformat()
                db_run('DELETE FROM sent_signals WHERE sent_at < ? AND signal_id NOT IN (SELECT id FROM active_signals WHERE is_active=1)',(cutoff,))
                db_run('DELETE FROM muted_signals WHERE signal_id NOT IN (SELECT id FROM active_signals WHERE is_active=1)')
                db_run("DELETE FROM close_delivery_v1593 WHERE status<>'pending' AND created_at<?",(int(now)-30*86400,))
                db_run(f"DELETE FROM {PARTIAL_OUTBOX} WHERE status<>'pending' AND created_at<?",(int(now)-30*86400,))
                db_run(f"DELETE FROM {DISPATCH_TABLE} WHERE attempted_at<? AND signal_id NOT IN (SELECT id FROM active_signals WHERE is_active IN (1,2))",(cutoff,))
                db_run(f"DELETE FROM {UPDATE_INBOX} WHERE status IN ('done','uncertain') AND finished_at<?",(int(now)-30*86400,))
                db_run(f'DELETE FROM {JOURNAL_TABLE} WHERE observed_at < ?',((msk_now()-timedelta(days=JOURNAL_RETENTION_DAYS)).isoformat(),))
                db_run(f'DELETE FROM {SHADOW_TABLE} WHERE is_active=0 AND closed_at<?',(cutoff,))
                db_run(f"DELETE FROM {SMART_TABLE} WHERE status<>'waiting' AND deadline_ms<?",(int((now-30*86400)*1000),))
            except Exception as e:
                log_error('cleanup_loop',e)
            last_cleanup = now
        _reset_reject_stats_if_needed()
        _stop_event.wait(.25 if candle_events.status()[0] else 1)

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


# ==================== OFFLINE CSV BACKTEST ====================
def load_replay_csv(path):
    df=pd.read_csv(path)
    required=['timestamp','open','high','low','close','volume']
    if not set(required)<=set(df.columns):
        raise ValueError('CSV requires: '+','.join(required))
    if pd.api.types.is_numeric_dtype(df['timestamp']):
        ts=pd.to_numeric(df['timestamp'],errors='raise')
        if not np.isfinite(ts).all() or not (ts==ts.astype('int64')).all():
            raise ValueError('timestamp must be integer milliseconds')
        df['timestamp']=ts.astype('int64')
    else:
        dt=pd.to_datetime(df['timestamp'],utc=True,errors='raise')
        df['timestamp']=dt.astype('datetime64[ns, UTC]').astype('int64')//1_000_000
    if len(df)<2 or df['timestamp'].duplicated().any() or not (df['timestamp'].diff().iloc[1:]==60000).all() or (df['timestamp']%60000!=0).any():
        raise ValueError('CSV 1m: timestamps ascending, unique, UTC minute-aligned, without gaps')
    for col in required[1:]:
        df[col]=pd.to_numeric(df[col],errors='raise')
    if not np.isfinite(df[required[1:]].to_numpy(dtype=float)).all():
        raise ValueError('Non-finite OHLCV')
    if ((df[['open','high','low','close']]<=0).any().any() or (df['volume']<0).any()
        or (df['high']<df[['open','low','close']].max(axis=1)).any()
        or (df['low']>df[['open','high','close']].min(axis=1)).any()):
        raise ValueError('Invalid OHLCV')
    for col in ('taker_buy_volume','open_interest','funding_rate_pct'):
        if col in df:
            df[col]=pd.to_numeric(df[col],errors='raise')
            if np.isinf(df[col]).any():
                raise ValueError(f'Infinite {col}')
    if 'taker_buy_volume' not in df:
        df['taker_buy_volume']=float('nan')
        df.attrs['missing_taker_buy']=True
    elif (df['taker_buy_volume'].isna() | (df['taker_buy_volume']<0) | (df['taker_buy_volume']>df['volume'])).any():
        raise ValueError('Invalid taker_buy_volume')
    return df


def replay_aggregate(df,tf):
    step=INTERVAL_MS[tf]
    tmp=df.assign(bucket=df['timestamp']//step*step)
    g=tmp.groupby('bucket',sort=True)
    a=g.agg(open=('open','first'),high=('high','max'),low=('low','min'),
            close=('close','last'),volume=('volume','sum'),
            count=('timestamp','size'))
    a['taker_buy_volume']=g['taker_buy_volume'].sum(min_count=1)
    a=a[a['count']==step//60000].drop(columns='count').reset_index().rename(columns={'bucket':'timestamp'})
    a['close_time']=a['timestamp']+step-1
    a['closed']=True
    a['taker_buy_volume']=a['taker_buy_volume'].astype(object).where(a['taker_buy_volume'].notna(),None)
    return a.to_dict('records')


def replay_slice(bars,ends,decision):
    from bisect import bisect_right
    i=bisect_right(ends,decision)
    return bars[max(0,i-150):i]


def replay_trade(c,bars,i,fee_bps,slippage_bps,funding_bps):
    # Offline approximation: no fill until a minute open is in the confirmed
    # TVH zone after a full contest. Do not invent intrabar tick order or fills.
    original_stamp=int(c['decision_ms'])
    if int(bars[i]['timestamp'])!=original_stamp:return None,'missing_entry'
    plan=smart_entry_plan(dict(c,status='eligible'))
    if plan is None:return None,'replay_plan_invalid'
    earliest=original_stamp+SELECTION_COLLECT_SEC*1000
    deadline=earliest+SMART_WAIT_MIN.get(c.get('_tf'),20)*60000
    if c['strategy'] in ('meme_reversal','pump_dump','early_impulse'):
        deadline=min(deadline,original_stamp+600000)
    sign=1 if c['direction']=='LONG' else -1
    sl=plan['stop_loss'];tp=plan['take_profit1'];e=plan['entry']
    drift=min(e*SMART_ENTRY_MAX_DRIFT,abs(e-sl)*.10)
    filled=False
    for j in range(i,len(bars)):
        bar=bars[j];start=int(bar['timestamp'])
        if start>=deadline:break
        entry=float(bar['open'])
        if not (sl<entry<tp if sign==1 else tp<entry<sl):
            return None,'replay_invalid_before_entry'
        if start>=earliest and 0<=sign*(e-entry)<=drift:
            test=dict(plan,entry=entry)
            if (validate_signal_levels(test) and target_guard_valid(test) and
                (not frozen_entry_setup(plan) or breakout_entry_allowed(plan,entry))):
                i=j; c=plan; filled=True;break
        if (float(bar['low'])<=sl or float(bar['high'])>=tp) if sign==1 else (float(bar['high'])>=sl or float(bar['low'])<=tp):
            return None,'replay_invalid_before_entry'
    if not filled:return None,'replay_no_touch'
    risk=abs(entry-c['stop_loss'])/entry*100
    if risk<c.get('_min_risk',0)-1e-6 or risk>c.get('_max_risk',float('inf'))+1e-6:
        return None,'fill_risk_outside_profile'
    if weighted_rr(test)<c.get('_min_rr',1.0):
        return None,'fill_rr_low'
    entry_veto=entry_plan_quality_reason(test)
    if entry_veto:return None,'fill_'+entry_veto
    expires=start+int(c['_ttl']*3600000)
    state=dict(direction=c['direction'],entry=entry,stop_loss=c['stop_loss'],
               tp1=c['take_profit1'],tp2=c['take_profit2'],tp3=c['take_profit3'],
               created_at=datetime.fromtimestamp(start/1000,timezone.utc).isoformat(),
               expires_at=datetime.fromtimestamp(expires/1000,timezone.utc).isoformat(),
               lifecycle_version=LIFECYCLE_VERSION,tracking_stop=c['stop_loss'],
               release_version=RELEASE_VERSION,score_features=feature_snapshot(c))
    last=min(expires,int(bars[-1]['timestamp'])+60000)
    stop_i=min(len(bars),i+int(math.ceil((expires-start)/60000)))
    result=advance_signal(state,bars[i:stop_i],last)
    if not result or not result['result']:
        return None,'unfinished'
    hours=(result['closed_ms']-start)/3600000
    costs=2*(fee_bps+slippage_bps)/100+funding_bps/100*max(0,hours)/8
    net=result['realized']-costs
    return dict(strategy=c['strategy'],direction=c['direction'],score=c['confidence'],tier=c['tier'],
                entry_ms=start,closed_ms=result['closed_ms'],result=result['result'],
                gross_pct=result['realized'],net_pct=net,net_r=net/risk,timeframe=c.get('_tf'),
                mfe_r=result['mfe_r'],mae_r=result['mae_r'],excursion_complete=result['excursion_complete']),None


def replay_metrics(rows):
    if not rows:
        return dict(n=0,win_rate=None,avg_net_r=None,profit_factor=None,max_drawdown_r=0)
    r=[x['net_r'] for x in sorted(rows,key=lambda x:(x['closed_ms'],x['entry_ms']))]
    pos=sum(max(0,x) for x in r)
    neg=-sum(min(0,x) for x in r)
    equity=peak=dd=0
    for v in r:
        equity+=v
        peak=max(peak,equity)
        dd=max(dd,peak-equity)
    out=dict(n=len(r),win_rate=round(100*sum(v>0 for v in r)/len(r),2),
                avg_net_r=round(sum(r)/len(r),4),profit_factor=round(pos/neg,4) if neg else None,
                max_drawdown_r=round(dd,4))
    paths=[x for x in rows if x.get('excursion_complete') and x.get('mfe_r') is not None and x.get('mae_r') is not None]
    if paths:out.update(excursion_n=len(paths),median_mfe_r=round(float(np.median([x['mfe_r'] for x in paths])),4),median_mae_r=round(float(np.median([x['mae_r'] for x in paths])),4))
    return out


def replay_report(rows,cutoff):
    train=[x for x in rows if x['entry_ms']<cutoff and x['closed_ms']<cutoff]
    hold=[x for x in rows if x['entry_ms']>=cutoff]
    thresholds={}
    for floor in (65,70,75,80,85,90):
        thresholds[str(floor)]=replay_metrics([x for x in train if x['score']>=floor])
    viable=[(int(f),r) for f,r in thresholds.items() if r['n']>=30 and r['avg_net_r']>0]
    suggested=max(viable,key=lambda x:(x[1]['avg_net_r'],x[1]['n']))[0] if viable else None
    return dict(split_ms=int(cutoff),excluded_cross_boundary=len(rows)-len(train)-len(hold),
        train_thresholds=thresholds,train_suggested_floor=suggested,
        holdout_75=replay_metrics([x for x in hold if x['score']>=75]),
        holdout_suggested=replay_metrics([x for x in hold if x['score']>=suggested]) if suggested is not None else None,
        holdout_by_strategy={s:replay_metrics([x for x in hold if x['strategy']==s and x['score']>=75]) for s in STRATEGY_TF},
        total=replay_metrics(rows))


def replay_scan_windows(df,symbol,btc_df,fee_bps,slippage_bps,entry_guard_mode,exit_geometry_mode,
                        exit_barrier_mode,recovery_enabled,profile='baseline',core_model=CORE_VERSION):
    tf_bars={tf:replay_aggregate(df,tf) for tf in ('5m','15m','1h','4h')}
    ends={tf:[int(x['close_time'])+1 for x in bs] for tf,bs in tf_bars.items()}
    btc_bars=replay_aggregate(btc_df,'15m') if btc_df is not None else []
    btc_ends=[int(x['close_time'])+1 for x in btc_bars]
    bars=replay_aggregate(df,'1m')
    turnover=(df['close']*df['volume']).rolling(1440,min_periods=1440).sum().to_numpy()
    for i in range(1440,len(bars)):
        stamp=int(bars[i]['timestamp'])
        if stamp%INTERVAL_MS['5m']:
            continue
        selected={tf for tf in LIVE_SIGNAL_TFS if stamp%INTERVAL_MS[tf]==0}
        sliced=[replay_slice(tf_bars[tf],ends[tf],stamp) for tf in ('5m','15m','1h','4h')]
        ctx={'entry_guard_mode':entry_guard_mode or ENTRY_GUARD_MODE,
             'entry_model_cost_pct':2*(fee_bps+slippage_bps)/100,
             'offline_quality_profile':profile,'offline_core_model':core_model,'exit_geometry_mode':exit_geometry_mode,'exit_barrier_mode':exit_barrier_mode or EXIT_BARRIER_MODE,'entry_recovery_enabled':recovery_enabled}
        if 'open_interest' in df:
            old=_safe_num(df['open_interest'].iloc[i-61])
            new=_safe_num(df['open_interest'].iloc[i-1])
            if old and old>0 and new is not None and new>0:
                ctx['oi_change']=(new-old)/old*100
        if 'funding_rate_pct' in df:
            ctx['funding_pct']=_safe_num(df['funding_rate_pct'].iloc[i-1])
        if btc_bars:
            ctx['btc']=klines_to_df(replay_slice(btc_bars,btc_ends,stamp))
        candidates=engine.analyze_all(symbol,*sliced,float(bars[i-1]['close']),timeframes=selected,
                       volume24=float(turnover[i-1]),decision_ms=stamp,offline=True,market_context=ctx,record=False)
        yield stamp,i,bars,sliced,candidates


def run_replay(df,symbol,btc_df=None,fee_bps=5,slippage_bps=3,funding_bps=0,entry_guard_mode=None,exit_geometry_mode="structural",exit_barrier_mode=None,entry_recovery_enabled=None):
    if min(fee_bps,slippage_bps,funding_bps)<0 or not all(math.isfinite(x) for x in (fee_bps,slippage_bps,funding_bps)):
        raise ValueError('Costs must be non-negative and finite')
    recovery_enabled=ENTRY_RECOVERY_ENABLED if entry_recovery_enabled is None else bool(entry_recovery_enabled)
    rows=[]
    counts={}
    for stamp,i,bars,sliced,candidates in replay_scan_windows(df,symbol,btc_df,fee_bps,slippage_bps,entry_guard_mode,
                  exit_geometry_mode,exit_barrier_mode,recovery_enabled):
        for c in candidates:
            key=c['reason']
            counts[key]=counts.get(key,0)+1
            if c['status'] not in ('eligible','observation'):
                continue
            if c.get('features',{}).get('direction_version'):
                # Preserve the replay's independent observation cohort, with
                # the same initial direction rules and without auto-delivery.
                veto=selection_gate(dict(c,status='eligible'),planning=True)
                if veto:
                    counts['direction:'+veto]=counts.get('direction:'+veto,0)+1
                    continue
            c['_klines']=sliced[('5m','15m','1h','4h').index(c['_tf'])]
            trade,reason=replay_trade(c,bars,i,fee_bps,slippage_bps,funding_bps)
            if trade:
                rows.append(trade)
            else:
                counts[reason]=counts.get(reason,0)+1
    cutoff=int(df['timestamp'].iloc[int(len(df)*0.6)])
    report=replay_report(rows,cutoff)
    report.update(symbol=symbol,minutes=len(df),counts=counts,fee_bps=fee_bps,slippage_bps=slippage_bps,
                  release_version=RELEASE_VERSION,stop_policy=STOP_POLICY,
                  entry_guard_mode=entry_guard_mode or ENTRY_GUARD_MODE,
                  exit_geometry_mode=exit_geometry_mode,exit_barrier_mode=exit_barrier_mode or EXIT_BARRIER_MODE,
                  entry_recovery_enabled=recovery_enabled,historical_public_news=False,live_timeframes=sorted(LIVE_SIGNAL_TFS,key=INTERVAL_MS.get),
                  funding_cost_bps_per_8h=funding_bps,
                  has_historical_funding='funding_rate_pct' in df,
                  has_historical_oi='open_interest' in df,
                  has_btc_context=btc_df is not None,
                  synthetic_taker_buy=False,missing_taker_buy=bool(df.attrs.get('missing_taker_buy',False)),
                  note='Independent candidate simulations using fresh minute opens in planned TVH after contest delay. Not portfolio/TOP-1 nor full live recheck; approximate costs and execution; no automatic calibration.')
    return report


def replay_rank_history(closed,stamp):
    groups={}
    cutoff=stamp-SELECTION_HISTORY_DAYS*86400000
    for row in closed:
        if not cutoff<=row['closed_ms']<=stamp:continue
        r=max(-2.,min(3.,float(row['net_r'])))
        st,d=row['strategy'],row['direction']
        regime=row.get('regime','unknown');tf=row.get('timeframe')
        keys=[('current',st,None),('current',st,d),('current','__side__',d),('current',st,d,regime),('current','__side__',d,regime)]
        if tf in ('5m','15m','1h','4h'):keys.append(('current',st,d,regime,tf))
        for key in keys:
            n,total=groups.get(key,(0,0.))
            groups[key]=(n+1,total+r)
    return groups


def run_top1_replay(datasets,btc_df=None,fee_bps=5,slippage_bps=3,funding_bps=0,core_model=CORE_VERSION):
    """Approximate multi-symbol TOP-1 on simultaneous closed events.
    No exchange access, no future outcomes in rank. A simulated entry is a
    minute open after delay; overlapping entry slots and duplicate symbol/side
    are rejected at their chronological simulated entry. No claim of live fills.
    """
    import heapq
    from itertools import groupby
    if not 1<=len(datasets)<=20:raise ValueError('Provide 1–20 symbols')
    if min(fee_bps,slippage_bps,funding_bps)<0 or not all(math.isfinite(x) for x in (fee_bps,slippage_bps,funding_bps)):
        raise ValueError('Invalid costs')
    # Using different coverage periods would distort the number of competitors.
    first,last={int(d['timestamp'].iloc[0]) for d in datasets.values()},{int(d['timestamp'].iloc[-1]) for d in datasets.values()}
    if len(first)!=1 or len(last)!=1:raise ValueError('All CSVs must cover identical UTC timestamps')
    def windows(symbol,df):
        for stamp,i,bars,sliced,candidates in replay_scan_windows(df,symbol,btc_df,fee_bps,slippage_bps,
            ENTRY_GUARD_MODE,'structural',EXIT_BARRIER_MODE,ENTRY_RECOVERY_ENABLED,profile='adaptive',core_model=core_model):
            yield stamp,symbol,i,bars,sliced,candidates
    streams=[windows(symbol,df) for symbol,df in sorted(datasets.items())]
    scheduled=[]; closed_queue=[]; completed=[]; active={}; waiting={}; counts={}; counter=0; last_slot=-1
    def add(key):
        counts[key]=counts.get(key,0)+1
    def advance(stamp):
        nonlocal last_slot
        while scheduled and scheduled[0][0]<=stamp:
            entry,ident,row,key=heapq.heappop(scheduled)
            waiting.pop(key,None)
            slot=entry//300000
            if slot==last_slot or active.get(key,-1)>entry:
                add('entry_slot_or_duplicate');continue
            last_slot=slot;active[key]=row['closed_ms'];add('filled')
            heapq.heappush(closed_queue,(row['closed_ms'],ident,row))
        while closed_queue and closed_queue[0][0]<=stamp:
            _,_,row=heapq.heappop(closed_queue);completed.append(row)
    for stamp,group in groupby(heapq.merge(*streams,key=lambda x:(x[0],x[1])),key=lambda x:x[0]):
        advance(stamp)
        pool=[]; data={}
        for _,symbol,i,bars,sliced,candidates in group:
            data[symbol]=(bars,i)
            for c in candidates:
                add('candidate:'+c['reason'])
                if c['status']!='eligible' or c['reason']!='passed':continue
                key=symbol
                if waiting.get(key,-1)>stamp or active.get(key,-1)>stamp:continue
                c['_klines']=sliced[('5m','15m','1h','4h').index(c['_tf'])]
                pool.append(c)
        if not pool:continue
        winner,n=select_best_signal(pool,replay_rank_history(completed,stamp),plan_aware=True)
        if winner is None:add('no_valid_plan');continue
        add('winner')
        symbol=winner['symbol'];key=symbol
        bars,i=data[symbol]
        trade,reason=replay_trade(winner,bars,i,fee_bps,slippage_bps,funding_bps)
        if trade is None:
            # Unknown exact expiry without a fill: conservatively reserve the
            # same symbol/side until original wait deadline. Never rerank using
            # a future no-fill or select a future winning alternative.
            waiting[key]=stamp+(SELECTION_COLLECT_SEC+SMART_WAIT_MIN.get(winner['_tf'],20)*60)*1000
            add(reason or 'no_fill');continue
        counter+=1
        trade['symbol']=symbol;trade['decision_ms']=stamp;trade['regime']=winner.get('regime','unknown')
        waiting[key]=trade['entry_ms']
        heapq.heappush(scheduled,(trade['entry_ms'],counter,trade,key))
    advance(next(iter(last))+60000)
    first_ms=next(iter(first));last_ms=next(iter(last))
    report=replay_report(completed,first_ms+int((last_ms-first_ms)*.6))
    report.update(symbols=sorted(datasets),release_version=core_model,counts=counts,
        fee_bps=fee_bps,slippage_bps=slippage_bps,funding_cost_bps_per_8h=funding_bps,
        stop_policy=STOP_POLICY,historical_public_news=False,model='top1_minute_open',
        note='Approximate simultaneous close TOP-1, pending minute-open fills, one auto entry per 5m. Ranking uses only prior closed outcomes. No tick order, historical RSS, live full rechecks, portfolio correlation, exact fees or liquidity. No guarantee of execution or profitability.')
    return report


def run_backtest_cli():
    parser=argparse.ArgumentParser(description='TRADE CENTER v15.8 offline 1m CSV replay')
    parser.add_argument('--backtest',required=True,metavar='CSV')
    parser.add_argument('--symbol',default='BTCUSDT')
    parser.add_argument('--top1-universe',action='store_true',help='--backtest is a folder of 1–20 SYMBOL.csv files with identical UTC bounds')
    parser.add_argument('--compare-core',action='store_true',help='Compare v16.6 and v17.0 scoring/ranking on same TOP-1 historical candles')
    parser.add_argument('--btc-csv')
    parser.add_argument('--fee-bps',type=float,default=5)
    parser.add_argument('--slippage-bps',type=float,default=3)
    parser.add_argument('--funding-bps-per-8h',type=float,default=0)
    parser.add_argument('--output')
    parser.add_argument('--compare-entry-guard',action='store_true',help='Same CSV: observe (legacy filter decisions) vs guarded; no historical news')
    parser.add_argument('--compare-exit-geometry',action='store_true',help='Same CSV: legacy 16.4.1 geometry vs structural 16.4.2; no historical news')
    parser.add_argument('--compare-barriers',action='store_true',help='Same CSV: strict vs significant v1 vs structural v2 barrier model')
    parser.add_argument('--compare-entry-recovery',action='store_true',help='Same CSV: previous geometry vs bounded alternative TVH')
    args=parser.parse_args()
    if sum((args.compare_entry_guard,args.compare_exit_geometry,args.compare_barriers,args.compare_entry_recovery))>1:parser.error('Choose one comparison')
    if args.compare_core and not args.top1_universe:parser.error('--compare-core requires --top1-universe')
    if args.top1_universe:
        if any((args.compare_entry_guard,args.compare_exit_geometry,args.compare_barriers,args.compare_entry_recovery)):
            parser.error('TOP-1 replay cannot be combined with independent comparisons.')
        import glob
        paths=sorted(glob.glob(os.path.join(args.backtest,'*.csv')))
        if not 1<=len(paths)<=20:parser.error('Provide a directory with 1–20 SYMBOL.csv files.')
        data={}
        for path in paths:
            sym=os.path.basename(path)[:-4].upper()
            if not re.fullmatch(r'[A-Z0-9]{2,26}USDT',sym) or sym in data:parser.error('Use unique SYMBOLUSDT.csv filenames.')
            data[sym]=load_replay_csv(path)
            if len(data[sym])<1441:parser.error('At least 1441 one-minute bars required.')
        btc=load_replay_csv(args.btc_csv) if args.btc_csv else data.get('BTCUSDT')
        if args.compare_core:
            report={version:run_top1_replay(data,btc,args.fee_bps,args.slippage_bps,args.funding_bps_per_8h,core_model=version)
                    for version in ('16.6.0',CORE_VERSION)}
            report['comparison_note']='Same historical candles, costs, detectors, new symbol exposure rule and approximate fill simulator. Only score, data/context gate and ranking/conflict policy differ. Not a byte-identical old-live replay.'
        else:
            report=run_top1_replay(data,btc,args.fee_bps,args.slippage_bps,args.funding_bps_per_8h)
        payload=json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)
        if args.output:
            with open(args.output,'w',encoding='utf-8') as f:f.write(payload+'\n')
        print(payload);return
    df=load_replay_csv(args.backtest)
    if len(df)<1441:
        parser.error('At least 1441 one-minute bars are needed for 24h warmup.')
    btc=load_replay_csv(args.btc_csv) if args.btc_csv else None
    if args.compare_entry_recovery:
        report={name:run_replay(df,args.symbol.upper(),btc,args.fee_bps,args.slippage_bps,args.funding_bps_per_8h,
                                entry_guard_mode='guarded',entry_recovery_enabled=enabled)
                for name,enabled in (('previous',False),('alternative',True))}
        report['comparison_note']='Same historical data, cost, strategy, confirmations and barriers; only alternative entry search differs. Independent candidates, no historical RSS or multi-coin TOP-1.'
    elif args.compare_barriers:
        report={mode:run_replay(df,args.symbol.upper(),btc,args.fee_bps,args.slippage_bps,args.funding_bps_per_8h,
                                entry_guard_mode='guarded',exit_barrier_mode=mode,entry_recovery_enabled=False)
                for mode in ('strict','significant','structural')}
        report['comparison_note']='Same historical data, SL/TP constraints, entry guards and expenses; independent candidates, no historical RSS or multi-coin TOP-1.'
    elif args.compare_exit_geometry:
        report={mode:run_replay(df,args.symbol.upper(),btc,args.fee_bps,args.slippage_bps,args.funding_bps_per_8h,
                                entry_guard_mode='guarded',exit_geometry_mode=mode,entry_recovery_enabled=False)
                for mode in ('legacy','structural')}
        report['comparison_note']='Same historical data, entry guards and stop policy; compare legacy and new geometry. Independent candidates, no historical RSS or multi-coin TOP-1.'
    elif args.compare_entry_guard:
        report={mode:run_replay(df,args.symbol.upper(),btc,args.fee_bps,args.slippage_bps,args.funding_bps_per_8h,mode,entry_recovery_enabled=False)
                for mode in ('observe','guarded')}
        report['comparison_note']='Same data and prior strategy gates; current stop policy in both; independent candidates, no historical RSS or multi-coin TOP-1.'
    else:
        report=run_replay(df,args.symbol.upper(),btc,args.fee_bps,args.slippage_bps,args.funding_bps_per_8h)
    payload=json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)
    if args.output:
        with open(args.output,'w',encoding='utf-8') as f:
            f.write(payload+'\n')
    print(payload)


# ==================== MAIN ====================
if __name__ == '__main__':
    if DB_CLI:
        run_db_cli()
        sys.exit(0)
    if OFFLINE_MODE:
        run_backtest_cli()
        sys.exit(0)
    init_db()
    guard_exchange_database()
    restore_smart_entries()
    resolve_bot_username()
    rate_limiter._restore_ban()
    restore_market_metadata()
    get_symbols(refresh=True)
    logger.info('=' * 60)
    logger.info('TRADE CENTER v%s — exchange=%s engine=%s release=%s / OHLC lifecycle', APP_VERSION, EXCHANGE, ENGINE_VERSION, RELEASE_VERSION)
    logger.info(f'Поддержка: {SUPPORT_USERNAME}')
    logger.info(f'Бот: @{BOT_USERNAME or "(unknown)"}')
    logger.info(f'MIN_CONFIDENCE: SCALP={PROFILE_SCALP["min_confidence"]} '
                f'MAJOR={PROFILE_MAJOR["min_confidence"]} '
                f'ALT={PROFILE_ALT["min_confidence"]} '
                f'MEME={PROFILE_MEME["min_confidence"]}')
    logger.info(f'RateLimiter: MAX_WEIGHT={rate_limiter.MAX_WEIGHT}, '
                f'MIN_INTERVAL={rate_limiter.MIN_INTERVAL_BASE}s')
    logger.info(f'Adaptive ATR; live score {live_score_label()}; shadow={SHADOW_ONLY}; new live={NEW_STRATEGIES_LIVE}')
    logger.info(f'Liq WS: {"ON" if LIQ_WS_ENABLED else "OFF"}')
    logger.info('LIVE TF=%s, shadow tracking=%s, scan workers=%s, batch=%s',sorted(LIVE_SIGNAL_TFS),SHADOW_TRACKING_ENABLED,SCAN_WORKERS,EVENT_BATCH)
    logger.info('=' * 60)
    recover_update_inbox()
    threading.Thread(target=telegram_inbox_loop,daemon=True,name='telegram_inbox').start()
    if TELEGRAM_MODE=='polling':
        start_polling()
    elif RENDER_URL:
        ok = set_webhook()
        logger.info(f'Webhook: {"OK" if ok else "FAIL"}')
        if not ok:
            logger.warning('Webhook не установлен; проверьте RENDER_URL и TOKEN.')
    liq_ws.start()
    kline_ws.load_cache()
    load_ws_oi_cache()
    threading.Thread(target=news_refresh_loop,daemon=True,name='news_refresh').start()
    if BLS_CALENDAR_ENABLED:threading.Thread(target=bls_calendar_loop,daemon=True,name='bls_calendar').start()
    if PUBLIC_NEWS_ENABLED:
        threading.Thread(target=public_news_loop,daemon=True,name='public_news').start()
    threading.Thread(target=market_feed_loop,daemon=True,name='market_feed').start()
    if IMPULSE_RADAR_ENABLED and AUTO_UNIVERSE_TOP_N:
        threading.Thread(target=impulse_radar_loop,daemon=True,name='impulse_radar').start()
    if EXCHANGE=='bybit' and BYBIT_ENTRY_BOOK_ENABLED:
        threading.Thread(target=entry_book_loop,daemon=True,name='entry_book').start()
    if os.getenv('TRADEGPT_INGEST_URL') and os.getenv('TRADEGPT_INGEST_TOKEN'):
        try:
            import tradegpt_export as _tradegpt_export
            threading.Thread(target=_tradegpt_export.run,
                args=(kline_ws,ticker_for,fetch_funding_ws,lambda s:candidate_oi(s,request=False),_stop_event,logger),
                daemon=True,name='tradegpt_export').start()
        except Exception:
            logger.warning('TRADE GPT exporter unavailable; main engine unchanged')
    threading.Thread(target=cvd_feed_loop,daemon=True,name='cvd_feed').start()
    threading.Thread(target=history_db_loop,daemon=True,name='history_db').start()
    threading.Thread(target=bootstrap_loop,daemon=True,name='bootstrap').start()
    threading.Thread(target=oi_worker,daemon=True,name='oi_worker').start()
    threading.Thread(target=market_metadata_loop,daemon=True,name='market_metadata').start()
    threading.Thread(target=market_data_loop,daemon=True,name='market_data').start()
    threading.Thread(target=tracking_subscriptions_loop,daemon=True,name='tracking_subscriptions').start()
    threading.Thread(target=lifecycle_loop,daemon=True,name='lifecycle').start()
    threading.Thread(target=close_delivery_loop,daemon=True,name='close_delivery').start()
    threading.Thread(target=shadow_loop,daemon=True,name='shadow').start()

    threading.Thread(target=scanner_loop, daemon=True, name='scanner').start()
    threading.Thread(target=candidate_journal_loop,daemon=True,name='candidate_journal').start()
    threading.Thread(target=broadcast_loop,daemon=True,name='broadcast').start()
    threading.Thread(target=daily_stats_loop, daemon=True, name='daily_stats').start()
    if DAILY_NEWS_ENABLED and PUBLIC_NEWS_ENABLED:
        threading.Thread(target=daily_news_loop,daemon=True,name='daily_news').start()
    threading.Thread(target=sqlite_backup_loop,daemon=True,name='sqlite_backup').start()
    threading.Thread(target=ping_loop, daemon=True, name='ping').start()
    try:
        host='127.0.0.1' if TELEGRAM_MODE=='polling' and not RENDER_URL else '0.0.0.0'
        try:
            from waitress import serve
        except ImportError:
            logger.warning('Waitress отсутствует; Flask development server. Добавьте waitress в requirements.txt.')
            app.run(host=host,port=PORT,debug=False,threaded=True)
        else:
            serve(app,host=host,port=PORT,threads=8)
    except Exception as e:
        logger.critical(f'FATAL app.run: {e}')
        sys.exit(1)
    finally:
        _stop_event.set()
        kline_ws.stop()
        tracking_ws.stop()
        bybit_ticker_ws.stop()
        bybit_entry_book.stop()
        bybit_cvd_manager.stop()
        save_ws_oi_cache()
        liq_ws.stop()
        for pool in (update_pool,signal_pool,ping_pool,close_notify_pool,scanner._pool,manual_scan_pool):
            pool.shutdown(wait=False,cancel_futures=True)

# EOF
