"""Coletor Shopee via API GraphQL de Afiliados.
Precisa de SHOPEE_APP_ID e SHOPEE_SECRET no .env. NAO TESTADO ainda (sem credenciais)."""
import hashlib, json, time, urllib.request
from motor import config
from motor.filtros import calcular_desconto
from motor.coletores.base import Coletor

ENDPOINT = "https://open-api.affiliate.shopee.com.br/graphql"
QUERY = """query($kw:String,$page:Int,$limit:Int){
 productOfferV2(keyword:$kw,page:$page,limit:$limit,sortType:5){
  nodes{itemId productName price priceMin priceMax priceDiscountRate ratingStar imageUrl offerLink productLink}}}"""

PALAVRAS = ["skincare", "maquiagem", "perfume feminino", "bolsa feminina", "vestido", "sandalia feminina", "cabelo"]


def _post(payload):
    app_id, secret = config.get("SHOPEE_APP_ID"), config.get("SHOPEE_SECRET")
    corpo = json.dumps(payload, separators=(",", ":"))
    ts = str(int(time.time()))
    assinatura = hashlib.sha256((app_id + ts + corpo + secret).encode()).hexdigest()
    req = urllib.request.Request(ENDPOINT, data=corpo.encode(), headers={
        "Content-Type": "application/json",
        "Authorization": f"SHA256 Credential={app_id}, Timestamp={ts}, Signature={assinatura}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


class Shopee(Coletor):
    loja = "shopee"

    def coletar(self):
        if not config.get("SHOPEE_APP_ID") or not config.get("SHOPEE_SECRET"):
            print("[shopee] sem credenciais, pulando")
            return []
        out = []
        for kw in PALAVRAS:
            dados = _post({"query": QUERY, "variables": {"kw": kw, "page": 1, "limit": 30}})
            for n in dados.get("data", {}).get("productOfferV2", {}).get("nodes", []):
                preco = float(n.get("priceMin") or n.get("price") or 0)
                taxa = float(n.get("priceDiscountRate") or 0)
                orig = round(preco / (1 - taxa / 100), 2) if 0 < taxa < 100 else None
                out.append({
                    "loja": "shopee", "id_loja": str(n["itemId"]), "titulo": n["productName"],
                    "categoria": kw, "preco": preco, "preco_original": orig,
                    "desconto": taxa or calcular_desconto(preco, orig),
                    "nota": float(n.get("ratingStar") or 0) or None,
                    "imagem": n.get("imageUrl", ""), "url": n.get("productLink", ""),
                    "link_afiliado": n.get("offerLink", ""),
                })
        return out
