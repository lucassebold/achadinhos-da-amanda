"""Ofertas ficticias para testar o pipeline sem credenciais."""
from motor.filtros import calcular_desconto
from motor.coletores.base import Coletor

ITENS = [
    ("shopee", "1001", "Kit Skincare Vitamina C 3 pecas", "skincare", 39.90, 89.90, 4.8),
    ("mercadolivre", "MLB2002", "Paleta de Sombras 18 Cores", "maquiagem", 49.90, 99.90, 4.7),
    ("shein", "3003", "Vestido Midi Floral Feminino", "moda", 59.90, 129.90, 4.6),
    ("amazon", "B004", "Secador de Cabelo 2000W", "cabelo", 119.90, 199.90, 4.7),
    ("shopee", "1005", "Bolsa Transversal Feminina", "bolsas", 45.00, 48.00, 4.9),
    ("shopee", "1006", "Esmalte Gel Barato", "unhas", 9.90, 30.00, 3.9),
]


class Demo(Coletor):
    loja = "demo"

    def coletar(self):
        return [{"loja": l, "id_loja": i, "titulo": t, "categoria": c, "preco": p, "preco_original": o,
                 "desconto": calcular_desconto(p, o), "nota": n, "imagem": "",
                 "url": f"https://exemplo.com/{l}/{i}", "link_afiliado": ""}
                for l, i, t, c, p, o, n in ITENS]
