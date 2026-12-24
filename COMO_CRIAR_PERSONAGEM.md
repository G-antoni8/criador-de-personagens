# Como criar um personagem (NPC) para o Roblox

Guia GERAL, vale para qualquer jogo e qualquer estilo. Quem for criar um personagem em outro chat: **leia este arquivo inteiro e o arquivo do estilo escolhido**.

| Assunto | Onde está |
|---|---|
| Visual, nº de triângulos, acabamento | `estilos/<estilo>.md` |
| Gerar a imagem de referência (prompt com todas as vistas) | `docs/prompt-imagem.md` |
| Erros que já cometemos (ler antes de separar partes e pintar) | `docs/armadilhas.md` |
| Importar e pintar no Roblox Studio | `docs/roblox-studio.md` |
| Personagens prontos, paletas e scripts de exemplo | `docs/exemplos.md` |

## 1. O que você precisa

- **Imagem de referência** do personagem (de preferência uma folha com várias vistas).
- **Blender 4.2+** aberto, com o conector ligado (Settings → Connectors → Blender). Desconectado = pedir à pessoa para abrir. (Código roda por `execute_blender_code`; variáveis NÃO persistem entre chamadas; não existe PIL dentro do Blender.)
- **Hunyuan3D-2 WinPortable** (variável de ambiente `HY3D_ROOT` apontando para a pasta). RTX 3060 6 GB: ~100 s com octree 380, ~500 s com 512.
- **Python com Pillow** (`grid_overlay.py` e `scripts/grade.py`). Instalação de tudo: `README.md`.
- Skill instalada `~/.claude/skills/blender-creature` (v3). **Usar a deste repositório** (`skill/`); a original do GitHub é mais simples.
- **Roblox Studio com MCP**, só se for importar.

## 2. Regras (valem sempre)

- Português, passos curtos, narrando. A pessoa pode ser iniciante. Pergunta de aprovação em parágrafo próprio no fim.
- **Separar desde o início** o que pode "grudar" cor: barba, óculos, bigode, sobrancelhas, cabelo, chapéu, objeto na mão, botões, fivelas. **Uma peça por cor.**
- O objeto da mão é peça separada. Nada de punho de manga extra.
- **Cores sem textura projetada** (textura deixa manchas e "mão impressa" no casaco).
- **Bordas retas entre cores.** Facetado cru da IA não é entregue.
- **Comparar com a referência parte por parte** (roupa, acessórios, rosto, mãos, sapatos), de perto, antes de mostrar.
- Depois de cada correção, **refazer a versão final** (o objeto que a pessoa vê no Blender) e conferir em ~6 ângulos. Não repintar o que já foi aprovado.
- **Nunca refazer por script uma área que a pessoa pintou à mão**; ajustes pequenos são feitos direto na cena.
- **Não exportar sem aprovação.** **Não subir nada ao Studio sem avisar e receber o OK.**
- Modelo rejeitado = APAGAR (não arquivar).
- Economia de tokens: preferir números (contagem de faces por material, grep) a prints; renders em grade.

## 3. Antes de começar: escolher o estilo

| Estilo | Arquivo | Situação |
|---|---|---|
| Low poly facetado | `estilos/low-poly.md` | testado |

O estilo define: aparência das faces, sombreamento, orçamento de triângulos e acabamento. Se a pessoa não disser o estilo, **perguntar**. Estilo novo = criar `estilos/<nome>.md` a partir de `estilos/_modelo.md`.

**Triângulos (só recomendação, dá para reduzir; o padrão continua sendo o que o estilo define):**
- README do repositório: menos de 5.000 para pet ou objeto.
- Se for low poly: ~7.000 no personagem inteiro.
- Limite, em qualquer estilo: nunca passar de 20.000 por peça (MeshPart).

## 4. Passo a passo

Pasta de cada personagem: `modelos/<nome>/` (referência, entrada, raw.glb, .blend, renders/, export/). Os scripts citados sem pasta são os da skill.

1. **Referência:** salvar como `folha_referencia.png` (serve para conferir cores e tirar a paleta em hex).
2. **Recortar UMA vista:** 3/4 de frente é a melhor, frente limpa é a segunda. ≥ 512 px (ampliar 2x se pequena). Nunca a folha inteira. Salvar como `entrada_3-4.png`.
3. **Gerar a forma** (em segundo plano, narrando `[1/4]..[4/4]`):
   ```
   "%HY3D_ROOT%\python_standalone\python.exe" -s <skill>/scripts/hy3d_shape.py entrada_3-4.png <nome>_raw.glb --seed 1234 --octree 512
   ```
   Saiu quebrado? Tentar seeds 7 e 42. Gera também `<nome>_raw_nobg.png`.
4. **Limpar** (`blender_cleanup.py`): `GLB, NAME, HEIGHT=6.0, TRIS=0, FLIP=False`. 6 studs, pé no chão, frente −Y. De costas → `FLIP=True`. Personagem em pé sai de lado: girar 90° em Z (`me.transform`) até a frente ficar em −Y.
5. **Checar** (`render_check.py`, `TAG="clay"`). Proporção errada → voltar ao passo 3 com outra seed (não esculpir por cima).
6. **Medir as partes** (`ortho_views.py` + `grid_overlay.py`): cabeça (frente e lado) e pés (baixo). Linhas vermelhas = 1 stud, azuis = 0,2.
7. **Separar as partes** (`project_parts.py`, formato de `skill/blender-creature/examples/voxel_bear_parts.py`): áreas grandes por COR dentro de caixas; peças pequenas por CAIXA. Trocar cor por caixa só se falhar, mostrando antes.
8. **Rosto e acessórios** (a skill só pinta o relevo; ela não cria olhos): olhos, pupilas, sobrancelhas, boca, dentes e acessórios feitos por procedimento (ver `docs/exemplos.md`). Roupa em relevo (colete, lapelas, gola) como painéis salientes.
9. **Reduzir e limpar a malha** (`clean_topology.py`): quantos triângulos e qual acabamento, o arquivo do estilo diz. Peças grandes e lisas reduzem mais, rosto pouco. Cortar por planos ANTES de classificar as cores (`docs/armadilhas.md`).
10. **Conferir:** ~6 ângulos (3/4, frente, costas, lado, cabeça, pés) com `scripts/senhor_roxo/sr_render.py`, juntados por `scripts/grade.py <pasta> <tag> <nomes...>`. Mostrar, corrigir, repetir até a pessoa dizer "está pronto".
11. **Acabamento do estilo** (se o estilo tiver).
12. **Exportar** (`export_parts_fbx.py`, `NAME`, `OUT`): uma malha por material, origem no centro do chão, 6 studs, frente −Y. Salvar o `.blend` com `save_as_mainfile(copy=True)` e entregar a paleta em hex.
13. **Roblox Studio** (se pedir): `docs/roblox-studio.md`.

## 5. Pedido pronto para um chat novo

> Crie o personagem <nome> no estilo <estilo>, seguindo `COMO_CRIAR_PERSONAGEM.md`. A folha de referência vai em anexo.
