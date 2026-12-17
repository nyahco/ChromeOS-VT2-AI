"""Exercise session history and the outgoing payload without network access."""
import base64
import json
from pathlib import Path
import tempfile
from unittest.mock import Mock, patch
from urllib.error import HTTPError
import study


history = []
for i in range(8):
    study.remember(history, bytes([i]), str(i))
assert [reply for _, reply in history] == list('34567')
with patch.object(study, 'HISTORY_BYTES', 4):
    study.remember(history, b'abc', 'last')
    assert history == [(b'\x07', '7'), (b'abc', 'last')]

with tempfile.TemporaryDirectory() as tmp, patch.object(study, 'RESET', Path(tmp)/'reset'), \
        patch.object(study, 'NewScreenshots') as watcher, patch('urllib.request.build_opener') as http:
    ui = Mock(stopped=False)
    watcher.return_value.poll.side_effect = [b'stem', b'options', b'why', b'new']
    sent = []
    def request(req, timeout):
        parts = json.loads(req.data)['contents'][0]['parts']
        sent.append([base64.b64decode(p['inlineData']['data']) for p in parts if 'inlineData' in p])
        n = len(sent)
        if n == 2:
            raise HTTPError('mock', 503, 'busy', {}, None)
        if n == 4:
            assert any(p.get('text') == 'Earlier reply: B. Paris' for p in parts)
            study.RESET.touch()
        answer = {1:'MISSING_CONTEXT', 3:'B. Paris', 4:'Because...', 5:'Hello'}[n]
        response = Mock()
        response.read.return_value = json.dumps({'candidates':[{'content':{'parts':[{'text':answer}]}}]}).encode()
        from contextlib import nullcontext
        return nullcontext(response)
    http.return_value.open.side_effect = request
    study.session(None, ui, 'fake', duration=5, limit=5)
    assert sent == [[b'stem'], [b'stem', b'options'], [b'stem', b'options'],
                    [b'stem', b'options', b'why'], [b'new']]
    # Reset during the fourth request suppresses its stale reply and preserves the file.
    assert watcher.return_value.delete_answered.call_count == 2
    assert [call.args[0] for call in ui.mirror_reply.call_args_list] == [
        study.GUIDANCE['MISSING_CONTEXT'], 'B. Paris', 'Hello']
    assert all(call.args[1] != 'Because...' for call in ui.show.call_args_list)
    assert not study.RESET.exists()
print('PASS memory bounds, multipart, retries, follow-ups and reset')

# Simulate a tap during 503 backoff. The next image must start a fresh chat.
with tempfile.TemporaryDirectory() as tmp, patch.object(study, 'RESET', Path(tmp)/'reset'), \
        patch.object(study, 'NewScreenshots') as watcher, patch.object(study, 'generate') as send:
    ui = Mock(stopped=False, reset_requested=False)
    def tap(seconds):
        if seconds == 3:
            ui.reset_requested = True
    ui.wait.side_effect = tap
    watcher.return_value.poll.side_effect = [b'first', b'busy', b'fresh']
    send.side_effect = ['answer', HTTPError('mock', 503, 'busy', {}, None), 'new answer']
    study.session(None, ui, 'fake', duration=5, limit=3)
    assert send.call_args_list[-1].args == (b'fresh', 'fake', ())
    assert not ui.stopped and not ui.reset_requested
    assert any('Conversation cleared' in call.args[1] for call in ui.show.call_args_list)
print('PASS reset button cancels retry and keeps session active')
