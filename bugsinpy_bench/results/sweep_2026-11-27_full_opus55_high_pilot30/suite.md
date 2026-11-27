# BugsInPy bench — agent_sdk @ high — sweep_2026-11-27_full_opus55_high_pilot30

Model: `claude-opus-5-5`.  Line tolerance: ±10.  N: 30 entries.

| entry | source | turns | cost (USD) | findings | file hit | line ±10 | exit | latency (s) | run_id |
|---|---|---:|---:|---:|:---:|:---:|---|---:|---:|
| PySnooper#3 | blame | 5 | $0.1936 | 3 | Y | Y | submit_findings | 41.1 | run_483 |
| ansible#3 | blame | 0 | $0.0000 | 0 | N | N | error | 43.8 | - |
| black#1 | blame | 4 | $0.1163 | 2 | Y | N | submit_findings | 24.5 | run_492 |
| cookiecutter#4 | blame | 4 | $0.1120 | 1 | Y | Y | submit_findings | 27.2 | run_493 |
| fastapi#8 | blame | 5 | $0.1041 | 1 | Y | N | submit_findings | 20.0 | run_496 |
| keras#3 | blame | 5 | $0.2081 | 2 | Y | N | submit_findings | 46.0 | run_499 |
| keras#4 | blame | 5 | $0.1401 | 2 | Y | N | submit_findings | 30.9 | run_504 |
| keras#13 | blame | 4 | $0.1011 | 1 | Y | Y | submit_findings | 25.1 | run_507 |
| keras#32 | blame | 5 | $0.1884 | 4 | Y | N | submit_findings | 38.5 | run_510 |
| luigi#2 | blame | 4 | $0.0960 | 1 | Y | N | submit_findings | 23.4 | run_515 |
| luigi#4 | blame | 6 | $0.1151 | 1 | Y | N | submit_findings | 27.8 | run_516 |
| luigi#5 | blame | 5 | $0.2218 | 4 | Y | N | submit_findings | 51.3 | run_517 |
| matplotlib#6 | blame | 4 | $0.1191 | 0 | N | N | submit_findings | 40.9 | run_521 |
| matplotlib#23 | blame | 3 | $0.1263 | 1 | Y | Y | submit_findings | 51.8 | run_525 |
| matplotlib#25 | blame | 6 | $0.2822 | 4 | Y | N | submit_findings | 81.3 | run_528 |
| pandas#6 | blame | 12 | $0.3670 | 2 | Y | N | submit_findings | 81.2 | run_532 |
| pandas#26 | blame | 8 | $0.2273 | 1 | Y | Y | submit_findings | 51.1 | run_538 |
| pandas#30 | blame | 4 | $0.0942 | 1 | Y | N | submit_findings | 70.1 | run_545 |
| pandas#104 | blame | 4 | $0.1437 | 1 | Y | Y | submit_findings | 30.4 | run_549 |
| sanic#1 | blame | 6 | $0.2574 | 3 | Y | Y | submit_findings | 72.1 | run_552 |
| scrapy#2 | blame | 4 | $0.1272 | 1 | Y | N | submit_findings | 28.0 | run_558 |
| scrapy#4 | blame | 4 | $0.1490 | 1 | Y | N | submit_findings | 30.7 | run_561 |
| scrapy#37 | blame | 3 | $0.0770 | 1 | Y | Y | submit_findings | 22.4 | run_563 |
| thefuck#1 | blame | 3 | $0.0950 | 1 | Y | Y | submit_findings | 24.9 | run_565 |
| thefuck#7 | blame | 3 | $0.0968 | 2 | Y | Y | submit_findings | 25.7 | run_566 |
| thefuck#9 | blame | 4 | $0.1279 | 3 | Y | Y | submit_findings | 27.5 | run_567 |
| tornado#4 | blame | 7 | $0.1854 | 1 | Y | N | submit_findings | 52.8 | run_568 |
| tornado#13 | blame | 6 | $0.1706 | 1 | Y | N | submit_findings | 56.5 | run_569 |
| tqdm#2 | blame | 4 | $0.1297 | 1 | Y | Y | submit_findings | 33.3 | run_570 |
| tqdm#4 | blame | 7 | $0.1514 | 2 | Y | N | submit_findings | 50.0 | run_571 |

**Summary:** 30 entries, total cost $4.5238, total turns 144, file-hit 28/30, line-hit 12/30.
