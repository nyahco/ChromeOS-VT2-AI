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
    assert not shot.exists() and not (folder.parent / 'StudySnap-Cleared').exists()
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
