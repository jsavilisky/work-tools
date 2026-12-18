#!/usr/bin/env python3
"""Makes MADE-UP .sor and .trc test traces from scratch (nothing here comes from a real test or a real customer).
   python3 gen_traces.py OUTDIR      writes a small tree of trace files for the tests; prints what each one should read as.
The EXFO container (record tree, zlib chunks) and the standard SOR blocks are written the way OTDR Trace Tools reads them."""
import math, os, random, struct, sys, zlib

MAGIC = b'AppReg Format Ex'
C = 299792458.0

# ---------------- the EXFO record tree ----------------
class N:
    """a record: name, and either children (type 0), an int, a float, a string, or raw bytes"""
    def __init__(self, name, v=None, kids=None, raw=None):
        self.name, self.v, self.kids, self.raw = name, v, kids, raw
    def value(self):
        if self.kids is not None: return 0, b''          # children are filled in when laid out
        if self.raw is not None: return 2, self.raw
        if isinstance(self.v, str): return 4, (self.v + '\0').encode('utf-16le')
        if isinstance(self.v, bool) or isinstance(self.v, int): return 1, struct.pack('<i', int(self.v))
        return 3, struct.pack('<d', float(self.v))

def emit(node, R):
    """bytes of this record placed at offset R, and the offset after it and all its children"""
    nm = node.name.encode('latin-1') + b'\0'
    if node.kids is not None:
        n = len(node.kids); vo = R + 16 + len(nm); size = 4 * n; pos = vo + size; body = b''; offs = []
        for k in node.kids:
            offs.append(pos); b, pos = emit(k, pos); body += b
        head = struct.pack('<IIII', R + 16, 0, size, vo) + nm + b''.join(struct.pack('<I', o) for o in offs)
        return head + body, pos
    t, val = node.value(); vo = R + 16 + len(nm)
    return struct.pack('<IIII', R + 16, t, len(val), vo) + nm + val, vo + len(val)

def container(root):
    body, _ = emit(root, 12)
    payload = struct.pack('<III', 4, 8, 12) + body
    chunks = [zlib.compress(payload[i:i + 32768]) for i in range(0, len(payload), 32768)]
    out = MAGIC + b'  \x00\x00' + struct.pack('<IIIII', 2, len(payload), 1, 0, len(chunks[0])) + chunks[0]
    for c in chunks[1:]: out += struct.pack('<I', len(c)) + c
    return out

# ---------------- a made-up fibre ----------------
def make_curve(rng, events, length, ior, rng_m, dt, inj=15.0, alpha=0.35):
    dx = C / 2 / ior * dt; n = int(rng_m / dx); y = []
    # the level: injection, falling by the fibre's attenuation, with a step at every loss event
    for i in range(n):
        x = i * dx
        if x <= length:
            lvl = inj - alpha * x / 1000 - sum(e['loss'] for e in events if e['pos'] < x and e['loss'])
            v = lvl + rng.gauss(0, 0.12)
        else:
            v = rng.uniform(0, 3.2) + (rng.random() < 0.01) * rng.uniform(0, 2)
        y.append(max(0.0, v))
    for e in events:                                  # reflective events: a spike, wider for bigger ones
        if e['refl'] is None: continue
        k = int(e['pos'] / dx); h = 36 + e['refl'] * 0.35 if e['pos'] < 2 else 12 + (e['refl'] + 45) * 0.9
        for j in range(-6, 14):
            if 0 <= k + j < n: y[k + j] = max(y[k + j], max(0.0, h * math.exp(-abs(j) * (0.5 if j < 0 else 0.22))))
    return dx, y

def fibre(rng, events, length, ior, rng_m, alpha=0.35, dt=7.8125e-10):
    """events: list of dicts pos, loss, refl. Returns everything a trace file needs."""
    dx, y = make_curve(rng, events, length, ior, rng_m, dt, alpha=alpha)
    sec_loss, prev = [], 0.0
    for e in events:
        sec_loss.append(alpha * (e['pos'] - prev) / 1000); prev = e['pos']
    span = sum(sec_loss) + sum(e['loss'] or 0 for e in events)
    return dict(events=events, length=length, ior=ior, range=rng_m, dt=dt, dx=dx, y=y, sec=sec_loss, span=span, alpha=alpha)

