# timenoodles.github.io

https://timenoodles.github.io/

Theme: [shibui](https://github.com/ntk148v/shibui)

Hugo >= 0.158 (o CI usa 0.169.0).

## Dev

```bash
hugo server --buildDrafts
hugo --minify
```

## Fonte japonesa

O site usa um subset auto-hospedado da fonte **Noto Sans JP** (variável, pesos
100–900) em `static/fonts/noto-sans-jp-subset.woff2`. O `unicode-range` em
`assets/css/custom.css` cobre apenas os caracteres japoneses usados no
conteúdo; o restante continua usando a fonte monoespaçada do tema.

Sempre que adicionar texto em japonês ao conteúdo, regenere o subset e o
`unicode-range`:

```bash
./scripts/subset-jp-font.sh
```

O script requer `python3`, `curl` e `fonttools` com suporte a WOFF2
(`pip install fonttools brotli`). Ele baixa a fonte oficial do repositório
Google Fonts, varre `content/**/*.md` e atualiza os arquivos gerados. A licença
SIL OFL está em `static/fonts/OFL.txt`. Trechos em japonês no Markdown devem
ser envolvidos em `<span lang="ja">…</span>`.

## Imagens

Padrão do blog (modelo do *Low-tech Magazine*): toda imagem de conteúdo — foto,
capa, ilustração — é um **PNG em tons de cinza com dither ordenado de 4
níveis**, na largura em que aparece (~400px no conteúdo). Assim ela fica leve e
combina com o layout.

Gere com o script do próprio repo e guarde em `static/`:

```bash
python3 scripts/dither.py <origem|URL> static/covers/<slug>.png
```

O original baixado **não** é versionado; só o PNG dithered entra no repo.
Referencie no Markdown como `![texto](/caminho/arquivo.png)` — o tema embrulha a
imagem num `<figure>` com o texto como legenda (com `![]` vazio, sai sem
legenda).

**Capas das listas:** em `content/lists/_index.md` cada capa fica **abaixo do
nome do livro**, em coluna única (~220px, alinhada à esquerda), sem legenda:

```markdown
- Título; autor

  ![](/covers/arquivo.png)
```

O estilo fica em `.page-lists` (`assets/css/custom.css`); o
`layouts/_default/list.html` envolve o conteúdo da seção num
`<div class="page-{section}">` para escopar esse CSS.

**Exceção:** diagramas e capturas de tela com texto — o dither atrapalha a
leitura; use SVG ou PNG normal.

Depende do ImageMagick (`magick`). Utilitário para processar uma pasta de
originais de uma vez: `python3 scripts/dither.py --inbox <dir>`.

Fontes das capas: Open Library (`covers.openlibrary.org`, por id), AniList
(mangá, capa do volume 1) e Wikipedia (Take Ivy, Guwange, e o ChessSet no
xadrez); Steam (`library_600x900` para os jogos de PC, `header` nos dois sem
retrato, e a capa do Mahjong Soul para o Riichi Mahjong). Sem capa por falta de
imagem na fonte — livros: *Yodo dono no nikki*, *Riichi Book I*, *O Anel de
Giges*, *No Surrender*.


