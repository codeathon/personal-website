#!/usr/bin/env python3
"""Writes the name and copyright into every JPEG of a folder, in the three places programs look (EXIF, IPTC, XMP).
Run on the web copies before copying them to the server:   python3 tools/tag_copyright.py photos
The picture data is left byte for byte as it was. Other EXIF (camera, GPS location) is dropped, except the rotation. Safe to run again."""
import glob, os, struct, sys
NAME = 'Rohit Ainapure'; RIGHTS = f'© {NAME}. All rights reserved.'; URL = 'https://rohitainapure.com/'

def orientation(d):                                   # the rotation in an existing EXIF block, 1 if none
    t = d[6:]; e = '<' if t[:2] == b'II' else '>'; o = struct.unpack(e + 'I', t[4:8])[0]
    for k in range(struct.unpack(e + 'H', t[o:o + 2])[0]):
        tag, _, _, v = struct.unpack(e + 'HHIH', t[o + 2 + 12*k:o + 12 + 12*k])
        if tag == 0x0112: return v
    return 1
def exif(turn):
    text = [(0x013B, NAME.encode() + b'\0'), (0x8298, f'Copyright {NAME}. All rights reserved.'.encode() + b'\0')]     # plain ASCII: this field has no agreed way to write ©
    n = len(text) + 1; off = 8 + 2 + 12*n + 4; data = b''; ifd = struct.pack('>H', n) + struct.pack('>HHIHH', 0x0112, 3, 1, turn, 0)
    for t, v in text: ifd += struct.pack('>HHII', t, 2, len(v), off + len(data)); data += v + (b'\0' if len(v) % 2 else b'')
    return b'Exif\0\0MM\0*' + struct.pack('>I', 8) + ifd + struct.pack('>I', 0) + data
def iptc():
    d = b'\x1c\x01\x5a\x00\x03\x1b%G'
    for k, v in ((80, NAME), (110, NAME), (116, RIGHTS)): b = v.encode(); d += b'\x1c\x02' + bytes([k]) + struct.pack('>H', len(b)) + b
    return b'Photoshop 3.0\x008BIM\x04\x04\0\0' + struct.pack('>I', len(d)) + d + (b'\0' if len(d) % 2 else b'')
XMP = ('http://ns.adobe.com/xap/1.0/\0<?xpacket begin="\ufeff" id="W5M0MpCehiHzreSzNTczkc9d"?><x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
       '<rdf:Description rdf:about="" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:xmpRights="http://ns.adobe.com/xap/1.0/rights/" xmlns:photoshop="http://ns.adobe.com/photoshop/1.0/" '
       f'xmpRights:Marked="True" xmpRights:WebStatement="{URL}" photoshop:Credit="{NAME}"><dc:creator><rdf:Seq><rdf:li>{NAME}</rdf:li></rdf:Seq></dc:creator>'
       f'<dc:rights><rdf:Alt><rdf:li xml:lang="x-default">{RIGHTS}</rdf:li></rdf:Alt></dc:rights></rdf:Description></rdf:RDF></x:xmpmeta><?xpacket end="w"?>').encode()
def seg(marker, body): return b'\xff' + bytes([marker]) + struct.pack('>H', len(body) + 2) + body
def split(b):                                         # the header segments, and the picture data after them
    if b[:2] != b'\xff\xd8': raise ValueError('not a JPEG')
    i, out = 2, []
    while b[i + 1] != 0xDA: n = struct.unpack('>H', b[i + 2:i + 4])[0]; out.append((b[i + 1], b[i + 4:i + 2 + n])); i += 2 + n
    return out, b[i:]
def ours(m, d): return (m == 0xE1 and (d[:4] == b'Exif' or d[:20] == b'http://ns.adobe.com/')) or (m == 0xED and d[:9] == b'Photoshop')

done = 0
for f in sorted(p for p in glob.glob(os.path.join(sys.argv[1], '*')) if p.lower().endswith(('.jpg', '.jpeg'))):
    b = open(f, 'rb').read(); segs, picture = split(b)
    turn = next((orientation(d) for m, d in segs if m == 0xE1 and d[:4] == b'Exif'), 1)
    jfif = [s for s in segs if s[0] == 0xE0]; rest = [s for s in segs if s[0] != 0xE0 and not ours(*s)]
    new = b'\xff\xd8' + b''.join(seg(*s) for s in jfif) + seg(0xE1, exif(turn)) + seg(0xE1, XMP) + seg(0xED, iptc()) + b''.join(seg(*s) for s in rest) + picture
    s2, p2 = split(new); assert p2 == picture and [s for s in s2 if not ours(*s)] == jfif + rest, f
    if new != b:
        with open(f, 'wb') as h: h.write(new)
    done += 1
print(f'{done} photos carry: {RIGHTS}')
