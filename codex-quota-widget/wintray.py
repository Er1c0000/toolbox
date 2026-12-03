"""Windows notification area icon for a Tk window."""

import ctypes as c
from collections import deque
from ctypes import wintypes as w
import tkinter as tk


class NotifyIconData(c.Structure):
    _fields_ = [
        ('cbSize', w.DWORD), ('hWnd', w.HWND), ('uID', w.UINT),
        ('uFlags', w.UINT), ('uCallbackMessage', w.UINT), ('hIcon', w.HICON),
        ('szTip', w.WCHAR * 128), ('dwState', w.DWORD), ('dwStateMask', w.DWORD),
        ('szInfo', w.WCHAR * 256), ('uVersion', w.UINT),
        ('szInfoTitle', w.WCHAR * 64), ('dwInfoFlags', w.DWORD),
        ('guidItem', c.c_ubyte * 16), ('hBalloonIcon', w.HICON),
    ]


def api(dll, name, result, *arguments):
    function = getattr(dll, name)
    function.restype = result
    function.argtypes = arguments
    return function


user = c.WinDLL('user32')
shell = c.WinDLL('shell32')
controls = c.WinDLL('comctl32')
SubclassProc = c.WINFUNCTYPE(c.c_ssize_t, w.HWND, w.UINT, w.WPARAM, w.LPARAM,
                            c.c_size_t, c.c_size_t)
set_subclass = api(controls, 'SetWindowSubclass', w.BOOL, w.HWND, SubclassProc,
                   c.c_size_t, c.c_size_t)
remove_subclass = api(controls, 'RemoveWindowSubclass', w.BOOL, w.HWND, SubclassProc,
                      c.c_size_t)
def_subclass = api(controls, 'DefSubclassProc', c.c_ssize_t, w.HWND, w.UINT, w.WPARAM,
                   w.LPARAM)
notify_icon = api(shell, 'Shell_NotifyIconW', w.BOOL, w.DWORD, c.POINTER(NotifyIconData))
get_ancestor = api(user, 'GetAncestor', w.HWND, w.HWND, w.UINT)
send_message = api(user, 'SendMessageW', c.c_ssize_t, w.HWND, w.UINT, w.WPARAM, w.LPARAM)
post_message = api(user, 'PostMessageW', w.BOOL, w.HWND, w.UINT, w.WPARAM, w.LPARAM)
find_window = api(user, 'FindWindowW', w.HWND, w.LPCWSTR, w.LPCWSTR)
register_message = api(user, 'RegisterWindowMessageW', w.UINT, w.LPCWSTR)
system_parameters = api(user, 'SystemParametersInfoW', w.BOOL, w.UINT, w.UINT,
                        c.c_void_p, w.UINT)
get_cursor_pos = api(user, 'GetCursorPos', w.BOOL, c.POINTER(w.POINT))
set_foreground = api(user, 'SetForegroundWindow', w.BOOL, w.HWND)
create_menu = api(user, 'CreatePopupMenu', w.HMENU)
append_menu = api(user, 'AppendMenuW', w.BOOL, w.HMENU, w.UINT, c.c_size_t, w.LPCWSTR)
track_menu = api(user, 'TrackPopupMenu', w.UINT, w.HMENU, w.UINT, c.c_int, c.c_int,
                 c.c_int, w.HWND, c.c_void_p)
destroy_menu = api(user, 'DestroyMenu', w.BOOL, w.HMENU)

WM_NOTIFY_ICON = 0x8001
WM_SHOW_DETAILS = register_message('CodexQuotaWidget.ShowDetails')
WM_TASKBAR_CREATED = register_message('TaskbarCreated')
WM_NCDESTROY, WM_CONTEXTMENU = 0x0082, 0x007B
WM_LBUTTONUP, WM_RBUTTONUP = 0x0202, 0x0205
NIN_SELECT, NIN_KEYSELECT = 0x0400, 0x0401
NIM_ADD, NIM_MODIFY, NIM_DELETE, NIM_SETFOCUS, NIM_SETVERSION = range(5)
NIF_MESSAGE, NIF_ICON, NIF_TIP, NIF_SHOWTIP = 0x01, 0x02, 0x04, 0x80
TPM_RIGHTBUTTON, TPM_NONOTIFY, TPM_RETURNCMD = 0x02, 0x80, 0x100


def show_running_window(title):
    hwnd = find_window('TkTopLevel', title)
    if hwnd and WM_SHOW_DETAILS:
        post_message(hwnd, WM_SHOW_DETAILS, 0, 0)


def work_area(root):
    area = w.RECT()
    if system_parameters(0x0030, 0, c.byref(area), 0):  # SPI_GETWORKAREA
        return area.right, area.bottom
    return root.winfo_screenwidth(), root.winfo_screenheight()


