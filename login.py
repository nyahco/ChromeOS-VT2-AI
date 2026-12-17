"""Native sign-in prompt. No files watched or Gemini traffic before Start."""
import fcntl
import os
import time
from pathlib import Path

from study import DURATION, MAX_REQUESTS, FOLDER, read_saved, check_key, select_key, session


def offer(ui, state):
    def report(text):
        print(text, flush=True)
        ui.show('StudySnap', text, stop=False)
        ui.wait(6)

    with (state/'session.lock').open('a') as lock:
        def available():
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return True
            except BlockingIOError:
                return False

        if not available():
            report('Startup checked. Your existing session is still running.')
            return
        # A pending notification must never block a manual launch.
        fcntl.flock(lock, fcntl.LOCK_UN)
        if not ui.offer_start(DURATION // 60, MAX_REQUESTS):
            return
        if not available():
            report('A session is already open.')
            return
        if not (state/'login-enabled').is_file():
            return
        key = read_saved(state/'gemini.key')
        if not key:
            report('No saved key. Use the key setup launcher.')
            return
        ui.show('StudySnap', 'Checking Gemini access…')
        primary = key
        fallback = read_saved(state/'fallback.key')
        key, error = select_key(primary, fallback, check_key)
        ui.sync()
        if ui.stopped:
            return
        if error:
            report(error + ' Start manually with bash ~/snap to retry.')
            return
        if (not (state/'login-enabled').is_file() or read_saved(state/'gemini.key') != primary
                or read_saved(state/'fallback.key') != fallback):
            report('Startup settings changed. Session cancelled.')
            return
        if fallback and key != fallback:
            session(FOLDER, ui, key, fallback=fallback)
        else:
            session(FOLDER, ui, key)


def main():
    if os.geteuid() == 0:
        raise SystemExit('Use the signed-in account.')
    os.umask(0o077)
    state = Path.home()/'.local/state/studysnap'
    if (not (state/'login-enabled').is_file() or not (state/'gemini.key').is_file()
            or state.is_symlink() or state.stat().st_uid != os.getuid()
            or state.stat().st_mode & 0o077):
        return
    from desktop import Desktop
    for attempt in range(8):
        try:
            ui = Desktop()
            break
        except (OSError, RuntimeError):
            if attempt == 7:
                raise
            time.sleep(3)
    try:
        (state/'login-ready').write_text(str(os.getpid()))
        offer(ui, state)
    finally:
        ui.finish()


if __name__ == '__main__':
    main()
