from motor import config


def aprovada(o, melhor_historico=None):
    """Regras de qualidade: desconto real, nota boa, preco valido."""
    if o["preco"] <= 0:
        return False
    if o.get("nota") is not None and o["nota"] < config.MIN_NOTA:
        return False
    if o.get("desconto", 0) < config.MIN_DESCONTO:
        return False
    # desconto "falso": preco atual acima do menor ja visto +15%
    if melhor_historico and o["preco"] > melhor_historico * 1.15:
        return False
    return True


def calcular_desconto(preco, original):
    if original and original > preco:
        return round((original - preco) / original * 100, 1)
    return 0.0
