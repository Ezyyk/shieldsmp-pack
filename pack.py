"""Jeden velky pack Shield SMP.

  python pack.py pridej <zip>   rozbali cizi pack do slozky pack/ (dalsi obrazky, menu, stity...)
                                Pack z ItemsAdderu pozna sam a ulozi ho cely do itemsadder/pack.zip.
  python pack.py sestav         spoji slozku pack/ s packem z ItemsAdderu, zkontroluje to
                                a vyrobi jeden zip do hotove/ a pack.json

Slozka prepis/ = nase obrazky misto tech z ItemsAdderu (znacky hodnosti). Zustanou i po vymene packu z ItemsAdderu.
"""
import hashlib, io, json, re, struct, sys, zipfile, zlib
from pathlib import Path

TADY = Path(__file__).resolve().parent
PACK, HOTOVE, INFO = TADY / 'pack', TADY / 'hotove', TADY / 'pack.json'
ITEMSADDER = TADY / 'itemsadder' / 'pack.zip'
PREPIS = TADY / 'prepis'
ADRESA = 'https://raw.githubusercontent.com/Ezyyk/shieldsmp-pack/main/hotove/'
CAS = (2026, 1, 1, 0, 0, 0)
JMENO_SOUBORU = re.compile(r'pack\.(mcmeta|png)|assets/[a-z0-9_.-]+/[a-z0-9_./-]+')


def konec(text, radky=()):
    print('CHYBA: ' + text)
    for radek in list(radky)[:30]:
        print('  ' + str(radek))
    sys.exit(1)


def nacti(slozka=PACK):
    return dict(sorted((f.relative_to(slozka).as_posix(), f.read_bytes()) for f in slozka.rglob('*') if f.is_file()))


def rozbal(data):
    """Zip z ItemsAdderu ma schvalne spatne kontrolni soucty, bezne nastroje ho neotevrou. Hra se na ne nediva."""
    konec_zipu = data.rfind(b'PK\5\6')
    misto = struct.unpack('<I', data[konec_zipu + 16:konec_zipu + 20])[0]
    soubory = {}
    while data[misto:misto + 4] == b'PK\1\2':
        h = struct.unpack('<4s6H3I5H2I', data[misto:misto + 46])
        jmeno = data[misto + 46:misto + 46 + h[10]].decode('utf-8')
        zacatek = h[16] + 30 + sum(struct.unpack('<2H', data[h[16] + 26:h[16] + 30]))
        obsah = data[zacatek:zacatek + h[8]]
        if not jmeno.endswith('/'):
            soubory[jmeno] = obsah if h[4] == 0 else zlib.decompressobj(-15).decompress(obsah)
        misto += 46 + h[10] + h[11] + h[12]
    return soubory


def je_itemsadder(soubory):
    return any(n.startswith('assets/_iainternal/') for n in soubory)


def itemsadder():
    """Soubory z ItemsAdderu tak, jak je vidi hra: vrstvy pro nasi verzi jsou rovnou pres zaklad."""
    if not ITEMSADDER.exists():
        return {}
    vse = rozbal(ITEMSADDER.read_bytes())
    nas = json.loads((PACK / 'pack.mcmeta').read_text('utf-8'))['pack']
    # assets/textures/ je v packu omylem, hra takovou slozku necte
    ven = {n: d for n, d in vse.items() if n.startswith('assets/') and not n.startswith('assets/textures/')}
    for vrstva in json.loads(vse['pack.mcmeta']).get('overlays', {}).get('entries', []):
        if vrstva['max_format'] < nas['min_format'] or vrstva['min_format'] > nas['max_format']:
            continue
        if vrstva['min_format'] > nas['min_format'] or vrstva['max_format'] < nas['max_format']:
            konec('vrstva z ItemsAdderu plati jen pro cast nasich verzi hry', [vrstva])
        zacatek = vrstva['directory'] + '/'
        ven.update({n[len(zacatek):]: d for n, d in vse.items() if n.startswith(zacatek)})
    return ven


def pridej(cesta):
    data = Path(cesta).read_bytes()
    if je_itemsadder(rozbal(data)):
        ITEMSADDER.parent.mkdir(exist_ok=True)
        ITEMSADDER.write_bytes(data)
        print('pack z ItemsAdderu je vymeneny. Ted spust: python pack.py sestav')
        return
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
    # Obrazky, kterym dal jmeno az atlas ("sprite": "ia:3"), na disku pod nim nejsou
    atlasy = {zdroj['sprite'] for n, d in soubory.items() if '/atlases/' in n
              for zdroj in json.loads(d.decode('utf-8-sig')).get('sources', []) if 'sprite' in zdroj}

    def je(odkaz, slozka, pripona, kde):
        if not isinstance(odkaz, str) or odkaz.startswith('#') or ':' not in odkaz or odkaz in atlasy:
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


def pisma(hlavni, soubory):
    """Obycejne pismo hry doplnuje ItemsAdder i my. Ve vyslednem souboru musi byt znaky z obou."""
    znaky = lambda pismo: {z for p in pismo['providers'] for r in p.get('chars', []) for z in r if z != '\0'}
    for n in [n for n in soubory if n.startswith('assets/minecraft/font/') and n in hlavni]:
        jejich, nase = (json.loads(d.decode('utf-8-sig')) for d in (hlavni[n], soubory.pop(n)))
        dvakrat = znaky(jejich) & znaky(nase)
        if dvakrat:
            konec(f'{n}: tyhle znaky uz pouziva ItemsAdder', sorted(hex(ord(z)) for z in dvakrat))
        jejich['providers'] += nase['providers']
        hlavni[n] = json.dumps(jejich, separators=(',', ':')).encode()


def sestav():
    soubory = nacti()
    hlavni = itemsadder()
    zbytecne = [n for n in nacti(PREPIS) if n not in hlavni]
    if zbytecne:
        konec('ve slozce prepis/ jsou soubory, ktere v packu z ItemsAdderu nejsou', zbytecne)
    hlavni.update(nacti(PREPIS))
    pisma(hlavni, soubory)
    spolecne = [n for n in hlavni if n in soubory and soubory[n] != hlavni[n]]
    if spolecne:
        konec('tyhle soubory jsou ve slozce pack/ i v packu z ItemsAdderu, kazde jine. Spoj je rucne', spolecne)
    soubory = dict(sorted({**hlavni, **soubory}.items()))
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
