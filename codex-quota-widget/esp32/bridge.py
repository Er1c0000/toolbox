import argparse
from datetime import datetime
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE / '.tools' / 'packages'), str(HERE.parent)]

import serial
from widget import Client, INTERVAL, WINDOWS, read_gemini, window_data


def source_payload(windows):
    values = []
    for minutes in WINDOWS:
        remaining, timestamp = windows[minutes]
        reset = datetime.fromtimestamp(timestamp).strftime('%m-%d %H:%M') if timestamp else ''
        values.append([None if remaining is None else round(remaining), reset])
    return {'status': 'ok', 'values': values, 'time': datetime.now().strftime('%H:%M:%S')}


def payload(client):
    try:
        limits = client.read()
        message = source_payload({minutes: window_data(limits, minutes) for minutes in WINDOWS})
    except (RuntimeError, OSError) as exc:
        client.close()
        print(f'Could not read Codex limits: {exc}', flush=True)
        message = {'status': 'error'}
    try:
        message['gemini'] = source_payload(read_gemini())
    except (RuntimeError, OSError) as exc:
        print(f'Could not read Gemini limits: {exc}', flush=True)
        message['gemini'] = {'status': 'error'}
    return message


def exchange(port, message):
    port.reset_input_buffer()
    port.write(('QUOTA ' + json.dumps(message, separators=(',', ':')) + '\n').encode('ascii'))
    deadline = time.monotonic() + 4
    while time.monotonic() < deadline:
        if port.readline().strip() == b'QUOTA OK':
            return
    raise RuntimeError('Board did not acknowledge the quota update')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', default='COM3')
    parser.add_argument('--once', action='store_true')
    args = parser.parse_args()
    client = Client()
    port = None
    try:
        while True:
            try:
                if port is None:
                    port = serial.Serial(baudrate=115200, timeout=.25, write_timeout=2)
                    port.dtr = port.rts = False
                    port.port = args.port
                    port.open()
                    time.sleep(2)
                message = payload(client)
                exchange(port, message)
                print(f'{args.port} acknowledged {message}', flush=True)
            except (RuntimeError, OSError) as exc:
                if args.once:
                    raise
                print(f'{args.port}: {exc}. Retrying.', flush=True)
                if port:
                    port.close()
                port = None
            if args.once:
                return
            time.sleep(INTERVAL)
    finally:
        if port:
            port.close()
        client.close()


if __name__ == '__main__':
    main()
