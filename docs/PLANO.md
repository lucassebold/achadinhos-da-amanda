# Achadinhos da Amanda: Plano

Nicho: beleza e moda feminina. Custo: o menor possível.
Marca: "Achadinhos da Amanda" (bolsa verde-oliva com coração dourado, fundo creme, emojis 💗👛).

## Programas de afiliado
| Programa | Status | Observação técnica |
|---|---|---|
| Shopee | tem conta | API GraphQL de afiliados (gera link curto e lista ofertas) |
| Mercado Livre | tem conta | Sem API pública de link; usar a tag/ferramenta de afiliados |
| Shein | tem conta | Sem API pública; links via painel/ferramenta |
| Amazon | falta conta | Associados: precisa de 3 vendas em 180 dias para liberar a PA-API |

## Fases
- [ ] Fase 0: contas, domínio, perfis (Lucas, quase pronto)
- [ ] Fase 1: motor de ofertas (coleta, filtro, link afiliado, banco)
- [ ] Fase 2: site com SEO
- [ ] Fase 3: WhatsApp (grupo atual com 18 membros, depois Canal)
- [ ] Fase 4: Instagram com imagens de IA (produto nunca alterado, só o cenário)
- [ ] Fase 5: métricas e escala (sem Telegram/Pinterest por enquanto)

## Regras
1. Imagem de IA: foto real do produto, IA muda só o cenário.
2. Sem bots não oficiais de WhatsApp (risco de banimento).
3. Aviso de afiliado visível no site e nas postagens.
4. Preço sempre com "pode variar".

## Estrutura
- `motor/`: coletores, geração de links, banco
- `site/`: site de promoções
- `social/`: WhatsApp e Instagram
- `assets/marca/`: identidade visual
- `docs/`: planejamento
