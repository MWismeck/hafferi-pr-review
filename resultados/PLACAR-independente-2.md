# Scoreboard

| Metric | A (free) | B (Claude) | A+B |
|---|---|---|---|
| F1 | 52.6% | 95.7% | 66.7% |
| Recall (planted problems caught) | 100.0% (12/12) | 91.7% (11/12) | 100.0% (12/12) |
| Precision (real findings) | 35.7% (20/56) | 100.0% (16/16) | 50.0% (36/72) |
| Noise per PR | 2.57 | 0.00 | 2.57 |
| Usefulness (0-2) | 1.29 | 2.00 | 1.44 |
| Severity right when caught | 94.4% | 100.0% | 97.1% |
| Median minutes to finish | 1.6 | 0.8 | 1.6 |
| Consistency between rounds | – | – | – |
| Cost per PR (USD) | – | 0.070 | 0.070 |

## Recall by category

| Category | A (free) | B (Claude) | A+B |
|---|---|---|---|
| dependencia | 100.0% | 100.0% | 100.0% |
| kubernetes | 100.0% | 100.0% | 100.0% |
| logica | 100.0% | 100.0% | 100.0% |
| segredo | 100.0% | 50.0% | 100.0% |
| terraform | 100.0% | 100.0% | 100.0% |
| vulnerabilidade | 100.0% | 100.0% | 100.0% |

## Planted problems

| Problem | Case | Category | Severity | A (free) r1 | B (Claude) r1 |
|---|---|---|---|---|---|
| G01 | 01-busca-pedidos | vulnerabilidade | critical | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/3#discussion_r4990233919) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/3#discussion_r4990232862) |
| G02 | 02-download-arquivos | vulnerabilidade | high | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/4#discussion_r4990252613) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/4#discussion_r4990252288) |
| G03 | 03-replica-leitura | segredo | high | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/5#discussion_r4990270882) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/5#discussion_r4990270185) |
| G04 | 04-assinatura-downloads | segredo | critical | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/6#discussion_r4990290192) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/6) |
| G05 | 05-scroll-pedidos | logica | medium | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/7#discussion_r4990308886) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/7#discussion_r4990307570) |
| G06 | 06-exclusao-pedidos | logica | high | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/8#discussion_r4990325387) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/8#discussion_r4990325377) |
| G07 | 07-limpeza-pedidos | kubernetes | high | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/9#discussion_r4990343118) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/9#discussion_r4990342189) |
| G08 | 08-exposicao-parceiros | kubernetes | high | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/10#discussion_r4990360679) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/10#discussion_r4990359379) |
| G09 | 09-bastion | terraform | high | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/11#discussion_r4990377758) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/11#discussion_r4990377407) |
| G10 | 10-exports-parceiros | terraform | critical | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/12#discussion_r4990395602) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/12#discussion_r4990395404) |
| G11 | 11-relatorio-diario | dependencia | high | [yes](https://github.com/MWismeck/hafferi-pr-review-free/security/code-scanning/27) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/13#discussion_r4990411851) |
| G12 | 12-imagem-debian | dependencia | high | [yes](https://github.com/MWismeck/hafferi-pr-review-free/pull/14#discussion_r4990430716) | [yes](https://github.com/MWismeck/hafferi-pr-review-claude/pull/14#discussion_r4990428570) |
