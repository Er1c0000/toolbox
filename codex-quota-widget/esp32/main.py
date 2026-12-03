from machine import Pin, SoftSPI
from time import sleep_ms, ticks_ms, ticks_diff
from struct import pack, unpack
import framebuf
import select
import sys
import json

SIZE = 240
# The 180-degree orientation maps the 240 visible rows to the start of GRAM.
ROW_OFFSET = 0
spi = SoftSPI(baudrate=8_000_000, sck=Pin(12), mosi=Pin(11), miso=Pin(13))
reset = Pin(8, Pin.OUT, value=1)
dc = Pin(9, Pin.OUT)
cs = Pin(10, Pin.OUT, value=1)
backlight = Pin(18, Pin.OUT, value=0)


def command(code, data=b''):
    cs.off()
    dc.off()
    spi.write(bytes((code,)))
    if data:
        dc.on()
        spi.write(data)
    cs.on()


def initialize():
    reset.off()
    sleep_ms(20)
    reset.on()
    sleep_ms(120)
    command(0x11)
    sleep_ms(120)
    command(0x3A, b'\x55')  # RGB565
    command(0x36, b'\x00')
    command(0x21)  # inversion for the IPS panel
    command(0x13)
    command(0x29)


def color(r, g, b):
    return ((r & 248) << 8) | ((g & 252) << 3) | (b >> 3)


background, panel, track, white, muted, mint, amber, blue = range(8)
palette = tuple(color(*rgb) for rgb in ((14, 21, 32), (24, 35, 51), (49, 63, 82),
                                        (237, 244, 250), (146, 167, 192), (97, 222, 182),
                                        (255, 178, 100), (156, 186, 255))) + (0,) * 8
PANEL_GAP = 8
PANEL_HEIGHT = (SIZE - 3 * PANEL_GAP) // 2
PROVIDERS = (('codex', 'CODEX', mint, PANEL_GAP),
             ('gemini', 'GEMINI', blue, PANEL_HEIGHT + 2 * PANEL_GAP))
sources = {key: {'values': ((None, ''), (None, '')), 'status': 'WAITING', 'updated': None}
           for key, _, _, _ in PROVIDERS}
