"""Importa ofertas de entrada/ofertas.csv. Serve para Shein, Amazon e qualquer loja sem API.
Colunas: loja,id_loja,titulo,categoria,preco,preco_original,nota,imagem,url,link_afiliado(opcional)
"""
import csv
from motor import config
from motor.filtros import calcular_desconto
from motor.coletores.base import Coletor


def _num(v):
    v = (v or "").strip().replace("R$", "").replace(" ", "")
    if not v:
        return None
    if "," in v:
        v = v.replace(".", "").replace(",", ".")
    return float(v)


class ManualCSV(Coletor):
    loja = "manual"

    def __init__(self, caminho=None, prefixo=""):
        self.caminho = caminho or config.ENTRADA_CSV
        self.prefixo = prefixo

    def coletar(self):
        if not self.caminho.exists():
            return []
        out = []
        with open(self.caminho, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                preco, orig = _num(r.get("preco")), _num(r.get("preco_original"))
                if not preco or not r.get("url"):
                    continue
                img = (r.get("imagem") or "").strip()
                if not img and self.prefixo:  # foto local: entrada/imagens-demo/<id>.jpg|png|webp
                    for ext in ("jpg", "jpeg", "png", "webp"):
                        if (self.caminho.parent / "imagens-demo" / f"{r['id_loja'].strip()}.{ext}").exists():
                            img = f"/img/{self.prefixo}{r['id_loja'].strip()}.{ext}"
                            break
                out.append({
                    "loja": r["loja"].strip().lower(),
                    "id_loja": self.prefixo + (r.get("id_loja") or r["url"]).strip(),
                    "titulo": r["titulo"].strip(),
                    "categoria": (r.get("categoria") or "").strip(),
                    "preco": preco, "preco_original": orig,
                    "desconto": calcular_desconto(preco, orig),
                    "nota": _num(r.get("nota")),
                    "imagem": img,
                    "url": r["url"].strip(),
                    "link_afiliado": (r.get("link_afiliado") or "").strip(),
                })
        return out
