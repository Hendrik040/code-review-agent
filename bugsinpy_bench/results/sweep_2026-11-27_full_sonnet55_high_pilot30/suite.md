# BugsInPy bench — agent_sdk @ high — sweep_2026-11-27_full_sonnet55_high_pilot30

Model: `claude-sonnet-5-5`.  Line tolerance: ±10.  N: 30 entries.

| entry | source | turns | cost (USD) | findings | file hit | line ±10 | exit | latency (s) | run_id |
|---|---|---:|---:|---:|:---:|:---:|---|---:|---:|
| PySnooper#3 | blame | 4 | $0.0750 | 2 | Y | Y | submit_findings | 28.0 | run_484 |
| ansible#3 | blame | 4 | $0.0541 | 0 | N | N | submit_findings | 29.1 | run_487 |
| black#1 | blame | 3 | $0.0372 | 1 | Y | N | submit_findings | 15.2 | run_488 |
| cookiecutter#4 | blame | 5 | $0.0550 | 1 | Y | Y | submit_findings | 22.6 | run_490 |
| fastapi#8 | blame | 5 | $0.0516 | 1 | Y | N | submit_findings | 48.6 | run_494 |
| keras#3 | blame | 3 | $0.0652 | 1 | Y | N | submit_findings | 26.0 | run_498 |
| keras#4 | blame | 5 | $0.0638 | 2 | Y | N | submit_findings | 28.9 | run_500 |
| keras#13 | blame | 4 | $0.0485 | 1 | Y | Y | submit_findings | 16.4 | run_503 |
| keras#32 | blame | 5 | $0.0864 | 2 | Y | N | submit_findings | 31.6 | run_505 |
| luigi#2 | blame | 4 | $0.0474 | 1 | Y | N | submit_findings | 17.6 | run_508 |
| luigi#4 | blame | 5 | $0.0480 | 1 | Y | N | submit_findings | 16.8 | run_511 |
| luigi#5 | blame | 6 | $0.0984 | 2 | Y | N | submit_findings | 40.4 | run_514 |
| matplotlib#6 | blame | 3 | $0.0428 | 0 | N | N | submit_findings | 51.5 | run_518 |
| matplotlib#23 | blame | 3 | $0.0641 | 1 | Y | Y | submit_findings | 56.7 | run_520 |
| matplotlib#25 | blame | 4 | $0.0667 | 3 | Y | N | submit_findings | 60.2 | run_524 |
| pandas#6 | blame | 3 | $0.0418 | 0 | N | N | submit_findings | 48.0 | run_527 |
| pandas#26 | blame | 4 | $0.0666 | 2 | Y | Y | submit_findings | 32.0 | run_530 |
| pandas#30 | blame | 5 | $0.0447 | 1 | Y | N | submit_findings | 32.2 | run_533 |
| pandas#104 | blame | 4 | $0.0736 | 1 | Y | Y | submit_findings | 28.1 | run_535 |
| sanic#1 | blame | 5 | $0.1088 | 2 | Y | Y | submit_findings | 34.8 | run_537 |
| scrapy#2 | blame | 3 | $0.0572 | 1 | Y | N | submit_findings | 23.1 | run_540 |
| scrapy#4 | blame | 4 | $0.0678 | 1 | Y | N | submit_findings | 32.4 | run_542 |
| scrapy#37 | blame | 3 | $0.0373 | 1 | Y | Y | submit_findings | 36.3 | run_543 |
| thefuck#1 | blame | 3 | $0.0436 | 1 | Y | Y | submit_findings | 18.0 | run_546 |
| thefuck#7 | blame | 3 | $0.0448 | 1 | Y | Y | submit_findings | 16.9 | run_548 |
| thefuck#9 | blame | 4 | $0.0500 | 2 | Y | Y | submit_findings | 19.3 | run_550 |
| tornado#4 | blame | 6 | $0.0666 | 1 | Y | N | submit_findings | 35.2 | run_553 |
| tornado#13 | blame | 5 | $0.0661 | 1 | Y | N | submit_findings | 28.6 | run_555 |
| tqdm#2 | blame | 5 | $0.0678 | 2 | Y | Y | submit_findings | 31.3 | run_557 |
| tqdm#4 | blame | 4 | $0.0491 | 1 | Y | N | submit_findings | 32.1 | run_560 |

**Summary:** 30 entries, total cost $1.7900, total turns 124, file-hit 27/30, line-hit 12/30.
