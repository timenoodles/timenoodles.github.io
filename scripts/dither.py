#!/usr/bin/env python3
"""Comprime uma imagem no estilo Low-tech Magazine.

Converte para tons de cinza com dither ordenado (4 níveis), redimensiona e
remove metadados — PNG indexado, leve. É o padrão de imagem do blog; ver a
seção "Imagens" no `README.md`.

Uso:
    python3 scripts/dither.py <origem|URL> static/<destino>.png [--largura 400]
    python3 scripts/dither.py --inbox <dir> [--largura 400]

No modo `--inbox`, ditheriza todas as imagens de `<dir>` ao lado de cada
original, como `<nome>.png`; um original que já seja `.png` vira
`<nome>-dithered.png` para não se sobrescrever. O original baixado nunca é
versionado.

Depende do ImageMagick (`magick`), não do Pillow.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

NIVEIS = "o8x8,4"  # dither ordenado 8x8, 4 níveis de cinza
EXTENSOES = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".tif", ".tiff", ".bmp"}


# alguns CDNs (ex.: AniList) recusam o User-Agent padrão do urllib com 403
UA = "Mozilla/5.0 (compatible; blog-dither/1.0)"


def baixar(url: str, destino: Path) -> None:
    pedido = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(pedido) as resposta, destino.open("wb") as saida:
        shutil.copyfileobj(resposta, saida)


def dither(origem: Path, destino: Path, largura: int = 400) -> None:
    if shutil.which("magick") is None:
        raise SystemExit("ImageMagick não encontrado (instale o pacote 'imagemagick')")
    comando = ["magick", str(origem), "-resize", f"{largura}x", "-colorspace", "Gray",
               "-ordered-dither", NIVEIS, "-strip", str(destino)]
    subprocess.run(comando, check=True)


def imagens(diretorio: Path) -> list[Path]:
    return sorted(p for p in diretorio.iterdir()
                  if p.is_file() and p.suffix.lower() in EXTENSOES)


def destino_de(origem: Path) -> Path:
    """`<nome>.png`; se o original já é `.png`, `<nome>-dithered.png`."""
    destino = origem.with_suffix(".png")
    return destino if destino != origem else origem.with_name(origem.stem + "-dithered.png")


def dither_inbox(diretorio: Path, largura: int = 400) -> int:
    arquivos = imagens(diretorio)
    if not arquivos:
        print(f"nenhuma imagem em {diretorio}")
        return 0
    for origem in arquivos:
        destino = destino_de(origem)
        dither(origem, destino, largura)
        print(f"{destino}: {destino.stat().st_size} bytes")
    return len(arquivos)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origem", nargs="?", help="arquivo local ou URL http(s)")
    parser.add_argument("destino", nargs="?", type=Path, help="PNG de saída")
    parser.add_argument("--inbox", type=Path, metavar="DIR",
                        help="ditheriza todas as imagens de DIR")
    parser.add_argument("--largura", type=int, default=400)
    args = parser.parse_args(argv)

    if args.inbox is not None:
        if not args.inbox.is_dir():
            print(f"erro: {args.inbox} não é um diretório", file=sys.stderr)
            return 1
        dither_inbox(args.inbox, args.largura)
        return 0

    if args.origem is None or args.destino is None:
        parser.error("informe <origem> e <destino>, ou use --inbox DIR")

    with tempfile.TemporaryDirectory() as tmp:
        if args.origem.startswith(("http://", "https://")):
            # preserva a extensão da URL: o ImageMagick às vezes precisa dela
            sufixo = Path(urllib.parse.urlsplit(args.origem).path).suffix
            origem = Path(tmp) / f"origem{sufixo}"
            baixar(args.origem, origem)
        else:
            origem = Path(args.origem)
            if not origem.is_file():
                print(f"erro: {origem} não encontrado", file=sys.stderr)
                return 1
        args.destino.parent.mkdir(parents=True, exist_ok=True)
        dither(origem, args.destino, args.largura)

    print(f"{args.destino}: {args.destino.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
