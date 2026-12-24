"""Baixa o modelo de IA para dentro da pasta do Hunyuan.
Uso: <HY3D>\\python_standalone\\python.exe -s baixar_pesos.py <pasta do HY3D>"""
import os, sys
raiz = sys.argv[1] if len(sys.argv) > 1 else os.environ["HY3D_ROOT"]
os.environ["HF_HUB_CACHE"] = os.path.join(raiz, "HuggingFaceHub")
from huggingface_hub import snapshot_download
pasta = snapshot_download("tencent/Hunyuan3D-2mini",
                          allow_patterns=["hunyuan3d-dit-v2-mini-turbo/*", "hunyuan3d-vae-v2-mini-turbo/*", "*.md"])
print("OK", pasta)