pixels = bytearray(SIZE * SIZE // 2)
pixel_view = memoryview(pixels)
transfer = bytearray(SIZE * 2 * 4)
screen = framebuf.FrameBuffer(pixels, SIZE, SIZE, framebuf.GS4_HMSB)
screen.pixel(0, 0, 1)
high_nibble_first = pixels[0] == 0x10
lookup = tuple(pack('>HH', palette[pair >> 4], palette[pair & 15]) if high_nibble_first
               else pack('>HH', palette[pair & 15], palette[pair >> 4]) for pair in range(256))
glyph = framebuf.FrameBuffer(bytearray(8), 8, 8, framebuf.MONO_HLSB)


def label(text, x, y, ink, scale=1):
    if scale == 1:
        screen.text(text, x, y, ink)
        return
    for char in text:
        glyph.fill(0)
        glyph.text(char, 0, 0, 1)
        for row in range(8):
            for col in range(8):
                if glyph.pixel(col, row):
                    screen.fill_rect(x + col * scale, y + row * scale, scale, scale, ink)
        x += 8 * scale


def draw():
    screen.fill(background)
    for key, title, accent, top in PROVIDERS:
        source = sources[key]
        screen.fill_rect(12, top, 216, PANEL_HEIGHT, panel)
        label(title, 20, top + 11, accent)
        status = source['status']
        label(status, 220 - len(status) * 8, top + 11,
              amber if status in ('FETCH ERROR', 'STALE') else muted)
        rows = (('5H', top + 28, 3, 6), ('WEEK', top + 78, 1, 4))
        for (name, y, scale, bar_height), (percent, reset_time) in zip(rows, source['values']):
            text_y = y + (scale - 1) * 4
            label(name, 20, text_y, white)
            amount = '--' if percent is None else '%d%%' % percent
            ink = muted if percent is None else amber if percent < 20 else accent
            label(amount, 134 - len(amount) * 8 * scale, y, ink, scale)
            label(reset_time or '--', 138, text_y, muted)
            bar_y = y + 8 * scale + 3
            screen.fill_rect(20, bar_y, 200, bar_height, track)
            if percent:
                screen.fill_rect(20, bar_y, 200 * percent // 100, bar_height, ink)
    command(0x2A, pack('>HH', 0, SIZE - 1))
    command(0x2B, pack('>HH', ROW_OFFSET, ROW_OFFSET + SIZE - 1))
    cs.off()
    dc.off()
    spi.write(b'\x2c')
    dc.on()
    packed_chunk = len(transfer) // 4
    for offset in range(0, len(pixels), packed_chunk):
        index = 0
        for pair in pixel_view[offset:offset + packed_chunk]:
            transfer[index:index + 4] = lookup[pair]
            index += 4
        spi.write(transfer)
    cs.on()


def start_ble():
    import bluetooth
    radio = bluetooth.BLE()
    radio.active(True)
    service = bluetooth.UUID('826573ca-c6fe-4e3a-8ed3-076587118382')
    rx = bluetooth.UUID('826573ca-c6fe-4e3a-8ed3-076587118383')
    ack = bluetooth.UUID('826573ca-c6fe-4e3a-8ed3-076587118384')
    ((rx_handle, ack_handle),) = radio.gatts_register_services(((service, (
        (rx, bluetooth.FLAG_WRITE), (ack, bluetooth.FLAG_READ))),))
    name = b'CQ-7244'
    advertisement = b'\x02\x01\x06\x11\x07' + bytes(service) + bytes((len(name) + 1, 9)) + name
    inbox = [None]

    def handler(event, data):
        if event == 2:  # central disconnected
            radio.gap_advertise(250_000, advertisement)
        elif event == 3 and data[1] == rx_handle:  # characteristic written
            inbox[0] = radio.gatts_read(rx_handle)

    radio.irq(handler)
    radio.gatts_write(ack_handle, b'\x00\x00\x00\x00')
    radio.gap_advertise(250_000, advertisement)
    return radio, ack_handle, inbox


def reset_label(encoded):
    if not encoded:
        return ''
    digits = '%08d' % encoded
    return digits[:2] + '-' + digits[2:4] + ' ' + digits[4:6] + ':' + digits[6:]


def apply_source(key, message):
    source = sources[key]
    if message['status'] == 'ok':
        values, clock = message['values'], message['time']
        if len(values) != 2 or not isinstance(clock, str) or len(clock) != 8:
            raise ValueError('Invalid quota update')
        for percent, reset_time in values:
            if percent is not None and (not isinstance(percent, int) or not 0 <= percent <= 100):
                raise ValueError('Invalid quota percentage')
            if not isinstance(reset_time, str) or len(reset_time) > 11:
                raise ValueError('Invalid reset time')
        source['values'] = values
        source['status'] = 'UPD ' + clock
        source['updated'] = ticks_ms()
    elif message['status'] == 'error':
        source['status'] = 'FETCH ERROR'
        source['updated'] = None
    else:
        raise ValueError('Invalid quota status')


def apply_message(message):
    apply_source('codex', message)
    if 'gemini' in message:
        apply_source('gemini', message['gemini'])
    draw()


def receive_ble(packet):
    if len(packet) != 19 or packet[0] not in (1, 2):
        return
    provider, first, second, reset_first, reset_second, clock, sequence = unpack('<BBBIIII', packet)
    if first == 254 and second == 254:
        message = {'status': 'error'}
    elif all(value <= 100 or value == 255 for value in (first, second)):
        digits = '%06d' % clock
        message = {'status': 'ok', 'time': digits[:2] + ':' + digits[2:4] + ':' + digits[4:],
                   'values': ((None if first == 255 else first, reset_label(reset_first)),
                              (None if second == 255 else second, reset_label(reset_second)))}
    else:
        return
    try:
        apply_source(PROVIDERS[provider - 1][0], message)
    except (ValueError, KeyError, TypeError):
        return
    draw()
    radio.gatts_write(ack_handle, pack('<I', sequence))


def start_wifi():
    import network
    import socket
    import hashlib
    from binascii import unhexlify
    with open('wifi.json') as file:
        config = json.load(file)
    key = unhexlify(config['key']) + bytes(32)
    inner = bytes(byte ^ 0x36 for byte in key)
    outer = bytes(byte ^ 0x5c for byte in key)

    def tag(data):
        return hashlib.sha256(outer + hashlib.sha256(inner + data).digest()).digest()[:16]

    sta = network.WLAN(network.WLAN.IF_STA)
    sta.active(True)
    sta.connect(config['ssid'], config['password'])
    receiver = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    receiver.bind(('0.0.0.0', 41824))
    receiver.setblocking(False)
    return sta, receiver, tag


def receive_wifi():
    try:
        data, peer = wifi_socket.recvfrom(256)
    except OSError:
        return
    if len(data) < 24 or not data.startswith(b'CQ1') or data[-16:] != wifi_tag(data[:-16]):
        return
    try:
        apply_message(json.loads(data[7:-16]))
        ack = b'ACK' + data[3:7]
        wifi_socket.sendto(ack + wifi_tag(ack), peer)
    except (ValueError, KeyError, TypeError, OSError):
        pass


initialize()
draw()
backlight.on()
try:
    radio, ack_handle, inbox = start_ble()
    print('QUOTA BLE READY')
except (ImportError, OSError, ValueError) as exc:
    inbox = [None]
    print('QUOTA BLE unavailable:', exc)
try:
    wifi, wifi_socket, wifi_tag = start_wifi()
except (ImportError, OSError, ValueError, KeyError) as exc:
    wifi = None
    print('QUOTA Wi-Fi unavailable:', exc)
wifi_ip = None
print('QUOTA READY')
poll = select.poll()
poll.register(sys.stdin, select.POLLIN)
line = ''
while True:
    if wifi is not None and wifi.isconnected():
        address = wifi.ifconfig()[0]
        if address != wifi_ip:
            wifi_ip = address
            print('QUOTA WIFI IP', address)
        receive_wifi()
    packet = inbox[0]
    if packet is not None:
        inbox[0] = None
        receive_ble(packet)
    if poll.poll(100):
        char = sys.stdin.read(1)
        if char in ('\r', '\n'):
            if line.startswith('QUOTA '):
                try:
                    apply_message(json.loads(line[6:]))
                    print('QUOTA OK')
                except (ValueError, KeyError, TypeError):
                    print('QUOTA INVALID')
            line = ''
        elif char:
            line = line + char if len(line) < 256 else ''
    stale = False
    for source in sources.values():
        updated = source['updated']
        if updated is not None and ticks_diff(ticks_ms(), updated) > 150_000:
            source['status'] = 'STALE'
            source['updated'] = None
            stale = True
    if stale:
        draw()
