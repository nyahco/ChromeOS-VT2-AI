"""Offline smoke tests. Only synthetic PNG data, no cloud delivery."""
import os,tempfile,threading,json,urllib.request,base64,subprocess
from pathlib import Path
import snap
from unittest.mock import patch
with tempfile.TemporaryDirectory() as root:
    snap.STATE=Path(root)/'state'
    snap.INBOX=Path(root)/'shots'
    snap.public=snap.setup()
    assert len(snap.public)==87
    msg=snap.jwt('https://fcm.googleapis.com')
    data,sig=msg.rsplit('.',1)
    raw=base64.urlsafe_b64decode(sig+'==')
    assert len(raw)==64
    def integer(s):
        b=s.lstrip(b'\0') or b'\0'
        if b[0]>=128:b=b'\0'+b
        return bytes([2,len(b)])+b
    der=integer(raw[:32])+integer(raw[32:])
    (snap.STATE/'sig').write_bytes(bytes([48,len(der)])+der)
    (snap.STATE/'pub').write_bytes(snap.openssl('pkey','-in',str(snap.STATE/'vapid.pem'),'-pubout'))
    assert b'OK' in snap.openssl('dgst','-sha256','-verify',str(snap.STATE/'pub'),'-signature',str(snap.STATE/'sig'),data=data.encode())
    assert not snap.valid('https://fcm.googleapis.com.bad.test/push')
    assert not snap.valid('http://127.0.0.1/')
    (snap.STATE/'endpoint').write_text('https://fcm.googleapis.com/fcm/send/TEST')
    shot=snap.INBOX/'test.png'
    shot.write_bytes(base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII='))
    with patch.object(snap,'post',return_value=b'') as out:
        snap.offer(shot)
        assert out.call_args.args[1]==b''
        old=snap.pending['id']
        snap.offer(shot)
        assert old!=snap.pending['id']
    server=snap.http.server.ThreadingHTTPServer(('127.0.0.1',0),snap.Handler)
    snap.HOST='127.0.0.1:'+str(server.server_port)
    snap.ORIGIN='http://'+snap.HOST
    threading.Thread(target=server.serve_forever,daemon=True).start()
    def call(path,obj={},origin=snap.ORIGIN):
        req=urllib.request.Request(snap.ORIGIN+path,json.dumps(obj).encode(),{'Origin':origin,'X-Study':'1'})
        with urllib.request.urlopen(req,timeout=3) as r: return json.load(r)
    try: call('/pending',origin='https://example.com')
    except urllib.error.HTTPError as e: assert e.code==403
    else: raise AssertionError('foreign origin accepted')
    assert 'expired' in call('/explain',{'id':old})['text']
    ident=call('/pending')['id']
    with patch.dict(os.environ,{'GEMINI_API_KEY':''}):
        assert 'Nothing sent' in call('/explain',{'id':ident})['text']
    assert 'expired' in call('/explain',{'id':ident})['text']
    with patch.object(snap,'post',return_value=b'{"candidates":[{"content":{"parts":[{"text":"hint"}]}}]}') as out, patch.dict(os.environ,{'GEMINI_API_KEY':'synthetic','USE_GENAI_SDK':'0'}):
        assert snap.explain(shot.read_bytes())=='hint'
        assert base64.b64encode(shot.read_bytes()) in out.call_args.args[1]
        snap.offer(shot)
        snap.pending['until']=0
        assert 'expired' in call('/explain',{'id':snap.pending['id']})['text']
    server.shutdown()
    server.server_close()
    print('PASS: VAPID signature, empty push, localhost origin guard, replacement, expiry, one-use consent, mock Gemini')
