"""Send one ChromeOS notification through Exo. Run with optional title and body arguments.
Protocol: https://chromium.googlesource.com/chromiumos/platform2/+/HEAD/vm_tools/notificationd/protocol/notification-shell-unstable-v1.xml
"""
import ctypes as c,os,sys
w=c.CDLL("libwayland-client.so.0",use_errno=True)
P=c.c_void_p; U=c.c_uint32; S=c.c_char_p
def fn(name,ret,*args):
 f=getattr(w,"wl_"+name); f.argtypes=args; f.restype=ret; return f
d=fn("display_connect",P,S)(b"/run/chrome/wayland-0")
if not d: sys.exit(os.strerror(c.get_errno()))
print("connected",flush=True)
rt=fn("display_roundtrip",c.c_int,P)
send=fn("proxy_marshal_flags",P,P,U,P,U,U)
reg=send(d,1,c.byref(c.c_byte.in_dll(w,"wl_registry_interface")),1,0,P())
found=[]
@c.CFUNCTYPE(None,P,P,U,S,U)
def add(data,registry,n,name,v):
 if name==b"zcr_notification_shell_v1": found.append((n,v))
@c.CFUNCTYPE(None,P,P,U)
def rem(*args): pass
listen=fn("proxy_add_listener",c.c_int,P,P,P)
cb=(P*2)(c.cast(add,P),c.cast(rem,P))
listen(reg,cb,None)
print("round trip",rt(d),"notification interface",found,flush=True)
if not found: sys.exit('No notification interface')
class Msg(c.Structure):
 _fields_=[('name',S),('signature',S),('types',P)]
class Interface(c.Structure):
 _fields_=[('name',S),('version',c.c_int),('nm',c.c_int),('methods',c.POINTER(Msg)),('ne',c.c_int),('events',c.POINTER(Msg))]
class Array(c.Structure):
 _fields_=[('size',c.c_size_t),('alloc',c.c_size_t),('data',P)]
empty=(P*6)()
note=Interface(b'zcr_notification_shell_notification_v1',1,2,(Msg*2)(Msg(b'destroy',b'',None),Msg(b'close',b'',None)),2,(Msg*2)(Msg(b'closed',b'u',c.addressof(empty)),Msg(b'clicked',b'i',c.addressof(empty))))
types=(P*6)(c.addressof(note))
shell=Interface(b'zcr_notification_shell_v1',1,1,(Msg*1)(Msg(b'create_notification',b'nssssa',c.addressof(types))),0,None)
proxy=send(reg,0,c.byref(shell),1,0,U(found[0][0]),S(shell.name),U(1),P())
if not proxy or rt(d)<0: sys.exit("Bind failed")
title=sys.argv[1].encode() if len(sys.argv)>1 else b'ChromeOS-VT2-AI test'
body=sys.argv[2].encode() if len(sys.argv)>2 else b'Native ChromeOS notification from Python. No browser tab needed.'
arr=Array()
n=send(proxy,0,c.byref(note),1,0,P(),S(title),S(body),S(b'ChromeOS-VT2-AI'),S(os.urandom(10).hex().encode()),c.byref(arr))
if not n: sys.exit('Cannot create notification')
@c.CFUNCTYPE(None,P,P,c.c_int)
def closed(*args): print('closed',args[-1],flush=True)
@c.CFUNCTYPE(None,P,P,c.c_int)
def clicked(*args): print('clicked',args[-1],flush=True)
events=(P*2)(c.cast(closed,P),c.cast(clicked,P))
listen(n,events,None)
if rt(d)<0: sys.exit('Display error')
print("Notification request processed",flush=True)
import time
for _ in range(60):
 time.sleep(.5)
 if rt(d)<0: break
fn("display_disconnect",None,P)(d)
