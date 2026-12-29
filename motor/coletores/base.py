class Coletor:
    loja = ""

    def coletar(self):
        """Retorna lista de dicts: loja,id_loja,titulo,categoria,preco,preco_original,desconto,nota,imagem,url,link_afiliado"""
        raise NotImplementedError
