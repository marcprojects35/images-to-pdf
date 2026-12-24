# images-to-pdf

Você tem dez fotos de um documento no celular e precisa enviar **um** PDF.
Subir suas imagens num site conversor resolve, mas entrega seu documento pra
um terceiro e ainda embaralha a ordem das páginas. Esta ferramenta faz o
trabalho localmente, em segundos.

## Uso

```bash
pip install -r requirements.txt

# arquivos avulsos
python images_to_pdf.py frente.jpg verso.jpg -o documento.pdf

# ou uma pasta inteira
python images_to_pdf.py ./documentos -o documento.pdf

# sobrescrever uma saída existente exige intenção explícita
python images_to_pdf.py ./documentos -o documento.pdf --force
```

Aceita JPG, PNG e WebP. Uma imagem por página, na ordem natural dos nomes:
`foto2` vem antes de `foto10`, como você espera — não na ordem alfabética
crua que a maioria dos scripts usa.

## Decisões técnicas

- **Ordenação natural.** Ordenar por nome com `sorted()` coloca `foto10`
  antes de `foto2` e seu documento sai fora de ordem sem nenhum erro visível.
  A chave de ordenação quebra o nome em trechos de texto e número e compara
  número como número.
- **Orientação EXIF aplicada.** Foto de celular guarda a rotação nos
  metadados, não nos pixels. Sem `exif_transpose`, metade das suas páginas
  sai deitada no PDF.
- **Transparência sobre fundo branco.** PDF de imagem não tem canal alfa
  aqui: um PNG transparente colado direto viraria fundo preto. A composição
  sobre branco é o comportamento que você espera de um documento.
- **Não sobrescreve sem `--force`.** Se a saída já existe, a ferramenta para
  e avisa. Perder um PDF pronto por um comando repetido é um erro bobo que
  custa caro.

## Trade-off

O Pillow reencoda cada imagem ao gerar o PDF: simples, portátil e sem
dependência de sistema, em troca de um arquivo um pouco maior do que uma
solução que embute o JPEG original sem recomprimir. Para documento e
anexo, a simplicidade ganha. Se o seu caso é arquivamento fotográfico sem
perda, você quer outra ferramenta.

## Testes

```bash
python -m pytest test_images_to_pdf.py
```

Cobrem a junção em PDF com número de páginas, a ordenação natural, a
transparência sobre fundo branco e a proteção contra sobrescrita.