# ---------------- the .trc / EXFO data ----------------
def native(fibres, cust='Demo Customer', comp='Demo Company', cable='39260000001', fid='connector1', job='Job 12', date='2026-12-17T10:20:30',
           limits=None, orl=26.5, model='MAX-720D-Q2-QUAD', sn='1900000', cal='2026-03-04T00:00:00', wl=1310e-9, fibercode=0):
    limits = {'SpliceLoss': 0.3, 'ConnectorLoss': 0.75, 'SpanOrl': 15.0, 'Reflectance': -40.0, 'SpanLoss': 20.0, 'FiberSectionAttenuation': 0.4} if limits is None else limits
    fk = []
    for fi, f in enumerate(fibres):
        ev = []
        prevpos = 0.0
        for i, e in enumerate(f['events']):
            ev.append(N('Event%d' % (2 * i), kids=[N('Type', 1), N('Position', e['pos']), N('Loss', e['loss'] or 0.0)] + ([N('Reflectance', e['refl'])] if e['refl'] is not None else []) + [N('Status', 0)]))
            if i + 1 < len(f['events']):
                nxt = f['events'][i + 1]['pos']
                ev.append(N('Event%d' % (2 * i + 1), kids=[N('CursorAPosition', e['pos']), N('CursorBPosition', nxt), N('Loss', f['sec'][i + 1])]))
        th = [N(k, kids=[N('Applicable', 1), N('Fail', v), N('Warning', v * 0.8)]) for k, v in limits.items()] + [N('FiberCode', fibercode)]
        raw = b''.join(struct.pack('<H', min(65535, int(round(v * 1024)))) for v in f['y'])
        tr = N('Trace0', kids=[
            N('Date', date), N('Comment', 'made-up trace'),
            N('JobInformation', kids=[N('Identifier', job), N('CustomerName', cust), N('CompanyName', comp), N('UserNameA', 'Tech A'), N('UserNameB', ''), N('Comment', '')]),
            N('Wavelength', wl), N('Range', float(f['range'])), N('Pulse', 5e-9), N('Duration', 5.0),
            N('FiberSectionCharacteristics', kids=[N('Section0', kids=[N('Ior', f['ior']), N('Rbs', -79.45), N('HelixFactor', 0.0)])]),
            N('SpliceLossThreshold', 0.02), N('ReflectanceThreshold', -72.0), N('EndOfFiberThreshold', 5.0),
            N('Thresholds', kids=th),
            N('SpansLength', float(f['length'])), N('SpansLoss', float(f['span'])), N('TotalOrl', -float(orl)), N('InjectionLevel', 10.7),
            N('EventTable', kids=ev),
            N('ModuleInformation', kids=[N('ModelName', model), N('SerialNumber', sn), N('LastCalibrationDate', cal), N('FiberCode', fibercode)]),
            N('SamplingPeriod', float(f['dt'])), N('ScaleFactor', 1024), N('RawSamples', raw=raw),
            N('SoftwareContext', kids=[N('SubCursorA', 250.0), N('CursorA', 500.0), N('CursorB', 750.0), N('SubCursorB', 1000.0)]),
        ])
        fk.append(N('Fiber%d' % fi, kids=[N('Cable', cable), N('Identifier', fid if fi == 0 else 'connector%d' % (fi + 1)), N('LocationA', 'Room A'), N('LocationB', 'Room B'), N('Traces', kids=[tr])]))
    return N('OtdrFile', kids=[N('OtdrData', kids=[N('Fibers', kids=fk)])])

# ---------------- the standard SOR blocks ----------------
def sblock(name, data): return name.encode() + b'\0' + data
def cs(s): return s.encode('latin-1') + b'\0'

def std_blocks(f, cable, fid, locA='Room A', locB='Room B', ts=1797000000, wl=1310, pw=5, module='MAX-720D', msn='1900000', with_events=True, with_curve=True):
    gen = b'EN' + cs(cable) + cs(fid) + struct.pack('<HH', 652, wl) + cs(locA) + cs(locB) + cs('') + b'BC' + b'\0' * 8 + cs('Tech A') + cs('made-up trace')
    sup = b''.join(cs(s) for s in ['Made Up', 'Mainframe', 'MF0001', module, msn, 'sw 1.0', ''])
    ior = f['ior']; spacing = int(round(f['dt'] * 1e14))   # spacing in 1e-14 s units, as the reader expects
    npts = len(f['y'])
    # the fixed tail the reader looks at: loss, reflectance and end-of-transmission thresholds, trace type, window
    tail = struct.pack('<HHH', 20, 25000, 5000) + b'ST' + b'\0' * 16
    fx = struct.pack('<I', ts) + b'mt' + struct.pack('<H', wl) + b'\0' * 8 + struct.pack('<H', 1) + struct.pack('<H', pw) + struct.pack('<I', spacing) + struct.pack('<I', npts) \
        + struct.pack('<I', int(round(ior * 1e5))) + struct.pack('<H', 795) + struct.pack('<I', 1) + struct.pack('<H', 50) + struct.pack('<I', int(f['range'] * ior / (1e-4 * 299.792458))) \
        + struct.pack('<I', 0) + struct.pack('<HHH', 0, 1000, 0) + tail
    blocks = [('GenParams', gen), ('SupParams', sup), ('FxdParams', fx)]
    if with_events:
        kd = b''; cum = 0.0
        for i, e in enumerate(f['events']):
            t = int(round(e['pos'] * ior / (1e-4 * 299.792458)))
            last = i == len(f['events']) - 1
            code = (('1' if e['refl'] is not None else '0') + ('E' if last else 'F') + '9999').encode()
            att = int(round(f['alpha'] * 1000)); loss = int(round((e['loss'] or 0) * 1000)); refl = int(round((e['refl'] or 0) * 1000))
            kd += struct.pack('<HIhhi', i + 1, t, att, loss, refl) + code + b'LS' + b'\0' * 20 + cs('')
        endt = int(round(f['length'] * ior / (1e-4 * 299.792458)))
        kd = struct.pack('<H', len(f['events'])) + kd + struct.pack('<iIIHII', int(round(f['span'] * 1000)), 0, endt, int(round(26500 * 1.0)), 0, endt)
        blocks.append(('KeyEvents', kd))
    if with_curve:
        base = 60000
        dp = struct.pack('<IH', npts, 1) + struct.pack('<IH', npts, 1000) + b''.join(struct.pack('<H', base - int(round(min(v, 55) * 1000))) for v in f['y'])
        blocks.append(('DataPts', dp))
    return blocks

