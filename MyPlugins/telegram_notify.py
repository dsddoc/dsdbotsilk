# Name: Telegram Notify
# Description: Telegram alerts: death, disconnect, low potions, level up
# Author: me
# Version: 1.0
"""Плагин для OasisBot. Кладётся в Build/Data/Python/Plugins.

При первом запуске создаёт <папка бота>/User/telegram_notify.json.
Впиши туда token и chat_id, затем перезагрузи плагины.
"""
import json
import os
import queue
import threading
import time
import urllib.parse
import urllib.request

from OasisBot import get_character, get_config_dir, get_inventory, log

DEFAULTS = {
    "token": "",
    "chat_id": "",
    "potion_limit": 50,
    # Часть кода предмета -> подпись. На кастомном сервере коды могут отличаться.
    "potions": {"_HP_POTION_": "HP", "_MP_POTION_": "MP"},
    "potion_check_sec": 30,
}

_cfg = dict(DEFAULTS)
_outbox = queue.Queue()
_worker = None
_dead = False
_level = None
_low = set()
_next_potion_check = 0.0


def _load_config():
    path = os.path.join(str(get_config_dir()), "telegram_notify.json")
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(DEFAULTS, f, ensure_ascii=False, indent=2)
        log("Telegram Notify: заполни " + path)
        return dict(DEFAULTS)
    with open(path, encoding="utf-8") as f:
        return {**DEFAULTS, **json.load(f)}


def _send_loop(outbox, token, chat_id):
    # Сеть только в отдельном потоке: колбэки бота нельзя задерживать.
    while True:
        text = outbox.get()
        if text is None:
            return
        try:
            data = urllib.parse.urlencode({"chat_id": chat_id, "text": text}).encode()
            url = "https://api.telegram.org/bot" + token + "/sendMessage"
            urllib.request.urlopen(url, data=data, timeout=10).close()
        except Exception as e:
            # Текст ошибки не пишем целиком, чтобы токен не попал в лог.
            log("Telegram Notify: не отправлено (" + type(e).__name__ + ")")


def _notify(text):
    if _worker is not None:
        _outbox.put(text)


def on_load():
    global _cfg, _outbox, _worker
    _cfg = _load_config()
    if not _cfg["token"] or not _cfg["chat_id"]:
        log("Telegram Notify: нет token или chat_id, уведомления выключены")
        return
    _outbox = queue.Queue()
    _worker = threading.Thread(
        target=_send_loop, args=(_outbox, _cfg["token"], _cfg["chat_id"]), daemon=True
    )
    _worker.start()
    log("Telegram Notify: готов")


def on_unload():
    global _worker
    if _worker is not None:
        _outbox.put(None)
        _worker = None


def on_disconnect():
    _notify("Дисконнект от сервера")


def event_loop():
    """Бот вызывает это примерно раз в 500 мс."""
    global _dead, _level, _next_potion_check
    char = get_character()
    if not char or not int(char["max_hp"]):
        return
    name = str(char["name"])

    dead = int(char["hp"]) == 0
    if dead and not _dead:
        _notify(name + " погиб: " + str(char["region_name"]))
    _dead = dead

    level = int(char["level"])
    if _level is not None and level > _level:
        _notify(name + ": новый уровень " + str(level))
    _level = level

    now = time.monotonic()
    if now >= _next_potion_check:
        _next_potion_check = now + _cfg["potion_check_sec"]
        _check_potions(name)


def _check_potions(name):
    items = [(str(i["servername"]), int(i["quantity"])) for i in get_inventory()["items"]]
    for code, label in _cfg["potions"].items():
        total = sum(q for servername, q in items if code in servername)
        if total < _cfg["potion_limit"]:
            if code not in _low:
                _low.add(code)
                _notify(name + ": мало банок " + label + ", осталось " + str(total))
        else:
            _low.discard(code)
