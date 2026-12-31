---
name: site-suspension
description: "Mecanismo padronizado e reversível para suspender e reativar sites administrados pela FVS7, com fluxo automatizado de ponta a ponta. Use quando o usuário solicitar 'suspender' ou 'ativar' um site, ou perguntar sobre estado de suspensão, página de indisponibilidade ou como reverter uma suspensão."
---

# Site Suspension — FVS7

Skill global da FVS7 para suspender e reativar sites de forma **padronizada, reversível, segura e automatizada**.

## Comandos reconhecidos

| Comando | Ação |
|---|---|
| `suspender` | Fluxo completo automatizado: toggle no repo → testes + build → commit → push → verificar deploy → confirmar suspensão no ar |
| `ativar` | Fluxo completo automatizado: remover toggle → testes + build → commit → push → verificar deploy → confirmar site normal no ar |
| `estado da suspensão` / status | Apenas verificar o estado atual (leitura), sem alterar nada |

**Autorização prévia e restrita:** para os comandos `suspender` e `ativar` em projetos administrados pela FVS7, o fluxo completo (incluindo commit, push e verificação de deploy) é **pré-autorizado** — executar de ponta a ponta **sem solicitar confirmação a cada etapa**. Essa autorização NÃO se estende a: outros projetos, outros comandos, outras alterações de código, mudanças de DNS/Cloudflare account, ou qualquer operação fora do escopo desta skill.

Ao receber "suspender" ou "ativar": não fazer perguntas desnecessárias, identificar o projeto atual automaticamente, verificar o estado antes de agir e executar. Se houver ambiguidade real (diretório não é um projeto conhecido, estado conflitante), parar e perguntar — uma pergunta é permitida nesses casos.

## Princípios obrigatórios

1. **Reversibilidade total.** Todo mecanismo implementado deve poder ser desativado sem perda de nada. Se não houver caminho seguro de reversão, não implementar — explicar e propor alternativa.
2. **Idempotência.** Rodar `suspender` duas vezes não pode duplicar nada nem quebrar nada (segunda execução: reportar "já está suspenso"). Rodar `ativar` sem suspensão ativa: reportar "já está ativo" e parar.
3. **Controle independente por projeto.** O estado de suspensão vive DENTRO de cada projeto. Suspender um site não pode tocar em nenhum outro.
4. **Preservação integral.** Nenhum arquivo, conteúdo, página, banco ou configuração original é excluído. Suspensão = interceptar, nunca apagar.
5. **Aparência de erro padrão.** A página de suspensão deve parecer uma página de erro padrão — estilo **404 Not Found** (não encontrada), servida com status HTTP 404 quando a plataforma permitir. Um 404 é um status real e legítimo que o próprio servidor emite; não simula falha de infraestrutura.
   - **Erro de DNS não pode ser simulado pelo site.** Falhas de DNS (ex.: `ERR_NAME_NOT_RESOLVED`) ocorrem ANTES da requisição chegar a qualquer servidor — a página não tem como reproduzi-las. O único modo real de produzir esse efeito é remover/alterar registros DNS no provedor do domínio, o que exige autorização explícita e está fora do escopo local desta skill (ver Regras de segurança).
   - Nunca simular erros 500, "servidor fora do ar" ou mensagens que prometem restabelecimento.

## Regras de segurança (não negociáveis)

Nunca, em nenhuma circunstância:

- `git reset --hard`, `git clean -fd`, `git push --force` / `--force-with-lease` destrutivo, ou qualquer comando que descarte trabalho.
- Sobrescrever alterações de terceiros (commits do cliente durante a suspensão ficam intactos).
- Commitar arquivos que não pertencem à operação (toggle, estado, e nada mais).
- Alterar a branch principal sem primeiro verificar a configuração do projeto (workflow de CI, branch de produção declarada).
- Expor tokens, credenciais ou variáveis secretas (nunca commitar `.env`, nunca ecoar segredos no output).
- Alterar DNS, domínio, nameservers ou configurações de conta Cloudflare/registrar.
- Executar `rm -rf`, `DROP`, `TRUNCATE` ou comandos destrutivos equivalentes.
- Interromper serviços de terceiros: APIs, e-mails, webhooks, bancos de dados, pagamentos.

**Regras de interrupção (stop-and-report):** interromper o fluxo imediatamente e informar o problema, sem improvisar, se:

