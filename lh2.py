"""Leitor do formato de textos LH2 ("2HCL") de Dante's Inferno (PS3).

Estrutura (big-endian), a partir da tag '2HCL' dentro de um bloco SHOC/SDAT:
  +0x00 '2HCL'
  +0x04 u32 tamanho do bloco LH2 (a partir de '2HCL'?)
  +0x08 u32 flags (0x40000001)
  +0x0c u32 tamanho dos dados
  +0x10 u32 número de strings (N)
  +0x14 u32 número de idiomas (L)
  +0x18 u32 0, +0x1c u32 0
  +0x20 N * u32 hashes
  depois L * N * u32 offsets (relativos ao início do '2HCL'?)
  depois as strings UTF-8 terminadas em 0.
"""
import struct


def parse(buf, pos):
    """pos = offset da tag '2HCL'. Devolve dict com hashes, offsets e strings por idioma."""
    assert buf[pos:pos + 4] == b"2HCL"
    size, flags, dsize, n, langs, z1, z2 = struct.unpack(">7I", buf[pos + 4:pos + 32])
    hashes = list(struct.unpack(">%dI" % n, buf[pos + 32:pos + 32 + 4 * n]))
    ostart = pos + 32 + 4 * n
    offs = list(struct.unpack(">%dI" % (n * langs), buf[ostart:ostart + 4 * n * langs]))
    # descobrir a base dos offsets: o primeiro offset aponta logo depois da tabela
    table_end = ostart + 4 * n * langs
    # Os offsets são SEMPRE relativos ao início da LH2 (tag '2HCL'), conferido nas 126 tabelas originais.
    # Nada de adivinhar a base: se algum offset apontar para dentro do cabeçalho/tabelas, é erro.
    base = pos
    if offs and min(offs) < table_end - pos:
        raise ValueError(f"LH2 inválida: offset {min(offs)} aponta para dentro do cabeçalho (mínimo {table_end - pos})")
    strings = []
    for o in offs:
        s = base + o
        e = buf.find(b"\x00", s)
        strings.append(buf[s:e].decode("utf-8", "replace"))
    return dict(size=size, flags=flags, dsize=dsize, n=n, langs=langs, hashes=hashes,
                offs=offs, base=base, strings=strings, ostart=ostart, table_end=table_end)
