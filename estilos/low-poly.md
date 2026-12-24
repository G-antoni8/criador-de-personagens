# Estilo: Low poly facetado

Referência: a personagem "Artesã". Os passos gerais estão em `../COMO_CRIAR_PERSONAGEM.md`; aqui fica só o que é DESTE estilo.

## Cara do estilo

- Faces chapadas e visíveis, como placas de papel dobrado. Nada arredondado ou liso.
- Cores chapadas, bordas retas entre elas.
- Cabelo em mechas pontudas. Acessórios (óculos, chaves, engrenagens, asas) com quinas.
- Exceção: a pele do rosto fica suave (facetada parece manchada).

## Triângulos

- Alvo: ~7.000 no total (Cavalheiro 7.200; Senhor Roxo 6.982 com 9 peças).
- Pode passar para não estragar rosto e pecinhas (Artesã: 15.505 no FBX final, em 44 peças).
- Redução: corpo e cabeça separados (Artesã: corpo 3500, cabeça 2000 antes dos cortes de cor). Peças pequenas não são reduzidas.
- Na skill: `clean_topology.py` com `MODE="planar"`, `TRIS≈4500`, `ANGLE≈12`. `WIRE=True` é só conferência.

## Rosto

- Olhos realistas e redondinhos: amendoados, íris grande, pupila, brilho, cílio e pálpebras sutis. Saem pouco do rosto (~0,045 num personagem de 6 studs).
- Camadas do olho e decalques (sardas etc.) com as laterais fechadas até dentro da pele.
- Exemplo: `../scripts/exemplos/olhos.py` (medidas são da Artesã: medir de novo).
- Orelhas: o cabelo da IA costuma engolir. Se faltar, criar facetadas na frente do cabelo (`../scripts/exemplos/orelhas.py`).
- Boca: lábios por fora da pele, dentes entre eles sem sobrepor (`../scripts/exemplos/boca.py`).
- Antes de exportar: faces dos decalques viradas para FORA e sem afundar na pele (no Roblox o lado de trás não aparece; se já subiu, `DoubleSided = true`).
- Óculos na testa: inclinados para cima (~24°), como na folha.

## Toque final: facetar (depois das cores e da pintura à mão, antes do export)

Salvar uma cópia do `.blend` e rodar no Blender `../scripts/facetar_lowpoly.py` com `OBJETOS` e `ROSTO` (instruções no topo do arquivo).

- Junta triângulos vizinhos em placas maiores (ângulo 24°) sem misturar cores e deixa as faces chapadas. Cabelo, rosto e peças pequenas ficam como estão.
- Não refaz a pintura, mas as bordas podem mudar um pouco: conferir.
- NÃO alisar a malha antes (amassa as bordas e derrete o cabelo). Decimate no lugar disso dá cara de papel amassado.
- Limite conhecido: na roupa as placas ainda saem menores e irregulares que no desenho.
