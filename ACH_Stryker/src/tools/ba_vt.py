# Текстуры материалов из виртуальных стеков Unity (Granite, .gts v6 + .gtp).
# python ba_vt.py <StreamingAssets> <src/source>
#
# Читает materials.json (поле "stacks" пишет ba_export.py), собирает уровень 0 каждого
# стека и кладёт в textures/:
#   <имя>_Normal.png  касательные нормали, обычная RGB-упаковка, зелёный вверх (OpenGL)
#   <имя>_Mask.png    RGBA как в игре
# Файлы игры только читаются. Справочник по формату: LSLib (VirtualTexture.cs, v5);
# отличие v6 Unity: запись о файле страниц 544 байта (в конце u64 — размер файла).
# Тайлы BC3 приходят с кодеком 4, а не 9 (BC) из LSLib.
import json, os, re, struct, sys
import lz4.block
import numpy as np
import texture2ddecoder
from PIL import Image

PAGE_FILE_RECORD = 544                     # имя[512] u32 страниц, guid, u32, u64 размер


class TileSet:
    def __init__(self, gts):
        self.dir = os.path.dirname(gts)
        with open(gts, 'rb') as f:
            d = self.d = f.read()
        magic, ver = self.u('II', 0)
        assert magic == 0x47505247 and ver == 6, (hex(magic), ver)
        self.layers = self.u('I', 28)[0]
        self.levels_off = self.u('Q', 44)[0]
        self.tw, self.th, self.border = self.u('iii', 52)
        self.flat_off = self.u('Q', 72)[0]
        self.page, npf, pf_off = self.u('IIQ', 128)
        self.files = [d[pf_off + i * PAGE_FILE_RECORD:][:512].decode('utf-16le').split('\0')[0]
                      for i in range(npf)]
        npb, pb_off = self.u('IQ', 156)
        self.params = {}
        for i in range(npb):
            pid, _codec, size, off = self.u('IIIQ', pb_off + 20 * i)
            self.params[pid] = d[off + 2:off + 18].split(b'\0')[0].decode()   # имя сжатия
        fsize, foff = self.u('IQ', 144)
        meta = dict(self.fourcc(foff, foff + fsize))['META']
        meta = dict(meta)
        self.layer_types = [dict(v)['TYPE'] for _t, v in meta['LINF']]
        self.textures = {}
        for _t, v in dict(meta['ATLS'])['TXTS']:
            t = dict(v)
            self.textures[t['NAME']] = (t['XXXX'], t['YYYY'], t['WDTH'], t['HGHT'])
        self.open = {}

    def u(self, fmt, off):
        return struct.unpack_from('<' + fmt, self.d, off)

    def fourcc(self, o, end):
        out = []
        while o < end:
            tag = self.d[o:o + 4].decode('latin1')
            fmt, ext, n = self.u('BBH', o + 4)
            o += 8
            if ext == 1:
                n |= self.u('I', o)[0] << 16
                o += 4
            if fmt == 1:
                v = self.fourcc(o, o + n)
            elif fmt == 2:
                v = self.d[o:o + n - 2].decode('utf-16le')
            elif fmt == 3:
                v = self.u('I', o)[0]
            else:
                v = self.d[o:o + n]
            out.append((tag, v))
            o = (o + n + 3) // 4 * 4
        return out

    def chunk(self, file_index, page, index):
        f = self.open.get(file_index)
        if f is None:
            f = self.open[file_index] = open(os.path.join(self.dir, self.files[file_index]), 'rb')
        base = page * self.page
        f.seek(base + (24 if page == 0 else 0))        # в нулевой странице сначала заголовок файла
        count = struct.unpack('<I', f.read(4))[0]
        assert index < count, (index, count)
        f.seek(4 * index, 1)
        off = struct.unpack('<I', f.read(4))[0]
        f.seek(base + off)
        _codec, pid, size = struct.unpack('<III', f.read(12))
        return self.params[pid], f.read(size)

    def extract(self, name, layer, level=0):
        x, y, w, h = self.textures[name]
        cw, ch = self.tw - 2 * self.border, self.th - 2 * self.border
        lw, _lh, off = self.u('IIQ', self.levels_off + 16 * level)
        w, h, x, y = w >> level, h >> level, x >> level, y >> level
        assert not (x % cw or y % ch or w % cw or h % ch), 'текстура не по границам тайлов'
        assert self.layer_types[layer] == 'BC3', self.layer_types[layer]
        top = (self.tw // 4) * (self.th // 4) * 16           # верхний мип тайла, за ним вложенный
        full = top + (self.tw // 8) * (self.th // 8) * 16
        img = Image.new('RGBA', (w, h))
        for ty in range(h // ch):
            for tx in range(w // cw):
                i = layer + self.layers * ((x // cw + tx) + (y // ch + ty) * lw)
                flat = struct.unpack_from('<I', self.d, off + 4 * i)[0]
                if flat & 0x80000000:
                    raise ValueError('нет тайла %s слой %d (%d, %d)' % (name, layer, tx, ty))
                fi, page, ci, _d, _id = self.u('HHHHI', self.flat_off + 12 * flat)
                method, raw = self.chunk(fi, page, ci)
                if len(raw) != full:
                    assert method == 'lz4', method
                    raw = lz4.block.decompress(raw, uncompressed_size=full)
                tile = Image.frombytes('RGBA', (self.tw, self.th),
                                       texture2ddecoder.decode_bc3(raw[:top], self.tw, self.th),
                                       'raw', 'BGRA')
                b = self.border
                img.paste(tile.crop((b, b, b + cw, b + ch)), (tx * cw, ty * ch))
        return img.transpose(Image.Transpose.FLIP_TOP_BOTTOM)    # атлас хранится снизу вверх


def unpack_normal(img):
    """DXT5nm игры (X в альфе, Y в зелёном) -> обычная RGB-карта."""
    a = np.array(img, float) / 127.5 - 1
    x, y = a[..., 3], a[..., 1]
    z = np.sqrt(np.clip(1 - x * x - y * y, 0, 1))
    return Image.fromarray((np.stack([x, y, z], -1) * 127.5 + 127.5).round().clip(0, 255).astype(np.uint8))


def main(streaming, source):
    mat_file = os.path.join(source, 'materials.json')
    with open(mat_file, encoding='utf-8') as f:
        mats = json.load(f)
    sets, done = {}, {}
    for name, m in mats.items():
        for st in m.get('stacks', []):
            key = (st['groupName'], st['itemName'])
            if key not in done:
                ts = sets.get(key[0]) or sets.setdefault(
                    key[0], TileSet(os.path.join(streaming, key[0] + '.gts')))
                # общий набор для всех раскрасок: имя без номера материала
                base = re.sub(r'(_Glass|( \d+)+)$', '', name).replace(' ', '_')
                ts.extract(key[1], 1).save(os.path.join(source, 'textures', base + '_Mask.png'))
                unpack_normal(ts.extract(key[1], 0)).save(os.path.join(source, 'textures', base + '_Normal.png'))
                done[key] = base
                print(base, ts.textures[key[1]])
            m['textures']['_VTNormal'] = done[key] + '_Normal.png'
            m['textures']['_VTMask'] = done[key] + '_Mask.png'
    with open(mat_file, 'w', encoding='utf-8') as f:
        json.dump(mats, f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
