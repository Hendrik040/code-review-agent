# BugsInPy bench — agent_sdk @ medium — sweep_2026-11-27_full_haiku55_medium_rest70

Model: `claude-haiku-5-5`.  Line tolerance: ±10.  N: 70 entries.

| entry | source | turns | cost (USD) | findings | file hit | line ±10 | exit | latency (s) | run_id |
|---|---|---:|---:|---:|:---:|:---:|---|---:|---:|
| ansible#15 | blame | 5 | $0.0073 | 0 | N | N | submit_findings | 32.1 | run_573 |
| black#5 | blame | 4 | $0.0033 | 0 | N | N | submit_findings | 11.7 | run_575 |
| black#11 | blame | 8 | $0.0112 | 1 | N | N | submit_findings | 55.7 | run_578 |
| black#12 | blame | 4 | $0.0067 | 0 | N | N | submit_findings | 36.1 | run_582 |
| black#13 | blame | 13 | $0.0227 | 0 | N | N | submit_findings | 112.9 | run_585 |
| black#16 | blame | 6 | $0.0042 | 0 | N | N | submit_findings | 14.4 | run_598 |
| cookiecutter#1 | blame | 3 | $0.0022 | 0 | N | N | submit_findings | 8.0 | run_600 |
| fastapi#12 | blame | 3 | $0.0034 | 0 | N | N | submit_findings | 20.4 | run_601 |
| httpie#2 | blame | 6 | $0.0049 | 0 | N | N | submit_findings | 18.3 | run_604 |
| keras#7 | blame | 4 | $0.0049 | 1 | Y | N | submit_findings | 18.7 | run_607 |
| keras#15 | blame | 4 | $0.0026 | 0 | N | N | submit_findings | 8.5 | run_610 |
| keras#17 | blame | 5 | $0.0036 | 0 | N | N | submit_findings | 12.4 | run_611 |
| keras#24 | blame | 4 | $0.0031 | 0 | N | N | submit_findings | 9.3 | run_614 |
| keras#26 | blame | 3 | $0.0044 | 1 | Y | N | submit_findings | 21.8 | run_615 |
| keras#28 | blame | 4 | $0.0062 | 4 | Y | N | submit_findings | 31.4 | run_619 |
| keras#34 | blame | 7 | $0.0075 | 3 | Y | N | submit_findings | 28.4 | run_622 |
| keras#35 | blame | 6 | $0.0056 | 2 | Y | N | submit_findings | 33.7 | run_625 |
| luigi#10 | blame | 7 | $0.0078 | 1 | Y | N | submit_findings | 63.0 | run_628 |
| luigi#16 | blame | 6 | $0.0050 | 0 | N | N | submit_findings | 29.5 | run_632 |
| luigi#18 | blame | 12 | $0.0165 | 1 | Y | N | submit_findings | 83.9 | run_634 |
| luigi#19 | blame | 9 | $0.0113 | 2 | Y | N | submit_findings | 56.4 | run_640 |
| luigi#26 | blame | 6 | $0.0053 | 2 | Y | Y | submit_findings | 22.5 | run_643 |
| luigi#33 | blame | 5 | $0.0043 | 0 | N | N | submit_findings | 20.0 | run_646 |
| matplotlib#10 | blame | 3 | $0.0022 | 0 | N | N | submit_findings | 31.7 | run_649 |
| matplotlib#14 | blame | 5 | $0.0036 | 1 | Y | N | submit_findings | 26.8 | run_651 |
| matplotlib#21 | blame | 5 | $0.0057 | 1 | Y | Y | submit_findings | 53.5 | run_654 |
| matplotlib#29 | blame | 6 | $0.0073 | 1 | N | N | submit_findings | 55.9 | run_657 |
| pandas#21 | blame | 10 | $0.0139 | 0 | N | N | submit_findings | 74.6 | run_661 |
| pandas#22 | blame | 8 | $0.0096 | 0 | N | N | submit_findings | 41.8 | run_665 |
| pandas#27 | blame | 23 | $0.0361 | 1 | N | N | submit_findings | 167.0 | run_668 |
| pandas#35 | blame | 9 | $0.0076 | 1 | Y | N | submit_findings | 55.4 | run_672 |
| pandas#42 | blame | 8 | $0.0105 | 3 | Y | Y | submit_findings | 50.9 | run_675 |
| pandas#48 | blame | 3 | $0.0061 | 0 | N | N | submit_findings | 45.5 | run_678 |
| pandas#50 | blame | 6 | $0.0054 | 1 | Y | Y | submit_findings | 41.4 | run_682 |
| pandas#61 | blame | 4 | $0.0030 | 0 | N | N | submit_findings | 15.2 | run_686 |
| pandas#69 | blame | 4 | $0.0047 | 0 | N | N | submit_findings | 27.2 | run_687 |
| pandas#95 | blame | 6 | $0.0108 | 1 | Y | Y | submit_findings | 56.5 | run_691 |
| pandas#106 | blame | 9 | $0.0080 | 1 | Y | N | submit_findings | 36.2 | run_694 |
| pandas#108 | blame | 12 | $0.0158 | 0 | N | N | submit_findings | 79.3 | run_699 |
| pandas#121 | blame | 16 | $0.0184 | 3 | Y | N | submit_findings | 86.3 | run_704 |
| pandas#132 | blame | 15 | $0.0234 | 2 | Y | N | submit_findings | 114.0 | run_710 |
| pandas#141 | blame | 6 | $0.0080 | 2 | Y | N | submit_findings | 50.6 | run_718 |
| pandas#147 | blame | 7 | $0.0049 | 0 | N | N | submit_findings | 20.2 | run_723 |
| pandas#149 | blame | 4 | $0.0071 | 1 | Y | N | submit_findings | 38.2 | run_726 |
| scrapy#10 | blame | 3 | $0.0029 | 0 | N | N | submit_findings | 9.6 | run_730 |
| scrapy#13 | blame | 3 | $0.0039 | 1 | Y | Y | submit_findings | 16.8 | run_732 |
| scrapy#14 | blame | 4 | $0.0031 | 0 | N | N | submit_findings | 11.8 | run_733 |
| scrapy#15 | blame | 4 | $0.0074 | 1 | Y | Y | submit_findings | 35.0 | run_734 |
| scrapy#24 | blame | 4 | $0.0029 | 0 | N | N | submit_findings | 12.8 | run_737 |
| scrapy#25 | blame | 6 | $0.0052 | 1 | Y | Y | submit_findings | 21.1 | run_739 |
| scrapy#27 | blame | 4 | $0.0047 | 2 | Y | Y | submit_findings | 19.3 | run_743 |
| scrapy#31 | blame | 5 | $0.0071 | 2 | Y | Y | submit_findings | 29.5 | run_745 |
| scrapy#36 | blame | 8 | $0.0086 | 1 | N | N | submit_findings | 40.3 | run_746 |
| scrapy#40 | blame | 3 | $0.0056 | 2 | Y | Y | submit_findings | 31.1 | run_749 |
| spacy#5 | blame | 6 | $0.0036 | 0 | N | N | submit_findings | 64.7 | run_751 |
| thefuck#8 | blame | 3 | $0.0019 | 0 | N | N | submit_findings | 5.9 | run_753 |
| thefuck#12 | blame | 4 | $0.0058 | 1 | Y | N | submit_findings | 33.9 | run_755 |
| thefuck#15 | blame | 5 | $0.0041 | 1 | Y | Y | submit_findings | 16.6 | run_757 |
| thefuck#20 | blame | 7 | $0.0113 | 6 | Y | Y | submit_findings | 59.8 | run_758 |
| thefuck#21 | blame | 8 | $0.0091 | 3 | Y | Y | submit_findings | 41.9 | run_761 |
| thefuck#23 | blame | 3 | $0.0054 | 2 | Y | Y | submit_findings | 31.8 | run_763 |
| thefuck#25 | blame | 3 | $0.0026 | 1 | Y | Y | submit_findings | 25.4 | run_765 |
| thefuck#26 | blame | 3 | $0.0034 | 1 | Y | Y | submit_findings | 16.5 | run_767 |
| thefuck#28 | blame | 7 | $0.0117 | 2 | Y | Y | submit_findings | 65.0 | run_768 |
| thefuck#32 | blame | 4 | $0.0031 | 0 | N | N | submit_findings | 11.1 | run_773 |
| tornado#5 | blame | 3 | $0.0028 | 0 | N | N | submit_findings | 13.5 | run_774 |
| tornado#11 | blame | 10 | $0.0145 | 1 | Y | N | submit_findings | 79.9 | run_775 |
| tornado#12 | blame | 4 | $0.0047 | 2 | Y | N | submit_findings | 19.8 | run_777 |
| tqdm#6 | blame | 5 | $0.0046 | 0 | N | N | submit_findings | 17.9 | run_779 |
| tqdm#7 | blame | 5 | $0.0058 | 1 | Y | N | submit_findings | 22.0 | run_781 |

**Summary:** 70 entries, total cost $0.5119, total turns 427, file-hit 37/70, line-hit 18/70.
