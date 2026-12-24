# Criador de personagens 3D para Roblox (com Claude)

Você manda a imagem de um personagem; o Claude gera o modelo 3D no Blender, separa em peças coloridas e entrega o FBX para o Roblox Studio.

**Como funciona:** o Hunyuan3D-2 (IA que roda no seu computador) cria a forma básica; o Claude limpa, separa as peças, arruma a malha e exporta um FBX. Créditos no fim da página.

## O que precisa

- Windows e placa de vídeo NVIDIA.
- Conta Claude com acesso ao [Claude Code](https://claude.com/claude-code).

## Configuração testada

| Item | Versão que funciona |
|---|---|
| Placa de vídeo | RTX 3060 Laptop |
| Blender | 5.3 |
| Python | 3.12 |
| uv | 0.14.0 |
| mcp-for-blender | 2.7.0 |
| Hunyuan3D-2 WinPortable | v3.3 (PyTorch 2.7.1, CUDA 12.8) |
| Modelo de IA | Hunyuan3D-2mini (mini-turbo) |

## Instalação

**Jeito fácil:** instale o [Claude Code](https://claude.com/claude-code), abra-o numa pasta vazia e cole:

> Instale o que está neste repositório no meu computador, seguindo o README: https://github.com/G-antoni8/criador-de-personagens

O Claude baixa o repositório, confere o que você já tem e pede seu OK antes de baixar ou instalar. Alguns cliques continuam sendo seus.

**Para o Claude, quando pedirem para instalar a partir do link:** baixe o repositório para a pasta atual (`git clone`; sem Git, use o Download ZIP), leia o `CLAUDE.md` baixado e siga a seção "Instalação" dele. No fim, diga à pessoa para abrir essa pasta no Claude Code para criar os personagens.

**Jeito manual:**

### 1. Programas
- [Blender](https://www.blender.org/download/) 4.2 ou mais novo
- [Python](https://www.python.org/downloads/)
- [Git](https://git-scm.com/download/win)
- [7-Zip](https://www.7-zip.org/)
- [Roblox Studio](https://create.roblox.com/) (só para importar o modelo)

No PowerShell:

```powershell
winget install --id=astral-sh.uv -e
```
```powershell
py -m pip install pillow
```

### 2. Baixar este repositório
Botão **Code → Download ZIP** (ou `git clone`). Guarde numa pasta fácil, como `Documentos\personagens`.

### 3. Instalar a skill
No PowerShell, dentro da pasta do repositório:

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills"
```
```powershell
Copy-Item -Recurse -Force ".\skill\blender-creature" "$HOME\.claude\skills\"
```

### 4. Hunyuan3D-2 (transforma a imagem em 3D)
Projeto oficial: [Tencent/Hunyuan3D-2](https://github.com/Tencent/Hunyuan3D-2). **Não instale o oficial**: a skill precisa do pacote pronto para Windows, [Hunyuan3D-2 WinPortable](https://github.com/YanWenKun/Hunyuan3D-2-WinPortable), versão [v3.3](https://github.com/YanWenKun/Hunyuan3D-2-WinPortable/releases/tag/v3.3).

1. Baixe os dois arquivos para a mesma pasta: [parte 1](https://github.com/YanWenKun/Hunyuan3D-2-WinPortable/releases/download/v3.3/Hunyuan3D2_WinPortable.7z.001) e [parte 2](https://github.com/YanWenKun/Hunyuan3D-2-WinPortable/releases/download/v3.3/Hunyuan3D2_WinPortable.7z.002).
2. Abra o `.001` com o 7-Zip e extraia de modo que a pasta fique em `C:\AI\Hunyuan3D2_WinPortable`.
3. Diga ao sistema onde ele está e **reinicie o Claude** depois:

```powershell
setx HY3D_ROOT "C:\AI\Hunyuan3D2_WinPortable"
```

4. Baixe o modelo de IA (dentro da pasta deste repositório):

```powershell
& "C:\AI\Hunyuan3D2_WinPortable\python_standalone\python.exe" -s scripts\baixar_pesos.py "C:\AI\Hunyuan3D2_WinPortable"
```

Leia a licença do [Hunyuan3D-2mini](https://huggingface.co/tencent/Hunyuan3D-2mini) antes de usar em jogo que ganha dinheiro.

### 5. Ligar o Claude ao Blender
Projeto: [mcp-for-blender](https://github.com/ahujasid/mcp-for-blender). Com o Blender fechado:

```powershell
uvx mcp-for-blender setup
```

Este repositório já traz o arquivo `.mcp.json` com a ligação ao Blender e ao Roblox Studio. Ao abrir a pasta no Claude Code, aceite quando ele perguntar.

Feche o Claude por completo (inclusive na bandeja do relógio) e abra de novo. No Blender: tecla **N** → aba **MCP for Blender** → **Connect to Claude**.

### 6. Ligar o Claude ao Roblox Studio (opcional)
No Studio: Assistant → **…** → Manage MCP Servers → **Enable Studio as MCP server**, depois em Quick connect ative o Claude. Guia: [Roblox MCP](https://create.roblox.com/docs/studio/mcp).

## Como usar

**Não tem a imagem?** Peça ao Claude: *"Quero o prompt para criar a imagem"*. Ele pergunta se é personagem ou objeto e manda o prompt com todos os ângulos ([ver os prompts](docs/prompt-imagem.md)).

1. Prepare uma **folha de referência**: o personagem de frente, lado, costas e 3/4, com a paleta de cores, funciona melhor.
2. Abra o Blender e conecte.
3. Abra a pasta do repositório no Claude Code, anexe a folha e peça:

> Crie o personagem <nome> no estilo low poly, seguindo COMO_CRIAR_PERSONAGEM.md. Separe em peças por cor e me mostre renders de conferência antes de exportar.

Também dá para chamar a skill direto com `/blender-creature`.

## Arquivos

| Arquivo | O que tem |
|---|---|
| `COMO_CRIAR_PERSONAGEM.md` | o passo a passo |
| `estilos/` | low poly e molde para estilo novo |
| `docs/` | erros a evitar, Roblox Studio, exemplos |
| `scripts/` | ferramentas e exemplos |
| `skill/` | a skill do Claude |

## Segurança

- São scripts simples em Python e Luau. Pode pedir ao Claude para explicar antes de rodar.
- A skill trabalha só na coleção `COL_<Nome>` e não mexe no resto da cena do Blender.
- A geração 3D roda no seu computador.

## Perguntas comuns

- **Funciona em Mac ou Linux?** Este tutorial é para Windows: o pacote do Hunyuan só existe para ele.
- **Precisa de placa NVIDIA?** Sim, para a parte da IA.
- **Dá para animar o personagem?** O processo gera modelos parados. Para quem vai fazer esqueleto, a skill tem o modo `quad` (`clean_topology.py`); confira as peças pequenas depois. Não testamos.
- **Posso usar no meu jogo?** A skill é MIT. O modelo Hunyuan tem licença própria: leia antes de ganhar dinheiro com o jogo.

## Créditos

- **Skill e método originais:** UIverse, no repositório [claude-roblox-blender-skill-uiverse](https://github.com/VynoxGames/claude-roblox-blender-skill-uiverse), licença MIT (cópia em `skill/LICENSE`). [Vídeo](https://youtu.be/GpquhIgPq0g) · [Discord](https://discord.com/invite/FtJFz6UGQX)
- **Geração 3D:** [Hunyuan3D-2](https://github.com/Tencent/Hunyuan3D-2), da Tencent (Tencent Hunyuan Community License).
- **Pacote para Windows:** [YanWenKun](https://github.com/YanWenKun/Hunyuan3D-2-WinPortable).
- **Ligação Claude e Blender:** [mcp-for-blender](https://github.com/ahujasid/mcp-for-blender), de ahujasid.
- **Modelagem:** [Blender](https://www.blender.org).
- **Guia em português, estilos e melhorias:** [G-antoni8](https://github.com/G-antoni8), feito com o Claude.
