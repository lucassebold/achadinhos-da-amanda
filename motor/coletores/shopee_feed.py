"""Coletor Shopee via Feed de Produto do painel de afiliados (CSV diario, sem precisar da API).
Precisa de SHOPEE_FEED_URL no .env (link do feed, em 'Criativo > Feed de produto > Ver Link').
Colunas usadas: itemid, title, price (original), sale_price (atual), discount_percentage, item_rating,
image_link, global_category1/2, product_link, 'product_short link' (link de afiliado)."""
import csv, io, urllib.request
from urllib.parse import quote
from motor import config
from motor.coletores.base import Coletor

MAX_POR_CATEGORIA = int(config.get("FEED_MAX_POR_CATEGORIA", "40"))


def categoria(c1, c2):
    """Converte a categoria da Shopee para as categorias do site. None = ignora."""
    if c1 == "Women Clothes":
        return None if c2 in ("Lingerie & Underwear", "Sleepwear & Loungewear") else "moda"
    if c1 == "Women Shoes":
        return "calcados"
    if c1 == "Women Bags":
        return "bolsas"
    if c1 == "Fashion Accessories":
        return "acessorios"
    if c1 == "Beauty":
        return {"Skincare": "skincare", "Makeup": "maquiagem", "Hair Care": "cabelo",
                "Perfumes & Fragrances": "perfume feminino", "Hand, Foot & Nail Care": "unhas"}.get(c2, "beleza")
    return None


def link_afiliado(url_produto, afiliado_id, sub_id="site"):
    """Link com a marca do afiliado (confirmado: redireciona com utm_source=an_<id>).
    O link pronto do feed NAO traz o ID, por isso nao e usado."""
    return f"https://shope.ee/an_redir?origin_link={quote(url_produto, safe='')}&affiliate_id={afiliado_id}&sub_id={sub_id}"


def _f(v, padrao=0.0):
    try:
        return float(str(v).replace("%", "").strip())
    except ValueError:
        return padrao


class ShopeeFeed(Coletor):
    loja = "shopee"

    def _baixar(self, url):
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.read().decode("utf-8-sig", errors="ignore")

    def coletar(self):
        url = config.get("SHOPEE_FEED_URL")
        if not url:
            print("[shopee-feed] sem SHOPEE_FEED_URL, pulando")
            return []
        afiliado_id = config.get("SHOPEE_AFFILIATE_ID").strip()
        if not afiliado_id.isdigit():
            print("[shopee-feed] SHOPEE_AFFILIATE_ID ausente: ofertas da Shopee NAO publicadas (links sem comissao)")
            return []
        csv.field_size_limit(10**8)
        melhores = {}
        for row in csv.DictReader(io.StringIO(self._baixar(url))):
            cat = categoria(row.get("global_category1", ""), row.get("global_category2", ""))
            produto = row.get("product_link", "")
            if not cat or not produto or not row.get("itemid"):
                continue
            atual, original = _f(row.get("sale_price")), _f(row.get("price"))
            desc, nota = _f(row.get("discount_percentage")), _f(row.get("item_rating"))
            if atual < 8 or original <= atual or desc < config.MIN_DESCONTO or desc > 70 or nota < config.MIN_NOTA:
                continue
            melhores.setdefault(cat, []).append({
                "loja": "shopee", "id_loja": row["itemid"], "titulo": row["title"].strip(), "categoria": cat,
                "preco": atual, "preco_original": original, "desconto": round(desc, 1), "nota": nota,
                "imagem": row.get("image_link", ""), "url": row.get("product_link", ""), "link_afiliado": link_afiliado(produto, afiliado_id)})
        out = []
        for cat, itens in melhores.items():
            itens.sort(key=lambda o: (min(o["desconto"], 60) * 0.5 + (o["nota"] - 4) * 60), reverse=True)
            out += itens[:MAX_POR_CATEGORIA]
        print(f"[shopee-feed] {sum(len(v) for v in melhores.values())} aprovadas, {len(out)} selecionadas")
        return out
