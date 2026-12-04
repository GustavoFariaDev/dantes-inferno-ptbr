"""Aplica a tradução PT-BR de Dante's Inferno (PS3, BLUS30405) na SUA cópia do jogo.

Uso:
    python aplicar_traducao.py "CAMINHO\\PS3_GAME\\USRDIR"

O que ele faz:
  1. confere se BIGFILE0.VIV e BIGFILE1.VIV são da versão certa (SHA-256);
  2. faz backup dos dois arquivos em USRDIR\\backup_original_ptbr (a não ser com --sem-backup);
  3. grava a tradução (só troca o texto; o resto do jogo não muda);
  4. relê e confere todas as tabelas alteradas.
Para desfazer: python aplicar_traducao.py "CAMINHO\\PS3_GAME\\USRDIR" --restaurar
"""
import sys, os, json, struct, hashlib, shutil, mmap, argparse
sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from lh2 import parse
from refpack import compress, decompress
from construtor import ler_indice, ler_arquivo, pecas_do_arquivo, montar_arquivo, gravar_no_fim

HASHES = {"BIGFILE0.VIV": "2A27A3D363013BB6147A59918F987C156C468A0F05486BD7AD7995783E25D241",
          "BIGFILE1.VIV": "3DC7BF4268DAA90341C8CBC93CCE4B1FF209F2415E466464A8AA3F7B1D3019FA"}


def sha256(p):
    with open(p, "rb") as f:
        m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        h = hashlib.sha256(m).hexdigest().upper(); m.close()
    return h


def nova_lh2(dados, ptbr, cinco_colunas):
    """Reconstrói a LH2 trocando a coluna 0 (inglês) pelos textos PT-BR (por índice).
    Nas tabelas de 5 colunas, as colunas 1, 2 e 4 passam a apontar para o mesmo texto PT
    e a tabela mantém exatamente o mesmo tamanho (completada com zeros)."""
    t = parse(dados, 0); n, L = t["n"], t["langs"]
    cols = [list(t["strings"][c * n:(c + 1) * n]) for c in range(L)]
    for i, s in ptbr.items():
        cols[0][int(i)] = s
    if cinco_colunas:
        for c in (1, 2, 4):
            if c < L:
                cols[c] = cols[0]
    base = t["table_end"] - t["base"]  # offsets contam do INÍCIO da LH2
    blob = bytearray(); visto = {}; offs = []
    for col in cols:
        for s in col:
            b = s.encode("utf-8") + b"\0"
            if b not in visto:
                visto[b] = base + len(blob); blob += b
            offs.append(visto[b])
    novo = bytearray(dados[:t["ostart"]]) + struct.pack(">%dI" % len(offs), *offs) + blob
    struct.pack_into(">I", novo, 4, len(novo))
    struct.pack_into(">I", novo, 12, (len(novo) - (t["size"] - t["dsize"])) if t["dsize"] else 0)
    if cinco_colunas:
        if len(novo) > len(dados):
            raise ValueError(f"tabela cresceu demais ({len(dados)} -> {len(novo)})")
        novo += b"\0" * (len(dados) - len(novo))
    return bytes(novo)


def pecas_fase(arq, rel):
    """Junta os chunks seguidos (Rpak/SDAT, pulando FILL) de uma LH2 até o tamanho declarado."""
    pecas = []; dados = b""; o = rel; decl = None
    while True:
        cs = struct.unpack_from(">I", arq, o + 4)[0]
        if bytes(arq[o:o + 4]) == b"FILL":
            o += cs; continue
        sub = bytes(arq[o + 8:o + 12])
        if sub == b"Rpak":
            d = decompress(arq, o + 16)[0]
        elif sub == b"SDAT":
            d = bytes(arq[o + 12:o + cs])
        else:
            raise ValueError("estrutura inesperada")
        pecas.append((o, cs, sub, len(d))); dados += d
        if decl is None:
            decl = struct.unpack(">I", dados[4:8])[0]
        if len(dados) >= decl:
            return pecas, dados
        o += cs


