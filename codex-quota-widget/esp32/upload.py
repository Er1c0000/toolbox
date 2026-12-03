import argparse
import json
from pathlib import Path
import secrets
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / '.tools' / 'packages'))

import serial


class StableSerial(serial.Serial):
    def __init__(self, port=None, *args, **kwargs):
        super().__init__(None, *args, **kwargs)
        self.dtr = self.rts = False
        if port is not None:
            self.port = port
            self.open()
            # CH343 can reset the board on open. Interrupt main.py during boot.
            for _ in range(20):
                self.write(b'\x03')
                time.sleep(.1)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', default='COM3')
    parser.add_argument('--wifi-qr', type=Path)
    args = parser.parse_args()
    serial.Serial = StableSerial
    from mpremote.main import main
    sys.argv = ['mpremote', 'connect', args.port]
    if args.wifi_qr:
        sys.path.insert(0, str(HERE / '.tools' / 'qr'))
        from PIL import Image
        import zxingcpp
        with Image.open(args.wifi_qr) as image:
            qr = zxingcpp.read_barcode(image, formats=zxingcpp.BarcodeFormat.QRCode)
        if qr is None or not qr.text.startswith('WIFI:'):
            parser.error('Could not read the Wi-Fi QR code')
        fields = dict(chunk.split(':', 1) for chunk in qr.text[5:].split(';') if ':' in chunk)
        if not fields.get('S') or not fields.get('P') or '\\' in qr.text:
            parser.error('Unsupported Wi-Fi QR format')
        key_path = HERE / '.tools' / 'wifi-key'
        key = key_path.read_text().strip() if key_path.exists() else secrets.token_hex(32)
        key_path.write_text(key)
        config = json.dumps({'ssid': fields['S'], 'password': fields['P'], 'key': key})
        sys.argv += ['exec', f"with open('wifi.json', 'w') as file: file.write({config!r})", '+']
    sys.argv += ['fs', 'cp', str(HERE / 'main.py'), ':main.py', '+', 'reset']
    sys.exit(main())
