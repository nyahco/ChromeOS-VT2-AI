"""Small ChromeOS Exo client. No privileges, browser or D-Bus daemon required.
Protocol: chromiumos/platform2/vm_tools/notificationd/protocol/notification-shell-unstable-v1.xml
"""
import ctypes as c
import os
import secrets
import select
import stat
import time

P, U, S = c.c_void_p, c.c_uint32, c.c_char_p


class Message(c.Structure):
    _fields_ = [('name', S), ('signature', S), ('types', P)]


class Interface(c.Structure):
    _fields_ = [('name', S), ('version', c.c_int), ('method_count', c.c_int),
                ('methods', c.POINTER(Message)), ('event_count', c.c_int),
                ('events', c.POINTER(Message))]


class Array(c.Structure):
    _fields_ = [('size', c.c_size_t), ('alloc', c.c_size_t), ('data', P)]


EMPTY = (P * 6)()
NOTE = Interface(
    b'zcr_notification_shell_notification_v1', 1, 2,
    (Message * 2)(Message(b'destroy', b'', None), Message(b'close', b'', None)), 2,
    (Message * 2)(Message(b'closed', b'u', c.addressof(EMPTY)),
                  Message(b'clicked', b'i', c.addressof(EMPTY))))
TYPES = (P * 6)(c.addressof(NOTE))
SHELL = Interface(
    b'zcr_notification_shell_v1', 1, 1,
    (Message * 1)(Message(b'create_notification', b'nssssa', c.addressof(TYPES))), 0, None)


def listener(*funcs):
    return (P * len(funcs))(*(c.cast(f, P) for f in funcs))


def clean(text, limit):
    line = ' '.join(text.replace('\0', '').split())
    return (line[:limit-1] + '…') if len(line) > limit else line


class Desktop:
    @staticmethod
    def mirror_reply(text):
        """Write output only to the signed-in user's second frecon console."""
        try:
            target = os.readlink('/run/frecon/vt1')
            if not target.startswith('/dev/pts/') or not target[9:].isdigit():
                return False
            fd = os.open(target, os.O_WRONLY | os.O_NOCTTY | os.O_NONBLOCK | os.O_NOFOLLOW)
            try:
                info = os.fstat(fd)
                if not stat.S_ISCHR(info.st_mode) or info.st_uid != os.getuid() or not os.isatty(fd):
                    return False
                safe = ''.join(ch if ch.isprintable() or ch == '\n' else ' ' for ch in text[:2048])
                message = ('\n[ChromeOS-VT2-AI] ' + safe.strip() + '\n').encode('utf-8')
                return os.write(fd, message) == len(message)
            finally:
                os.close(fd)
        except OSError:
            return False

    def __init__(self):
        self.lib = c.CDLL("libwayland-client.so.0", use_errno=True)
        def fn(name, ret, *args):
            f = getattr(self.lib, 'wl_' + name)
            f.argtypes, f.restype = args, ret
            return f

        self.rt = fn('display_roundtrip', c.c_int, P)
        self.disconnect = fn('display_disconnect', None, P)
        self.send = fn('proxy_marshal_flags', P, P, U, P, U, U)
        self.listen = fn('proxy_add_listener', c.c_int, P, P, P)
        self.dispatch = fn('display_dispatch', c.c_int, P)
        self.d = fn('display_connect', P, S)(b'/run/chrome/wayland-0')
        if not self.d:
            raise RuntimeError('Cannot reach the ChromeOS display. Sign in before starting.')
        self.fd = fn('display_get_fd', c.c_int, P)(self.d)
        reg = self.send(self.d, 1, c.byref(c.c_byte.in_dll(self.lib, 'wl_registry_interface')), 1, 0, P())
        self.notifications = {}
        self.stopped = False
        self.reset_requested = False
        self.start_requested = False
        found = []

        @c.CFUNCTYPE(None, P, P, U, S, U)
        def add(data, registry, number, name, version):
            if name == SHELL.name:
                found.append(number)

        @c.CFUNCTYPE(None, P, P, U)
        def remove(*_):
            pass

        @c.CFUNCTYPE(None, P, P, U)
        def closed(data, note, by_user):
            self.notifications.pop(note, None)

        @c.CFUNCTYPE(None, P, P, c.c_int32)
        def clicked(data, note, index):
            actions = self.notifications.get(note, ())
            if not 0 <= index < len(actions):
                return
            action = actions[index]
            if action == 'start':
                self.start_requested = True
            elif action == 'stop':
                self.stopped = True
            elif action == 'reset':
                self.reset_requested = True

        self.callbacks = (add, remove, closed, clicked)
        self.registry_events = listener(add, remove)
        self.note_events = listener(closed, clicked)
        if self.listen(reg, self.registry_events, None) < 0:
            raise RuntimeError('Could not attach the Wayland listener.')
        self.sync()
        if not found:
            raise RuntimeError('The desktop does not provide notification support.')
        self.shell = self.send(reg, 0, c.byref(SHELL), 1, 0, U(found[0]), S(SHELL.name), U(1), P())
        if not self.shell:
            raise RuntimeError('Could not bind the notification interface.')
        self.sync()

    def sync(self):
        if self.rt(self.d) < 0:
            raise RuntimeError('Desktop connection ended.')

    def show(self, title, text, stop=True, *, start=False):
        # At most one session card. Closing the popup is distinct from pressing Stop.
        for n in list(self.notifications):
            self.send(n, 1, None, 1, 0)
        self.sync()
        actions = ('start',) if start else (('stop', 'reset') if stop else ())
        labels = {'start': b'Start session', 'stop': b'Stop session', 'reset': b'Reset conversation'}
        buf = c.create_string_buffer(b'\0'.join(labels[a] for a in actions))
        buttons = Array(c.sizeof(buf), c.sizeof(buf), c.addressof(buf)) if actions else Array()
        n = self.send(self.shell, 0, c.byref(NOTE), 1, 0, P(),
                      S(clean(title, 56).encode()), S(clean(text, 250).encode()),
                      S(b'ChromeOS-VT2-AI'), S(secrets.token_hex(12).encode()), c.byref(buttons))
        if not n or self.listen(n, self.note_events, None) < 0:
            raise RuntimeError('Could not create notification.')
        self.notifications[n] = actions
        self.sync()

    def offer_start(self, minutes, limit, timeout=900):
        self.start_requested = False
        self.show('ChromeOS-VT2-AI · Ready',
                  f'Send new StudyShots plus up to 5 earlier screenshots and replies to Gemini for {minutes} min or {limit} requests. Charges may apply.',
                  stop=False, start=True)
        deadline = time.monotonic() + timeout
        while self.notifications and not self.start_requested and time.monotonic() < deadline:
            self.wait(.25)
        return self.start_requested

    def wait(self, seconds):
        end = time.monotonic() + seconds
        while not self.stopped and not self.reset_requested and time.monotonic() < end:
            if not select.select([self.fd], [], [], max(0, end-time.monotonic()))[0]:
                break
            if self.dispatch(self.d) < 0:
                raise RuntimeError('Desktop connection ended.')

    def finish(self):
        try:
            for n, active in list(self.notifications.items()):
                if active:
                    self.send(n, 1, None, 1, 0)
            self.sync()
        finally:
            self.disconnect(self.d)
