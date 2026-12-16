from protocol import *
def reply(code,v):
    p=bytes([0x5a,code,v&255,v>>8]);return p+bytes([(-sum(p))&255])
assert speed_frame(2000).hex()=='a5c3d007c1'
assert read_frame(0x80).hex()=='a53c803966'
assert read_frame(0x88).hex()=='a53c88395e'
for code,name in FIELDS: assert sum(read_frame(code))%256==0
assert decode(reply(0x88,485),0x88)==(48.5,None)
assert decode(reply(0x82,305),0x82)==(305,None)
assert decode(reply(0x80,3000),0x80)==(3000,None)
assert decode(reply(0x83,0xFF06),0x83)==(0xFF06,None)
assert status_text(0xFF06)==('Stopped',['Overload / protection','Under speed'])
assert status_text(0x0002)==('Running',['Overload / protection'])
assert decode(reply(0xF2,65535),0x80)==(None,'Checksum error')
assert decode(reply(0x80,65535),0x80)[0] is None
assert decode(reply(0x84,320),0x80)[0] is None
assert decode(b'\x5a\x80\x01\x00\x00',0x80)[0] is None
print('All 13 protocol checks passed (plus all read checksums).')
