"""Pipeline: coleta -> link afiliado -> filtro -> banco.
Uso: python -m motor.main [--demo]"""
import sys
from motor.db import database as db
from motor.links import afiliado
from motor.filtros import aprovada
from motor.coletores.shopee import Shopee
from motor.coletores.manual_csv import ManualCSV
from motor.coletores.demo import Demo


def rodar(demo=False):
    coletores = [Demo()] if demo else [Shopee(), ManualCSV()]
    con = db.conectar()
    vistos = salvos = 0
    for c in coletores:
        for o in c.coletar():
            vistos += 1
            if not o.get("link_afiliado"):
                o["link_afiliado"] = afiliado.gerar(o["loja"], o["url"])
            melhor = db.melhor_preco_historico(con, o["loja"], o["id_loja"])
            if aprovada(o, melhor):
                db.salvar(con, o)
                salvos += 1
    print(f"Coletadas: {vistos} | Aprovadas e salvas: {salvos}")


if __name__ == "__main__":
    rodar(demo="--demo" in sys.argv)