def sor_file(std, extra=None):
    """std = [(name, data)], extra = [(name, data)] put before Cksum (the EXFO block)"""
    blocks = [(n, d) for n, d in std] + (extra or []) + [('Cksum', struct.pack('<H', 0))]
    body = [sblock(n, d) for n, d in blocks]
    names = [n for n, _ in blocks]
    mapsize = 12 + sum(len(n) + 1 + 6 for n in names)
    mp = b'Map\0' + struct.pack('<HIH', 200, mapsize, len(blocks) + 1) + b''.join(n.encode() + b'\0' + struct.pack('<HI', 100, len(b)) for n, b in zip(names, body))
    assert len(mp) == mapsize, (len(mp), mapsize)
    return mp + b''.join(body)

# ---------------- the test tree ----------------
def ev(pos, loss, refl): return dict(pos=pos, loss=loss, refl=refl)

def main(out):
    os.makedirs(out, exist_ok=True)
    rng = random.Random(7)
    W = lambda p, b: (os.makedirs(os.path.dirname(os.path.join(out, p)) or out, exist_ok=True), open(os.path.join(out, p), 'wb').write(b))
    good = fibre(rng, [ev(0.0, 0.0, -35.2), ev(150.4, 0.08, None), ev(299.7, 0.31, -41.5)], 299.7, 1.4677, 1250.0)
    bad = fibre(rng, [ev(0.0, 0.0, -30.1), ev(120.3, 1.2, -22.4), ev(260.9, 0.0, -44.0)], 260.9, 1.4677, 1250.0)
    many = fibre(rng, [ev(0.0, 0.0, -34.0)] + [ev(round(20 * i + 3.3, 1), 0.05 + (i % 4) * 0.02, None if i % 3 else -45 - i % 5) for i in range(1, 58)] + [ev(1180.2, 0.4, -41.0)], 1180.2, 1.4677, 1250.0)
    W('good_Pass.trc', container(native([good], cable='39260000001', fid='connector1')))
    W('bad_Fail.trc', container(native([bad], cable='39260000002', fid='connector2', orl=12.1)))
    W('sub/deeper/many_events.trc', container(native([many], cable='39260000003', fid='connector3')))
    two = [fibre(rng, [ev(0.0, 0.0, -33.0), ev(200.0, 0.05, None), ev(400.0, 0.2, -42.0)], 400.0, 1.4677, 1250.0), fibre(rng, [ev(0.0, 0.0, -33.5), ev(180.0, 0.9, -39.0)], 180.0, 1.4677, 1250.0)]
    W('two_fibers.trc', container(native(two, cable='39260000004', fid='connectorA')))
    # a .sor with both the standard blocks and the EXFO data block, like an instrument writes it
    both = native([good], cable='39260000005', fid='connector5')
    W('instrument.sor', sor_file(std_blocks(good, '39260000005', 'connector5'), [('ExfoNewProprietaryBlock 01', container(both))]))
    # a .sor with only the standard blocks
    W('std_only.sor', sor_file(std_blocks(good, '39260000006', 'connector6')))
    W('sub/std_no_curve.sor', sor_file(std_blocks(good, '39260000007', 'connector7', with_curve=False)))
    # the same name as a .sor and a .trc in one folder
    W('same/dup.sor', sor_file(std_blocks(good, '39260000008', 'connector8')))
    W('same/dup.trc', container(native([good], cable='39260000008', fid='connector8')))
    # something that is not a trace, and a damaged one, a cut one, and a PDF that is already there
    W('broken.sor', bytes(random.Random(3).randrange(256) for _ in range(5000)))
    full = container(native([good], cable='39260000009', fid='connector9'))
    W('cut_short.trc', full[:len(full) // 2])
    W('notes.txt', b'not a trace file\n')
    W('already.sor', sor_file(std_blocks(good, '39260000010', 'connector10')))
    W('already.pdf', b'%PDF-1.4\n% made-up placeholder that must never be replaced\n')
    print('wrote the test tree in', out)

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'traces')
