# CF05D product manual, May 2020, pp. 29-34
FIELDS = ((0x80,'rpm'),(0x83,'status'),(0x82,'power'),(0x88,'temp'),(0x84,'bus'),(0x81,'trials'),(0x8A,'limit'))
ERRORS = {0xF0:'Fourth byte error',0xF2:'Checksum error',0xF4:'Command error',0xF8:'Third byte error'}
FLAGS = ((1,'Start failure'),(2,'Overload / protection'),(4,'Under speed'),(8,'Wrong rotor position'),(16,'Short circuit'),(32,'Over temperature'),(128,'Speed out of specification'))
def frame(cmd,lo,hi):
    p=bytes((0xA5,cmd,lo,hi))
    return p+bytes(((-sum(p))&255,))
def read_frame(code): return frame(0x3C,code,0x39)
def speed_frame(rpm): return frame(0xC3,rpm&255,rpm>>8)
def decode(f,expected):
    if len(f)!=5 or f[0]!=0x5A or sum(f)&255: return None,'Invalid frame'
    if f[1] in ERRORS and f[2:4]==b'\xff\xff': return None,ERRORS[f[1]]
    if f[1]!=expected: return None,'Unexpected response'
    v=f[2]+256*f[3]
    if v==65535: return None,'Unavailable / invalid data'
    if expected==0x88: return (v-65536 if v>=32768 else v)/10,None
    return v,None
def status_text(v):
    if v is None: return 'Unknown',[]
    hi=v>>8; lo=v&255
    state='Running' if hi==0 else 'Stopped' if hi==255 else 'Unknown status'
    flags=[name for mask,name in FLAGS if lo&mask]
    if lo&0x40: flags.append('Undocumented bit 6')
    return state,flags
