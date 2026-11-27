#!/usr/bin/env python3
"""Build the Korean language packs from ko_KR/tintin.po.

The font slots come unchanged from base/*.pbl; only the STRINGS slot (a gettext
.mo) is rebuilt. Strings that are in the base pack but no longer in tintin.po
are kept, so the pack still works with older firmware.

  build_langpack.py --version N --out DIR --name PREFIX [--pot pebbleos.pot]

writes DIR/PREFIX.pbl (full), DIR/PREFIX-lite.pbl and DIR/untranslated.txt.
"""

import argparse
import ast
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from crc import stm32_crc  # noqa: E402
from mo import build_mo, read_mo  # noqa: E402

TABLE_OFFSET = 0x0C
CONTENT_OFFSET = 0x100C


def parse_po(path):
    """Returns [(msgctxt or None, msgid, msgstr)] for every entry but the header."""
    entries = []
    fields = {}
    current = None

    def flush():
        if 'msgid' in fields and fields['msgid'] != '':
            entries.append((fields.get('msgctxt'), fields['msgid'], fields.get('msgstr', '')))
        fields.clear()

    for raw in Path(path).read_text(encoding='utf-8').splitlines():
        line = raw.strip()
        if not line or line.startswith('#'):
            if not line and fields:
                flush()
                current = None
            continue
        if line.startswith('"'):
            fields[current] += ast.literal_eval(line)
            continue
        key, _, value = line.partition(' ')
        if key == 'msgctxt' and 'msgid' in fields:
            flush()
        current = key
        fields[key] = ast.literal_eval(value)
    if fields:
        flush()
    return entries


def mo_key(ctx, msgid):
    return ((ctx + '\x04' + msgid) if ctx else msgid).encode()


def header(version):
    return (
        f'Project-Id-Version: {version}\nLanguage: ko_KR\nName: Korean\nMIME-Version: 1.0\n'
        'Content-Type: text/plain; charset=UTF-8\nContent-Transfer-Encoding: 8bit\n'
        'Plural-Forms: nplurals=1; plural=0;\n'
    ).encode()


def build_pack(base_path, out_path, po_entries, version):
    base = Path(base_path).read_bytes()
    count = struct.unpack_from('<I', base, 0)[0]
    entries = [
        list(struct.unpack_from('<IIII', base, TABLE_OFFSET + i * 16)) for i in range(count)
    ]
    assert entries[0][0] == 1, 'slot 1 must be STRINGS'
    _, offset, length, _ = entries[0]
    old_pairs, _ = read_mo(base[CONTENT_OFFSET + offset : CONTENT_OFFSET + offset + length])

    catalog = {}
    for ctx, msgid, msgstr in po_entries:
        if msgstr:
            catalog[mo_key(ctx, msgid)] = msgstr.encode()
    kept = 0
    for key, value in old_pairs:
        if key and key not in catalog:
            catalog[key] = value
            kept += 1
    mo = build_mo([(b'', header(version))] + list(catalog.items()))

    # STRINGS first, then every distinct font blob once, shared as in the base pack
    content = bytearray(mo)
    new_entries = [[1, 0, len(mo), 0]]
    moved = {}
    for slot, offset, length, _ in entries[1:]:
        if length == 0:
            new_entries.append([slot, None, 0, 0])
            continue
        if (offset, length) not in moved:
            moved[(offset, length)] = len(content)
            content += base[CONTENT_OFFSET + offset : CONTENT_OFFSET + offset + length]
        new_entries.append([slot, moved[(offset, length)], length, 0])
    for entry in new_entries:
        if entry[1] is None:
            entry[1] = len(content)
        entry[3] = stm32_crc(bytes(content[entry[1] : entry[1] + entry[2]]))

    out = bytearray(CONTENT_OFFSET)
    struct.pack_into(
        '<III', out, 0, count, stm32_crc(bytes(content)), struct.unpack_from('<I', base, 8)[0]
    )
    for i, entry in enumerate(new_entries):
        struct.pack_into('<IIII', out, TABLE_OFFSET + i * 16, *entry)
    out += content
    Path(out_path).write_bytes(out)
    return len(catalog), kept


def pack_keys(pack_path):
    pack = Path(pack_path).read_bytes()
    _, offset, length, _ = struct.unpack_from('<IIII', pack, TABLE_OFFSET)
    pairs, _ = read_mo(pack[CONTENT_OFFSET + offset : CONTENT_OFFSET + offset + length])
    return {key for key, value in pairs if key and value}


def untranslated(pack_path, pot_path):
    """Strings of the firmware that the built pack does not translate."""
    translated = pack_keys(pack_path)
    return [
        (ctx, msgid)
        for ctx, msgid, _ in parse_po(pot_path)
        if mo_key(ctx, msgid) not in translated
    ]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--version', type=int, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--pot', type=Path)
    parser.add_argument('--po', type=Path, default=HERE / 'ko_KR' / 'tintin.po')
    args = parser.parse_args()

    po_entries = parse_po(args.po)
    args.out.mkdir(parents=True, exist_ok=True)
    for variant, suffix in (('full', ''), ('lite', '-lite')):
        out = args.out / f'{args.name}{suffix}.pbl'
        total, kept = build_pack(HERE / 'base' / f'{variant}.pbl', out, po_entries, args.version)
        print(f'{out.name}: {out.stat().st_size} bytes, {total} strings ({kept} kept from base)')

    missing = untranslated(args.out / f'{args.name}.pbl', args.pot) if args.pot else []
    lines = [f'{ctx}\x04{msgid}' if ctx else msgid for ctx, msgid in missing]
    (args.out / 'untranslated.txt').write_text(
        f'# {len(lines)} untranslated strings\n'
        + ''.join(line.replace('\n', '\\n') + '\n' for line in lines),
        encoding='utf-8',
    )
    print(f'untranslated: {len(missing)}')


if __name__ == '__main__':
    main()
