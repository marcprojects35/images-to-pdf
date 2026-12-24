#!/usr/bin/env python3
"""Junta imagens (JPG/PNG/WebP) num único PDF, uma página por imagem.

Uso:
    python images_to_pdf.py foto1.jpg foto2.png -o documento.pdf
    python images_to_pdf.py ./documentos -o documento.pdf
    python images_to_pdf.py ./documentos -o documento.pdf --force
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from PIL import Image, ImageOps

EXTENSOES = {".jpg", ".jpeg", ".png", ".webp"}


def chave_natural(caminho: Path) -> list:
    """Ordenação natural: foto2 vem antes de foto10."""
    partes = re.split(r"(\d+)", caminho.name.lower())
    return [int(p) if p.isdigit() else p for p in partes]


def coletar(entradas: list[Path]) -> list[Path]:
    """Expande arquivos e pastas numa lista ordenada de imagens."""
    imagens: list[Path] = []
    for entrada in entradas:
        if entrada.is_dir():
            imagens.extend(
                p for p in entrada.iterdir()
                if p.is_file() and p.suffix.lower() in EXTENSOES
            )
        elif entrada.is_file() and entrada.suffix.lower() in EXTENSOES:
            imagens.append(entrada)
        else:
            raise FileNotFoundError(f"não é imagem suportada: {entrada}")
    if not imagens:
        raise ValueError("nenhuma imagem encontrada nas entradas")
    return sorted(imagens, key=chave_natural)


def preparar(caminho: Path) -> Image.Image:
    """Abre a imagem pronta pra virar página: EXIF aplicado, fundo branco."""
    with Image.open(caminho) as img:
        img = ImageOps.exif_transpose(img)
        if img.mode in ("RGBA", "LA", "P"):
            img = img.convert("RGBA")
            fundo = Image.new("RGB", img.size, (255, 255, 255))
            fundo.paste(img, mask=img.split()[-1])
            return fundo
        return img.convert("RGB")


def juntar(imagens: list[Path], saida: Path, force: bool = False) -> Path:
    if saida.exists() and not force:
        raise FileExistsError(
            f"{saida} já existe; use --force se você quer sobrescrever"
        )
    paginas = [preparar(p) for p in imagens]
    primeira, resto = paginas[0], paginas[1:]
    primeira.save(saida, "PDF", save_all=True, append_images=resto)
    return saida


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Junta imagens JPG/PNG/WebP num PDF único."
    )
    parser.add_argument("entradas", nargs="+", type=Path,
                        help="imagens ou uma pasta com imagens")
    parser.add_argument("-o", "--saida", type=Path, default=Path("documento.pdf"),
                        help="arquivo PDF de saída (padrão: documento.pdf)")
    parser.add_argument("--force", action="store_true",
                        help="sobrescreve a saída se ela já existir")
    args = parser.parse_args(argv)
    try:
        imagens = coletar(args.entradas)
        juntar(imagens, args.saida, force=args.force)
    except (FileNotFoundError, FileExistsError, ValueError) as erro:
        print(f"erro: {erro}", file=sys.stderr)
        return 1
    print(f"{len(imagens)} imagem(ns) -> {args.saida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
