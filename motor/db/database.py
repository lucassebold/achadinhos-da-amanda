import sqlite3
from datetime import datetime, timezone
from motor import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS ofertas (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  loja TEXT NOT NULL,
  id_loja TEXT NOT NULL,
  titulo TEXT NOT NULL,
  categoria TEXT DEFAULT '',
  preco REAL NOT NULL,
  preco_original REAL,
  desconto REAL DEFAULT 0,
  nota REAL,
  imagem TEXT DEFAULT '',
  url TEXT NOT NULL,
  link_afiliado TEXT DEFAULT '',
  atualizado_em TEXT,
  primeira_vez TEXT,
  publicado_whatsapp INTEGER DEFAULT 0,
  publicado_instagram INTEGER DEFAULT 0,
  UNIQUE(loja, id_loja)
);
CREATE TABLE IF NOT EXISTS historico_preco (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  loja TEXT, id_loja TEXT, preco REAL, data TEXT
);
"""


def conectar():
    config.DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(config.DB_PATH)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    try:  # bancos antigos (cache do CI) nao tem a coluna
        con.execute("ALTER TABLE ofertas ADD COLUMN primeira_vez TEXT")
        con.execute("UPDATE ofertas SET primeira_vez = atualizado_em WHERE primeira_vez IS NULL")
        con.commit()
    except sqlite3.OperationalError:
        pass
    return con


def salvar(con, o):
    agora = datetime.now(timezone.utc).isoformat()
    con.execute(
        """INSERT INTO ofertas (loja,id_loja,titulo,categoria,preco,preco_original,desconto,nota,imagem,url,link_afiliado,atualizado_em,primeira_vez)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
           ON CONFLICT(loja,id_loja) DO UPDATE SET titulo=excluded.titulo,categoria=excluded.categoria,
             preco=excluded.preco,preco_original=excluded.preco_original,desconto=excluded.desconto,
             nota=excluded.nota,imagem=excluded.imagem,url=excluded.url,
             link_afiliado=excluded.link_afiliado,atualizado_em=excluded.atualizado_em""",
        (o["loja"], o["id_loja"], o["titulo"], o.get("categoria", ""), o["preco"], o.get("preco_original"),
         o.get("desconto", 0), o.get("nota"), o.get("imagem", ""), o["url"], o.get("link_afiliado", ""), agora, agora),
    )
    con.execute("INSERT INTO historico_preco (loja,id_loja,preco,data) VALUES (?,?,?,?)",
                (o["loja"], o["id_loja"], o["preco"], agora))
    con.commit()


def melhor_preco_historico(con, loja, id_loja):
    r = con.execute("SELECT MIN(preco) m FROM historico_preco WHERE loja=? AND id_loja=?", (loja, id_loja)).fetchone()
    return r["m"]
