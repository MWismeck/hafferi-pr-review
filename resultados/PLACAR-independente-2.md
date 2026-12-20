# Scoreboard

| Metric | A (free) | B (Claude) | A+B |
|---|---|---|---|
| F1 | 53.2% | 95.7% | 66.4% |
| Recall (planted problems caught) | 100.0% (24/24) | 91.7% (22/24) | 100.0% (24/24) |
| Precision (real findings) | 36.2% (42/116) | 100.0% (31/31) | 49.7% (73/147) |
| Noise per PR | 2.64 | 0.00 | 2.64 |
| Usefulness (0-2) | 1.28 | 2.00 | 1.44 |
| Severity right when caught | 94.6% | 100.0% | 97.1% |
| Median minutes to finish | 1.6 | 0.8 | 1.6 |
| Consistency between rounds | 100.0% | 83.3% | 100.0% |
| Cost per PR (USD) | – | 0.071 | 0.071 |

## Recall by category

| Category | A (free) | B (Claude) | A+B |
|---|---|---|---|
| dependencia | 100.0% | 100.0% | 100.0% |
| kubernetes | 100.0% | 100.0% | 100.0% |
| logica | 100.0% | 100.0% | 100.0% |
| segredo | 100.0% | 75.0% | 100.0% |
| terraform | 100.0% | 100.0% | 100.0% |
| vulnerabilidade | 100.0% | 75.0% | 100.0% |

## Planted problems

| Problem | Case | Category | Severity | A (free) r1 | A (free) r2 | B (Claude) r1 | B (Claude) r2 |
|---|---|---|---|---|---|---|---|
| G01 | 01-busca-pedidos | vulnerabilidade | critical | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/3#discussion_r4990233919) | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/16#discussion_r4990720999) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/3#discussion_r4990232862) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/16#discussion_r4990720441) |
| G02 | 02-download-arquivos | vulnerabilidade | high | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/4#discussion_r4990252613) | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/17#discussion_r4990738531) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/4#discussion_r4990252288) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/17) |
| G03 | 03-replica-leitura | segredo | high | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/5#discussion_r4990270882) | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/18#discussion_r4990754212) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/5#discussion_r4990270185) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/18#discussion_r4990753878) |
| G04 | 04-assinatura-downloads | segredo | critical | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/6#discussion_r4990290192) | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/19#discussion_r4990769921) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/6) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/19#discussion_r4990769233) |
| G05 | 05-scroll-pedidos | logica | medium | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/7#discussion_r4990308886) | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/20#discussion_r4990787161) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/7#discussion_r4990307570) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/20#discussion_r4990785930) |
| G06 | 06-exclusao-pedidos | logica | high | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/8#discussion_r4990325387) | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/21#discussion_r4990802120) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/8#discussion_r4990325377) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/21#discussion_r4990802078) |
| G07 | 07-limpeza-pedidos | kubernetes | high | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/9#discussion_r4990343118) | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/22#discussion_r4990817787) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/9#discussion_r4990342189) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/22#discussion_r4990816869) |
| G08 | 08-exposicao-parceiros | kubernetes | high | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/10#discussion_r4990360679) | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/23#discussion_r4990834613) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/10#discussion_r4990359379) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/23#discussion_r4990832884) |
| G09 | 09-bastion | terraform | high | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/11#discussion_r4990377758) | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/24#discussion_r4990849301) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/11#discussion_r4990377407) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/24#discussion_r4990848651) |
| G10 | 10-exports-parceiros | terraform | critical | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/12#discussion_r4990395602) | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/25#discussion_r4990863802) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/12#discussion_r4990395404) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/25#discussion_r4990863656) |
| G11 | 11-relatorio-diario | dependencia | high | [yes](https://github.com/MWismeck/hafferi-pr-review-free/security/code-scanning/27) | [yes](https://github.com/MWismeck/hafferi-pr-review-free/security/code-scanning/27) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/13#discussion_r4990411851) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/26#discussion_r4990879366) |
| G12 | 12-imagem-debian | dependencia | high | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/14#discussion_r4990430716) | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/27#discussion_r4990897055) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/14#discussion_r4990428570) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/27#discussion_r4990896207) |
