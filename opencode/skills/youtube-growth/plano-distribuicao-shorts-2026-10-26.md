# PLANO DE DISTRIBUIÇÃO — YouTube Shorts FVS7

Criado: 2026-10-26 | Base: GA4 (28d), YouTube Analytics, history.json, check_24h, logs do Buffer

---

## 1. Diagnóstico (fatos)

| Métrica | Valor |
|---|---|
| Canal orgânico vídeo no GA4 | **194 sessões/28d** — melhor canal real do site |
| Sessões orgânicas (busca) | 15/28d — SEO ainda não joga |
| Estado real do canal (sincronizado 26/10) | **86 públicos / 18 agendados / 3 privados** |
| Fila real de publicação | 18 vídeos → **cadência 2/dia até 04/11** |
| Views por vídeo (24h, recentes) | 1–11 — teste do algoritmo ainda reprova quase tudo |
| TikTok | 10/10 agendados, **06:00 BRT** (27/10→05/11), 7 vídeos piloto na frente |
| Reels / outras plataformas | **não existem** — decisão do usuário: só YouTube + TikTok |
| Comentários CTA | **43/43 vídeos públicos com CTA** (fixar é manual no Studio) |

### Causas-raiz da baixa distribuição
1. 🔴 **Formato antigo reprova no teste** — prova do teste A/B 07–13/10 (lido em 26/10):

   | Grupo | Retenção média | Views média (28d) |
   |---|---|---|
   | **Piloto** (roteiro novo ≤30s, hook ≤8 palavras) | **48,0%** | **48,6** |
   | Controle** (formato antigo) | 21,7% | 18,9 |

   Critério de decisão do teste (≥4/7 acima da baseline + média > controle): **5/7 venceram → adotar formato piloto como padrão oficial.** Ainda falta para a meta de 60% de retenção — sobra o hook dos primeiros 3s.

2. 🔴 **Fila restante está 100% no formato antigo** — os 18 vídeos a publicar têm **34–56s** (gate do Shorts da skill: ≤30s). Nenhum segue o padrão que provou 48%. **É o gargalo do próximo ciclo.**

3. ✅ **TikTok truncado (resolvido)** — token inválido + REST morto → GraphQL; fila reabastecida às 06:00 BRT.

4. ✅ **Cegueira de dados (resolvido)** — `check_24h.py` tinha `KeyError: 'video.id'`; a API devolve a coluna `video`. Gate de retenção voltou a funcionar.

5. ✅ **Histórico dessincronizado (resolvido)** — 42 vídeos constavam como "scheduled" mas já eram públicos; fila real é 18, não 54.

6. 🟡 **Fila apertando** — com 2/dia os 18 vídeos acabam em **04/11**. Precisa de produção nova no formato piloto.

7. 🟡 **Zero engajamento pós-publicação** — CTA comentado em todos, mas **pin é manual no Studio** e não há respostas nos primeiros minutos.

---

## 2. Plano (4 frentes)

### Fase A — Reparar a tubulação (imediato, 1–2 dias)
| # | Ação | Feito por | Status |
|---|---|---|---|
| A1 | Reautenticar Buffer (token inválido) e rodar `tiktok-buffer-fill` — devolve 1 post/dia ao TikTok | usuário (link de auth) + automação | ✅ feito 26/10 — nova API key GraphQL, fila reabastecida |
| A2 | Corrigir `check_24h.py`: coluna `video` em vez de `video.id` → gate de retenção volta a funcionar | agente | ✅ feito 26/10 |
| A3 | Comentar CTA no vídeo pendente e pinar no Studio | agente + usuário (pin) | ✅ feito 26/10 — **43/43 vídeos públicos com CTA** (pin é manual) |
| A4 | Rodar `check_24h` + marcar os 3 rechecks vencidos em `pending_checks.json` | agente | ✅ feito 26/10 |
| A5 | Agendar os 7 vídeos `uploaded` (privados) nos slots livres | agente | ✅ feito 26/10 — agenda 2/dia até 04/11 |
| A6 | Trocar TikTok para 06:00 BRT (cancelar fila 19:00 + reabastecer) | agente | ✅ feito 26/10 — 10 posts agendados, 06:00 BRT |

