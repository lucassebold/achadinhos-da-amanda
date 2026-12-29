import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def _carregar_env():
    arq = RAIZ / ".env"
    if arq.exists():
        for linha in arq.read_text(encoding="utf-8").splitlines():
            linha = linha.strip()
            if linha and not linha.startswith("#") and "=" in linha:
                k, v = linha.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


_carregar_env()


def get(chave, padrao=""):
    return os.environ.get(chave) or padrao


DB_PATH = RAIZ / "dados" / "ofertas.db"
ENTRADA_CSV = RAIZ / "entrada" / "ofertas.csv"
MIN_DESCONTO = float(get("MIN_DESCONTO", "20"))
MIN_NOTA = float(get("MIN_NOTA", "4.5"))
MODO_DEMO = (RAIZ / "entrada" / "MODO_DEMO").exists()
MODO_PRIVADO = (RAIZ / "entrada" / "PRIVADO").exists()  # site no ar mas escondido do Google
