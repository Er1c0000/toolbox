import argparse
import hmac
import json
from pathlib import Path
import secrets
import socket
import time

from bridge import Client, INTERVAL, payload

PORT = 41824


def signed(key, data):
    return data + hmac.digest(key, data, 'sha256')[:16]


def exchange(key, destination, message):
    sequence = secrets.token_bytes(4)
    packet = signed(key, b'CQ1' + sequence + json.dumps(message, separators=(',', ':')).encode('ascii'))
    expected = signed(key, b'ACK' + sequence)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as connection:
        connection.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        for _ in range(3):
            connection.sendto(packet, (destination, PORT))
            deadline = time.monotonic() + 1.5
            while time.monotonic() < deadline:
                connection.settimeout(max(.01, deadline - time.monotonic()))
                try:
                    reply, peer = connection.recvfrom(128)
                except TimeoutError:
                    break
                if peer[1] == PORT and hmac.compare_digest(reply, expected):
                    return peer[0]
    raise RuntimeError(f'No Wi-Fi reply from {destination}')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--host')
    parser.add_argument('--once', action='store_true')
    parser.add_argument('--ble-fallback', action='store_true')
    args = parser.parse_args()
    if args.ble_fallback:
        import asyncio
        from ble_bridge import BleakError, NAME, send_once
    key_path = Path(__file__).resolve().parent / '.tools' / 'wifi-key'
    key = bytes.fromhex(key_path.read_text().strip())
    host_path = key_path.with_name('wifi-last-host')
    broadcast = '255.255.255.255'
    host = args.host or (host_path.read_text().strip() if host_path.exists() else broadcast)
    client = Client()
    try:
        while True:
            message = payload(client)
            try:
                try:
                    host = exchange(key, host, message)
                except (RuntimeError, OSError):
                    if host == broadcast or args.host:
                        raise
                    host = exchange(key, broadcast, message)
                print(f'{host} acknowledged over Wi-Fi {message}', flush=True)
                if not args.host:
                    host_path.write_text(host, encoding='ascii')
            except (RuntimeError, OSError) as exc:
                if args.ble_fallback:
                    try:
                        asyncio.run(send_once(message))
                        print(f'{NAME} acknowledged over BLE {message}', flush=True)
                    except (BleakError, RuntimeError, OSError, TimeoutError) as ble_exc:
                        if args.once:
                            raise
                        print(f'{exc}. BLE fallback: {ble_exc}. Retrying.', flush=True)
                elif args.once:
                    raise
                else:
                    print(f'{exc}. Retrying Wi-Fi.', flush=True)
            if args.once:
                return
            time.sleep(INTERVAL)
    finally:
        client.close()


if __name__ == '__main__':
    main()
