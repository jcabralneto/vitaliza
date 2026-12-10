"""Prepara o modelo público na primeira execução e serve ambos os processos no Mac."""
import hashlib
import os
from pathlib import Path
import platform
import socket
import subprocess
import sys
import tempfile
import time
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
CACHE = Path(os.environ.get("VITALIZA_CACHE", Path.home() / "Library/Caches/Vitaliza-S10"))
MODEL = "https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/9217f5db79a29953eb74d5343926648285ec7e67/qwen2.5-0.5b-instruct-q4_k_m.gguf"
RUNTIME = "https://github.com/ggml-org/llama.cpp/releases/download/b12793/llama-b12793-bin-macos-arm64.tar.gz"


def obter(nome, url, digest):
    caminho = CACHE / nome
    def valido(p):
        h = hashlib.sha256()
        with p.open("rb") as stream:
            for parte in iter(lambda: stream.read(1024 * 1024), b""):
                h.update(parte)
        return h.hexdigest() == digest
    if caminho.is_file() and valido(caminho):
        return caminho
    with tempfile.TemporaryDirectory(dir=CACHE) as pasta:
        download = Path(pasta) / nome
        subprocess.run(["/usr/bin/curl", "--fail", "--location", "--retry", "2",
                        "--progress-bar", url, "-o", str(download)], check=True)
        if not valido(download):
            raise RuntimeError("A integridade do arquivo baixado não foi confirmada.")
        download.replace(caminho)
    return caminho


def iniciar():
    if platform.system() != "Darwin" or platform.machine() != "arm64":
        raise RuntimeError("Esta demonstração ao vivo requer um Mac com chip Apple. As mensagens gravadas estão no HTML.")
    CACHE.mkdir(exist_ok=True, parents=True)
    print("Preparando a demonstração. No primeiro uso são baixados cerca de 510 MB.", flush=True)
    modelo = obter("Qwen-Q4.gguf", MODEL, "74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db")
    arquivo = obter("llama-mac.tgz", RUNTIME, "c527e239abf288cf04469734341943ba2887b13e6cdad26be981dd3f76e1b620")
    exe = CACHE / "llama-b12793/llama-server"
    if not exe.is_file():
        subprocess.run(["/usr/bin/tar", "-xzf", str(arquivo), "-C", str(CACHE)], check=True)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        porta = sock.getsockname()[1]
    cmd = [str(exe), "--model", str(modelo), "--host", "127.0.0.1", "--port", str(porta),
           "--device", "none", "--no-op-offload", "--n-gpu-layers", "0", "--threads", "4",
           "--ctx-size", "2048", "--parallel", "1", "--alias", "vitaliza-qwen"]
    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(100):
            if proc.poll() is not None:
                raise RuntimeError("O serviço de inferência encerrou durante a partida.")
            try:
                with urlopen(f"http://127.0.0.1:{porta}/health", timeout=1) as resposta:
                    if resposta.status == 200:
                        break
            except OSError:
                time.sleep(0.2)
        else:
            raise RuntimeError("O modelo demorou para iniciar. Tente novamente.")
        env = {**os.environ, "VITALIZA_PORTA_LLM": str(porta)}
        subprocess.run([sys.executable, str(ROOT / "app.py")], env=env, check=True)
    finally:
        proc.terminate()
        proc.wait()


if __name__ == "__main__":
    iniciar()
