"""Run with python3 -B test_study.py [--notify]. No real images or API calls."""
import base64
import json
from pathlib import Path
import sys
import tempfile
import threading
import urllib.error
from unittest.mock import patch
import study

sample = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=')

class Console:
    stopped = False
    def __init__(self):
        self.messages = []
        self.terminal = []
    def mirror_reply(self, text): self.terminal.append(text)
    def show(self,title,msg,stop=True): self.messages.append(msg)
    def wait(self,n):
        if n<1: __import__('time').sleep(.07)
    def sync(self): pass
    def finish(self): pass

def test_folder(folder):
    first = folder/'Screenshot old.png'
    first.write_bytes(sample)
    watch=study.NewScreenshots(folder)
    try:
        first.write_bytes(sample)
        (folder/'Screenshot link.png').symlink_to(first)
        (folder/'personal.png').write_bytes(sample)
        (folder/'Screenshot broken.png').write_bytes(sample[:-4])
        assert watch.poll() is None and watch.poll() is None
        new=folder/'Screenshot 2026-12-17 4.02.01 PM.png'
        new.write_bytes(sample[:10])
        assert watch.poll() is None
        new.write_bytes(sample)
        assert watch.poll() is None and watch.poll()==sample
        (folder/'Screenshot duplicate.png').write_bytes(sample)
        assert watch.poll() is None and watch.poll() is None
        with (folder/'Screenshot big.png').open('wb') as f: f.truncate(study.MAX_SIZE+1)
        assert watch.poll() is None and '4 MiB' in watch.poll()
    finally: watch.close()

def test_requests(folder):
    with patch('urllib.request.build_opener') as http:
        def fake(data):
            assert data==sample
            return study.generate(data,'FAKE_KEY')
        mock=http.return_value.open
        mock.return_value.__enter__.return_value.read.return_value=json.dumps({
           'candidates':[{'content':{'parts':[{'text':'skip','thought':True},
            {'text':'Test passed. Synthetic screenshot received. No image was sent to Gemini.'}]}}]}).encode()
        if '--notify' in sys.argv:
            from desktop import Desktop
            ui=Desktop()
        else: ui=Console()
        try:
            timer=threading.Timer(.25,(folder/'Screenshot test.png').write_bytes,args=(sample,))
            timer.start()
            study.session(folder,ui,None,duration=6,limit=1,mock=fake)
            timer.join()
            assert mock.call_count==1
            req=mock.call_args.args[0]
            assert req.get_header('X-goog-api-key')=='FAKE_KEY'
            assert req.host=='generativelanguage.googleapis.com'
            parts = json.loads(req.data)['contents'][0]['parts']
            assert base64.b64decode(parts[0]['inlineData']['data']) == sample
            assert parts[1]['text'] == study.PROMPT
            if isinstance(ui,Console): assert ui.messages[-1].startswith('Test passed')
        finally: ui.finish()
        ui=Console()
        mock.side_effect=urllib.error.HTTPError('mock',403,'access denied',{},None)
        threading.Timer(.2,(folder/'Screenshot unauthorized.png').write_bytes,args=(sample,)).start()
        study.session(folder,ui,'FAKE_KEY',duration=2)
        assert 'HTTP 403' in ui.messages[-1] and mock.call_count==2
        threading.Timer(.2,(folder/'Screenshot local.png').write_bytes,args=(sample,)).start()
        study.session(folder,ui,None,duration=2,limit=1)
        assert 'Nothing uploaded' in ui.messages[-1] and mock.call_count==2
        assert ui.terminal == [ui.messages[-3]]
        ui.stopped=True
        study.session(folder,ui,'FAKE_KEY',duration=2)
        assert mock.call_count==2

with tempfile.TemporaryDirectory() as tmp:
    test_folder(Path(tmp))
    test_requests(Path(tmp))
print('PASS: new screenshots, stable writes, link exclusion, duplicates, size limit, mock Gemini, 403, demo and stop')