class TrayIcon:
    def __init__(self, root, show, commands, colors):
        self.root = root
        self.show = show
        self.commands = commands
        self.colors = colors
        self.hwnd = get_ancestor(root.winfo_id(), 2)  # GA_ROOT
        self.data = NotifyIconData(cbSize=c.sizeof(NotifyIconData), hWnd=self.hwnd, uID=1,
                                   uFlags=NIF_MESSAGE | NIF_ICON | NIF_TIP | NIF_SHOWTIP,
                                   uCallbackMessage=WM_NOTIFY_ICON)
        self.image = tk.PhotoImage(master=root, width=32, height=32)
        self.values = None
        self.added = False
        self.version4 = False
        self.pending = deque()
        self.handler = SubclassProc(self.on_message)
        self.attached = bool(set_subclass(self.hwnd, self.handler, 1, 0))
        if self.attached:
            root.after(80, self.dispatch)

    def update(self, values, tooltip):
        if not self.attached:
            return False
        if self.values != values:
            # Tk owns the HICON. Shell_NotifyIcon copies it when adding or changing the icon.
            self.image.put('#19212d', to=(1, 1, 31, 31))
            for index, value in enumerate(values):
                y = (4, 10, 18, 24)[index]
                self.image.put('#4a5668', to=(4, y, 28, y + 4))
                if value is not None and value > 0:
                    width = max(1, round(24 * min(value, 100) / 100))
                    self.image.put(self.colors[index // 2], to=(4, y, 4 + width, y + 4))
            self.root.iconphoto(False, self.image)
            self.data.hIcon = send_message(self.hwnd, 0x007F, 0, 0)  # WM_GETICON, ICON_SMALL
            if not self.data.hIcon:
                return False
            self.values = values
        self.data.szTip = tooltip[:127]
        return self.install()

    def install(self):
        if not self.attached or not self.data.hIcon:
            return False
        if self.added and notify_icon(NIM_MODIFY, c.byref(self.data)):
            return True
        self.added = bool(notify_icon(NIM_ADD, c.byref(self.data))
                          or notify_icon(NIM_MODIFY, c.byref(self.data)))
        if self.added:
            self.data.uVersion = 4
            self.version4 = bool(notify_icon(NIM_SETVERSION, c.byref(self.data)))
        return self.added

    def reinstall(self):
        self.added = False
        self.install()

    def on_message(self, hwnd, message, wparam, lparam, subclass_id, ref_data):
        # Win32 can call this during Tcl dispatch. Defer all Tk calls to its timer.
        if message == WM_NOTIFY_ICON:
            event = lparam & 0xFFFF
            if event in (WM_LBUTTONUP, NIN_SELECT, NIN_KEYSELECT):
                self.pending.append(self.show)
            elif event == (WM_CONTEXTMENU if self.version4 else WM_RBUTTONUP):
                self.pending.append(self.open_menu)
            return 0
        if WM_SHOW_DETAILS and message == WM_SHOW_DETAILS:
            self.pending.append(self.show)
            return 0
        if WM_TASKBAR_CREATED and message == WM_TASKBAR_CREATED:
            self.pending.append(self.reinstall)
        elif message == WM_NCDESTROY:
            self.close()
        return def_subclass(hwnd, message, wparam, lparam)

    def dispatch(self):
        while self.attached and self.pending:
            self.pending.popleft()()
        if self.attached:
            self.root.after(80, self.dispatch)

    def open_menu(self):
        point = w.POINT()
        if not get_cursor_pos(c.byref(point)):
            return
        menu = create_menu()
        if not menu:
            return
        try:
            for index, (label, _) in enumerate(self.commands, 1):
                if label:
                    append_menu(menu, 0, index, label)
                else:
                    append_menu(menu, 0x0800, 0, None)  # MF_SEPARATOR
            set_foreground(self.hwnd)
            result = track_menu(menu, TPM_RIGHTBUTTON | TPM_NONOTIFY | TPM_RETURNCMD,
                                point.x, point.y, 0, self.hwnd, None)
            post_message(self.hwnd, 0, 0, 0)  # WM_NULL lets the menu dismiss on the next click.
        finally:
            destroy_menu(menu)
        if result:
            self.commands[result - 1][1]()
        elif self.added:
            notify_icon(NIM_SETFOCUS, c.byref(self.data))

    def close(self):
        if self.added:
            notify_icon(NIM_DELETE, c.byref(self.data))
            self.added = False
        if self.attached:
            remove_subclass(self.hwnd, self.handler, 1)
            self.attached = False
