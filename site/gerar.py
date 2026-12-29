"""Gera o site estatico em public/ a partir do banco de ofertas.
Uso: python site/gerar.py   (ou: python -m site.gerar nao funciona, use o caminho)"""
import html, re, shutil, sys, unicodedata
from urllib.parse import urlparse
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from motor import config  # noqa: E402
from motor.db import database as db  # noqa: E402

RAIZ = config.RAIZ
SAIDA = RAIZ / "public"
SITE_URL = config.get("SITE_URL", "https://lucassebold.github.io/achadinhos-da-amanda").rstrip("/")
BASE = urlparse(SITE_URL).path.rstrip("/")  # subpasta (GitHub Pages) ou vazio (dominio proprio)
NOME = "Achadinhos da Amanda"
GRUPO_ZAP = config.get("WHATSAPP_GRUPO_URL", "")
LOJA = {"shopee": "Shopee", "mercadolivre": "Mercado Livre", "shein": "Shein", "amazon": "Amazon"}
e = html.escape


def slug(txt):
    t = unicodedata.normalize("NFKD", txt).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:70]


def brl(v):
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pagina(titulo, desc, caminho, corpo, extra_head=""):
    canon = f"{SITE_URL}{caminho}"
    zap = f'<a class="btn zap" href="{e(GRUPO_ZAP)}" rel="noopener">Entrar no grupo do WhatsApp</a>' if GRUPO_ZAP else ""
    return f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo)}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}"><link rel="stylesheet" href="/estilo.css">
