"""Шаги 5-6: дата-центр, сборка, расшифровка, проверка пароля и ответ."""

import json

from crypto import xor_decrypt
from ui import (
    BOLD, CYAN, GRAY, GREEN, RED, YELLOW,
    arrow, box, color, fail, info, ok, pause, result_box, step,
)

SERVER_PORT = 8080


def receive_and_reassemble(packets, session_key):
    """Шаг 5: вход в дата-центр, сборка пакетов и расшифровка TLS."""
    step(5, 6, "Дата-центр и Сервер")
    pause("Войти в дата-центр")
    info("Трафик входит на граничное сетевое оборудование дата-центра")
    arrow("Border Router  →  Стойка #4  →  Сервер #12  →  Порт "
          + str(SERVER_PORT))

    pause("Собрать пакеты по порядку (TCP)")
    info("TCP собирает пакеты обратно по порядковым номерам:")
    print()
    ordered = sorted(packets, key=lambda p: p["seq"])
    for packet in ordered:
        print("  " + color(f"#{packet['seq']}", BOLD + CYAN)
              + color("   payload = ", GRAY)
              + color(f'"{packet["payload_enc"]}"', BOLD + YELLOW)
              + color("   → в буфер", GRAY))

    encrypted_body = "".join(p["payload_enc"] for p in ordered)
    ok("Пакеты собраны в единый шифрованный поток")
    box("Собранный шифротекст", [color(encrypted_body, BOLD + YELLOW)])

    # Этап расшифровки на сервере перед проверкой пароля
    pause("Расшифровать трафик на сервере")
    info("Сервер применяет сессионный ключ TLS и расшифровывает данные:")
    print()
    plain_chunks = []
    for packet in ordered:
        plain = xor_decrypt(packet["payload_enc"], session_key)
        plain_chunks.append(plain)
        print("  " + color(f"#{packet['seq']}", BOLD + CYAN)
              + color(f'  "{packet["payload_enc"]}"', GRAY)
              + color("  →  ", GRAY)
              + color(f'"{plain}"', BOLD + GREEN))

    body = "".join(plain_chunks)
    ok("Трафик расшифрован обратно в исходный запрос")
    box("Расшифрованный запрос", [color(body, BOLD + GREEN)])
    return body


def process(body, db_path):
    """Шаг 6: чтение базы, сверка пароля, ответ и обратный путь."""
    step(6, 6, "Обработка, База данных и Ответ")
    pause("Передать запрос серверному приложению")
    info("Серверное приложение принимает запрос и читает базу данных")

    # Достаём пароль из тела "password=..."
    received = body.split("=", 1)[1] if "=" in body else body

    with open(db_path, "r", encoding="utf-8") as file:
        db = json.load(file)
    expected = db.get("password", "")

    pause("Сверить пароль с базой данных")
    box("Проверка пароля", [
        f"Получено от клиента : {color(repr(received), YELLOW)}",
        f"Эталон в базе       : {color(repr(expected), GREEN)}",
    ])

    allowed = received == expected
    if allowed:
        response = "HTTP/1.1 200 OK — Доступ разрешён"
        ok("Пароли совпадают")
    else:
        response = "HTTP/1.1 401 Unauthorized — Неверный пароль"
        fail("Пароли не совпадают")

    pause("Сформировать и отправить ответ")
    info("Формируется ответ:")
    box("HTTP-ответ", [color(response, BOLD + (GREEN if allowed else RED))])

    # Кратко показываем обратный путь ответа
    info("Ответ идёт обратно к браузеру:")
    path = "  →  ".join([
        color("Сервер #12", CYAN),
        color("Дата-центр", CYAN),
        color("IX", CYAN),
        color("Провайдер", CYAN),
        color("Роутер", CYAN),
        color("Браузер", CYAN),
    ])
    print("    " + path)

    if allowed:
        result_box(True, "ДОСТУП РАЗРЕШЁН", "HTTP 200 OK — добро пожаловать!")
    else:
        result_box(False, "ДОСТУП ЗАПРЕЩЁН", "HTTP 401 Unauthorized — неверный пароль")

    return allowed
