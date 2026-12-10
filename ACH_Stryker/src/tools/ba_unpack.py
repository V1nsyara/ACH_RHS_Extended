# Распаковка UnityFS-бандла (Unity 6, блоки LZ4) в файлы CAB-* на диске.
# python ba_unpack.py <бандл> <новая папка>
# Нужен пакет lz4 (ставится вместе с UnityPy). Файлы игры только читаются.
import os, struct, sys
import lz4.block


def cstr(f):
    b = b''
    while (c := f.read(1)) != b'\0':
        b += c
    return b.decode()


def main(src, out_dir):
    with open(src, 'rb') as f:
        sig = cstr(f)
        ver = struct.unpack('>I', f.read(4))[0]
        cstr(f), cstr(f)
        assert sig == 'UnityFS' and ver >= 7, (sig, ver)
        size, csize, usize, flags = struct.unpack('>qIII', f.read(20))
        f.seek((f.tell() + 15) // 16 * 16)
        if flags & 0x80:                      # таблица блоков в конце файла
            pos = f.tell()
            f.seek(-csize, 2)
            raw = f.read(csize)
            f.seek(pos)
        else:
            raw = f.read(csize)
        if flags & 0x3f in (2, 3):
            raw = lz4.block.decompress(raw, uncompressed_size=usize)
        if flags & 0x200:                     # выравнивание перед данными
            f.seek((f.tell() + 15) // 16 * 16)
        o = 16
        n = struct.unpack_from('>i', raw, o)[0]
        o += 4
        blocks = [struct.unpack_from('>IIH', raw, o + 10 * i) for i in range(n)]
        o += 10 * n
        m = struct.unpack_from('>i', raw, o)[0]
        o += 4
        nodes = []
        for _ in range(m):
            off, length, _fl = struct.unpack_from('>qqI', raw, o)
            o += 20
            e = raw.index(b'\0', o)
            nodes.append((off, length, raw[o:e].decode()))
            o = e + 1
        os.makedirs(out_dir, exist_ok=False)
        stream = os.path.join(out_dir, '_stream.bin')
        with open(stream, 'wb') as w:
            for u, c, fl in blocks:
                data = f.read(c)
                if fl & 0x3f in (2, 3):
                    data = lz4.block.decompress(data, uncompressed_size=u)
                elif fl & 0x3f:
                    raise SystemExit('неизвестное сжатие %d' % (fl & 0x3f))
                assert len(data) == u
                w.write(data)
    with open(stream, 'rb') as s:
        for off, length, name in nodes:
            s.seek(off)
            with open(os.path.join(out_dir, os.path.basename(name)), 'wb') as w:
                while length:
                    b = s.read(min(length, 1 << 24))
                    w.write(b)
                    length -= len(b)
            print(name)
    os.remove(stream)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
