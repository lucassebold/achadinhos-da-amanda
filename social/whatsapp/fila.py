"""Gera a fila de posts do WhatsApp: saida/fila-whatsapp.html (arquivo local, abre no navegador).
Cada oferta tem: imagem, texto pronto, botao Copiar e botao Abrir no WhatsApp.
Uso: python -m social.whatsapp.fila [quantidade] [--sem-marcar]"""
import html, sys
from urllib.parse import quote
from motor import config
from motor.db import database as db
from social.whatsapp.mensagem import montar

SAIDA = config.RAIZ / "saida"
e = html.escape


def main(qtd=8, marcar=True):
    con = db.conectar()
    ofertas = [dict(r) for r in con.execute(
        "SELECT * FROM ofertas WHERE publicado_whatsapp=0 ORDER BY desconto DESC LIMIT ?", (qtd,))]
    cards = []
    for i, o in enumerate(ofertas):
        txt = montar(o, usar_ia=True)
        img = f'<img src="{e(o["imagem"])}" alt="">' if o["imagem"] else '<div class="sem">👜</div>'
        baixar = f'<a href="{e(o["imagem"])}" target="_blank" download>Baixar imagem</a>' if o["imagem"] else ""
        cards.append(f'''<section class="c">{img}<pre id="t{i}">{e(txt)}</pre>
<div class="b"><button onclick="copiar({i},this)">Copiar texto</button>
<a class="zap" href="https://wa.me/?text={quote(txt)}" target="_blank">Abrir no WhatsApp</a>{baixar}</div></section>''')
        if marcar:
            con.execute("UPDATE ofertas SET publicado_whatsapp=1 WHERE id=?", (o["id"],))
    con.commit()
    corpo = "".join(cards) or '<p class="v">Nada novo para publicar. Rode <code>python -m motor.main</code> para coletar ofertas.</p>'
    SAIDA.mkdir(exist_ok=True)
    arq = SAIDA / "fila-whatsapp.html"
    arq.write_text(f'''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Fila WhatsApp</title><style>
body{{font-family:system-ui;background:#f6f3ec;margin:0;padding:20px;color:#23231b}}h1{{color:#4f5130}}
.c{{background:#fff;border:1px solid #e9e3d3;border-radius:14px;padding:16px;margin:0 auto 16px;max-width:560px;display:grid;gap:10px}}
.c img{{max-width:240px;border-radius:10px;justify-self:center}}.sem{{font-size:4rem;text-align:center}}
pre{{white-space:pre-wrap;font:inherit;background:#e7f7d9;border-radius:10px;padding:12px;margin:0}}
.b{{display:flex;gap:8px;flex-wrap:wrap}}button,.b a{{padding:9px 16px;border-radius:999px;border:0;font-weight:700;cursor:pointer;text-decoration:none;font-size:.9rem;background:#e9e3d3;color:#23231b}}
.zap{{background:#25a244!important;color:#fff!important}}.ok{{background:#4f5130!important;color:#fff!important}}.v{{text-align:center}}
</style><h1>Fila do WhatsApp ({len(cards)} ofertas)</h1>{corpo}
<script>function copiar(i,b){{navigator.clipboard.writeText(document.getElementById('t'+i).innerText);b.textContent='Copiado!';b.classList.add('ok')}}</script></html>''', encoding="utf-8")
    print(f"{len(cards)} ofertas na fila: {arq}")
    return arq


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(int(args[0]) if args else 8, "--sem-marcar" not in sys.argv)
