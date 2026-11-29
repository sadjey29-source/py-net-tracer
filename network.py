"""Шаг 4: путешествие зашифрованных пакетов через глобальную сеть."""

import random

from ui import (
    BOLD, CYAN, GRAY, YELLOW,
    arrow, color, info, ok, pause, step, warn,
)

CLIENT_IP = "192.168.1.42"
CLIENT_PORT = 54321
PUBLIC_IP = "95.24.17.88"
PUBLIC_PORT = 61001
SERVER_IP = "185.42.10.5"


def _shuffle(packets):
    """Перемешивает пакеты, гарантируя нарушение порядка при 2+ пакетах."""
    order = packets[:]
    random.shuffle(order)
    if len(order) > 1 and [p["seq"] for p in order] == sorted(p["seq"] for p in order):
        order.reverse()
    return order


def route_to_datacenter(packets):
    """Шаг 4: роутер, провайдер, магистраль/IX и приход не по порядку."""
    step(4, 6, "Глобальная сеть / Маршрутизация")
    pause("Выйти в интернет")
    info("Пакеты покидают компьютер и идут через интернет")

    # 1) Домашний роутер и NAT
    pause("Пройти через домашний роутер")
    print()
    print("  " + color("1) Домашний роутер", BOLD + CYAN))
    arrow(f"NAT: {CLIENT_IP}:{CLIENT_PORT}  →  {PUBLIC_IP}:{PUBLIC_PORT}")
    info("Локальный IP спрятан за внешним адресом роутера")

    # 2) Оборудование провайдера
    pause("Пройти через оборудование провайдера")
    print()
    print("  " + color("2) Оборудование интернет-провайдера", BOLD + CYAN))
    arrow("Коммутаторы и маршрутизаторы провайдера")
    info("Пакеты попадают в сеть оператора связи")

    sample = packets[0]["payload_enc"] if packets else "..."
    warn("Если хакер перехватит пакет в сети, он увидит только бесполезный")
    print("    " + color("набор байтов без ключа: ", YELLOW)
          + color(f'"{sample}"', BOLD + YELLOW)
          + color("  ← без ключа это мусор", GRAY))

    # 3) Магистраль и точка обмена трафиком (IX)
    pause("Пройти через магистраль и точку обмена (IX)")
    print()
    print("  " + color("3) Магистральные линии и точка обмена (IX)", BOLD + CYAN))
    arrow("Магистральный маршрутизатор → IX → сеть дата-центра")
    info("Маршрутизаторы выбирают путь к IP " + color(SERVER_IP, BOLD))

    # Пакеты могут идти разными путями и прийти не по порядку
    pause("Пакеты прибывают в дата-центр")
    order = _shuffle(packets)
    print()
    info("Пакеты шли разными путями и пришли не по порядку:")
    seqs = "  ".join(color(f"#{p['seq']}", BOLD + YELLOW) for p in order)
    print("    " + color("Порядок прибытия: ", GRAY) + seqs)
    ok("Пакеты достигли дата-центра")
    return order
