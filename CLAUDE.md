# hafferi-pr-review

Benchmark público que compara duas stacks de revisão de PR nos mesmos PRs:
A (grátis: CodeAnt, Semgrep, Gitleaks, Trivy, dependency-review) e
B (Claude via claude-code-action com o plugin code-review).

## Estrutura
- app/: API Node 24 + TypeScript + Express + Postgres (docker compose). Testes com Vitest + supertest.
  Clean architecture: src/domain (entidades e erros), src/application (ports e use cases),
  src/infrastructure (Postgres, arquivos), src/http (Express: rotas, middlewares, schemas).
  Dependências só apontam para dentro: http e infrastructure dependem de application, que depende de domain.
- deploy/k8s, deploy/terraform: manifests e IaC corretos, base que os casos estragam.
- casos/: por caso, NN-nome.patch (git diff contra o main, sem commit) e NN-nome.pr.md (1ª linha: título da PR e da mensagem de commit; resto: descrição). Cada patch aplica sozinho no main.
- stacks/free, stacks/claude: workflows e configs de cada stack.
- scripts/: espelhar.sh, abrir-prs.sh e revelar.sh (bash, Git Bash no Windows e Linux); coletar.py, placar.py e montar-avaliacao.py (Python 3, só biblioteca padrão + gh CLI). montar-avaliacao.py gera em docs/ o prompt de avaliação cega independente, sem pistas de quem é cada revisor. revelar.sh confere o sha256 do gabarito com o README, exige tudo com nota e copia gabarito e chave cega para resultados/
- resultados/: prs.csv (gerado pelo abrir-prs.sh), achados.csv, execucoes.csv e para-nota.csv (gerados pelo coletar.py; as notas digitadas no para-nota.csv são preservadas) e PLACAR.md. PLACAR.md é gerado, nunca editado à mão.
- Valores de classificacao: pegou, extra_real, falso_positivo, ruido. utilidade: 0, 1 ou 2. severidade_ok: sim ou nao.
- REGRAS.md: regras de revisão iguais para as duas stacks.
- docs/: notas locais de ideia e decisões. Ignorado pelo git, nunca sobe.

## Regras
- O gabarito.yaml nunca entra neste repo nem nos espelhos. Ele fica em ../arena-privado/. Não copiar o conteúdo dele para nenhum arquivo do repo.
- Os espelhos recebem só app/, deploy/, REGRAS.md e a pasta da stack. Nunca casos/, scripts/, docs/, resultados/ nem este arquivo.
- Caso de teste não tem pista: nada de comentário, TODO, nome de variável ou mensagem de commit que entregue o problema.
- Nenhum segredo real em lugar nenhum. Segredo plantado é falso, gerado na hora, sem formato de token de provedor.
- Toda action fixada por SHA completo do commit, com a tag num comentário ao lado. Conferir o SHA com gh api antes de escrever.
- Workflows só com pull_request, nunca pull_request_target. Permissões mínimas por job.
- Arquivos do repo para o Claude (este CLAUDE.md, REGRAS.md) descrevem o estado atual e as regras, de forma idempotente: sem histórico, sem justificativa de decisão.
- Commits e push são feitos por mim. Nunca rodar git commit nem git push. Nunca adicionar Co-Authored-By.
- Antes de criar repositório, mexer em secret ou abrir PR: me mostrar o comando e esperar meu ok.
- Código, README e commits em inglês (Conventional Commits). Comentários no código só quando indispensáveis. Conversa comigo em português.
- Antes de dizer que terminou: npm test, npm run lint e actionlint nos workflows, e mostrar a saída.