<meta property="og:title" content="{e(titulo)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website"><meta property="og:url" content="{canon}">{extra_head}</head><body>
<header class="topo"><div class="wrap"><a class="logo" href="/">👜 Achadinhos <span>da Amanda</span></a>
<nav><a href="/">Ofertas</a><a href="/sobre/">Sobre</a><a href="/aviso-afiliado/">Aviso de afiliado</a></nav></div></header>
<main class="wrap">{corpo}</main>
<footer><div class="wrap">{zap}<p>© {date.today().year} {NOME}. Alguns links são de afiliado: podemos receber comissão sem custo extra para você. Preços e estoque podem variar a qualquer momento.</p>
<p><a href="/aviso-afiliado/">Aviso de afiliado</a></p></div></footer></body></html>"""


def card(o):
    img = f'<img loading="lazy" src="{e(o["imagem"])}" alt="{e(o["titulo"])}">' if o["imagem"] else ""
    de = f'<span class="de">{brl(o["preco_original"])}</span>' if o["preco_original"] else ""
    return (f'<a class="card" href="/oferta/{o["slug"]}/">{img}<span class="tag">{o["desconto"]:.0f}% OFF</span>'
            f'<h3>{e(o["titulo"])}</h3>{de}<span class="preco">{brl(o["preco"])}</span>'
            f'<span class="loja">{LOJA.get(o["loja"], o["loja"])}</span></a>')


def escrever(caminho, conteudo):
    p = SAIDA / caminho.strip("/") / "index.html" if caminho != "/" else SAIDA / "index.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    if BASE:
        conteudo = conteudo.replace('href="/', f'href="{BASE}/').replace('src="/', f'src="{BASE}/')
    p.write_text(conteudo, encoding="utf-8")


def main():
    con = db.conectar()
    ofertas = [dict(r) for r in con.execute("SELECT * FROM ofertas ORDER BY desconto DESC")]
    for o in ofertas:
        o["slug"] = f'{slug(o["titulo"])}-{o["loja"]}-{slug(o["id_loja"])}'
    if SAIDA.exists():
        shutil.rmtree(SAIDA)
    SAIDA.mkdir()
    shutil.copy(RAIZ / "site" / "estatico" / "estilo.css", SAIDA / "estilo.css")
    urls = ["/", "/sobre/", "/aviso-afiliado/"]

    cats = sorted({o["categoria"] for o in ofertas if o["categoria"]})
    chips = "".join(f'<a href="/categoria/{slug(c)}/">{e(c.capitalize())}</a>' for c in cats)
    corpo = (f'<section class="hero"><h1>Achadinhos de beleza e moda com desconto de verdade</h1>'
             f'<p>Selecionamos ofertas da Shopee, Shein, Mercado Livre e Amazon. Só entra o que tem desconto real e boa avaliação.</p></section>'
             f'<div class="chips">{chips}</div><div class="grade">{"".join(card(o) for o in ofertas[:60])}</div>'
             if ofertas else '<section class="hero"><h1>Ofertas em breve</h1><p>Estamos preparando os primeiros achadinhos.</p></section>')
    escrever("/", pagina(f"{NOME}: ofertas de beleza e moda", "Ofertas de beleza e moda feminina com desconto real: Shopee, Shein, Mercado Livre e Amazon.", "/", corpo))

    for c in cats:
        itens = [o for o in ofertas if o["categoria"] == c]
        cam = f"/categoria/{slug(c)}/"
        urls.append(cam)
        corpo = f'<section class="hero"><h1>{e(c.capitalize())}: melhores ofertas</h1><p>{len(itens)} ofertas selecionadas.</p></section><div class="grade">{"".join(card(o) for o in itens)}</div>'
        escrever(cam, pagina(f"{c.capitalize()}: ofertas e promoções | {NOME}", f"As melhores ofertas de {c} com desconto real.", cam, corpo))

    for o in ofertas:
        cam = f"/oferta/{o['slug']}/"
        urls.append(cam)
        link = o["link_afiliado"] or o["url"]
        hist = con.execute("SELECT preco,data FROM historico_preco WHERE loja=? AND id_loja=? ORDER BY data DESC LIMIT 5", (o["loja"], o["id_loja"])).fetchall()
        minimo = min(h["preco"] for h in hist) if hist else o["preco"]
        img = f'<img src="{e(o["imagem"])}" alt="{e(o["titulo"])}">' if o["imagem"] else ""
        de = f'<p class="de">De {brl(o["preco_original"])}</p>' if o["preco_original"] else ""
        corpo = (f'<article class="produto"><div>{img}</div><div><span class="tag">{o["desconto"]:.0f}% OFF</span>'
                 f'<h1>{e(o["titulo"])}</h1>{de}<p class="preco">{brl(o["preco"])}</p>'
                 f'<p class="loja">Vendido por {LOJA.get(o["loja"], o["loja"])} · menor preço que registramos: {brl(minimo)}</p>'
                 f'<p><a class="btn" href="{e(link)}" rel="sponsored nofollow noopener" target="_blank">Ver oferta na {LOJA.get(o["loja"], o["loja"])}</a></p>'
                 f'<p class="aviso">Link de afiliado. Preço e estoque podem variar. Última verificação: {e((o["atualizado_em"] or "")[:10])}.</p></div></article>')
        schema = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"Product","name":%s,"image":%s,'
                  '"offers":{"@type":"Offer","priceCurrency":"BRL","price":"%.2f","url":%s,"availability":"https://schema.org/InStock"}}</script>') % (
            __import__("json").dumps(o["titulo"], ensure_ascii=False), __import__("json").dumps(o["imagem"] or ""), o["preco"],
            __import__("json").dumps(f"{SITE_URL}{cam}"))
        escrever(cam, pagina(f'{o["titulo"]} com {o["desconto"]:.0f}% OFF | {NOME}', f'{o["titulo"]} por {brl(o["preco"])} na {LOJA.get(o["loja"], o["loja"])}. Veja o histórico e aproveite.', cam, corpo, schema))

    escrever("/sobre/", pagina(f"Sobre | {NOME}", "Quem somos e como selecionamos as ofertas.", "/sobre/",
        f'<section class="hero"><h1>Sobre o {NOME}</h1><p>Garimpamos ofertas de beleza e moda feminina e só publicamos o que tem desconto real e boas avaliações.</p></section>'))
    escrever("/aviso-afiliado/", pagina(f"Aviso de afiliado | {NOME}", "Como ganhamos comissão com os links.", "/aviso-afiliado/",
        '<section class="hero"><h1>Aviso de afiliado</h1><p>Somos afiliados da Shopee, Shein, Mercado Livre e Amazon. Quando você compra por um link nosso, podemos receber uma comissão, sem custo extra para você. Isso não influencia o preço nem a seleção das ofertas.</p></section>'))

    sm = "".join(f"<url><loc>{SITE_URL}{u}</loc></url>" for u in urls)
    (SAIDA / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>', encoding="utf-8")
    (SAIDA / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")
    print(f"Site gerado em {SAIDA}: {len(ofertas)} ofertas, {len(cats)} categorias, {len(urls)} URLs")


if __name__ == "__main__":
    main()
