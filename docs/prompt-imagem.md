# Prompt para gerar a imagem de referência (todas as vistas)

## Como funciona

Peça ao Claude: **"Quero o prompt para criar a imagem"**.

**Para o Claude:**
1. Perguntar: **"É personagem ou objeto?"** (se o pedido já disser, não perguntar).
2. Mandar o prompt básico correspondente, num bloco para copiar.
3. Se a pessoa já descreveu o que quer, preencher os `[ ]` em inglês; se não, deixar os `[ ]` e oferecer ajuda para preencher (o que é, partes e cores, detalhes e de que lado).
4. O estilo já vem em low poly. Outro estilo: trocar só o texto depois de "Style:".

## Personagem

```
Reference sheet of [WHO + clothes, colors and accessories]. Style: low-poly faceted 3D, chunky toy-like proportions, flat colors with a subtle gradient per face.

One wide image, plain white background, the SAME character in 6 views, side by side:
front, back, left side, right side, front three-quarter, and a head close-up.

A-pose, arms away from the body, legs slightly apart. Same size, same colors and same details in every view, feet on the same line. No perspective, even lighting, no shadows, no text, nothing cropped.
```

## Objeto

```
Reference sheet of [WHAT + shape, colors and details]. Style: low-poly faceted 3D, chunky toy-like proportions, flat colors with a subtle gradient per face.

One wide image, plain white background, the SAME object in 5 views, side by side:
front, back, side, top, and front three-quarter.

Same size, same colors and same details in every view. No perspective, even lighting, no shadows, no text, nothing cropped.
```

## Para que serve cada vista

| Vista | Serve para |
|---|---|
| 3/4 de frente | gerar a forma do modelo |
| Frente e costas | largura, cores e detalhes dos dois lados |
| Lados | profundidade e perfil |
| Rosto de perto (personagem) | olhos, boca e acessórios |
| Cima (objeto) | posição dos detalhes vistos de cima |

Antes de usar a imagem, conferir se todas as vistas são o mesmo modelo. Se uma sair diferente, pedir de novo dizendo qual vista errou.
