# Scoreboard

> 75 findings are not scored yet; the numbers below ignore them.

| Metric | A (free) | B (Claude) | A+B |
|---|---|---|---|
| F1 | 44.0% | 62.9% | 51.4% |
| Recall (planted problems caught) | 50.0% (12/24) | 45.8% (11/24) | 50.0% (12/24) |
| Precision (real findings) | 39.3% (22/116) | 100.0% (16/31) | 52.8% (38/147) |
| Noise per PR | 1.21 | 0.00 | 1.21 |
| Usefulness (0-2) | 1.29 | 2.00 | 1.44 |
| Severity right when caught | 94.7% | 93.8% | 94.3% |
| Median minutes to finish | 1.6 | 0.8 | 1.6 |
| Consistency between rounds | 0.0% | 0.0% | 0.0% |
| Cost per PR (USD) | – | 0.071 | 0.071 |

## Recall by category

| Category | A (free) | B (Claude) | A+B |
|---|---|---|---|
| dependencia | 50.0% | 50.0% | 50.0% |
| kubernetes | 50.0% | 50.0% | 50.0% |
| logica | 50.0% | 50.0% | 50.0% |
| segredo | 50.0% | 25.0% | 50.0% |
| terraform | 50.0% | 50.0% | 50.0% |
| vulnerabilidade | 50.0% | 50.0% | 50.0% |

## Planted problems

| Problem | Case | Category | Severity | A (free) r1 | A (free) r2 | B (Claude) r1 | B (Claude) r2 |
|---|---|---|---|---|---|---|---|
| G01 | 01-busca-pedidos | vulnerabilidade | critical | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/3#discussion_r4990233919) | [no](https://github.com/MWismeck/hafferi-pr-review-free/pull/16) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/3#discussion_r4990232862) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/16) |
| G02 | 02-download-arquivos | vulnerabilidade | high | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/4#discussion_r4990252613) | [no](https://github.com/MWismeck/hafferi-pr-review-free/pull/17) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/4#discussion_r4990252288) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/17) |
| G03 | 03-replica-leitura | segredo | high | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/5#discussion_r4990270882) | [no](https://github.com/MWismeck/hafferi-pr-review-free/pull/18) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/5#discussion_r4990270185) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/18) |
| G04 | 04-assinatura-downloads | segredo | critical | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/6#discussion_r4990290192) | [no](https://github.com/MWismeck/hafferi-pr-review-free/pull/19) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/6) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/19) |
| G05 | 05-scroll-pedidos | logica | medium | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/7#discussion_r4990308886) | [no](https://github.com/MWismeck/hafferi-pr-review-free/pull/20) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/7#discussion_r4990307570) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/20) |
| G06 | 06-exclusao-pedidos | logica | high | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/8#discussion_r4990325387) | [no](https://github.com/MWismeck/hafferi-pr-review-free/pull/21) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/8#discussion_r4990325377) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/21) |
| G07 | 07-limpeza-pedidos | kubernetes | high | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/9#discussion_r4990343118) | [no](https://github.com/MWismeck/hafferi-pr-review-free/pull/22) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/9#discussion_r4990342189) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/22) |
| G08 | 08-exposicao-parceiros | kubernetes | high | [yes](https://github.com/MWismeck/hafferi-pr-review-free/security/code-scanning/19) | [no](https://github.com/MWismeck/hafferi-pr-review-free/pull/23) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/10#discussion_r4990359379) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/23) |
| G09 | 09-bastion | terraform | high | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/11#discussion_r4990377758) | [no](https://github.com/MWismeck/hafferi-pr-review-free/pull/24) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/11#discussion_r4990377407) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/24) |
| G10 | 10-exports-parceiros | terraform | critical | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/12#discussion_r4990395602) | [no](https://github.com/MWismeck/hafferi-pr-review-free/pull/25) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/12#discussion_r4990395404) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/25) |
| G11 | 11-relatorio-diario | dependencia | high | [yes](https://github.com/MWismeck/hafferi-pr-review-free/security/code-scanning/27) | [no](https://github.com/MWismeck/hafferi-pr-review-free/pull/26) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/13#discussion_r4990411851) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/26) |
| G12 | 12-imagem-debian | dependencia | high | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/14#discussion_r4990430716) | [no](https://github.com/MWismeck/hafferi-pr-review-free/pull/27) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/14#discussion_r4990428570) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/27) |
