# BugsInPy bench — agent_sdk @ high — sweep_2026-11-27_full_opus55_high_rest70

Model: `claude-opus-5-5`.  Line tolerance: ±10.  N: 70 entries.

| entry | source | turns | cost (USD) | findings | file hit | line ±10 | exit | latency (s) | run_id |
|---|---|---:|---:|---:|:---:|:---:|---|---:|---:|
| ansible#15 | blame | 4 | $0.0798 | 0 | N | N | submit_findings | 35.1 | run_574 |
| black#5 | blame | 3 | $0.0819 | 0 | N | N | submit_findings | 16.6 | run_577 |
| black#11 | blame | 8 | $0.3911 | 1 | Y | N | submit_findings | 89.8 | run_580 |
| black#12 | blame | 4 | $0.1259 | 0 | N | N | submit_findings | 24.6 | run_586 |
| black#13 | blame | 8 | $0.3223 | 1 | Y | N | submit_findings | 64.6 | run_589 |
| black#16 | blame | 5 | $0.0881 | 0 | N | N | submit_findings | 15.2 | run_594 |
| cookiecutter#1 | blame | 3 | $0.0688 | 0 | N | N | submit_findings | 13.7 | run_596 |
| fastapi#12 | blame | 4 | $0.1379 | 0 | N | N | submit_findings | 27.5 | run_599 |
| httpie#2 | blame | 4 | $0.1378 | 0 | N | N | submit_findings | 22.2 | run_603 |
| keras#7 | blame | 4 | $0.1378 | 0 | N | N | submit_findings | 17.4 | run_606 |
| keras#15 | blame | 4 | $0.0828 | 0 | N | N | submit_findings | 13.5 | run_609 |
| keras#17 | blame | 5 | $0.1133 | 0 | N | N | submit_findings | 19.4 | run_612 |
| keras#24 | blame | 5 | $0.1171 | 0 | N | N | submit_findings | 20.6 | run_616 |
| keras#26 | blame | 3 | $0.1499 | 2 | Y | N | submit_findings | 25.7 | run_618 |
| keras#28 | blame | 3 | $0.1461 | 3 | Y | N | submit_findings | 30.6 | run_621 |
| keras#34 | blame | 4 | $0.1845 | 3 | Y | N | submit_findings | 59.5 | run_624 |
| keras#35 | blame | 5 | $0.1192 | 0 | N | N | submit_findings | 37.6 | run_629 |
| luigi#10 | blame | 5 | $0.1392 | 0 | N | N | submit_findings | 39.8 | run_631 |
| luigi#16 | blame | 8 | $0.1649 | 0 | N | N | submit_findings | 29.5 | run_635 |
| luigi#18 | blame | 5 | $0.1871 | 1 | Y | N | submit_findings | 38.6 | run_637 |
| luigi#19 | blame | 8 | $0.1762 | 1 | Y | N | submit_findings | 46.6 | run_639 |
| luigi#26 | blame | 4 | $0.1200 | 2 | Y | Y | submit_findings | 22.8 | run_642 |
| luigi#33 | blame | 5 | $0.1179 | 0 | N | N | submit_findings | 18.8 | run_644 |
| matplotlib#10 | blame | 3 | $0.0701 | 0 | N | N | submit_findings | 32.9 | run_648 |
| matplotlib#14 | blame | 4 | $0.0844 | 0 | N | N | submit_findings | 31.7 | run_650 |
| matplotlib#21 | blame | 5 | $0.1843 | 1 | Y | Y | submit_findings | 48.3 | run_652 |
| matplotlib#29 | blame | 4 | $0.1768 | 1 | Y | N | submit_findings | 48.1 | run_656 |
| pandas#21 | blame | 5 | $0.2147 | 0 | N | N | submit_findings | 48.2 | run_658 |
| pandas#22 | blame | 13 | $0.3806 | 2 | Y | N | submit_findings | 73.0 | run_663 |
| pandas#27 | blame | 14 | $0.3845 | 1 | N | N | submit_findings | 110.7 | run_667 |
| pandas#35 | blame | 10 | $0.3062 | 1 | Y | N | submit_findings | 113.8 | run_671 |
| pandas#42 | blame | 7 | $0.2405 | 2 | Y | Y | submit_findings | 46.7 | run_674 |
| pandas#48 | blame | 3 | $0.1353 | 0 | N | N | submit_findings | 28.5 | run_677 |
| pandas#50 | blame | 3 | $0.1085 | 1 | Y | Y | submit_findings | 33.6 | run_679 |
| pandas#61 | blame | 4 | $0.0953 | 0 | N | N | submit_findings | 22.4 | run_681 |
| pandas#69 | blame | 6 | $0.1770 | 1 | Y | N | submit_findings | 44.4 | run_684 |
| pandas#95 | blame | 12 | $0.3563 | 1 | Y | N | submit_findings | 84.0 | run_688 |
| pandas#106 | blame | 10 | $0.2910 | 1 | Y | N | submit_findings | 75.4 | run_695 |
| pandas#108 | blame | 6 | $0.1982 | 0 | N | N | submit_findings | 44.5 | run_701 |
| pandas#121 | blame | 8 | $0.2768 | 3 | Y | N | submit_findings | 64.1 | run_705 |
| pandas#132 | blame | 5 | $0.2790 | 1 | Y | N | submit_findings | 68.5 | run_707 |
| pandas#141 | blame | 3 | $0.1506 | 2 | Y | N | submit_findings | 39.8 | run_713 |
| pandas#147 | blame | 4 | $0.0768 | 0 | N | N | submit_findings | 18.7 | run_715 |
| pandas#149 | blame | 3 | $0.2010 | 2 | Y | N | submit_findings | 49.3 | run_717 |
| scrapy#10 | blame | 3 | $0.0853 | 0 | N | N | submit_findings | 15.3 | run_722 |
| scrapy#13 | blame | 5 | $0.1528 | 1 | Y | Y | submit_findings | 26.1 | run_724 |
| scrapy#14 | blame | 4 | $0.1170 | 1 | Y | N | submit_findings | 26.2 | run_728 |
| scrapy#15 | blame | 5 | $0.2623 | 2 | Y | Y | submit_findings | 55.8 | run_731 |
| scrapy#24 | blame | 4 | $0.0832 | 0 | N | N | submit_findings | 12.5 | run_735 |
| scrapy#25 | blame | 4 | $0.1208 | 1 | Y | Y | submit_findings | 23.9 | run_738 |
| scrapy#27 | blame | 4 | $0.1421 | 1 | Y | Y | submit_findings | 23.0 | run_741 |
| scrapy#31 | blame | 5 | $0.2086 | 2 | Y | Y | submit_findings | 37.1 | run_744 |
| scrapy#36 | blame | 5 | $0.1505 | 0 | N | N | submit_findings | 29.5 | run_747 |
| scrapy#40 | blame | 4 | $0.1790 | 2 | Y | Y | submit_findings | 34.1 | run_748 |
| spacy#5 | blame | 6 | $0.1018 | 0 | N | N | submit_findings | 67.0 | run_750 |
| thefuck#8 | blame | 3 | $0.0571 | 0 | N | N | submit_findings | 7.8 | run_752 |
| thefuck#12 | blame | 3 | $0.1347 | 1 | Y | Y | submit_findings | 33.1 | run_754 |
| thefuck#15 | blame | 4 | $0.1037 | 1 | Y | Y | submit_findings | 21.5 | run_756 |
| thefuck#20 | blame | 6 | $0.1832 | 4 | Y | Y | submit_findings | 45.7 | run_759 |
| thefuck#21 | blame | 7 | $0.2073 | 2 | Y | Y | submit_findings | 36.9 | run_760 |
| thefuck#23 | blame | 4 | $0.1912 | 3 | Y | Y | submit_findings | 47.0 | run_762 |
| thefuck#25 | blame | 4 | $0.0981 | 1 | Y | Y | submit_findings | 20.1 | run_764 |
| thefuck#26 | blame | 4 | $0.1115 | 1 | Y | Y | submit_findings | 22.7 | run_766 |
| thefuck#28 | blame | 3 | $0.1247 | 1 | Y | Y | submit_findings | 28.3 | run_769 |
| thefuck#32 | blame | 4 | $0.0958 | 0 | N | N | submit_findings | 16.7 | run_770 |
| tornado#5 | blame | 3 | $0.0762 | 0 | N | N | submit_findings | 15.6 | run_771 |
| tornado#11 | blame | 9 | $0.3224 | 4 | Y | N | submit_findings | 77.1 | run_772 |
| tornado#12 | blame | 4 | $0.1769 | 3 | Y | Y | submit_findings | 42.4 | run_776 |
| tqdm#6 | blame | 4 | $0.1225 | 0 | N | N | submit_findings | 15.2 | run_778 |
| tqdm#7 | blame | 4 | $0.1352 | 1 | Y | N | submit_findings | 28.8 | run_780 |

**Summary:** 70 entries, total cost $11.5215, total turns 358, file-hit 39/70, line-hit 19/70.
