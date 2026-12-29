"""Gera o site estatico em public/ a partir do banco de ofertas.
Uso: python site/gerar.py"""
import hashlib, html, json, re, shutil, sys, unicodedata
from datetime import date
from pathlib import Path
from urllib.parse import quote, urlparse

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
LOJA_SUB = {"shopee": "ofertas e cupons", "mercadolivre": "frete rápido", "shein": "moda a preço baixo", "amazon": "ofertas Prime"}
EMOJI = {"skincare": "🧴", "maquiagem": "💄", "cabelo": "💇‍♀️", "moda": "👗", "bolsas": "👜", "perfume feminino": "🌸", "unhas": "💅", "calcados": "👡", "acessorios": "💍", "beleza": "💖"}
e = html.escape
ICO_ZAP = '<svg class="ico" viewBox="0 0 24 24" width="18" height="18" fill="currentColor" aria-hidden="true"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"/></svg>'
ICO_BOLSA = ('<svg viewBox="0 0 24 24" width="%s" height="%s" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
             '<path d="M5.5 8.5h13l1 11.5h-15z"/><path d="M9 8.5V7a3 3 0 016 0v1.5"/><path d="M12 17.2s-2.6-1.6-2.6-3.3a1.4 1.4 0 012.6-.5 1.4 1.4 0 012.6.5c0 1.700-2.600 3.300-2.600 3.300z" fill="#c9a24b" stroke="none"/></svg>')
DEMO = config.MODO_DEMO
ESCONDER = config.MODO_DEMO or config.MODO_PRIVADO
FAIXA_DEMO = '<div style="background:#c9a24b;color:#23231b;text-align:center;padding:8px 12px;font-size:.88rem;font-weight:700">Versão de demonstração: ofertas e preços de exemplo, ainda não são reais.</div>' if DEMO else ''
VERSAO_CSS = hashlib.md5((RAIZ / "site" / "estatico" / "estilo.css").read_bytes()).hexdigest()[:8]

JS = """<script>
(function(){var n=document.querySelector('.nav');if(!n)return;var k='navx';
function pos(){var s=sessionStorage.getItem(k);if(s!==null){n.scrollLeft=+s}else{var a=n.querySelector('a.ativo');if(a)n.scrollLeft=Math.max(0,a.offsetLeft-24)}}
pos();window.addEventListener('load',pos);
n.addEventListener('scroll',function(){sessionStorage.setItem(k,n.scrollLeft)});})();
(function(){
var cards=[].slice.call(document.querySelectorAll('.card'));
var grade=document.querySelector('.grade');
if(!grade)return;
var PAG=24,mostrar=PAG,ordem=cards.slice(),q=document.getElementById('q'),mais=document.getElementById('mais');
function embaralhar(a){for(var i=a.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1));var t=a[i];a[i]=a[j];a[j]=t;}return a;}
function tempo(){cards.forEach(function(c){var t=Date.parse(c.dataset.ts);var el=c.querySelector('.tempo');
 if(!t||!el)return;var m=Math.max(1,Math.round((Date.now()-t)/60000));
 el.textContent='há '+(m<60?m+' min':m<1440?Math.round(m/60)+' h':Math.round(m/1440)+' d');});}
function aplicar(){var v=q?q.value.toLowerCase().trim():'';var n=0;
 ordem.forEach(function(c){grade.appendChild(c);
  if(v){c.style.display=c.dataset.busca.indexOf(v)>-1?'':'none';return;}
  c.style.display=(n<mostrar)?'':'none';n++;});
 if(mais)mais.style.display=(!v&&n>mostrar)?'':'none';}
function ordenar(k){
 if(k==='descobrir')ordem=embaralhar(cards.slice());
 else ordem=cards.slice().sort(function(a,b){
  if(k==='recentes')return Date.parse(b.dataset.ts)-Date.parse(a.dataset.ts);
  if(k==='menor')return a.dataset.preco-b.dataset.preco;
  return b.dataset.off-a.dataset.off;});
 mostrar=PAG;aplicar();}
document.querySelectorAll('.abas button').forEach(function(b){b.addEventListener('click',function(){
 document.querySelectorAll('.abas button').forEach(function(x){x.classList.remove('ativo');});b.classList.add('ativo');ordenar(b.dataset.ordem);});});
if(q)q.addEventListener('input',aplicar);
if(mais)mais.addEventListener('click',function(){mostrar+=PAG;aplicar();});
tempo();ordenar('descobrir');
})();
</script>"""


