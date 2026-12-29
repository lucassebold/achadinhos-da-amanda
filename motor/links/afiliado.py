from urllib.parse import quote
from motor import config


def gerar(loja, url):
    """Devolve o link de afiliado, ou '' se faltar ID/tag da loja."""
    if loja == "amazon":
        tag = config.get("AMAZON_TAG")
        if not tag:
            return ""
        sep = "&" if "?" in url else "?"
        return f"{url}{sep}tag={tag}"
    if loja == "mercadolivre":
        return _template("ML_LINK_TEMPLATE", "ML_AFFILIATE_ID", url)
    if loja == "shein":
        return _template("SHEIN_LINK_TEMPLATE", "SHEIN_AFFILIATE_ID", url)
    return ""  # shopee: link vem da API (generateShortLink)


def _template(chave_tpl, chave_id, url):
    id_ = config.get(chave_id)
    tpl = config.get(chave_tpl)
    if not id_ or not tpl:
        return ""
    return tpl.replace("{url}", url).replace("{id}", quote(id_))
