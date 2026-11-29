"""Единая точка входа: запускает симулятор прохождения запроса."""

import json
import os

import client
import crypto
import datacenter
import network
from ui import banner, setup_console

# Файл-«база данных» лежит рядом со скриптом
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "db.json")


def ensure_db():
    """Создаёт db.json с паролем "admin", если файла ещё нет."""
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, "w", encoding="utf-8") as file:
            json.dump({"user": "admin", "password": "admin"}, file,
                      ensure_ascii=False, indent=2)


def main():
    setup_console()
    ensure_db()
    banner()

    # Шаг 1: браузер, DNS и HTTP-запрос
    password = client.ask_password()
    client.dns_lookup()
    request = client.build_request(password)

    # Шаг 2: TLS-рукопожатие и общий сессионный ключ
    session_key = crypto.tls_handshake()

    # Шаг 3: ОС, шифрование, пакеты и сетевая карта
    packets = client.packetize(request, session_key)
    client.send_via_nic(packets)

    # Шаг 4: путешествие по глобальной сети
    arriving = network.route_to_datacenter(packets)

    # Шаг 5: дата-центр, сборка пакетов и расшифровка
    body = datacenter.receive_and_reassemble(arriving, session_key)

    # Шаг 6: проверка пароля, ответ и обратный путь
    datacenter.process(body, DB_FILE)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nСимуляция прервана пользователем.")