- Push for rejeitado ou houver conflito (pull/rebase só se for trivial e seguro; senão, parar).
- O build ou os testes falharem — **nunca deployar com testes falhando**.
- Houver alterações pendentes externas à suspensão que não puderem ser preservadas com segurança.
- O estado atual contradizer o comando (ex.: `suspender` com projeto já suspenso).

## Regra crítica: a flag vive no repositório, não no ambiente local

O build de CI (GitHub Actions, Cloudflare Pages) **não herda variáveis de ambiente locais**. Um toggle só em `.env` ou variável local suspende o build local mas **não suspende o site no ar** após commit+push (erro real ocorrido e corrigido em produção).

Portanto, em todo projeto, o toggle de suspensão é um **arquivo commitado na branch de produção**:

- **Suspender** = `suspension/ON` presente e commitado (ou o arquivo de estado do projeto marcando SUSPENSO).
- **Ativar** = `suspension/ON` removido via `git rm` + commit.

Variável de ambiente `SITE_SUSPENDED` é permitida apenas como **override manual** (CI configurado, testes pontuais, emergência) — nunca como única fonte.

---

# COMANDO: suspender

## Fluxo automatizado (executar de ponta a ponta)

### 1. Identificar o projeto e a arquitetura

- Confirmar diretório de trabalho (raiz do projeto). Detectar arquitetura inspecionando o repo (nunca presumir): `astro.config.*` → Astro; `next.config.*` → Next.js; `vite.config.*` + react → Vite/React; `package.json` com apenas `build` → estático com bundler; HTML solto → estático puro; `wrangler.*` → Cloudflare Pages/Worker.
- Identificar **como o site é publicado**: workflow de CI (`.github/workflows/*`), integração Git→Cloudflare Pages, wrangler, outro. Anotar a **branch de produção** declarada no workflow (nunca assumir sem verificar).

### 2. Verificar estado do Git e preservar alterações alheias

- `git status --short` + branch atual (`git branch --show-current`) + remoto (`git remote -v`).
- Identificar alterações pendentes que NÃO fazem parte da suspensão. **Preservá-las**: commitar apenas os arquivos da operação (toggle/estado), stage sempre por caminho explícito — nunca `git add .` / `git add -A`.
- Branch correta: garantir que o push vai para a branch de produção verificada no passo 1.

### 3. Verificar idempotência

- Ler o estado atual (`suspension/STATE.md`, presença de `suspension/ON`, último commit). Já suspenso → reportar e parar.

### 4. Garantir o mecanismo (se ainda não existir)

- Se o mecanismo de suspensão ainda não existe no projeto, implementá-lo (ver "Mecanismos por arquitetura" abaixo) seguindo o princípio da menor alteração possível e a página-padrão. Se a arquitetura não permitir implementação segura, **parar**: explicar e propor alternativa — sem deploy.

### 5. Ativar o toggle

- Criar/assegurar `suspension/ON` (e atualizar `suspension/STATE.md`).

### 6. Testes + build de produção

- Executar o build de produção (mesmo comando do CI).
- Validar a saída (ver "Validação padrão" abaixo). Falha → **interromper e reportar**; nada é commitado.

### 7. Commit

- Mensagem exata: `chore: suspend website`
- Incluir apenas: `suspension/ON`, `suspension/STATE.md` e (se primeira vez) os arquivos do mecanismo.
- Alterações alheias pendentes permanecem no working directory, intactas.

### 8. Push

- `git push` para a branch de produção detectada. Push rejeitado/conflito → interromper e reportar. Nunca force push.

### 9. Verificar o deploy (não confundir push com deploy)

- Push bem-sucedido ≠ site publicado. Verificar o status real:
  - **GitHub Actions:** `gh run list --branch <prod>` / `gh run watch <run-id>` até concluir; falha no run → reportar.
  - **Cloudflare Pages (integração Git):** verificar o deployment no dashboard/API quando disponível; se não houver acesso, registrar isso.
  - **wrangler/CLI:** conferir o log de execução quando houver.
- Aguardar a conclusão (polling; a conclusão pode levar minutos).

### 10. Confirmar a suspensão no ar (fonte da verdade: o domínio)

- `curl` no domínio de produção real e verificar:
  - HTTP 404 (status real quando o método suporta; senão 200 com o HTML de 404).
  - Presença da assinatura "404 Not Found" no HTML.
  - `noindex` presente.
