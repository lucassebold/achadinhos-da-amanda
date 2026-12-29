"""Gera mensagens de WhatsApp com tom humano.
Ganchos por categoria (variados) + opcionalmente 1 frase unica gerada por IA (ANTHROPIC_API_KEY).
Uso: python -m social.whatsapp.mensagem [quantidade]"""
import json, sys, urllib.request, zlib
from motor import config
from motor.db import database as db

LOJA = {"shopee": "Shopee", "mercadolivre": "Mercado Livre", "shein": "Shein", "amazon": "Amazon"}

GANCHOS = {
    "moda": ["Conjuntinho maravilhoso pra esse verão 😎", "Look lindo e baratinho pra arrasar 💃", "Esse aqui é a cara do verão ☀️",
             "Achei e já lembrei de vocês 😍", "Pra montar aquele look sem gastar muito 👗", "Peça linda demais, olha esse preço 🔥"],
    "bolsas": ["Bolsa linda pra completar o look 👜", "Essa bolsa é um charme, e tá em promoção 😍", "Achadinho perfeito pra quem ama bolsa 💕",
               "Bolsa bonita e com preço bom, difícil de achar 🙌"],
    "skincare": ["Skincare com preço bom é assim, vai por mim 🧴", "Pra quem quer cuidar da pele sem pesar no bolso ✨",
                 "Esse aqui eu não deixaria passar 💧", "Cuidando da pele gastando pouco 🙌"],
    "maquiagem": ["Make linda e com preço de promoção 💄", "Pra renovar a make sem gastar muito 😍", "Quem ama maquiagem vai gostar desse 💋",
                  "Achadinho de make que vale a pena 🔥"],
    "cabelo": ["Cabelo cuidado sem gastar muito 💇‍♀️", "Pra deixar o cabelo lindo com preço bom ✨", "Esse aqui tá bom demais de preço 🙌"],
    "perfume feminino": ["Perfume gostoso com preço bom 🌸", "Pra cheirar bem gastando pouco 💕", "Achei um cheirinho ótimo em promoção 😍"],
    "calcados": ["Pra combinar com todos os looks 👡", "Confortável, bonito e com preço bom 😍", "Esse eu não deixaria passar 🔥"],
    "acessorios": ["O detalhe que faltava no look 💍", "Barato e lindo, vai por mim ✨", "Pra dar aquele up no visual 😍"],
    "beleza": ["Achadinho de beleza com preço bom 💖", "Pra se cuidar gastando pouco ✨", "Esse aqui tá com preço ótimo 🙌"],
    "unhas": ["Unhas lindas gastando pouco 💅", "Pra quem ama uma unha bem feita 💖"],
    "_geral": ["Achadinho do dia 😍", "Olha o que eu encontrei pra vocês ✨", "Esse preço tá muito bom, aproveita 🙌", "Corre que promoção não dura 🔥"],
}
URGENCIA = ["Corre que tá metade do preço! 🏃‍♀️", "Desconto desses é raro, aproveita! 🔥", "Tá com mais de 50% OFF, não perde! 😱"]


def brl(v):
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _pick(lista, chave):
    return lista[zlib.crc32(chave.encode()) % len(lista)]


def gancho_ia(o):
    """Frase unica via Claude Haiku. Retorna '' se nao houver chave ou falhar."""
    chave = config.get("ANTHROPIC_API_KEY")
    if not chave:
        return ""
    prompt = (f"Escreva UMA frase curta (máx. 12 palavras) em português do Brasil, tom de amiga indicando uma promoção, com 1 emoji no final. "
              f"Produto: {o['titulo']}. Categoria: {o['categoria']}. Desconto: {o['desconto']:.0f}%. "
              "Não invente características do produto, não use hashtags e não cite preço. Responda só com a frase.")
    corpo = json.dumps({"model": "claude-haiku-5-5", "max_tokens": 60, "messages": [{"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=corpo, headers={
        "x-api-key": chave, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.load(r)["content"][0]["text"].strip()
    except Exception:
        return ""


def montar(o, usar_ia=False):
    chave = f"{o['loja']}{o['id_loja']}"
    g = (gancho_ia(o) if usar_ia else "")
    if not g:
        g = _pick(URGENCIA, chave) if o["desconto"] >= 50 and zlib.crc32(chave.encode()) % 2 == 0 else \
            _pick(GANCHOS.get(o["categoria"], GANCHOS["_geral"]), chave)
    titulo = o["titulo"] if len(o["titulo"]) <= 75 else o["titulo"][:72].rstrip() + "..."
    linhas = [g, "", titulo, ""]
    if o["preco_original"]:
        linhas.append(f"💸 de ~{brl(o['preco_original'])}~ por *{brl(o['preco'])}* ({o['desconto']:.0f}% OFF)")
    else:
        linhas.append(f"💸 por *{brl(o['preco'])}*")
    link = (o["link_afiliado"] or o["url"]).replace("sub_id=site", "sub_id=whatsapp")  # rastreia o canal
    linhas += [f"🛍️ {LOJA.get(o['loja'], o['loja'])}", "", f"👉 {link}", "", "_preço pode variar_"]
    return "\n".join(linhas)


def main(qtd=5):
    sys.stdout.reconfigure(encoding="utf-8")
    con = db.conectar()
    linhas = con.execute("SELECT * FROM ofertas WHERE publicado_whatsapp=0 ORDER BY desconto DESC LIMIT ?", (qtd,)).fetchall()
    for o in linhas:
        print(montar(dict(o), usar_ia=True))
        print("\n" + "-" * 30 + "\n")
        con.execute("UPDATE ofertas SET publicado_whatsapp=1 WHERE id=?", (o["id"],))
    con.commit()
    if not linhas:
        print("Nada novo para publicar.")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 5)
