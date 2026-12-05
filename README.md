# Dante's Inferno (PS3) — Tradução PT-BR

**Feita por Gustavo Silva Faria** — [github.com/GustavoFariaDev](https://github.com/GustavoFariaDev)

Tradução **completa** de Dante's Inferno (PlayStation 3, versão americana **BLUS30405**) para o português do Brasil. Testada no emulador RPCS3. **Versão atual: 1.1** (05/12/2026).

**O que está traduzido:**
- menus, opções, dicas de carregamento e tutoriais;
- itens, relíquias, magias e o Diário de Dante (enciclopédia);
- todas as falas e legendas da história e dos personagens (Virgílio, Beatriz, Lúcifer, os condenados...);
- os textos das fases;
- **o poema completo** (a Divina Comédia que o jogo traz nos Extras), em português literário, com "tu/vós".

**O que fica em inglês, de propósito:**
- nomes de pessoas nos créditos;
- frases em latim e os cânticos em enoquiano;
- o aviso de controle desconectado, que o jogo já traz em outros idiomas.

> Este repositório **não contém nenhum arquivo do jogo**. Ele traz só a tradução e o programa que a aplica na **sua** cópia. Você precisa ter o jogo original.

---

## Requisitos

| Item | Detalhe |
|---|---|
| Jogo | Dante's Inferno **BLUS30405** (EUA), na sua versão original, sem patch de tradução. O programa confere isso sozinho. |
| Python | 3.10 ou mais novo: <https://www.python.org/downloads/>. Na instalação, marque **"Add Python to PATH"**. |
| Espaço livre | ~5,5 GB para o backup automático dos arquivos originais (recomendado). |
| Emulador | RPCS3: <https://rpcs3.net>. Também funciona num PS3 desbloqueado, copiando os arquivos de volta. |

> Versões europeias (BLES00713/BLES00714) e japonesa **não** são compatíveis. Os arquivos são diferentes e o programa recusa.

---

## Instalação (passo a passo)

1. **Baixe este repositório:** botão verde **Code → Download ZIP**. Extraia numa pasta qualquer.
2. **Ache a pasta do jogo.** No RPCS3: clique com o botão direito no jogo → **Abrir pasta de instalação**. Dentro dela, entre em `PS3_GAME\USRDIR`. Lá estão os arquivos `BIGFILE0.VIV`, `BIGFILE1.VIV` e `BIGFILE2.VIV`.
3. **Feche o RPCS3.** O jogo não pode estar aberto.
4. **Dê dois cliques em `APLICAR.bat`**, arraste a pasta `USRDIR` para a janela preta e aperte **Enter**.
   - Por linha de comando: `python aplicar_traducao.py "CAMINHO\PS3_GAME\USRDIR"`
5. Espere. O programa:
   1. confere se o jogo é a versão certa (SHA-256);
   2. faz **backup** dos originais em `USRDIR\backup_original_ptbr`;
   3. aplica a tradução;
   4. **confere tudo** no final.

   Leva de 2 a 5 minutos. Quando aparecer **"Pronto! Tradução aplicada e conferida."**, é só jogar.

### Desfazer
```
python aplicar_traducao.py "CAMINHO\PS3_GAME\USRDIR" --restaurar
```

### Opções
| Opção | Para quê |
|---|---|
| `--sem-backup` | Não faz backup (economiza 5,5 GB). Só use se você já tem cópia dos originais. |
| `--restaurar` | Volta os arquivos originais a partir do backup. |
| `--forcar` | Aplica mesmo se a versão não bater. **Não recomendado**: pode quebrar o jogo. |

---

## Configuração recomendada do RPCS3 (melhor qualidade)

O arquivo `patch/config_BLUS30405.yml` traz uma configuração só para este jogo:

| Configuração | Valor | Por quê |
|---|---|---|
| Renderizador | Vulkan | O mais rápido e estável |
| Escala de resolução | **300%** (4K interno) | O jogo é 720p nativo; 300% dá a imagem mais nítida, reduzida para a sua tela |
| Filtro anisotrópico | 16x | Texturas nítidas de longe |
| VSync | Ligado | Sem imagem "rasgando" |
| Tela cheia | Ligada | Alt+Enter alterna |


### 60 FPS (opcional, recomendado)
O jogo original roda a 30 FPS. O RPCS3 tem o patch oficial **"Unlock FPS"** (autor: franks), que libera **60 FPS** com a velocidade do jogo correta. Ele exige a **atualização 1.04** do jogo instalada no RPCS3.
- **Pelo RPCS3:** menu **Gerenciar → Patches de jogo → Baixar patches mais recentes**. Depois procure *Dante's Inferno → Unlock FPS* e marque.
- **Ou copie** `patch/patch_config.yml` para a pasta `config\` do RPCS3. O `config_BLUS30405.yml` já vem com limite de 60 FPS.

**Para usar:** copie `config_BLUS30405.yml` para a pasta `config\custom_configs\` do RPCS3. Crie a pasta se ela não existir.

- O jogo não oferece a opção 1080p porque o original é 720p. A escala de resolução já resolve isso, com qualidade melhor.
- **PC mais fraco?** Abra o arquivo e troque `Resolution Scale: 300` por `200` ou `150`.

---

## Problemas comuns

| Problema | Solução |
|---|---|
| "PARADO: ... não é o arquivo original" | Seu jogo já está traduzido, é de outra região ou foi modificado. Use os arquivos originais (ou `--restaurar`). |
| "Não achei ...BIGFILE0.VIV" | Você apontou a pasta errada. Tem que ser a `PS3_GAME\USRDIR`. |
| `python` não é reconhecido | Reinstale o Python marcando **"Add Python to PATH"**. |
| Primeira vez abrindo demora | O RPCS3 prepara os gráficos (shaders) na primeira execução. É normal. |
| Algum texto estranho no jogo | Abra uma *issue* com um print da tela e onde aconteceu. |

**Save states do RPCS3:** funcionam normalmente (Ctrl+S, ou o menu Emulação). Mesmo assim, salve também nas Estátuas de Beatriz, porque save state é experimental.

---

## Versões

**1.1 — 05/12/2026: revisão integral**
- As 13.524 frases foram relidas uma a uma, com o inglês ao lado: 94 correções.
- Poema: versos com o sentido invertido corrigidos (ex.: "os pisanos não podem ver Lucca"), um verso que estava vazio, concordância e nomes (Capraia, Calcabrina).
- Falas: expressões traduzidas ao pé da letra ("Vá embora com você!" → "Fora daqui!", "Vou alimentar você com os cachorros" → "Vou jogar você para os cachorros!").
- Acentos: 6 frases que apareciam com "?" no lugar de letra acentuada (ex.: "N?o vou desistir dele!") agora saem certas.
- Menus: "Featurettes" virou "Vídeos de Bastidores"; habilidades com a descrição corrigida.

Quem já aplicou a 1.0: rode `--restaurar` e depois aplique a 1.1 (ou aplique direto sobre os originais).

**1.0 — 04/12/2026:** primeira versão completa.

---

## Como foi feito (para curiosos e tradutores)

- Os textos ficam em tabelas **LH2** (`2HCL`) dentro dos `BIGFILE.VIV`, que estão no formato **BIGH** da EA. Parte delas está comprimida com **RefPack**, em blocos de 64 KB.
- **Menus, diálogos e poema** têm tabelas próprias, uma por idioma. A versão PT-BR é reconstruída e gravada no fim do VIV, e o índice passa a apontar para ela. Nada mais se move.
- **Textos das fases** ficam em tabelas de 5 colunas dentro dos cenários. A coluna em inglês recebe o PT-BR, as colunas de espanhol e francês passam a apontar para o mesmo texto, e a tabela mantém o tamanho exato.
- Os acentos (á, ã, ç, õ...) aparecem certos com a fonte original do jogo.
- `patch/traducao_ptbr.json` guarda só o texto em português, por tabela e posição.

### Créditos
- Tradução, engenharia reversa e ferramentas: **Gustavo Silva Faria** ([GustavoFariaDev](https://github.com/GustavoFariaDev)). O crédito também aparece dentro do jogo, na tela de abertura, junto do aviso de copyright. A tradução e a revisão foram feitas com auxílio de IA (Claude e Codex), com validação automática dos códigos do jogo e testes no RPCS3.
- A tradução das DLCs (Dark Forest e outras) é um trabalho separado, do grupo **Brazilian Warriors**, e não faz parte deste repositório.
- Dante's Inferno © Electronic Arts / Visceral Games. Projeto de fã, sem fins lucrativos e sem afiliação com a EA.

## Licença
O código (`*.py`) está sob a licença MIT (veja `LICENSE`). O texto da tradução é distribuído livremente para uso pessoal com uma cópia legítima do jogo.
