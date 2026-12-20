# Scoreboard

> 72 findings are not scored yet; the numbers below ignore them.

| Metric | A (free) | B (Claude) | A+B |
|---|---|---|---|
| F1 | – | – | – |
| Recall (planted problems caught) | 0.0% (0/12) | 0.0% (0/12) | 0.0% (0/12) |
| Precision (real findings) | – (0/56) | – (0/16) | – (0/72) |
| Noise per PR | 0.00 | 0.00 | 0.00 |
| Usefulness (0-2) | – | – | – |
| Severity right when caught | – | – | – |
| Median minutes to finish | 1.6 | 0.8 | 1.6 |
| Consistency between rounds | – | – | – |
| Cost per PR (USD) | – | 0.070 | 0.070 |

## Recall by category

| Category | A (free) | B (Claude) | A+B |
|---|---|---|---|
| dependencia | 0.0% | 0.0% | 0.0% |
| kubernetes | 0.0% | 0.0% | 0.0% |
| logica | 0.0% | 0.0% | 0.0% |
| segredo | 0.0% | 0.0% | 0.0% |
| terraform | 0.0% | 0.0% | 0.0% |
| vulnerabilidade | 0.0% | 0.0% | 0.0% |

## Planted problems

| Problem | Case | Category | Severity | A (free) r1 | B (Claude) r1 |
|---|---|---|---|---|---|
| G01 | 01-busca-pedidos | vulnerabilidade | critical | [no](https://github.com/MWismeck/hafferi-pr-review-free/pull/3) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/3) |
| G02 | 02-download-arquivos | vulnerabilidade | high | [no](https://github.com/MWismeck/hafferi-pr-review-free/pull/4) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/4) |
| G03 | 03-replica-leitura | segredo | high | [no](https://github.com/MWismeck/hafferi-pr-review-free/pull/5) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/5) |
| G04 | 04-assinatura-downloads | segredo | critical | [no](https://github.com/MWismeck/hafferi-pr-review-free/pull/6) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/6) |
| G05 | 05-scroll-pedidos | logica | medium | [no](https://github.com/MWismeck/hafferi-pr-review-free/pull/7) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/7) |
| G06 | 06-exclusao-pedidos | logica | high | [no](https://github.com/MWismeck/hafferi-pr-review-free/pull/8) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/8) |
| G07 | 07-limpeza-pedidos | kubernetes | high | [no](https://github.com/MWismeck/hafferi-pr-review-free/pull/9) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/9) |
| G08 | 08-exposicao-parceiros | kubernetes | high | [no](https://github.com/MWismeck/hafferi-pr-review-free/pull/10) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/10) |
| G09 | 09-bastion | terraform | high | [no](https://github.com/MWismeck/hafferi-pr-review-free/pull/11) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/11) |
| G10 | 10-exports-parceiros | terraform | critical | [no](https://github.com/MWismeck/hafferi-pr-review-free/pull/12) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/12) |
| G11 | 11-relatorio-diario | dependencia | high | [no](https://github.com/MWismeck/hafferi-pr-review-free/pull/13) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/13) |
| G12 | 12-imagem-debian | dependencia | high | [no](https://github.com/MWismeck/hafferi-pr-review-free/pull/14) | [no](https://github.com/MWismeck/hafferi-pr-review-claude/pull/14) |
