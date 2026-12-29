"""Pipeline: coleta -> link afiliado -> filtro -> banco.
Uso: python -m motor.main [--demo]"""
import sys
from motor.db import database as db
from motor.links import afiliado
from motor.filtros import aprovada
from motor.coletores.shopee import Shopee
from motor.coletores.shopee_feed import ShopeeFeed
from motor.coletores.manual_csv import ManualCSV
from motor.coletores.demo import Demo
from motor import config


def rodar(demo=False):
    coletores = [Demo()] if demo else [ShopeeFeed(), Shopee(), ManualCSV()]
    con = db.conectar()
    if config.MODO_DEMO and not demo:
        coletores.append(ManualCSV(config.RAIZ / "entrada" / "demo.csv", prefixo="demo-"))
    elif not demo:  # saiu do modo demo: remove ofertas de exemplo do banco
        con.execute("DELETE FROM ofertas WHERE id_loja LIKE 'demo-%'")
        con.execute("DELETE FROM historico_preco WHERE id_loja LIKE 'demo-%'")
        con.commit()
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
    if not demo:  # remove ofertas da Shopee antigas, sem o ID de afiliado
        con.execute("DELETE FROM ofertas WHERE loja='shopee' AND link_afiliado LIKE '%an_redir%' AND link_afiliado NOT LIKE '%affiliate_id=%'")
        con.commit()
    if not demo:  # remove ofertas que sumiram das fontes ha mais de 3 dias
        con.execute("DELETE FROM ofertas WHERE atualizado_em < datetime('now','-3 days')")
        con.commit()
    print(f"Coletadas: {vistos} | Aprovadas e salvas: {salvos}")


if __name__ == "__main__":
    rodar(demo="--demo" in sys.argv)
