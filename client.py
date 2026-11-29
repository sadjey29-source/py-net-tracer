"""Шаги 1 и 3: браузер, DNS, HTTP-запрос, шифрование и разбиение на пакеты."""

import random

from crypto import xor_encrypt
from ui import (
    BOLD, CYAN, GRAY, GREEN, YELLOW,
    box, color, info, ok, pause, step,
)

# Условные адреса нашей модели
DOMAIN = "auth.myservice.ru"
SERVER_IP = "185.42.10.5"
SERVER_PORT = 8080
CLIENT_IP = "192.168.1.42"
CLIENT_PORT = 54321


def ask_password():
    """Шаг 1: пользователь вводит пароль в браузере."""
    step(1, 6, "Клиент / Браузер")
    info(f"Пользователь открыл сайт {color(DOMAIN, BOLD)} и вводит пароль")

    password = input("  " + color("Введите пароль: ", BOLD + YELLOW))

    ok(f"Браузер принял пароль ({len(password)} симв.)")
    return password


def dns_lookup():
    """Шаг 1: доменное имя превращается в IP-адрес дата-центра."""
    pause("DNS-запрос")
    info("Браузеру нужен IP-адрес: выполняется DNS-запрос")

    print("    " + color("браузер", CYAN)
          + color("  ── DNS query ──▶  ", GRAY) + color("DNS-сервер", CYAN))
    print("    " + color("браузер", CYAN)
          + color("  ◀── A-запись ───  ", GRAY) + color("DNS-сервер", CYAN))

    box("DNS-ответ", [
        f"Домен : {color(DOMAIN, BOLD)}",
        f"IP    : {color(SERVER_IP, BOLD + GREEN)}",
        f"TTL   : 300 сек",
    ])
    return SERVER_IP


def build_request(password):
    """Шаг 1: формируется HTTP-запрос с паролем в теле."""
    pause("Сформировать HTTP-запрос")
    request = {
        "method": "POST",
        "path": "/login",
        "host": DOMAIN,
        "body": f"password={password}",
    }
    info("Формируется HTTP-запрос:")
    box("HTTP-запрос", [
        color(f"{request['method']} {request['path']} HTTP/1.1", BOLD),
        f"Host: {request['host']}",
        "",
        color(request["body"], YELLOW),
    ])
    return request


def packetize(request, session_key):
    """Шаг 3: ОС режет тело запроса на пакеты и шифрует каждый XOR-ключом."""
    step(3, 6, "ОС и Сетевая карта")
    pause("Передать запрос в сетевой стек ОС")
    info("ОС добавляет TCP/IP-заголовки и разбивает данные на пакеты")
    info("Каждый фрагмент шифруется сессионным ключом TLS (XOR → hex)")

    body = request["body"]
    packets = []
    index = 0
    seq = 1
    while index < len(body):
        size = random.choice([2, 3])           # пакет несёт 2-3 символа
        chunk = body[index:index + size]
        packets.append({
            "seq": seq,
            "total": 0,                        # заполним после цикла
            "src_ip": CLIENT_IP,
            "src_port": CLIENT_PORT,
            "dst_ip": SERVER_IP,
            "dst_port": SERVER_PORT,
            "proto": "TCP",
            "payload_enc": xor_encrypt(chunk, session_key),  # что уйдёт в сеть
            "payload_plain": chunk,                          # только для подсказки
        })
        index += size
        seq += 1

    for packet in packets:
        packet["total"] = len(packets)

    print()
    for packet in packets:
        header = (f"seq={packet['seq']}/{packet['total']}  "
                  f"{packet['src_ip']}:{packet['src_port']} → "
                  f"{packet['dst_ip']}:{packet['dst_port']}  [{packet['proto']}]")
        print("  " + color(f"Пакет #{packet['seq']}", BOLD + CYAN)
              + color("   Header: ", GRAY) + color(header, GRAY))
        print("        " + color("Payload: ", GRAY)
              + color(f'"{packet["payload_enc"]}"', BOLD + YELLOW)
              + color(f'  (для тебя: "{packet["payload_plain"]}")', GRAY))

    ok(f"Запрос разбит на {len(packets)} пакет(ов) и зашифрован")
    return packets


def send_via_nic(packets):
    """Шаг 3: пакеты уходят через сетевую карту в локальную сеть."""
    pause("Отправить пакеты через сетевую карту")
    info("Сетевая карта превращает пакеты в сигналы и отправляет их")
    print("    " + color("[ NIC ]", CYAN)
          + color("  ~~~~ 01011010 ~~~~▶  ", GRAY) + color("домашний роутер", CYAN))
    ok(f"{len(packets)} пакет(ов) отправлено в локальную сеть")