def aplicar(usr, patch):
    for tab in patch["tabelas"]:
        path = os.path.join(usr, f"BIGFILE{tab['viv']}.VIV")
        if tab["tipo"] == "arquivo":
            with open(path, "rb") as f:
                ent = next(e for e in ler_indice(f) if e[2] == tab["hash"])
                cab, shdr, _, dados = pecas_do_arquivo(ler_arquivo(f, ent))
            novo = nova_lh2(dados, tab["ptbr"], False)
            gravar_no_fim(path, {tab["hash"]}, montar_arquivo(cab, shdr, novo))
        else:
            with open(path, "r+b") as f:
                ent = next(e for e in ler_indice(f) if e[0] <= tab["pos"] < e[0] + e[1])
                arq = bytearray(ler_arquivo(f, ent)); rel = tab["pos"] - ent[0]
                pecas, dados = pecas_fase(arq, rel)
                novo = nova_lh2(dados, tab["ptbr"], True)
                k = 0
                for (o, cs, sub, n) in pecas:
                    parte = novo[k:k + n]; k += n
                    if sub == b"Rpak":
                        cp = compress(parte)
                        if 16 + len(cp) > cs:
                            raise ValueError("bloco comprimido não coube")
                        arq[o:o + cs] = (b"SHOC" + struct.pack(">I", cs) + b"Rpak" + struct.pack(">I", len(cp))
                                         + cp + b"\0" * (cs - 16 - len(cp)))
                    else:
                        arq[o + 12:o + 12 + n] = parte
                f.seek(ent[0]); f.write(arq)
        print(".", end="", flush=True)
    print()


def conferir(usr, patch):
    erros = 0
    for tab in patch["tabelas"]:
        path = os.path.join(usr, f"BIGFILE{tab['viv']}.VIV")
        with open(path, "rb") as f:
            if f.read(4) != b"BIGH":
                print("ERRO: cabeçalho destruído em", path); return 1
            if tab["tipo"] == "arquivo":
                ent = next(e for e in ler_indice(f) if e[2] == tab["hash"])
                dados = pecas_do_arquivo(ler_arquivo(f, ent))[3]
            else:
                ent = next(e for e in ler_indice(f) if e[0] <= tab["pos"] < e[0] + e[1])
                dados = pecas_fase(bytearray(ler_arquivo(f, ent)), tab["pos"] - ent[0])[1]
        s = parse(dados, 0)["strings"]
        erros += sum(1 for i, t in tab["ptbr"].items() if s[int(i)] != t)
    return erros


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("usrdir", help="pasta PS3_GAME\\USRDIR do jogo (onde ficam os BIGFILE*.VIV)")
    ap.add_argument("--sem-backup", action="store_true", help="não copia os originais (economiza ~5,5 GB)")
    ap.add_argument("--forcar", action="store_true", help="aplica mesmo se o SHA-256 não bater (NÃO recomendado)")
    ap.add_argument("--restaurar", action="store_true", help="volta os arquivos do backup")
    a = ap.parse_args()
    usr = a.usrdir; bk = os.path.join(usr, "backup_original_ptbr")
    if a.restaurar:
        for n in HASHES:
            shutil.copy2(os.path.join(bk, n), os.path.join(usr, n)); print("restaurado:", n)
        return
    patch = json.load(open(os.path.join(AQUI, "patch", "traducao_ptbr.json"), encoding="utf-8"))
    print("Conferindo a versão do jogo (pode levar 1-2 minutos)...")
    for n, h in HASHES.items():
        p = os.path.join(usr, n)
        if not os.path.exists(p):
            sys.exit(f"Não achei {p}. Aponte para a pasta PS3_GAME\\USRDIR.")
        if sha256(p) != h:
            msg = f"{n} não é o arquivo original BLUS30405 (já traduzido, outra versão ou outro país)."
            if not a.forcar:
                sys.exit("PARADO: " + msg + " Use o backup/arquivo original, ou --forcar por sua conta e risco.")
            print("AVISO:", msg)
    if not a.sem_backup:
        os.makedirs(bk, exist_ok=True)
        for n in HASHES:
            if not os.path.exists(os.path.join(bk, n)):
                print("Backup de", n, "..."); shutil.copy2(os.path.join(usr, n), os.path.join(bk, n))
    print(f"Aplicando {patch['strings']} textos em {len(patch['tabelas'])} tabelas")
    aplicar(usr, patch)
    e = conferir(usr, patch)
    if e:
        sys.exit(f"ERRO: {e} textos não conferem. Restaure com --restaurar e abra uma issue.")
    print("Pronto! Tradução aplicada e conferida. Bom jogo!")


if __name__ == "__main__":
    main()
