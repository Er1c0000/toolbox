"""Read-only Codex and Antigravity quota monitor. Python standard library only."""
import argparse
import ctypes
import json
import os
from pathlib import Path
import queue
import shutil
import subprocess
import threading
import time
from datetime import datetime

ROOT = Path(__file__).resolve().parent
INTERVAL = 60
WINDOWS = {300: '5 小时', 10080: '周额度'}
WINDOW_TITLE = 'Codex 与 Gemini 额度浮窗'
CODEX_COLOR, GEMINI_COLOR = '#64d9b0', '#9cbaff'


def find_codex():
    base = Path(os.environ['LOCALAPPDATA']) / 'OpenAI/Codex/bin'
    choices = list(base.glob('*/codex.exe'))
    if not choices:
        raise RuntimeError('未找到 Codex，请先安装并登录桌面应用')
    return str(max(choices, key=lambda p: p.stat().st_mtime))


class Client:
    def __init__(self):
        self.process = None
        self.lines = queue.Queue()
        self.serial = 0

    def close(self):
        p, self.process = self.process, None
        if p:
            try:
                p.stdin.close()
                p.terminate()
                p.wait(timeout=3)
            except (OSError, subprocess.TimeoutExpired):
                if p.poll() is None:
                    p.kill()

    def send(self, value):
        self.process.stdin.write(json.dumps(value) + '\n')
        self.process.stdin.flush()

    def request(self, method, params=None):
        self.serial += 1
        request = {'id': self.serial, 'method': method}
        if params is not None:
            request['params'] = params
        self.send(request)
        deadline = time.monotonic() + 25
        while time.monotonic() < deadline:
            try:
                line = self.lines.get(timeout=max(.01, deadline - time.monotonic()))
            except queue.Empty:
                break
            if line is None:
                raise RuntimeError('Codex 连接已断开')
            try:
                message = json.loads(line)
            except ValueError:
                continue
            if message.get('id') != self.serial:
                continue
            if 'error' in message:
                # Do not persist RPC errors that could contain account details.
                raise RuntimeError('额度接口暂不可用，请确认 Codex 已登录')
            return message['result']
        raise RuntimeError('读取超时，将自动重试')

    def read(self):
        if self.process is None or self.process.poll() is not None:
            self.close()
            self.lines = queue.Queue()
            self.process = subprocess.Popen(
                [find_codex(), 'app-server', '--stdio'],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL, text=True, encoding='utf-8',
                creationflags=subprocess.CREATE_NO_WINDOW,
                env={**os.environ, 'CODEX_HOME': os.environ.get('CODEX_HOME') or str(Path.home() / '.codex')},
            )
            def collect(stream, out):
                try:
                    for line in stream:
                        out.put(line)
                finally:
                    out.put(None)
            threading.Thread(target=collect, args=(self.process.stdout, self.lines), daemon=True).start()
            self.request('initialize', {'clientInfo': {
                'name': 'codex_quota_widget', 'title': 'Codex Quota Widget', 'version': '1.0.0'}})
            self.send({'method': 'initialized'})
        result = self.request('account/rateLimits/read')
        buckets = result.get('rateLimitsByLimitId') or {}
        limits = buckets.get('codex') or result.get('rateLimits')
        if not limits:
            raise RuntimeError('当前账户未提供额度数据')
        return limits


def window_data(limits, minutes):
    for key in ('primary', 'secondary'):
        window = limits.get(key)
        if window and window.get('windowDurationMins') == minutes:
            used = window.get('usedPercent')
            reset = window.get('resetsAt')
            return (None if used is None else max(0, min(100, 100 - used)), reset)
    return None, None


def gemini_windows(payload):
    groups = payload['command']['data']['groups']
    bucket_ids = {'gemini-5h': 300, 'gemini-weekly': 10080}
    windows = dict.fromkeys(WINDOWS, (None, None))
    for group in groups:
        for bucket in group['buckets']:
            minutes = bucket_ids.get(bucket.get('id'))
            fraction = bucket.get('remaining_fraction')
            if minutes is None or type(fraction) not in (int, float) or not 0 <= fraction <= 1:
                continue
            reset = None
            reset_time = bucket.get('reset_time')
            if isinstance(reset_time, str):
                try:
                    reset = datetime.fromisoformat(reset_time).timestamp()
                except (ValueError, OSError, OverflowError):
                    pass
            windows[minutes] = round(100 * fraction), reset if reset and reset > 0 else None
    if all(remaining is None for remaining, _ in windows.values()):
        raise RuntimeError('Antigravity 暂未返回 Gemini 额度')
    return windows


