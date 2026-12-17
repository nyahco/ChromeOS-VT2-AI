"""Offline end-to-end terminal client and live watcher with a fake Gemini endpoint."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import threading
import time
from unittest.mock import Mock, patch
import study


with tempfile.TemporaryDirectory() as tmp, patch.object(study, 'CHAT', Path(tmp)/'chat.sock'), \
        patch.object(study, 'RESET', Path(tmp)/'reset'), patch.object(study, 'FOLDER', Path(tmp)), \
        patch.object(study, 'NewScreenshots') as watch, patch('urllib.request.build_opener') as http:
    ui = Mock(stopped=False, reset_requested=False)
    ui.wait.side_effect = lambda _: time.sleep(.01)
    first = threading.Event()
    ui.mirror_reply.side_effect = lambda _: first.set()
    watch.return_value.poll.side_effect = lambda: None if first.is_set() else b'image'
    sent = []
    def request(req, timeout):
        sent.append(json.loads(req.data)['contents'][0]['parts'])
        reply = ['Paris', 'It is the capital.', 'Follow-up', 'Fresh'][len(sent)-1]
        return io.BytesIO(json.dumps({'candidates':[{'content':{'parts':[{'text':reply}]}}]}).encode())
    http.return_value.open.side_effect = request
    worker = threading.Thread(target=study.session, args=(study.FOLDER,ui,'fake'), kwargs={'duration':5})
    worker.start()
    try:
        assert first.wait(2)
        output = io.StringIO()
        with patch('sys.stdin.isatty', return_value=True), contextlib.redirect_stdout(output), \
                patch('builtins.input', side_effect=['why','tell me more','/reset','hello','/exit']):
            study.chat()
        assert 'It is the capital.' in output.getvalue() and 'Conversation cleared.' in output.getvalue()
        assert worker.is_alive() and len(sent) == 4
        assert 'inlineData' in sent[1][1] and sent[1][-1]['text'].endswith('why')
        assert 'Earlier user message: why' in str(sent[2])
        assert len(sent[3]) == 1 and sent[3][0]['text'].endswith('hello')
        assert watch.return_value.delete_answered.call_count == 1
    finally:
        ui.stopped = True
        worker.join(3)
    assert not worker.is_alive() and not study.CHAT.exists()
print('PASS local socket, screenshot follow-up, shared context, reset, exit and cleanup')