def slug(txt):
    t = unicodedata.normalize("NFKD", txt).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:70]


EMOJI_RE = re.compile('[\U0001F000-\U0001FFFF\u2190-\u21FF\u2300-\u23FF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200D]')


def limpa(t):
    return re.sub(r'\s{2,}', ' ', EMOJI_RE.sub('', t or '')).strip()


def brl(v):
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pagina(titulo, desc, caminho, corpo, extra_head="", cats=(), ativo=""):
    canon = f"{SITE_URL}{caminho}"
    btn_zap = f'<a class="btn zap" href="{e(GRUPO_ZAP)}" rel="noopener" target="_blank">{ICO_ZAP} Entrar no grupo</a>' if GRUPO_ZAP else ""
    rank_links = " · ".join(f'<a href="/melhores/{slug(c)}/">Melhores de {e(c)}</a>' for c in cats[:6])
    flutuante = (f'<a class="flutuante" href="{e(GRUPO_ZAP)}" rel="noopener" target="_blank" aria-label="Entrar no grupo do WhatsApp"><span>Entrar no grupo</span>{ICO_ZAP}</a>' if GRUPO_ZAP else "")
    nav = '<a href="/" class="%s">Ofertas</a><span class="sep"></span>' % ("ativo" if caminho == "/" else "")
    nav += "".join(f'<a href="/categoria/{slug(c)}/" class="{"ativo" if ativo == c else ""}">{e(c.capitalize())}</a>' for c in cats)
    nav += '<span class="sep"></span>' + "".join(f'<a href="/loja/{k}/">{v}</a>' for k, v in LOJA.items())
    return f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo)}</title><meta name="description" content="{e(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap"><link rel="canonical" href="{canon}"><link rel="stylesheet" href="/estilo.css?v={VERSAO_CSS}">
