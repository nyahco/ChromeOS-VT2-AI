"""Offline tests using synthetic files and a simulated clock."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch, Mock
from urllib.error import HTTPError
import study


def busy():
    return HTTPError('mock', 503, 'busy', {}, None)


with TemporaryDirectory() as tmp:
    folder = Path(tmp) / 'StudyShots'
    folder.mkdir()
    data = study.PNG + b'test' + study.IEND
    shot = folder / 'Screenshot 1.png'
    shot.write_bytes(data)
    other = folder / 'other.png'
    other.write_bytes(data)
    (folder / 'Screenshot link.png').symlink_to(other)
    os.link(other, folder / 'Screenshot hard.png')
    (folder / 'Screenshot partial.png').write_bytes(data[:-1])
    (folder / 'Screenshot dir.png').mkdir()
    assert study.clear_shots(folder) == (1, len(data))
    assert not shot.exists() and not (folder.parent / 'ChromeOS-VT2-AI-Cleared').exists()
    assert len(list(folder.iterdir())) == 5 and study.clear_shots(folder) == (0, 0)
    assert other.read_bytes() == data
    link = folder.parent / 'linked-folder'
    link.symlink_to(folder)
    try:
        study.clear_shots(link)
    except OSError:
        pass
    else:
        raise AssertionError('Followed a symlinked folder')


def exercise(results, limit, duration=60, stop=False):
    ui = Mock(stopped=False)
    elapsed = 0
    def wait(seconds):
        nonlocal elapsed
        elapsed += seconds
        if stop and seconds == 3:
            ui.stopped = True
    ui.wait.side_effect = wait
    with patch.object(study, 'NewScreenshots') as watch, patch.object(
            study.time, 'monotonic', lambda: elapsed), patch.object(
            study, 'generate', side_effect=results) as send:
        watch.return_value.poll.side_effect = [b'one', b'two']
        study.session(None, ui, 'fake', duration=duration, limit=limit)
        return [call.args[0] for call in send.call_args_list]


assert exercise([busy(), busy(), 'ok'], 3) == [b'one'] * 3
assert exercise([busy(), busy(), busy(), 'ok'], 4) == [b'one'] * 3 + [b'two']
assert exercise([busy()], 1) == [b'one']
assert exercise([busy()], 4, duration=2) == [b'one']
assert exercise([busy()], 4, stop=True) == [b'one']
with patch.object(study.time, 'sleep') as sleep, patch('urllib.request.build_opener') as http:
    http.return_value.open.side_effect = [busy(), busy(), busy()]
    assert '503' in study.check_key('fake')
    assert [c.args[0] for c in sleep.call_args_list] == [3, 6]
print('PASS cleanup, recovery, repeated 503, limit, expiry, stop and model check')


def check_deletion(results, *, keep=True, changed=False, failed_ui=False, demo=False):
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        old = folder / 'Screenshot existing.png'
        old.write_bytes(data)
        shot = folder / 'Screenshot new.png'
        ui = Mock(stopped=False)
        def show(title, body, stop=True):
            if not shot.exists() and ui.show.call_count == 1:
                shot.write_bytes(data)
                return
            assert shot.read_bytes() == data
            if results[-1] in study.GUIDANCE:
                assert body == study.GUIDANCE[results[-1]]
            if changed:
                shot.unlink()
                shot.write_bytes(b'replacement')
            if failed_ui:
                raise RuntimeError('notification failed')
        ui.show.side_effect = show
        with patch.object(study, 'generate', side_effect=results) as generate:
            try:
                study.session(folder, ui, None if demo else 'fake', duration=2, limit=len(results))
            except RuntimeError as exc:
                assert failed_ui and str(exc) == 'notification failed'
            assert generate.call_count == (0 if demo else len(results))
        assert old.read_bytes() == data
        assert shot.exists() == keep
        if changed:
            assert shot.read_bytes() == b'replacement'


check_deletion(['B. Paris'], keep=False)
check_deletion([busy(), 'B. Paris'], keep=False)
check_deletion([busy()])
check_deletion([study.NO_ANSWER])
check_deletion(['Clearer crop needed.'])
for code in study.GUIDANCE:
    check_deletion([code])
check_deletion(['ok'], changed=True)
check_deletion(['ok'], failed_ui=True)
check_deletion(['ok'], demo=True)
print('PASS automatic deletion after notification, retries and preservation cases')
