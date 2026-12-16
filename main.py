import network, socket, time, machine, json, gc, os, sys
from machine import UART, Pin
from protocol import FIELDS, frame, read_frame, speed_frame, decode, status_text
# Keep the USB REPL (UART0) free. No speed command is sent at startup.
ap=network.WLAN(network.AP_IF)
ap.active(True)
ap.config(essid='NIDEC-Test',password='12345678')
sta=network.WLAN(network.STA_IF); sta.active(False)
settings={'baud':600,'tx':17,'rx':16,'itx':1,'irx':1,'interval':400,'timeout':850}
allowed=(16,17,18,19,21,22,23,25,26,27,32,33)
uart=None
polling=True
values={name:None for code,name in FIELDS}
stamps={name:None for code,name in FIELDS}
stats={'sent':0,'valid':0,'timeouts':0,'bad':0,'errors':0}
logs=[]; sample=None; seq=0; pos=0; last_ok=None; next_poll=time.ticks_ms(); command='No speed command sent'
key=''.join('%02x'%x for x in os.urandom(8))
boot=time.ticks_ms()
def elapsed(t): return time.ticks_diff(time.ticks_ms(),t)
def hx(b): return ' '.join('%02X'%x for x in b)
def log(kind,b,detail=''):
    logs.append([max(0,elapsed(boot)//1000),kind,hx(b),detail])
    if len(logs)>40: logs.pop(0)
def configure(cfg):
    global uart
    inv=(UART.INV_TX if cfg['itx'] else 0)|(UART.INV_RX if cfg['irx'] else 0)
    if uart is None: uart=UART(2,baudrate=cfg['baud'],bits=8,parity=None,stop=1,tx=cfg['tx'],rx=cfg['rx'],invert=inv,timeout=0,timeout_char=20,rxbuf=256)
    else: uart.init(baudrate=cfg['baud'],bits=8,parity=None,stop=1,tx=cfg['tx'],rx=cfg['rx'],invert=inv,timeout=0,timeout_char=20,rxbuf=256)
    # Configure weak pull only without reassigning the UART pin's function.
    # External RX pull-up to 3.3 V is required by the interface design.
configure(settings)
def exchange(p,expected):
    global last_ok
    if uart.any(): uart.read()
    log('TX',p); stats['sent']+=1
    uart.write(p)
    buf=b''; received=b''; start=time.ticks_ms(); bad=False
    while elapsed(start)<settings['timeout']:
        if uart.any():
            chunk=uart.read() or b''
            received=(received+chunk)[-96:]; buf=(buf+chunk)[-96:]
            while len(buf)>=5:
                if buf[0]!=0x5A: buf=buf[1:]; bad=True; continue
                f=buf[:5]
                if sum(f)&255: buf=buf[1:]; bad=True; continue
                buf=buf[5:]
                v,err=decode(f,expected)
                log('RX',f,err or 'OK')
                if err=='Unexpected response': bad=True; continue
                if err: stats['errors']+=1; return None,err
                stats['valid']+=1; last_ok=time.ticks_ms(); return v,None
        time.sleep_ms(5)
    if received: log('RX?',received,'No matching valid response'); stats['bad']+=1
    else: log('TIMEOUT',b'','No data'); stats['timeouts']+=1
    return None,'Invalid/unmatched response' if received or bad else 'No response'
def poll_one():
    global pos,seq,next_poll,sample
    code,name=FIELDS[pos]
    try: v,err=exchange(read_frame(code),code)
    except Exception as e: v=None; log('ERROR',b'',str(e))
    values[name]=v; stamps[name]=time.ticks_ms() if v is not None else None
    pos=(pos+1)%len(FIELDS)
    if pos==0:
        seq+=1; sample=values.copy()
    next_poll=time.ticks_add(time.ticks_ms(),settings['interval'])
def snapshot():
    age={k:None if t is None else max(0,elapsed(t)//1000) for k,t in stamps.items()}
    # A missing response is never replaced with a simulated or stale value.
    stale=max(12,((settings['timeout']+settings['interval'])*len(FIELDS)*2)//1000)
    data={k:(v if age[k] is not None and age[k]<=stale else None) for k,v in values.items()}
    state,flags=status_text(data['status'])
    return {'values':data,'age':age,'state':state,'flags':flags,'stats':stats,'logs':logs,'seq':seq,'sample':sample,'polling':polling,'connected':last_ok is not None and elapsed(last_ok)<stale*1000,'command':command,'settings':settings,'key':key,'heap':gc.mem_free(),'uptime':max(0,elapsed(boot)//1000)}
def reply(c,obj,code='200 OK'):
    b=json.dumps(obj).encode(); send(c,b,'application/json',code)
def send(c,b,kind,code='200 OK'):
    c.write(('HTTP/1.1 '+code+'\r\nContent-Type: '+kind+'; charset=utf-8\r\nContent-Length: '+str(len(b))+'\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n').encode()); c.write(b)
def params(path):
    if '?' not in path: return {}
    return dict(p.split('=',1) for p in path.split('?',1)[1].split('&') if '=' in p)
def reset_data():
    global last_ok,pos,seq,next_poll,sample
    for k in values: values[k]=None; stamps[k]=None
    last_ok=None; sample=None; pos=0; seq+=1; next_poll=time.ticks_ms()
def handle(c):
    global polling,settings,command,next_poll,last_ok,pos,sample
    c.settimeout(1)
    req=b''
    while b'\r\n\r\n' not in req and len(req)<4096:
        part=c.recv(512)
        if not part: break
        req+=part
    line=req.split(b'\r\n',1)[0].decode().split()
    if len(line)<2: return
    method,path=line[:2]; route=path.split('?')[0]; q=params(path)
    if method=='GET' and route=='/':
        with open('index.html','rb') as f: send(c,f.read(),'text/html')
        return
    if method=='GET' and route=='/api': reply(c,snapshot()); return
    if method!='POST' or ('x-nidec-key: '+key).encode() not in req.lower().split(b'\r\n'):
        reply(c,{'error':'Not found or invalid session'},'403 Forbidden'); return
    if route=='/poll':
        polling=q.get('on')=='1'; next_poll=time.ticks_ms()
        if not polling: reset_data()
        reply(c,{'ok':True}); return
    if route=='/settings':
        cfg={k:int(q.get(k,str(v))) for k,v in settings.items()}
        if cfg['baud'] not in (600,1200,2400,4800,9600,19200,38400) or cfg['tx'] not in allowed or cfg['rx'] not in allowed or cfg['tx']==cfg['rx'] or cfg['itx'] not in (0,1) or cfg['irx'] not in (0,1) or not 150<=cfg['interval']<=5000 or not 300<=cfg['timeout']<=2000: raise ValueError('Invalid UART settings')
        configure(cfg); settings=cfg; reset_data(); reply(c,{'ok':True}); return
    if route=='/speed':
        rpm=int(q.get('rpm','-1'))
        if rpm!=0:
            if not 1800<=rpm<=4500: raise ValueError('Speed must be 1800-4500 RPM')
            if q.get('confirm')!='1': raise ValueError('Explicit confirmation required')
            if not polling or settings['baud']!=600 or not snapshot()['connected'] or values['status'] is None or elapsed(stamps['status'])>15000: raise ValueError('Fresh inverter status and 600 baud required before starting')
            if rpm not in (1800,2400,3000,3600,4500) and q.get('custom')!='1': raise ValueError('Intermediate speed must be verified for this compressor')
        v,err=exchange(speed_frame(rpm),0x83)
        state,flags=status_text(v)
        if v is not None: values['status']=v; stamps['status']=time.ticks_ms()
        else: values['status']=None; stamps['status']=None
        command=('STOP' if rpm==0 else str(rpm)+' RPM')+': '+(err or ('Reply: '+state+(' / '+', '.join(flags) if flags else '')))
        # ACK is only a protocol response, not confirmation of mechanical speed.
        values['rpm']=None; stamps['rpm']=None; pos=0; sample=None
        next_poll=time.ticks_ms()
        reply(c,{'ack':v,'message':command}); return
    if route=='/clear':
        logs[:]=[]
        for k in stats: stats[k]=0
        reply(c,{'ok':True}); return
    if route=='/loopback':
        # Only run with inverter physically disconnected and TX/RX jumpered.
        if q.get('confirm')!='1': raise ValueError('Disconnect inverter first')
        polling=False; reset_data()
        if uart.any(): uart.read()
        p=b'\xaa\x55\x01\x02'; uart.write(p); b=b''; t=time.ticks_ms()
        while elapsed(t)<settings['timeout']:
            if uart.any(): b+=uart.read() or b''
            if len(b)>=len(p): break
            time.sleep_ms(5)
        log('LOOP TX',p); log('LOOP RX',b[:64]); reply(c,{'ok':b==p,'tx':hx(p),'rx':hx(b[:64])}); return
    reply(c,{'error':'Unknown endpoint'},'404 Not Found')
s=socket.socket(); s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); s.bind(('0.0.0.0',80)); s.listen(3); s.settimeout(0.05)
print('NIDEC Studio V0.3',ap.ifconfig())
while True:
    try: c,_=s.accept()
    except OSError: c=None
    if c:
        try: handle(c)
        except Exception as e:
            try: reply(c,{'error':str(e)},'400 Bad Request')
            except Exception: pass
        finally: c.close()
    if polling and time.ticks_diff(time.ticks_ms(),next_poll)>=0: poll_one()
    if gc.mem_free()<30000: gc.collect()