def read_gemini():
    installed = Path(os.environ['LOCALAPPDATA']) / 'agy/bin/agy.exe'
    executable = str(installed) if installed.is_file() else shutil.which('agy.exe')
    if not executable:
        registry = Path(os.environ['LOCALAPPDATA']) / 'Zed/external_agents/registry/antigravity-acp'
        candidates = registry.glob('v_*/cli_windows_x64.exe')
        executable = max((p for p in candidates if p.is_file()),
                         key=lambda p: p.stat().st_mtime, default=None)
    if not executable:
        raise RuntimeError('未找到 Antigravity CLI（agy）')
    try:
        result = subprocess.run(
            [executable, 'usage', '--json'], cwd=ROOT, stdin=subprocess.DEVNULL,
            capture_output=True, encoding='utf-8', errors='replace', timeout=20,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
    except subprocess.TimeoutExpired:
        raise RuntimeError('Antigravity 查询超时') from None
    if result.returncode:
        if 'please sign in' in result.stderr.lower():
            raise RuntimeError('请先在 Antigravity CLI 登录')
        raise RuntimeError('Antigravity 查询失败，请检查登录及网络')
    try:
        return gemini_windows(json.loads(result.stdout))
    except (ValueError, KeyError, TypeError, AttributeError):
        raise RuntimeError('Antigravity 未返回可读的额度数据') from None


def main():
    parser = argparse.ArgumentParser()
    probes = parser.add_mutually_exclusive_group()
    probes.add_argument('--probe', action='store_true')
    probes.add_argument('--probe-gemini', action='store_true')
    parser.add_argument('--smoke', action='store_true')
    args = parser.parse_args()
    if args.probe_gemini:
        try:
            print(json.dumps(read_gemini()))
        except (RuntimeError, OSError) as exc:
            parser.exit(1, f'{exc}\n')
        return
    client = Client()
    if args.probe:
        try:
            limits = client.read()
            print(json.dumps({str(m): window_data(limits, m) for m in WINDOWS}))
        finally:
            client.close()
        return

    import tkinter as tk
    from tkinter import ttk
    from wintray import TrayIcon, show_running_window, work_area

    # A session-local mutex keeps one tray icon and one set of quota workers.
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel.CreateMutexW.restype = ctypes.c_void_p
    mutex = kernel.CreateMutexW(None, False, 'Local\\CodexQuotaWidget')
    if ctypes.get_last_error() == 183:
        kernel.CloseHandle(ctypes.c_void_p(mutex))
        if not args.smoke:
            show_running_window(WINDOW_TITLE)
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (OSError, AttributeError):
        pass
    root = tk.Tk()
    root.withdraw()
    root.title(WINDOW_TITLE)
    root.attributes('-topmost', True)
    root.resizable(True, True)
    root.configure(bg='#303744')
    bg, fg, muted = '#19212d', '#edf3fa', '#9aa9ba'
    body = tk.Frame(root, bg=bg, padx=16, pady=10)
    body.pack(fill='both', expand=True, padx=1, pady=1)

    def exit_monitor():
        stop.set()
        refresh_all()
        tray.close()
        root.destroy()

    def hide_details():
        if tray.added:
            root.withdraw()
        else:
            exit_monitor()

    def show_details():
        root.deiconify()
        root.lift()
        root.focus_force()

    style = ttk.Style(root)
    style.theme_use('clam')
    style.configure('Quota.TSizegrip', background=bg)
    ttk.Sizegrip(root, style='Quota.TSizegrip').place(relx=1, rely=1, anchor='se')

    def section(name, accent, refresh):
        panel = tk.Frame(body, bg=bg)
        panel.pack(fill='x', expand=True, pady=(6, 0))
        heading = tk.Frame(panel, bg=bg)
        heading.pack(fill='x')
        tk.Label(heading, text=name, bg=bg, fg=accent,
                 font=('Microsoft YaHei UI', 9, 'bold')).pack(side='left')
        status = tk.Label(panel, text='正在读取…', bg=bg, fg=muted,
                          font=('Microsoft YaHei UI', 8), anchor='w', cursor='hand2')
        status.bind('<Button-1>', lambda _: refresh.set())
        bar_style = f'{name.split()[0]}.Horizontal.TProgressbar'
        style.configure(bar_style, troughcolor='#303b4a', background=accent,
                        borderwidth=0, lightcolor=accent, darkcolor=accent, thickness=7)
        rows = {}
        for minutes, label in WINDOWS.items():
            line = tk.Frame(panel, bg=bg)
            line.pack(fill='x', pady=(3, 1))
            tk.Label(line, text=label, bg=bg, fg=fg,
                     font=('Microsoft YaHei UI', 9)).pack(side='left')
            value = tk.Label(line, text='--', bg=bg, fg=accent, font=('Segoe UI', 11, 'bold'))
            value.pack(side='right')
            reset = tk.Label(line, text='', bg=bg, fg=muted, font=('Microsoft YaHei UI', 8))
            reset.pack(side='right', padx=(4, 8))
            bar = ttk.Progressbar(panel, style=bar_style, maximum=100)
            bar.pack(fill='x')
            rows[minutes] = (value, bar, reset)
        status.pack(fill='x', pady=(5, 0))
        return rows, status

    stop = threading.Event()
    codex_refresh, gemini_refresh = threading.Event(), threading.Event()
    sections = {
        'codex': section('Codex', CODEX_COLOR, codex_refresh),
        'gemini': section('Gemini · Antigravity', GEMINI_COLOR, gemini_refresh),
    }

    def refresh_all():
        codex_refresh.set()
        gemini_refresh.set()

    results = queue.Queue()
    def read_codex():
        try:
            limits = client.read()
        except Exception:
            client.close()
            raise
        return {minutes: window_data(limits, minutes) for minutes in WINDOWS}

    def worker(source, read, refresh, fallback):
        while not stop.is_set():
            refresh.clear()
            try:
                results.put((source, read(), None))
            except Exception as exc:
                error = str(exc) if isinstance(exc, RuntimeError) else fallback
                results.put((source, None, error))
            if not stop.is_set():
                refresh.wait(INTERVAL)

    menu = tk.Menu(root, tearoff=False)
    menu.add_command(label='立即刷新全部', command=refresh_all)
    def toggle_pin():
        root.attributes('-topmost', not root.attributes('-topmost'))
    menu.add_command(label='切换置顶', command=toggle_pin)
    menu.add_separator()
    menu.add_command(label='退出', command=exit_monitor)
    def popup(event):
        menu.tk_popup(event.x_root, event.y_root)
    root.bind('<Button-3>', popup)
    root.bind('<Escape>', lambda _: hide_details())
    root.protocol('WM_DELETE_WINDOW', hide_details)
    root.update_idletasks()
    scale = root.winfo_fpixels('1i') / 96
    min_width = max(round(270 * scale), root.winfo_reqwidth())
    min_height = root.winfo_reqheight()
    root.minsize(min_width, min_height)
    width = max(round(310 * scale), min_width)
    height = min_height + round(18 * scale)
    right, bottom = work_area(root)
    x, y = max(0, right - width - round(20 * scale)), max(0, bottom - height - round(48 * scale))
    root.geometry(f'{width}x{height}+{x}+{y}')

    tray = TrayIcon(root, show_details, (
        ('打开额度详情', show_details),
        ('立即刷新全部', refresh_all),
        (None, None),
        ('退出', exit_monitor),
    ), (CODEX_COLOR, GEMINI_COLOR))
    tray_values = {source: (None, None) for source in sections}
    tray_errors = set()

    def update_tray():
        tooltip = ['剩余额度（5 小时 / 周）']
        for source, label in (('codex', 'Codex'), ('gemini', 'Gemini')):
            values = ' / '.join('--' if value is None else f'{value:g}%' for value in tray_values[source])
            tooltip.append(f'{label}  {values}' + ('（刷新失败）' if source in tray_errors else ''))
        return tray.update(tray_values['codex'] + tray_values['gemini'], '\n'.join(tooltip))

    if not update_tray() or args.smoke:
        root.deiconify()

    def tick():
        changed = False
        try:
            while True:
                source, windows, error = results.get_nowait()
                changed = True
                rows, status = sections[source]
                if error:
                    tray_errors.add(source)
                    status.configure(text=error, fg='#f4b77b')
                else:
                    tray_errors.discard(source)
                    tray_values[source] = tuple(windows[minutes][0] for minutes in WINDOWS)
                    for minutes, (value, bar, reset) in rows.items():
                        remaining, timestamp = windows[minutes]
                        value.configure(text='--' if remaining is None else f'{remaining:g}%')
                        bar['value'] = remaining or 0
                        reset.configure(text=('重置 ' + datetime.fromtimestamp(timestamp).strftime('%m-%d %H:%M'))
                                        if timestamp else '')
                    status.configure(text=f'更新于 {datetime.now():%H:%M:%S} · 点击刷新', fg=muted)
        except queue.Empty:
            pass
        if changed:
            update_tray()
        root.after(200, tick)
    workers = (
        threading.Thread(target=worker, daemon=True, args=(
            'codex', read_codex, codex_refresh, '连接失败，请检查 Codex 登录及网络')),
        threading.Thread(target=worker, daemon=True, args=(
            'gemini', read_gemini, gemini_refresh, '连接失败，请检查 Antigravity 登录及网络')),
    )
    for thread in workers:
        thread.start()
    tick()
    if args.smoke:
        root.update_idletasks()
        for _, status in sections.values():
            assert status.winfo_rooty() + status.winfo_height() <= root.winfo_rooty() + root.winfo_height()
        print('UI layout OK; closing automatically in 7 seconds.', flush=True)
        root.after(7000, exit_monitor)
    try:
        root.mainloop()
    finally:
        tray.close()
        stop.set()
        refresh_all()
        for thread in workers:
            thread.join(timeout=1)
        client.close()
        kernel.CloseHandle(ctypes.c_void_p(mutex))


if __name__ == '__main__':
    main()
