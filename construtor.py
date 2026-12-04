"""Reconstrói arquivos de texto (ols3 com LH2 comprimida em Rpak) e os grava no FIM de uma cópia do VIV,
atualizando só a entrada do índice BIGH. Nada mais no VIV se move.

Layout de um arquivo ols3 de texto:
  'ols3' 00 00 00 0c 00 02 06 01           (12 bytes)
  SHOC tam 'SHDR' ... (+0x28 a partir do SHOC = tamanho total descomprimido) nome...
  SHOC tam 'Rpak' u32 tam_comp | 10 FB ...  (peça 1, dentro da página 0)
  [SHOC 0x10000 'Rpak' ...]                  (peças seguintes, cada uma começando numa página de 64 KB)
  FILL até completar a página.
"""
import struct
from refpack import compress, decompress

PAGE = 0x10000


def ler_arquivo(f, entrada):
    off, size, h = entrada
    f.seek(off)
    return f.read(size)


def pecas_do_arquivo(buf):
    """Devolve (cabecalho_ols3, shdr_chunk_bytes, lista de (tag, payload)) e os dados descomprimidos juntos."""
    assert buf[:4] == b"ols3"
    o = 0x0c
    shdr = None
    pecas = []
    dados = bytearray()
    while o + 8 <= len(buf):
        tag = buf[o:o + 4]
        cs = struct.unpack(">I", buf[o + 4:o + 8])[0]
        if cs < 8:
            break
        sub = buf[o + 8:o + 12]
        if tag == b"SHOC" and sub == b"SHDR":
            shdr = bytes(buf[o:o + cs])
        elif tag == b"SHOC" and sub == b"Rpak":
            n = struct.unpack(">I", buf[o + 12:o + 16])[0]
            d, used = decompress(buf, o + 16)
            dados += d
            pecas.append(("Rpak", n))
        elif tag == b"SHOC" and sub == b"SDAT":
            d = buf[o + 12:o + cs]
            dados += d
            pecas.append(("SDAT", len(d)))
        o += cs
    return bytes(buf[:0x0c]), shdr, pecas, bytes(dados)


def _chunk_rpak(comp):
    body = b"Rpak" + struct.pack(">I", len(comp)) + comp
    size = 8 + len(body)
    size = (size + 3) & ~3
    return b"SHOC" + struct.pack(">I", size) + body + b"\x00" * (size - 8 - len(body))


def montar_arquivo(cab, shdr, dados):
    """Monta um novo ols3 com SHDR atualizado e os dados divididos em peças Rpak de no máximo uma página."""
    shdr = bytearray(shdr)
    struct.pack_into(">I", shdr, 0x28, len(dados))
    out = bytearray(cab) + shdr
    pos = 0
    primeira = True
    while pos < len(dados):
        livre = PAGE - (len(out) % PAGE)
        if livre < 64:  # completa a página com FILL e começa outra
            out += b"FILL" + struct.pack(">I", livre) + b"\x00" * (livre - 8)
            continue
        limite = livre - 16 - 8  # SHOC(8) + 'Rpak'+len(8) + folga p/ FILL mínimo
        # busca binária do maior pedaço que cabe comprimido
        lo, hi = 1, len(dados) - pos
        melhor = None
        c = compress(dados[pos:pos + hi])
        if len(c) <= limite:
            melhor = (hi, c)
        else:
            while lo <= hi:
                mid = (lo + hi) // 2
                c = compress(dados[pos:pos + mid])
                if len(c) <= limite:
                    melhor = (mid, c); lo = mid + 1
                else:
                    hi = mid - 1
        n, c = melhor
        ch = _chunk_rpak(c)
        out += ch
        pos += n
        primeira = False
    resto = (-len(out)) % PAGE
    if resto:
        if resto < 8:
            resto += PAGE
        out += b"FILL" + struct.pack(">I", resto) + b"\x00" * (resto - 8)
    return bytes(out)


def ler_indice(f):
    f.seek(0)
    magic, a, count, hdrsize = struct.unpack(">4sIII", f.read(16))
    raw = f.read(12 * count)
    return [list(struct.unpack(">III", raw[12 * k:12 * k + 12])) for k in range(count)]


def gravar_no_fim(path, hashes_alvo, novo):
    """Anexa 'novo' no fim do VIV (alinhado a 0x800) e aponta as entradas com esses hashes para ele."""
    with open(path, "r+b") as f:
        ents = ler_indice(f)
        f.seek(0, 2)
        fim = f.tell()
        alinhado = (fim + 0x7FF) & ~0x7FF
        f.write(b"\x00" * (alinhado - fim))
        f.write(novo)
        mudou = 0
        for k, e in enumerate(ents):
            if e[2] in hashes_alvo:
                f.seek(16 + 12 * k)
                f.write(struct.pack(">III", alinhado, len(novo), e[2]))
                mudou += 1
        return alinhado, mudou
