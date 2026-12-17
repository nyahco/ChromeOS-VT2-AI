"""Offline coverage for the native sign-in flow."""
import fcntl
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
import login

with TemporaryDirectory() as tmp, patch.object(login, 'read_saved', return_value='fake') as key, \
        patch.object(login, 'check_key', return_value='') as check, patch.object(login, 'session') as start:
    state = Path(tmp)
    (state/'login-enabled').touch()
    ui = Mock(stopped=False)
    ui.offer_start.return_value = False
    login.offer(ui, state)
    key.assert_not_called()
    check.assert_not_called()
    start.assert_not_called()
    ui.offer_start.return_value = True
    with (state/'session.lock').open('a') as other:
        fcntl.flock(other, fcntl.LOCK_EX)
        login.offer(ui, state)
        key.assert_not_called()
    check.return_value = 'Offline'
    login.offer(ui, state)
    start.assert_not_called()
    check.return_value = ''
    login.offer(ui, state)
    start.assert_called_once_with(login.FOLDER, ui, 'fake')
    print('PASS: dismissal, active session, failed validation, confirmed start')
