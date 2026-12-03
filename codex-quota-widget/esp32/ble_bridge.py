import argparse
import asyncio
from pathlib import Path
from struct import pack
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent / '.tools' / 'ble'))

from bleak import BleakClient, BleakScanner
from bleak.exc import BleakError
from bridge import Client, INTERVAL, payload

NAME = 'CQ-7244'
SERVICE = '826573ca-c6fe-4e3a-8ed3-076587118382'
RX = '826573ca-c6fe-4e3a-8ed3-076587118383'
ACK = '826573ca-c6fe-4e3a-8ed3-076587118384'


def digits(text):
    return int(''.join(char for char in text if char.isdecimal()) or '0')


async def send_source(board, source, message):
    sequence = time.time_ns() & 0xFFFFFFFF or 1
    if message['status'] == 'ok':
        (first, reset_first), (second, reset_second) = message['values']
        packet = pack('<BBBIIII', source, 255 if first is None else first, 255 if second is None else second,
                      digits(reset_first), digits(reset_second), digits(message['time']), sequence)
    else:
        packet = pack('<BBBIIII', source, 254, 254, 0, 0, 0, sequence)
    await board.write_gatt_char(RX, packet, response=True)
    expected = pack('<I', sequence)
    for _ in range(20):
        if await board.read_gatt_char(ACK, use_cached=False) == expected:
            return
        await asyncio.sleep(.15)
    name = 'Codex' if source == 1 else 'Gemini'
    raise RuntimeError(f'Board did not acknowledge the {name} BLE update')


async def exchange(board, message):
    # Separate writes retain the original Codex frame and fit the 20-byte BLE limit.
    await send_source(board, 1, message)
    await send_source(board, 2, message['gemini'])


async def find_board():
    device = await BleakScanner.find_device_by_filter(
        lambda _, ad: ad.local_name == NAME and SERVICE in ad.service_uuids, timeout=15)
    if device is None:
        raise RuntimeError(f'BLE device {NAME} not found')
    return device


async def send_once(message):
    async with BleakClient(await find_board()) as board:
        await exchange(board, message)


async def run(once):
    client = Client()
    try:
        while True:
            try:
                async with BleakClient(await find_board()) as board:
                    while board.is_connected:
                        message = await asyncio.to_thread(payload, client)
                        await exchange(board, message)
                        print(f'{NAME} acknowledged over BLE {message}', flush=True)
                        if once:
                            return
                        await asyncio.sleep(INTERVAL)
            except (BleakError, RuntimeError, OSError, TimeoutError) as exc:
                if once:
                    raise
                print(f'{exc}. Retrying BLE.', flush=True)
                await asyncio.sleep(5)
    finally:
        client.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--once', action='store_true')
    asyncio.run(run(parser.parse_args().once))