### Fase B — Formato em escala (semanal, contínuo)
| # | Ação | Feito por | Status |
|---|---|---|---|
| B1 | **Adotar o padrão piloto como oficial** na video-creator (roteiro 65–75 palavras, hook ≤8 palavras com número+dor, ≤30s, CTA de marca só após 3s) | agente | 🟡 pendente — teste A/B validado (48,0% vs 21,7%), falta gravar nos prompts |
| B2 | Meta de retenção: subir de 48% → **>60%** iterando só o hook (2–3 variações por tema, medir 7 dias) | agente + leitura semanal | 🟡 pendente |
| B3 | Manter 2/dia no YouTube (12:00 e 00:00 BRT) e produzir o lote de novembro antes de 04/11 | agente (video-creator) | 🟡 pendente — **fila real acaba 04/11** |
| B4 | Leitura semanal toda segunda: retenção, views, gate — registrar em `relatorio-performance-*.md` | agente | 🟡 pendente |

### Fase C — Multiplataforma (novos canais, mesmos ativos)
| # | Ação | Feito por | Status |
|---|---|---|---|
| C1 | **Instagram Reels** | — | ❌ **descartado pelo usuário em 26/10** — funil definido: YouTube Shorts + TikTok |
| C2 | TikTok: fila cheia (10 agendados rolantes) com cron diário | automação | ✅ ativo — 10/10 agendados, 06:00 BRT, 27/10→05/11,MPV |
| C3 | TikTok prioriza os vídeos de maior retenção na fila | agente | ✅ 26/10 — 7 vídeos piloto ocuparam os 7 primeiros slots |
| C4 | (Opcional, fase 2) LinkedIn/ Kwai — avaliar só depois de TikTok rodando | decisão futura | pendente |

### Fase D — Loop de conversão (distribuição que traz cliente)
| # | Ação | Feito por |
|---|---|---|
| D1 | Comentário fixado com UTM (`utm_source=youtube&utm_medium=shorts&utm_campaign=<id>`) em **todo** vídeo novo (automático no `publish-now`; nos agendados, rodar `comment` pós-publicação) | agente |
| D2 | Responder os primeiros comentários nas 2–4h após publicar | agente/usuário |
| D3 | GA4: monitorar sessões por `utm_source` (youtube/tiktok/instagram) — meta: **194 → 400 sessões de vídeo/mês** em 60 dias | agente (relatório semanal) |
| D4 | Nos posts do TikTok/Reels, CTA de bio → diagnóstico grátis (já existe a URL com UTM) | mantido |

---

## 3. Metas por fase (marcos mensuráveis)

| Prazo | Métrica | De → Para |
|---|---|---|
| 2 semanas | Retenção média (formato piloto) | 48% → **>55%** |
| 30 dias | Views médias por Short | ~20–50 → **≥100** |
| 30 dias | Vídeos ativos no TikTok | fill quebrado → **1/dia contínuo** |
| 30 dias | Plataformas distribuídas | 2 → **3** (Instagram Reels no ar) |
| 60 dias | Sessões GA4 vindas de vídeo | 194/mês → **400/mês** |
| 60 dias | Inscritos / comentários por vídeo | ~0 → **engajamento base ≥1 comentário/vídeo** |

## 4. Regras de ouro (não negociáveis)
1. Nada de subir volume sem ler retenção antes — gate **>60%** para escalar.
2. Toda descrição e título começam com a keyword (regra da youtube-growth).
3. Nunca afirmar publicação sem confirmar na plataforma (YouTube/Buffer/TikTok/Instagram).
4. Distribuição nova só entra depois que a tubulação atual (Fase A) estiver verde.