- Testar ao menos 1 rota interna além da home.
- **Não conseguir verificar?** Informar isso claramente ao usuário — nunca afirmar "suspenso" sem evidência do domínio.

### 11. Reportar

- Commit + link do run de CI, resultado do curl no domínio, e estado final.

---

# COMANDO: ativar

## Fluxo automatizado (executar de ponta a ponta)

### 1. Estado do Git

- Mesma checagem do `suspender` (branch, remoto, alterações pendentes alheias → preservar).

### 2. Idempotência

- Não suspenso (sem `suspension/ON`) → reportar "Este projeto não está suspenso" e parar.

### 3. Desativar o toggle

- `git rm suspension/ON` + atualizar `suspension/STATE.md` (novo registro no histórico, status ATIVO).
- **Nunca apagar** a página de suspensão nem o mecanismo — ficam versionados e inativos, prontos para reuso.
- Nunca reverter commits legítimos feitos durante a suspensão; a reversão desativa SOMENTE o toggle.

### 4. Testes + build de produção

- Build normal e validação: todas as rotas públicas voltam ao conteúdo real (apenas a própria `/suspended/` pode conter o texto — está inativa). Falha → interromper.

### 5. Commit

- Mensagem exata: `chore: reactivate website`
- Apenas os arquivos da operação.

### 6. Push

- Para a branch de produção detectada. Conflito → interromper e reportar.

### 7. Verificar o deploy

- Igual ao `suspender` (status real do CI/deployment, não só o push).

### 8. Confirmar no domínio

- `curl` no domínio: home + rotas internas com conteúdo real, sem página de suspensão, títulos originais presentes.
- Não conseguir verificar → informar claramente.

---

# Validação padrão (local, antes de qualquer commit)

1. **Estado suspenso:** build gera todas as rotas com a página de suspensão (contar páginas totais × páginas suspensas — devem bater, inclusive rotas acessadas diretamente).
2. **Estado ativo:** build gera todas as rotas com o conteúdo original (zero rotas suspensas).
3. **Toggle testado nos dois sentidos** na mesma sessão (ativar/desativar e rebuild) — o ciclo completo.
4. Página de suspensão: visual de erro 404 padrão, `noindex`, sem tracking, sem identidade de marca, responsiva. Status HTTP 404 quando o método suporta.
5. A variável de controle não aparece em nenhum HTML publicado.
6. Build sem erros. Declarar explicitamente o que não foi possível testar.

# Mecanismos por arquitetura

## Astro estático — mecanismo validado em produção (preferencial)

- `src/config/site.ts`: leitura do toggle (`fs.existsSync('suspension/ON')`, com override por env `SITE_SUSPENDED`).
- `src/middleware.ts` (build-time): se suspenso, `Astro.rewrite('/suspended/')` para toda rota — HTML da suspensão servido na URL original (sem redirects, sem loops, cobre acesso direto).
- `src/pages/suspended.astro`: página de suspensão (usar template abaixo), com `Astro.response.status = 404` no frontmatter para emitir **status HTTP 404 real**.
- Toggle: presença de `suspension/ON` commitado.

## Método A — Interceptor de build (sites estáticos: Vite/React, HTML estático)

- `suspension/index.html` na raiz; passo pós-build copia a página para o diretório de saída (hook `closeBundle` no Vite, script npm, etc.) quando o toggle está ativo. Nunca alterar os fontes das páginas reais.

## Método B — Middleware/edge (Next.js SSR, Cloudflare Worker)

- `middleware.ts` reescreve todas as rotas para a página de suspensão quando o toggle (arquivo commitado leído em build para conteúdo estático, ou env do deploy para runtime) está ativo. Nunca apagar middleware preexistente — apenas adicionar/remover o ramo de suspensão.

## Cloudflare Pages

- Preferir a integração Git→Pages (build automático no push). Alternativa: `_redirects` incluído na saída de build quando ativo. Publicar manualmente via wrangler somente quando a integração não existir.

## Sites não suspensíveis com segurança

Sem build controlável nem runtime interceptável (ex.: WordPress gerenciado, SaaS fechado) → **não implementar**: explicar o motivo técnico e apresentar alternativas.

---

# Estado da suspensão (por projeto)

Diretório `suspension/` na raiz:

