# O que aprendemos errando

## Cores limpas (técnica principal)
1. Decimar PRIMEIRO (cabeça mais densa com vertex group: `invert_vertex_group=True, vertex_group_factor=10`), depois **cortar por planos** (`bmesh.ops.bisect_plane`; `scripts/senhor_roxo/sr_cut3.py`, lista `PLANOS`) e SÓ ENTÃO classificar as faces por centro, normais e componentes conectados (`sr_class3.py`).
2. Fechar com `dissolve_limit(angle ~6°, delimit={"MATERIAL"})`. Pipeline completo: `sr_low3.py` (`ALVO`, `W_CAB`, `ANG`).
3. **Pernas** = componentes conectados na faixa de altura (`|x|<1`, chegando perto do chão). **Botas** = `z` baixo. **Mãos** = `|x|` grande numa faixa de altura.
4. **Peças separadas** = casca duplicada das faces de uma cor, deslocada pelas normais; faces novas precisam de `material_index=0`.

## Armadilhas
- `mesh.materials.clear()` **ZERA** os `material_index`. Não limpar materiais para "remapear".
- `bpy.ops.object.join` já junta slots repetidos: juntar SEM `materials.clear()`.
- Nomes `.001` no FBX = sobraram objetos com o mesmo nome. Limpar e reexportar.
- Regra de cor sem limite pinta o que não deve (nariz, testa, peito): sempre teto/piso de `z`, limite de `y` e excluir o nariz. Gola atrás da orelha não pode virar barba.
- Bigode: só o bigode, não o rosto em volta. Olhar de baixo para cima: a cor do casaco não pode vazar.
- Não inventar peça que a referência não pede (ex.: camisa sob o queixo virou faixa feia).
- Óculos já esculpidos: achatar o relevo (não só pintar) e então criar o aro procedural. Nunca ficar com dois.
- **Objeto na mão:** apagar o que a IA fez junto da mão e refazer como peça separada atravessando o punho. Fragmentos no casaco voltam para a cor do casaco.
- Objeto GRANDE grudado na mão/perna: não recortar (deixa furos). Espelhar a outra mão/perna. Melhor gerar sem o objeto na imagem de entrada.
- Olhos: elipsoides sobre a superfície achada por raio (`surf`), pupila levemente à frente.
- Junções: cabelo/pele puxados para dentro da aba do chapéu; peças de metal não podem ficar enterradas.
- Imagem de entrada ampliada 2x melhora detalhes; octree 512 é melhor para quinas.
