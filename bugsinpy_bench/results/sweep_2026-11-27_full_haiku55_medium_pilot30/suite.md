# BugsInPy bench — agent_sdk @ medium — sweep_2026-11-27_full_haiku55_medium_pilot30

Model: `claude-haiku-5-5`.  Line tolerance: ±10.  N: 30 entries.

| entry | source | turns | cost (USD) | findings | file hit | line ±10 | exit | latency (s) | run_id |
|---|---|---:|---:|---:|:---:|:---:|---|---:|---:|
| PySnooper#3 | blame | 4 | $0.0032 | 2 | Y | Y | submit_findings | 22.4 | run_485 |
| ansible#3 | blame | 8 | $0.0068 | 0 | N | N | submit_findings | 35.4 | run_486 |
| black#1 | blame | 4 | $0.0032 | 1 | Y | N | submit_findings | 18.6 | run_489 |
| cookiecutter#4 | blame | 7 | $0.0051 | 2 | Y | Y | submit_findings | 24.2 | run_491 |
| fastapi#8 | blame | 4 | $0.0032 | 1 | Y | N | submit_findings | 39.5 | run_495 |
| keras#3 | blame | 4 | $0.0055 | 3 | Y | N | submit_findings | 31.6 | run_497 |
| keras#4 | blame | 6 | $0.0057 | 1 | Y | N | submit_findings | 24.1 | run_501 |
| keras#13 | blame | 6 | $0.0060 | 2 | Y | Y | submit_findings | 20.9 | run_502 |
| keras#32 | blame | 4 | $0.0066 | 3 | Y | N | submit_findings | 33.8 | run_506 |
| luigi#2 | blame | 4 | $0.0032 | 1 | Y | N | submit_findings | 14.7 | run_509 |
| luigi#4 | blame | 5 | $0.0031 | 0 | N | N | submit_findings | 12.1 | run_512 |
| luigi#5 | blame | 8 | $0.0110 | 3 | Y | N | submit_findings | 53.9 | run_513 |
| matplotlib#6 | blame | 8 | $0.0100 | 0 | N | N | submit_findings | 75.3 | run_519 |
| matplotlib#23 | blame | 4 | $0.0055 | 1 | Y | Y | submit_findings | 39.2 | run_522 |
| matplotlib#25 | blame | 4 | $0.0053 | 4 | Y | N | submit_findings | 43.0 | run_523 |
| pandas#6 | blame | 3 | $0.0066 | 3 | N | N | submit_findings | 44.5 | run_526 |
| pandas#26 | blame | 3 | $0.0048 | 1 | Y | Y | submit_findings | 35.3 | run_529 |
| pandas#30 | blame | 4 | $0.0031 | 1 | Y | N | submit_findings | 17.2 | run_531 |
| pandas#104 | blame | 6 | $0.0069 | 1 | Y | Y | submit_findings | 33.6 | run_534 |
| sanic#1 | blame | 5 | $0.0087 | 3 | Y | N | submit_findings | 42.1 | run_536 |
| scrapy#2 | blame | 5 | $0.0058 | 2 | Y | N | submit_findings | 28.0 | run_539 |
| scrapy#4 | blame | 4 | $0.0062 | 1 | Y | N | submit_findings | 40.5 | run_541 |
| scrapy#37 | blame | 5 | $0.0033 | 1 | Y | Y | submit_findings | 32.3 | run_544 |
| thefuck#1 | blame | 3 | $0.0050 | 2 | Y | Y | submit_findings | 29.1 | run_547 |
| thefuck#7 | blame | 5 | $0.0053 | 2 | Y | Y | submit_findings | 25.0 | run_551 |
| thefuck#9 | blame | 6 | $0.0071 | 3 | Y | Y | submit_findings | 31.8 | run_554 |
| tornado#4 | blame | 6 | $0.0056 | 1 | Y | N | submit_findings | 44.5 | run_556 |
| tornado#13 | blame | 5 | $0.0050 | 1 | Y | N | submit_findings | 18.0 | run_559 |
| tqdm#2 | blame | 8 | $0.0121 | 1 | Y | Y | submit_findings | 48.2 | run_562 |
| tqdm#4 | blame | 5 | $0.0042 | 1 | Y | N | submit_findings | 34.9 | run_564 |

**Summary:** 30 entries, total cost $0.1728, total turns 153, file-hit 26/30, line-hit 11/30.
