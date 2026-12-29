"""Gera mensagens prontas para colar no grupo/canal do WhatsApp.
Uso: python -m social.whatsapp.mensagem [quantidade]  (marca como publicadas ao final)"""
import sys
from motor.db import database as db

EMOJI = {"skincare": "🧴", "maquiagem": "💄", "cabelo": "💇‍♀️", "moda": "👗", "bolsas": "👜", "perfume feminino": "🌸"}
LOJA = {"shopee": "Shopee", "mercadolivre": "Mercado Livre", "shein": "Shein", "amazon": "Amazon"}


def brl(v):
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def montar(o):
    e = EMOJI.get(o["categoria"], "✨")
    linhas = [f"{e} *{o['titulo']}*", ""]
    if o["preco_original"]:
        linhas.append(f"❌ ~{brl(o['preco_original'])}~")
    linhas.append(f"✅ *{brl(o['preco'])}* ({o['desconto']:.0f}% OFF)")
    linhas.append(f"🛍️ {LOJA.get(o['loja'], o['loja'])}")
    linhas += ["", f"👉 {o['link_afiliado'] or o['url']}", "", "_Preço pode variar. Link de afiliado._"]
    return "\n".join(linhas)


def main(qtd=5):
    sys.stdout.reconfigure(encoding="utf-8")
    con = db.conectar()
    linhas = con.execute("SELECT * FROM ofertas WHERE publicado_whatsapp=0 ORDER BY desconto DESC LIMIT ?", (qtd,)).fetchall()
    for o in linhas:
        print(montar(dict(o)))
        print("\n" + "-" * 30 + "\n")
        con.execute("UPDATE ofertas SET publicado_whatsapp=1 WHERE id=?", (o["id"],))
    con.commit()
    if not linhas:
        print("Nada novo para publicar.")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 5)
