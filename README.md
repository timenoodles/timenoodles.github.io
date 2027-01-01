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

## Capas das listas

`content/lists/_index.md` mostra uma grade de capas de livros e mangá. A grade
é o shortcode `{{% gallery %}}` (`layouts/shortcodes/gallery.html`, estilizado
em `assets/css/custom.css`); cada imagem é um `![título](/covers/arquivo.png)`
e vira um `<figure>` com o título embaixo. Os PNGs ficam em `static/covers/`.

As capas seguem o padrão low-tech (modelo do *Low-tech Magazine*): tons de
cinza com dither ordenado de 4 níveis, geradas com o `tools/dither.py` da wiki
pessoal (`python3 tools/dither.py <origem|URL> <destino.png>`); o original
baixado não é versionado. Fontes usadas: Open Library
(`covers.openlibrary.org`, por id), AniList (mangá, capa do volume 1) e
Wikipedia (Take Ivy).

Quatro títulos ficaram sem capa por falta de imagem na fonte: *Yodo dono no
nikki*, *Riichi Book I*, *O Anel de Giges* e *No Surrender*.

