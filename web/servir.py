"""Sobe o site e mostra o endereço de acesso.

Uso, na raiz do repositório:
    python web/servir.py
"""

import functools
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PORTA = 8765
RAIZ = Path(__file__).resolve().parents[1]


def main():
    porta = int(sys.argv[1]) if len(sys.argv) > 1 else PORTA
    endereco = f"http://127.0.0.1:{porta}/web/index.html"
    handler = functools.partial(SimpleHTTPRequestHandler, directory=str(RAIZ))
    try:
        servidor = ThreadingHTTPServer(("127.0.0.1", porta), handler)
    except OSError:
        print(f"A porta {porta} já está em uso. Feche o outro servidor ou escolha outra porta:", flush=True)
        print(f"    python web/servir.py {porta + 1}", flush=True)
        sys.exit(1)

    print("Site disponível em", flush=True)
    print(f"    {endereco}", flush=True)
    print("Encerre com Ctrl+C.", flush=True)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")
    finally:
        servidor.server_close()


if __name__ == "__main__":
    main()
