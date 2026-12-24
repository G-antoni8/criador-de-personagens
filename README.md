# Criador de personagens 3D para Roblox (com Claude)

Você manda a imagem de um personagem; o Claude gera o modelo 3D no Blender, separa em peças coloridas e entrega o FBX para o Roblox Studio.

Baseado em [VynoxGames/claude-roblox-blender-skill-uiverse](https://github.com/VynoxGames/claude-roblox-blender-skill-uiverse) (licença MIT, em `skill/LICENSE`), com melhorias: peças por cor, rosto por procedimento, estilos e lista de erros a evitar.

## O que precisa

- Windows e placa de vídeo NVIDIA (testado com RTX 3060 6 GB). O Hunyuan pede 24 GB de RAM.
- Conta Claude com acesso ao [Claude Code](https://claude.com/claude-code).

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
Projeto: [YanWenKun/Hunyuan3D-2-WinPortable](https://github.com/YanWenKun/Hunyuan3D-2-WinPortable). Baixe **os dois arquivos** (.001 e .002) de uma das versões:

| Placa | Parte 1 | Parte 2 |
|---|---|---|
| RTX 20 a 50 | [cu129 .001](https://github.com/YanWenKun/Hunyuan3D-2-WinPortable/releases/download/v4-cu129/Hunyuan3D2_WinPortable_cu129.7z.001) | [cu129 .002](https://github.com/YanWenKun/Hunyuan3D-2-WinPortable/releases/download/v4-cu129/Hunyuan3D2_WinPortable_cu129.7z.002) |
| GTX 900/10 | [cu126 .001](https://github.com/YanWenKun/Hunyuan3D-2-WinPortable/releases/download/v4-cu126/Hunyuan3D2_WinPortable_cu126.7z.001) | [cu126 .002](https://github.com/YanWenKun/Hunyuan3D-2-WinPortable/releases/download/v4-cu126/Hunyuan3D2_WinPortable_cu126.7z.002) |

1. Abra o `.001` com o 7-Zip e extraia para um caminho curto, ex.: `C:\AI\Hunyuan3D2_WinPortable`.
2. Rode `UPDATE.bat` e depois `RUN.bat` uma vez.
3. Diga ao sistema onde ele está (ajuste o caminho se for outro):

```powershell
setx HY3D_ROOT "C:\AI\Hunyuan3D2_WinPortable"
```

O modelo usado, [Hunyuan3D-2mini](https://huggingface.co/tencent/Hunyuan3D-2mini), deve ser baixado sozinho na primeira geração. Leia a licença dele antes de usar em jogo que ganha dinheiro.

### 5. Ligar o Claude ao Blender
Projeto: [mcp-for-blender](https://github.com/ahujasid/mcp-for-blender). Com o Blender fechado:

```powershell
uvx mcp-for-blender setup
```

Feche o Claude por completo (inclusive na bandeja do relógio) e abra de novo. No Blender: tecla **N** → aba **MCP for Blender** → **Connect to Claude**.

### 6. Ligar o Claude ao Roblox Studio (opcional)
No Studio: Assistant → **…** → Manage MCP Servers → **Enable Studio as MCP server**, depois em Quick connect ative o Claude. Guia: [Roblox MCP](https://create.roblox.com/docs/studio/mcp).

## Como usar

1. Abra o Blender e conecte.
2. Abra a pasta do repositório no Claude Code.
3. Anexe a imagem do personagem e peça:

> Crie o personagem <nome> no estilo low poly, seguindo COMO_CRIAR_PERSONAGEM.md.

## Arquivos

| Arquivo | O que tem |
|---|---|
| `COMO_CRIAR_PERSONAGEM.md` | o passo a passo |
| `estilos/` | low poly e molde para estilo novo |
| `docs/` | erros a evitar, Roblox Studio, exemplos |
| `scripts/` | ferramentas e exemplos |
| `skill/` | a skill do Claude |