```
suspension/
├── STATE.md        # estado + receita de reversão (fonte da verdade)
└── ON              # marcador: presente+commitado = SUSPENSO; ausente = ATIVO
```

## `suspension/STATE.md` — obrigatório

```markdown
# Estado de suspensão — <nome do projeto>

## Estado atual
- status: SUSPENSO | ATIVO
- desde: <data/hora>
- por: <contexto>

## Arquitetura detectada
- stack: <Astro / Next.js / Vite+React / estático / Worker / ...>
- publicação: <workflow de CI / integração Git→Cloudflare / wrangler ...>
- branch de produção: <branch>

## Método usado
<Descrição curta do mecanismo e dos arquivos envolvidos.>

## Toggle
<Suspender = X; Ativar = Y.>

## Ponto de reversão
<Registro EXATO de como desativar, lendo só este arquivo.>

## Histórico
- <data>: <evento> (<commit>)
```

Leia antes de qualquer ação; atualize após qualquer ação.

---

# Página de suspensão (template)

Requisitos: visual de **erro 404 padrão** (estilo página default de servidor nginx/Apache) — título "404 Not Found", mensagem "The requested URL was not found on this server."; status HTTP 404 quando a plataforma permitir; nenhuma menção a suspensão, manutenção, "em breve", prazo ou identidade da agência; **sem personalização por projeto** (o objetivo é parecer uma página de erro default, não uma página construída); fundo branco, tipografia sans-serif, sem dependências externas (funciona offline, sem CDN); `<meta name="robots" content="noindex, nofollow">`; sem JS obrigatório, sem tracking, sem links do projeto.

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex, nofollow">
  <title>404 Not Found</title>
  <style>
    * { margin: 0; box-sizing: border-box; }
    body {
      min-height: 100dvh;
      display: grid; place-items: center;
      background: #fff; color: #1a1a1a;
      font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
      padding: 24px; text-align: center;
    }
    main { max-width: 34rem; }
    h1 { font-size: 2rem; font-weight: 500; margin-bottom: .5rem; }
    p { font-size: .95rem; color: #555; }
    .server { margin-top: 1.5rem; font-size: .8rem; color: #999; }
  </style>
</head>
<body>
  <main>
    <h1>404 Not Found</h1>
    <p>The requested URL was not found on this server.</p>
    <div class="server">nginx</div>
  </main>
</body>
</html>
```

**Sobre erro de DNS:** falhas de DNS (`ERR_NAME_NOT_RESOLVED`, `DNS_PROBE_FINISHED_NXDOMAIN`) ocorrem ANTES da requisição chegar a qualquer servidor — o site não tem como simulá-las com HTML. O único modo real de produzir esse efeito é remover/alterar registros DNS no provedor do domínio, o que exige autorização explícita do usuário e está fora do escopo desta skill (alterações em contas externas). Não simular DNS em HTML.

**Status HTTP por método:** Astro (`Astro.response.status = 404` no frontmatter) e Workers/SSR (`new Response(html, { status: 404 })`) suportam status real. Saída estática interceptada por cópia de arquivo em geral serve 200 com o HTML de 404 — aceitável; documentar no `STATE.md` qual é o caso do projeto.

---

# Cloudflare — integração e verificação de deploy

1. **Identificar a integração** inspecionando o repo (workflow de GitHub Actions, `wrangler.*`, deploy hooks) — nunca presumir.
2. **Priorizar o deploy automático** já configurado (GitHub Actions ou integração Git→Cloudflare Pages). Push dispara; a skill aguarda e verifica.
3. **Verificar o status real da publicação**: sucesso do push NÃO é deploy confirmado. Checar o run/deployment e, como fonte da verdade final, o conteúdo servido no domínio de produção via `curl`.
4. **Sem acesso à verificação?** Declarar explicitamente: "Não consegui verificar a publicação" — nunca afirmar sucesso sem evidência.

---

# Como invocar

Em qualquer projeto aberto pelo OpenCode:

- "suspender" / "suspenda este site" → fluxo completo automatizado de suspensão
- "ativar" / "reativar o site" → fluxo completo automatizado de reativação
- "verificar estado da suspensão" → apenas leitura de `suspension/STATE.md` + estado do repo

Escopo da automação: exclusivamente projetos administrados pela FVS7 e os dois comandos acima. Qualquer outra operação segue as regras de autorização padrão do AGENTS.md.
