import sys
from pathlib import Path

import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from images_to_pdf import coletar, juntar, preparar  # noqa: E402


def criar(caminho: Path, cor=(200, 30, 30), tamanho=(120, 80), modo="RGB"):
    Image.new(modo, tamanho, cor).save(caminho)
    return caminho


def paginas(pdf: Path) -> int:
    return pdf.read_bytes().count(b"/Type /Page") - pdf.read_bytes().count(b"/Type /Pages")


def test_junta_varias_imagens_num_pdf(tmp_path):
    a = criar(tmp_path / "foto1.jpg")
    b = criar(tmp_path / "foto2.png", cor=(30, 200, 30))
    saida = juntar([a, b], tmp_path / "doc.pdf")
    assert saida.read_bytes().startswith(b"%PDF")
    assert paginas(saida) == 2


def test_ordenacao_natural_foto2_antes_de_foto10(tmp_path):
    for nome in ("foto10.jpg", "foto2.jpg", "foto1.jpg"):
        criar(tmp_path / nome)
    nomes = [p.name for p in coletar([tmp_path])]
    assert nomes == ["foto1.jpg", "foto2.jpg", "foto10.jpg"]


def test_transparencia_vira_fundo_branco(tmp_path):
    png = criar(tmp_path / "logo.png", cor=(255, 0, 0, 0), modo="RGBA")
    pagina = preparar(png)
    assert pagina.mode == "RGB"
    assert pagina.getpixel((0, 0)) == (255, 255, 255)


def test_nao_sobrescreve_sem_force(tmp_path):
    a = criar(tmp_path / "foto1.jpg")
    saida = juntar([a], tmp_path / "doc.pdf")
    with pytest.raises(FileExistsError):
        juntar([a], saida)
    juntar([a], saida, force=True)  # com --force, sobrescreve
