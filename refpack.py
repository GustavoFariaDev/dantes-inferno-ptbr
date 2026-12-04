"""RefPack (EA, assinatura 0x10FB) — descompressão e compressão."""


def decompress(src, pos=0):
    """src[pos:] começa no cabeçalho (ex.: 10 FB + tamanho de 3 bytes). Devolve (dados, bytes_consumidos)."""
    p = pos
    flags = src[p]; sig = src[p + 1]; p += 2
    assert sig == 0xFB, "não é RefPack"
    big = flags & 0x80
    if flags & 0x01:  # tem tamanho comprimido
        p += 4 if big else 3
    n = 4 if big else 3
    usize = int.from_bytes(src[p:p + n], "big"); p += n
    out = bytearray()
    while True:
        b0 = src[p]
        if b0 < 0x80:  # 2 bytes
            b1 = src[p + 1]; p += 2
            lit = b0 & 3
            out += src[p:p + lit]; p += lit
            cnt = ((b0 & 0x1C) >> 2) + 3
            off = ((b0 & 0x60) << 3) + b1 + 1
        elif b0 < 0xC0:  # 3 bytes
            b1, b2 = src[p + 1], src[p + 2]; p += 3
            lit = (b1 >> 6) & 3
            out += src[p:p + lit]; p += lit
            cnt = (b0 & 0x3F) + 4
            off = ((b1 & 0x3F) << 8) + b2 + 1
        elif b0 < 0xE0:  # 4 bytes
            b1, b2, b3 = src[p + 1], src[p + 2], src[p + 3]; p += 4
            lit = b0 & 3
            out += src[p:p + lit]; p += lit
            cnt = ((b0 & 0x0C) << 6) + b3 + 5
            off = ((b0 & 0x10) << 12) + (b1 << 8) + b2 + 1
        elif b0 < 0xFC:  # literais
            p += 1
            lit = ((b0 & 0x1F) << 2) + 4
            out += src[p:p + lit]; p += lit
            continue
        else:  # fim
            p += 1
            lit = b0 & 3
            out += src[p:p + lit]; p += lit
            break
        start = len(out) - off
        for k in range(cnt):
            out.append(out[start + k])
    assert len(out) == usize, f"tamanho {len(out)} != {usize}"
    return bytes(out), p - pos


def compress(data):
    """Compressor RefPack guloso com hash de 3 bytes (janela 128 KB). Saída: 10 FB + tamanho(3)."""
    n = len(data)
    assert n < (1 << 24)
    out = bytearray([0x10, 0xFB]) + n.to_bytes(3, "big")
    head = {}
    i = 0
    lit_start = 0

    def flush_literals(upto):
        nonlocal lit_start
        while upto - lit_start >= 4:
            run = min(112, (upto - lit_start) & ~3)
            out.append(0xE0 + ((run - 4) >> 2))
            out.extend(data[lit_start:lit_start + run])
            lit_start += run
        return upto - lit_start  # 0..3 literais pendentes

    while i < n:
        best_len = 0; best_off = 0
        if i + 3 <= n:
            key = data[i:i + 3]
            cands = head.get(key)
            if cands:
                for j in reversed(cands[-16:]):
                    off = i - j
                    if off > 131072: continue
                    L = 3
                    mx = min(1028, n - i)
                    while L < mx and data[j + L] == data[i + L]:
                        L += 1
                    if L > best_len:
                        best_len, best_off = L, off
                        if L == mx: break
        if best_len >= 3:
            off = best_off
            L = best_len
            # restrições por forma
            if L <= 10 and off <= 1024:
                form = 2
            elif L >= 4 and L <= 67 and off <= 16384:
                form = 3
            elif L >= 5:
                form = 4; L = min(L, 1028)
            else:
                form = 0
            if form:
                pend = flush_literals(i)
                lit = data[lit_start:i]
                o = off - 1
                if form == 2:
                    out.append(((o >> 3) & 0x60) | ((L - 3) << 2) | pend)
                    out.append(o & 0xFF)
                elif form == 3:
                    out.append(0x80 | (L - 4))
                    out.append((pend << 6) | (o >> 8))
                    out.append(o & 0xFF)
                else:
                    c = L - 5
                    out.append(0xC0 | ((o >> 12) & 0x10) | ((c >> 6) & 0x0C) | pend)
                    out.append((o >> 8) & 0xFF)
                    out.append(o & 0xFF)
                    out.append(c & 0xFF)
                out.extend(lit)
                for k in range(i, min(i + L, n - 2)):
                    head.setdefault(data[k:k + 3], []).append(k)
                i += L
                lit_start = i
                continue
        if i + 3 <= n:
            head.setdefault(data[i:i + 3], []).append(i)
        i += 1
    pend = flush_literals(n)
    out.append(0xFC + pend)
    out.extend(data[lit_start:n])
    return bytes(out)
