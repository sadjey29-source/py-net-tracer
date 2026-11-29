"""Имитация TLS: обмен ключами (Диффи-Хеллман) и XOR-шифрование."""

import hashlib
import random

from ui import (
    BOLD, GRAY, GREEN, YELLOW,
    box, color, info, ok, pause, step,
)


def xor_encrypt(text, key):
    """Обратимое XOR-шифрование строки; возвращает hex-строку."""
    raw = text.encode("utf-8")
    data = bytes(byte ^ key[i % len(key)] for i, byte in enumerate(raw))
    return data.hex()


def xor_decrypt(hex_text, key):
    """Расшифровывает hex-строку обратно в текст тем же ключом."""
    raw = bytes.fromhex(hex_text)
    data = bytes(byte ^ key[i % len(key)] for i, byte in enumerate(raw))
    return data.decode("utf-8")


def tls_handshake():
    """Шаг 2: показ TLS-рукопожатия и вывод общего сессионного ключа."""
    step(2, 6, "TLS-рукопожатие (имитация HTTPS)")
    pause("Начать TLS-рукопожатие")
    info("Браузер → Сервер: ClientHello (версия TLS, набор шифров)")

    pause("Получить ServerHello и сертификат")
    info("Сервер → Браузер: ServerHello + сертификат")
    box("Сертификат сервера", [
        "Владелец : auth.myservice.ru",
        "Издатель : Trusted CA",
        "Срок     : до 2027-01-01",
        "Статус   : " + color("доверенный", BOLD + GREEN),
    ])
    ok("Сертификат проверен, соединение защищено")

    pause("Выполнить обмен ключами")
    info("Обмен ключами Диффи-Хеллмана (браузер ↔ сервер)")

    p = 9973                       # простое число
    g = 7                          # генератор
    a = random.randint(2, p - 2)   # секрет браузера
    b = random.randint(2, p - 2)   # секрет сервера
    public_a = pow(g, a, p)        # открытый ключ браузера
    public_b = pow(g, b, p)        # открытый ключ сервера
    shared_browser = pow(public_b, a, p)
    shared_server = pow(public_a, b, p)

    print("    " + color(f"браузер : A = g^a mod p = {public_a}", GRAY))
    print("    " + color(f"сервер  : B = g^b mod p = {public_b}", GRAY))
    print("    " + color(f"общий секрет = {shared_browser}", GRAY))

    # Из общего секрета обе стороны выводят одинаковый 8-байтовый ключ
    key = hashlib.sha256(str(shared_browser).encode()).digest()[:8]

    if shared_browser == shared_server:
        ok("Обе стороны вычислили одинаковый секрет")
    print("    " + color("Сессионный ключ: ", GRAY) + color(key.hex(), BOLD + YELLOW))
    info("Ключ известен только браузеру и серверу")
    return key
