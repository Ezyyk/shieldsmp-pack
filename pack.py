"""Jeden velky pack Shield SMP.

  python pack.py pridej <zip>   rozbali cizi pack do slozky pack/ (dalsi obrazky, menu, stity...)
  python pack.py sestav         zkontroluje slozku pack/ a vyrobi z ni zip do hotove/ a pack.json
"""
import hashlib, io, json, re, sys, zipfile
from pathlib import Path

TADY = Path(__file__).resolve().parent
PACK, HOTOVE, INFO = TADY / 'pack', TADY / 'hotove', TADY / 'pack.json'
ADRESA = 'https://raw.githubusercontent.com/Ezyyk/shieldsmp-pack/main/hotove/'
CAS = (2026, 1, 1, 0, 0, 0)
JMENO_SOUBORU = re.compile(r'pack\.(mcmeta|png)|assets/[a-z0-9_.-]+/[a-z0-9_./-]+')


def konec(text, radky=()):
    print('CHYBA: ' + text)
    for radek in list(radky)[:30]:
        print('  ' + str(radek))
    sys.exit(1)


def nacti():
    return dict(sorted((f.relative_to(PACK).as_posix(), f.read_bytes()) for f in PACK.rglob('*') if f.is_file()))


def pridej(cesta):
    nove = {}
    with zipfile.ZipFile(cesta) as z:
        for i in z.infolist():
            if i.is_dir() or i.filename in ('pack.mcmeta', 'pack.png'):
                continue
            if not JMENO_SOUBORU.fullmatch(i.filename) or '..' in i.filename:
                konec('tenhle soubor do packu nepatri', [i.filename])
            nove[i.filename] = z.read(i)
    stare = nacti()
    zmenene = [n for n, d in nove.items() if n in stare and stare[n] != d]
    # Soubory v assets/minecraft muze menit vic packu naraz, prepsanim by se jeden z nich ztratil.
    spolecne = [n for n in zmenene if n.startswith('assets/minecraft/')]
    if spolecne:
        konec('tyhle soubory uz ve velkem packu jsou s jinym obsahem, spoj je rucne', spolecne)
    for n, d in nove.items():
        cil = PACK / n
        cil.parent.mkdir(parents=True, exist_ok=True)
        cil.write_bytes(d)
    print(f'pridano {len([n for n in nove if n not in stare])}, zmeneno {len(zmenene)}. Ted spust: python pack.py sestav')


def zkontroluj(soubory):
    chyby = [f'spatny nazev: {n}' for n in soubory if not JMENO_SOUBORU.fullmatch(n)]

    def je(odkaz, slozka, pripona, kde):
        if not isinstance(odkaz, str) or odkaz.startswith('#') or ':' not in odkaz:
            return
        jmeno, cesta = odkaz.split(':', 1)
        if jmeno != 'minecraft' and f'assets/{jmeno}/{slozka}/{cesta}{pripona}' not in soubory:
            chyby.append(f'{kde}: chybi {slozka}/{odkaz}')

    def projdi(o, kde):
        if isinstance(o, list):
            for v in o:
                projdi(v, kde)
        elif isinstance(o, dict):
            for k, v in o.items():
                if k in ('model', 'parent'):
                    je(v, 'models', '.json', kde)
                elif k == 'file':
                    je(v, 'textures', '', kde)
                elif k == 'textures' and isinstance(v, dict):
                    for t in v.values():
                        je(t.get('sprite') if isinstance(t, dict) else t, 'textures', '.png', kde)
                projdi(v, kde)

    for n, d in soubory.items():
        if n.endswith('.png') and not d.startswith(b'\x89PNG\r\n\x1a\n'):
            chyby.append(f'neni PNG: {n}')
        elif n.endswith(('.json', '.mcmeta')):
            try:
                projdi(json.loads(d.decode('utf-8-sig')), n)
            except ValueError as e:
                chyby.append(f'spatny JSON: {n} ({e})')
    if 'pack.mcmeta' not in soubory:
        chyby.append('chybi pack.mcmeta')
    if chyby:
        konec(f'pack ma {len(chyby)} chyb, nic se nevyrobilo', chyby)


def sestav():
    soubory = nacti()
    zkontroluj(soubory)
    otisk = hashlib.sha1()
    for n, d in soubory.items():
        otisk.update(n.encode() + b'\0' + hashlib.sha1(d).digest())
    if INFO.exists() and json.loads(INFO.read_text('utf-8')).get('obsah') == otisk.hexdigest():
        print('beze zmeny, plati ' + json.loads(INFO.read_text('utf-8'))['url'])
        return
    ven = io.BytesIO()
    with zipfile.ZipFile(ven, 'w') as z:
        for n in sorted(soubory, key=lambda n: (n != 'pack.mcmeta', n)):
            i = zipfile.ZipInfo(n, CAS)
            i.compress_type, i.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            z.writestr(i, soubory[n], compresslevel=9)
    data = ven.getvalue()
    sha1 = hashlib.sha1(data).hexdigest()
    HOTOVE.mkdir(exist_ok=True)
    jmeno = f'ShieldSMP-Resource-Pack-{sha1[:8]}.zip'
    (HOTOVE / jmeno).write_bytes(data)
    info = {'url': ADRESA + jmeno, 'sha1': sha1, 'obsah': otisk.hexdigest()}
    INFO.write_bytes((json.dumps(info, indent=2) + '\n').encode())
    print(f'hotovo: {jmeno}, {len(soubory)} souboru, {len(data)} B')


if len(sys.argv) == 3 and sys.argv[1] == 'pridej':
    pridej(sys.argv[2])
elif len(sys.argv) == 2 and sys.argv[1] == 'sestav':
    sestav()
else:
    print(__doc__)