<meta property="og:title" content="{e(titulo)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website"><meta property="og:url" content="{canon}">{'<meta name="robots" content="noindex,nofollow">' if ESCONDER else ""}{extra_head}</head><body>
{FAIXA_DEMO}<header class="topo"><div class="wrap"><div class="topo-linha">
<a class="logo" href="/"><i>{ICO_BOLSA % (20, 20)}</i><span>Achadinhos <b>da Amanda</b></span></a>
<div class="busca"><input id="q" type="search" placeholder="Pesquisar oferta (ex.: batom, vestido, perfume)" aria-label="Pesquisar oferta"></div>
{btn_zap}</div><nav class="nav">{nav}</nav></div></header>
<main class="wrap">{corpo}</main>
<footer><div class="wrap"><p><strong>{NOME}</strong>: ofertas de beleza e moda feminina.</p>
<p>Alguns links são de afiliado: podemos receber comissão sem custo extra para você. Preços e estoque podem variar a qualquer momento. © {date.today().year}</p>
<p>{rank_links}</p>
<p><a href="/sobre/">Sobre</a> · <a href="/aviso-afiliado/">Aviso de afiliado</a></p></div></footer>{flutuante}{JS}</body></html>"""


def zap_link(o):
    txt = f'{o["titulo"]} por {brl(o["preco"])} ({o["desconto"]:.0f}% OFF) {SITE_URL}/oferta/{o["slug"]}/'
    return "https://wa.me/?text=" + quote(txt)


def foto(o):
    if o["imagem"]:
        return f'<img loading="lazy" src="{e(o["imagem"])}" alt="{e(o["titulo"])}">'
    return ICO_BOLSA % (44, 44)


def card(o):
    de = f'<span class="de">{brl(o["preco_original"])}</span>' if o["preco_original"] else ""
    loja = LOJA.get(o["loja"], o["loja"])
    busca = e(f'{o["titulo"]} {o["categoria"]} {loja}'.lower())
    return (f'<article class="card" data-busca="{busca}" data-off="{o["desconto"]}" data-preco="{o["preco"]}" data-ts="{e(o.get("primeira_vez") or o["atualizado_em"] or "")}">'
            f'<div class="topo-card"><span class="lj">{loja}</span>'
            f'<a class="zapbtn" href="{e(zap_link(o))}" target="_blank" rel="noopener" title="Compartilhar no WhatsApp" aria-label="Compartilhar no WhatsApp">{ICO_ZAP}</a></div>'
            f'<a class="foto" href="/oferta/{o["slug"]}/">{foto(o)}</a>'
            f'<div class="meta"><span>{e(o["categoria"].capitalize())}</span><span class="tempo"></span></div>'
            f'<h3><a href="/oferta/{o["slug"]}/">{e(o["titulo"])}</a></h3>'
            f'<div class="precos"><span class="preco">{brl(o["preco"])}</span>{de}<span class="off">{o["desconto"]:.0f}% OFF</span></div>'
            f'<a class="btn pegar" href="{e(o["link_afiliado"] or o["url"])}" rel="sponsored nofollow noopener" target="_blank">Pegar oferta</a></article>')


def lateral(cats, ofertas):
    grupo = (f'<a class="btn zap" href="{e(GRUPO_ZAP)}" rel="noopener" target="_blank">{ICO_ZAP} Entrar no grupo</a>' if GRUPO_ZAP
             else f'<a class="btn zap" href="/sobre/">{ICO_ZAP} Em breve: grupo no WhatsApp</a>')
    cat_li = "".join(f'<li><a href="/categoria/{slug(c)}/"><span>{e(c.capitalize())}</span><span>{sum(1 for o in ofertas if o["categoria"] == c)}</span></a></li>' for c in cats)
    return (f'<aside class="lateral"><div class="box"><h4>Receba as ofertas primeiro</h4>'
            f'<p>Entre no nosso grupo do WhatsApp e ganhe os achadinhos antes de acabarem.</p>{grupo}</div>'
            f'<div class="box"><h4>Categorias</h4><ul>{cat_li or "<li><a>Em breve</a></li>"}</ul></div></aside>')


def feed(titulo, itens, cats, ofertas, hero=""):
    if itens:
        abas = ('<div class="abas"><button class="ativo" data-ordem="descobrir">Descobrir</button>'
                '<button data-ordem="destaques">Maiores descontos</button><button data-ordem="recentes">Recentes</button>'
                '<button data-ordem="menor">Menor preço</button></div>')
        conteudo = (f'{abas}<div class="grade">{"".join(card(o) for o in itens)}</div>'
                    '<div class="vermais"><button id="mais" class="btn grande">Ver mais ofertas</button></div>')
    else:
        conteudo = '<div class="vazio"><h3>Ofertas em breve</h3><p>Estamos garimpando os primeiros achadinhos. Volte já já!</p></div><div class="grade"></div>'
    return f'{hero}<div class="layout"><section><h2 class="titulo-sec">{e(titulo)}</h2>{conteudo}</section>{lateral(cats, ofertas)}</div>'


def escrever(caminho, conteudo):
    p = SAIDA / caminho.strip("/") / "index.html" if caminho != "/" else SAIDA / "index.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    if BASE:
        conteudo = conteudo.replace('href="/', f'href="{BASE}/').replace('src="/', f'src="{BASE}/')
    p.write_text(conteudo, encoding="utf-8")


def pagina_postar(ofertas):
    """Painel privado para postar no grupo do WhatsApp pelo celular (/postar/). Fora do sitemap, sempre noindex."""
    from social.whatsapp.mensagem import montar
    por_cat = {}
    for o in ofertas:
        por_cat.setdefault(o["categoria"], []).append(o)
    ordem = []
    while any(por_cat.values()):  # intercala categorias p/ variar o grupo
        for c in sorted(por_cat):
            if por_cat[c]:
                ordem.append(por_cat[c].pop(0))
    cats = sorted({o["categoria"] for o in ofertas})
    chips = '<button class="chip on" data-c="">Todas</button>' + "".join(
        f'<button class="chip" data-c="{e(c)}">{e(c.capitalize())}</button>' for c in cats)
    cards = []
    for o in ordem:
        txt = montar(o)
        img = f'<img loading="lazy" src="{e(o["imagem"])}" alt="">' if o["imagem"] else '<div class="sem">👜</div>'
        cards.append(f'''<section class="c" data-id="{e(o["loja"] + ":" + str(o["id_loja"]))}" data-c="{e(o["categoria"])}">{img}
<pre>{e(txt)}</pre><div class="b"><button class="cp">1. Copiar texto</button>
<a class="zap" href="https://wa.me/?text={quote(txt)}" target="_blank" rel="noopener">2. Abrir no WhatsApp</a>
<button class="fz">✅ Já postei</button><button class="pu">🔄 Não gostei, pular</button></div><small>Dica: segure o dedo na foto para salvar e anexar no grupo.</small></section>''')
    pag = f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>Postar no grupo</title><style>
body{{font-family:system-ui;background:#fbf3e4;margin:0;padding:14px;color:#23231b}}h1{{color:#4f5130;font-size:1.3rem;margin:4px 0 2px}}
p.s{{margin:0 0 10px;color:#6b6b58;font-size:.9rem}}.chips{{display:flex;gap:6px;overflow-x:auto;padding:4px 0 10px}}
.chip{{white-space:nowrap;border:1px solid #e0d6bd;background:#fff;border-radius:999px;padding:8px 14px;font-size:.9rem}}.chip.on{{background:#4f5130;color:#fff}}
.c{{background:#fff;border:1px solid #e9e3d3;border-radius:14px;padding:14px;margin:0 auto 14px;max-width:560px;display:grid;gap:10px}}
.c img{{max-width:240px;width:100%;border-radius:10px;justify-self:center}}.sem{{font-size:4rem;text-align:center}}
pre{{white-space:pre-wrap;word-break:break-word;font:inherit;background:#e7f7d9;border-radius:10px;padding:12px;margin:0}}
.b{{display:grid;gap:8px}}button,.b a{{padding:13px;border-radius:12px;border:0;font-weight:700;font-size:1rem;text-align:center;text-decoration:none;background:#e9e3d3;color:#23231b}}
.zap{{background:#25a244!important;color:#fff!important}}.ok{{background:#4f5130!important;color:#fff!important}}.pu{{background:#f3e3e3!important}}
small{{color:#8a8a75;text-align:center}}.tools{{display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;font-size:.9rem}}.tools button{{padding:8px 12px;font-size:.85rem}}
</style></head><body><h1>👜 Postar no grupo</h1><p class="s">Toque em copiar, abra o WhatsApp e cole no grupo. Depois toque em “Já postei”.</p>
<div class="chips">{chips}</div><div class="tools"><span id="n"></span><button id="rs">Mostrar postadas e puladas</button></div><div id="lista">{"".join(cards)}</div><button id="mais" class="zap" style="width:100%;max-width:560px;display:block;margin:0 auto 30px">Ver mais ofertas</button>
<script>
var K="postadas",S="puladas",P=JSON.parse(localStorage.getItem(K)||"{{}}"),X=JSON.parse(localStorage.getItem(S)||"{{}}"),cat="",ver=false,lim=10,box=document.getElementById("lista"),C=[].slice.call(document.querySelectorAll(".c"));
for(var i=C.length-1;i>0;i--){{var j=Math.floor(Math.random()*(i+1)),t=C[i];C[i]=C[j];C[j]=t}}
C.forEach(function(c){{box.appendChild(c)}});
function R(){{var n=0,tot=0;C.forEach(function(c){{var id=c.dataset.id,f=P[id],x=X[id],m=(!cat||c.dataset.c==cat)&&(ver||(!f&&!x));if(m)tot++;var mostra=m&&n<lim;if(mostra)n++;c.style.display=mostra?"":"none";c.querySelector(".fz").textContent=f?"↩️ Desmarcar":"✅ Já postei"}});
document.getElementById("n").textContent=tot+" ofertas disponíveis";document.getElementById("mais").style.display=tot>n?"":"none"}}
function G(){{localStorage.setItem(K,JSON.stringify(P));localStorage.setItem(S,JSON.stringify(X))}}
C.forEach(function(c){{c.querySelector(".cp").onclick=function(){{var b=this,t=c.querySelector("pre").innerText;(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).catch(function(){{var a=document.createElement("textarea");a.value=t;document.body.appendChild(a);a.select();document.execCommand("copy");a.remove()}});b.textContent="Copiado! ✔";b.classList.add("ok")}};
c.querySelector(".fz").onclick=function(){{var id=c.dataset.id;if(P[id])delete P[id];else P[id]=1;G();R()}};
c.querySelector(".pu").onclick=function(){{X[c.dataset.id]=1;G();R()}}}});
document.querySelectorAll(".chip").forEach(function(b){{b.onclick=function(){{document.querySelectorAll(".chip").forEach(function(x){{x.classList.remove("on")}});b.classList.add("on");cat=b.dataset.c;lim=10;R()}}}});
document.getElementById("mais").onclick=function(){{lim+=10;R()}};
document.getElementById("rs").onclick=function(){{ver=!ver;this.textContent=ver?"Esconder postadas e puladas":"Mostrar postadas e puladas";R()}};R();
</script></body></html>'''
    (SAIDA / "postar").mkdir()
    (SAIDA / "postar" / "index.html").write_text(pag, encoding="utf-8")


def main():
    con = db.conectar()
    ofertas = [dict(r) for r in con.execute("SELECT * FROM ofertas ORDER BY desconto DESC")]
    for o in ofertas:
        o["titulo"] = limpa(o["titulo"]) or o["titulo"]
        o["slug"] = f'{slug(o["titulo"])}-{o["loja"]}-{slug(o["id_loja"])}'
    if SAIDA.exists():
        shutil.rmtree(SAIDA)
    SAIDA.mkdir()
    shutil.copy(RAIZ / "site" / "estatico" / "estilo.css", SAIDA / "estilo.css")
    (SAIDA / "gerador-instagram").mkdir()
    shutil.copy(RAIZ / "site" / "estatico" / "gerador-instagram.html", SAIDA / "gerador-instagram" / "index.html")
    imgs = RAIZ / "entrada" / "imagens-demo"
    if DEMO and imgs.exists():
        (SAIDA / "img").mkdir()
        for f in imgs.iterdir():
            if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
                shutil.copy(f, SAIDA / "img" / f"demo-{f.name}")
    urls = ["/", "/sobre/", "/aviso-afiliado/"]
    cats = sorted({o["categoria"] for o in ofertas if o["categoria"]})

    btn_hero = (f'<a class="btn zap grande" href="{e(GRUPO_ZAP)}" rel="noopener" target="_blank">{ICO_ZAP} Entrar no grupo grátis</a>' if GRUPO_ZAP else "")
    chamada = '<p class="chamada">Entre no nosso grupo do WhatsApp e receba as ofertas antes de acabarem.</p>' if GRUPO_ZAP else ""
    hero = (f'<section class="hero"><div><h1>Achadinhos de <em>beleza e moda</em> com desconto de verdade</h1>'
            f'<p>Garimpamos todo dia as melhores ofertas da Shopee, Shein, Mercado Livre e Amazon. Só entra o que tem desconto real.</p>{chamada}{btn_hero}</div>'
            f'<div class="bolsa">{ICO_BOLSA % (96, 96)}</div></section>'
            '<div class="lojas">' + "".join(f'<a class="l-{k}" href="/loja/{k}/">{v}<small>{LOJA_SUB[k]}</small></a>' for k, v in LOJA.items()) + "</div>")
    escrever("/", pagina(f"{NOME}: ofertas de beleza e moda feminina", "Ofertas de beleza e moda feminina com desconto real: Shopee, Shein, Mercado Livre e Amazon.", "/",
                         feed("Ofertas para você", ofertas, cats, ofertas, hero), cats=cats))

    for c in cats:
        itens = [o for o in ofertas if o["categoria"] == c]
        cam = f"/categoria/{slug(c)}/"
        urls.append(cam)
        escrever(cam, pagina(f"{c.capitalize()}: ofertas e promoções | {NOME}", f"As melhores ofertas de {c} com desconto real.", cam,
                             feed(f"{c.capitalize()}: melhores ofertas", itens, cats, ofertas), cats=cats, ativo=c))

    MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
    hoje = date.today()
    quando = f"{MESES[hoje.month - 1]} de {hoje.year}"
    for c in cats:
        itens = sorted([o for o in ofertas if o["categoria"] == c], key=lambda o: (o["nota"] or 0) * 12 + min(o["desconto"], 60), reverse=True)[:12]
        if len(itens) < 3:
            continue
        cam = f"/melhores/{slug(c)}/"
        urls.append(cam)
        nome = c.capitalize()
        lista = json.dumps({"@context": "https://schema.org", "@type": "ItemList", "name": f"Melhores ofertas de {c} em {quando}",
                            "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE_URL}/oferta/{o['slug']}/", "name": o["titulo"]} for i, o in enumerate(itens)]}, ensure_ascii=False)
        corpo = (f'<div class="texto"><h1>Melhores ofertas de {e(c)} em {quando}</h1>'
                 f'<p>Reunimos as {len(itens)} melhores ofertas de {e(c)} que estão no ar agora. Para entrar na lista, o produto precisa ter desconto real, '
                 f'boa avaliação dos compradores e preço dentro da faixa que já vimos antes, para você não cair em promoção inflada.</p>'
                 f'<p class="meta">Lista atualizada em {hoje.strftime("%d/%m/%Y")}. Os preços mudam o tempo todo: confira o valor final na loja.</p></div>'
                 f'<div class="grade">{"".join(card(o) for o in itens)}</div>'
                 f'<div class="texto"><p>Quer ver mais? Veja <a href="/categoria/{slug(c)}/"><strong>todas as ofertas de {e(c)}</strong></a> '
                 f'ou entre no nosso grupo do WhatsApp para receber os achadinhos antes de acabarem.</p></div>')
        escrever(cam, pagina(f"Melhores ofertas de {c} em {quando} | {NOME}", f"As {len(itens)} melhores ofertas de {c} hoje, com desconto real e boas avaliações.", cam,
                             corpo, f'<script type="application/ld+json">{lista}</script>', cats=cats))

    for k, nome in LOJA.items():
        itens = [o for o in ofertas if o["loja"] == k]
        cam = f"/loja/{k}/"
        urls.append(cam)
        escrever(cam, pagina(f"Ofertas {nome} de beleza e moda | {NOME}", f"Ofertas da {nome} em beleza e moda feminina.", cam,
                             feed(f"Ofertas {nome}", itens, cats, ofertas), cats=cats))

    for o in ofertas:
        cam = f"/oferta/{o['slug']}/"
        urls.append(cam)
        loja = LOJA.get(o["loja"], o["loja"])
        link = o["link_afiliado"] or o["url"]
        hist = con.execute("SELECT preco FROM historico_preco WHERE loja=? AND id_loja=?", (o["loja"], o["id_loja"])).fetchall()
        minimo = min([h["preco"] for h in hist] + [o["preco"]])
        de = f'<span class="de">{brl(o["preco_original"])}</span>' if o["preco_original"] else ""
        corpo = (f'<article class="produto"><a class="foto" href="{e(link)}" rel="sponsored nofollow noopener" target="_blank">{foto(o)}</a><div>'
                 f'<span class="off">{o["desconto"]:.0f}% OFF</span><h1>{e(o["titulo"])}</h1>'
                 f'<div class="precos"><span class="preco">{brl(o["preco"])}</span>{de}</div>'
                 f'<p class="meta">Vendido por {loja} · menor preço que registramos: {brl(minimo)}</p>'
                 f'<p class="acoes"><a class="btn pegar grande" href="{e(link)}" rel="sponsored nofollow noopener" target="_blank">Pegar oferta na {loja}</a> '
                 f'<a class="btn zap grande" href="{e(zap_link(o))}" target="_blank" rel="noopener">{ICO_ZAP} Compartilhar</a></p>'
                 f'<p class="aviso">Link de afiliado. Preço e estoque podem variar. Última verificação: {e((o["atualizado_em"] or "")[:10])}.</p></div></article>')
        schema = ('<script type="application/ld+json">' + json.dumps({
            "@context": "https://schema.org", "@type": "Product", "name": o["titulo"], "image": o["imagem"] or "",
            "offers": {"@type": "Offer", "priceCurrency": "BRL", "price": f'{o["preco"]:.2f}', "url": f"{SITE_URL}{cam}",
                       "availability": "https://schema.org/InStock"}}, ensure_ascii=False) + "</script>")
        escrever(cam, pagina(f'{o["titulo"]} com {o["desconto"]:.0f}% OFF | {NOME}', f'{o["titulo"]} por {brl(o["preco"])} na {loja}. Veja o histórico e aproveite.', cam, corpo, schema, cats=cats))

    escrever("/sobre/", pagina(f"Sobre | {NOME}", "Quem somos e como selecionamos as ofertas.", "/sobre/",
        f'<div class="texto"><h1>Sobre o {NOME}</h1><p>Garimpamos ofertas de beleza e moda feminina e só publicamos o que tem desconto real e boas avaliações.</p></div>', cats=cats))
    escrever("/aviso-afiliado/", pagina(f"Aviso de afiliado | {NOME}", "Como ganhamos comissão com os links.", "/aviso-afiliado/",
        '<div class="texto"><h1>Aviso de afiliado</h1><p>Somos afiliados da Shopee, Shein, Mercado Livre e Amazon. Quando você compra por um link nosso, podemos receber uma comissão, sem custo extra para você. Isso não influencia o preço nem a seleção das ofertas.</p></div>', cats=cats))

    pagina_postar(ofertas)

    sm = "".join(f"<url><loc>{SITE_URL}{u}</loc></url>" for u in urls)
    (SAIDA / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>', encoding="utf-8")
    (SAIDA / "robots.txt").write_text(("User-agent: *\nDisallow: /\n" if ESCONDER else f"User-agent: *\nAllow: /\nDisallow: /postar/\nDisallow: /gerador-instagram/\nSitemap: {SITE_URL}/sitemap.xml\n"), encoding="utf-8")
    print(f"Site gerado em {SAIDA}: {len(ofertas)} ofertas, {len(cats)} categorias, {len(urls)} URLs")


if __name__ == "__main__":
    main()
