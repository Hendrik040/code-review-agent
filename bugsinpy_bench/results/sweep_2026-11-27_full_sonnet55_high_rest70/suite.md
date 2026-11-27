# BugsInPy bench — agent_sdk @ high — sweep_2026-11-27_full_sonnet55_high_rest70

Model: `claude-sonnet-5-5`.  Line tolerance: ±10.  N: 70 entries.

| entry | source | turns | cost (USD) | findings | file hit | line ±10 | exit | latency (s) | run_id |
|---|---|---:|---:|---:|:---:|:---:|---|---:|---:|
| ansible#15 | blame | 5 | $0.0457 | 0 | N | N | submit_findings | 33.5 | run_572 |
| black#5 | blame | 3 | $0.0378 | 0 | N | N | submit_findings | 13.9 | run_576 |
| black#11 | blame | 5 | $0.1025 | 1 | Y | N | submit_findings | 41.6 | run_579 |
| black#12 | blame | 4 | $0.0539 | 0 | N | N | submit_findings | 19.1 | run_581 |
| black#13 | blame | 5 | $0.0807 | 0 | N | N | submit_findings | 23.8 | run_583 |
| black#16 | blame | 6 | $0.0492 | 0 | N | N | submit_findings | 15.0 | run_584 |
| cookiecutter#1 | blame | 3 | $0.0315 | 0 | N | N | submit_findings | 9.6 | run_587 |
| fastapi#12 | blame | 4 | $0.0616 | 0 | N | N | submit_findings | 19.7 | run_588 |
| httpie#2 | blame | 5 | $0.0705 | 0 | N | N | submit_findings | 21.7 | run_590 |
| keras#7 | blame | 5 | $0.0702 | 0 | N | N | submit_findings | 16.0 | run_591 |
| keras#15 | blame | 4 | $0.0380 | 0 | N | N | submit_findings | 12.0 | run_592 |
| keras#17 | blame | 3 | $0.0333 | 0 | N | N | submit_findings | 9.4 | run_593 |
| keras#24 | blame | 4 | $0.0407 | 0 | N | N | submit_findings | 12.3 | run_595 |
| keras#26 | blame | 3 | $0.0742 | 2 | Y | N | submit_findings | 24.1 | run_597 |
| keras#28 | blame | 3 | $0.0746 | 4 | Y | N | submit_findings | 28.0 | run_602 |
| keras#34 | blame | 5 | $0.0917 | 1 | Y | N | submit_findings | 20.8 | run_605 |
| keras#35 | blame | 6 | $0.0614 | 1 | Y | N | submit_findings | 19.8 | run_608 |
| luigi#10 | blame | 4 | $0.0578 | 0 | N | N | submit_findings | 22.5 | run_613 |
| luigi#16 | blame | 5 | $0.0579 | 0 | N | N | submit_findings | 21.5 | run_617 |
| luigi#18 | blame | 5 | $0.0989 | 1 | Y | N | submit_findings | 33.8 | run_620 |
| luigi#19 | blame | 4 | $0.0489 | 1 | Y | N | submit_findings | 30.9 | run_623 |
| luigi#26 | blame | 4 | $0.0565 | 2 | Y | Y | submit_findings | 20.4 | run_626 |
| luigi#33 | blame | 7 | $0.0669 | 0 | N | N | submit_findings | 46.2 | run_627 |
| matplotlib#10 | blame | 3 | $0.0305 | 0 | N | N | submit_findings | 19.9 | run_630 |
| matplotlib#14 | blame | 4 | $0.0356 | 0 | N | N | submit_findings | 28.8 | run_633 |
| matplotlib#21 | blame | 4 | $0.0767 | 1 | Y | Y | submit_findings | 44.1 | run_636 |
| matplotlib#29 | blame | 5 | $0.0831 | 1 | Y | N | submit_findings | 55.2 | run_638 |
| pandas#21 | blame | 6 | $0.1122 | 0 | N | N | submit_findings | 48.3 | run_641 |
| pandas#22 | blame | 6 | $0.0918 | 0 | N | N | submit_findings | 34.4 | run_645 |
| pandas#27 | blame | 14 | $0.1976 | 1 | N | N | submit_findings | 70.9 | run_647 |
| pandas#35 | blame | 5 | $0.0726 | 0 | N | N | submit_findings | 35.4 | run_653 |
| pandas#42 | blame | 8 | $0.1140 | 1 | Y | Y | submit_findings | 42.9 | run_655 |
| pandas#48 | blame | 3 | $0.0618 | 0 | N | N | submit_findings | 20.8 | run_659 |
| pandas#50 | blame | 3 | $0.0527 | 1 | Y | Y | submit_findings | 21.7 | run_660 |
| pandas#61 | blame | 4 | $0.0466 | 0 | N | N | submit_findings | 19.6 | run_662 |
| pandas#69 | blame | 5 | $0.0732 | 0 | N | N | submit_findings | 29.6 | run_664 |
| pandas#95 | blame | 7 | $0.1241 | 1 | N | N | submit_findings | 55.7 | run_666 |
| pandas#106 | blame | 9 | $0.1037 | 0 | N | N | submit_findings | 50.4 | run_669 |
| pandas#108 | blame | 6 | $0.1075 | 0 | N | N | submit_findings | 130.7 | run_670 |
| pandas#121 | blame | 5 | $0.0803 | 1 | Y | N | submit_findings | 53.6 | run_673 |
| pandas#132 | blame | 5 | $0.1045 | 0 | N | N | submit_findings | 39.6 | run_676 |
| pandas#141 | blame | 3 | $0.0696 | 2 | Y | N | submit_findings | 44.2 | run_680 |
| pandas#147 | blame | 4 | $0.0389 | 0 | N | N | submit_findings | 19.9 | run_683 |
| pandas#149 | blame | 4 | $0.0791 | 0 | N | N | submit_findings | 39.1 | run_685 |
| scrapy#10 | blame | 3 | $0.0402 | 0 | N | N | submit_findings | 10.8 | run_689 |
| scrapy#13 | blame | 4 | $0.0682 | 1 | Y | Y | submit_findings | 15.6 | run_690 |
| scrapy#14 | blame | 3 | $0.0372 | 0 | N | N | submit_findings | 15.5 | run_692 |
| scrapy#15 | blame | 4 | $0.1068 | 1 | Y | Y | submit_findings | 43.2 | run_693 |
| scrapy#24 | blame | 3 | $0.0298 | 0 | N | N | submit_findings | 9.2 | run_696 |
| scrapy#25 | blame | 5 | $0.0583 | 0 | N | N | submit_findings | 15.4 | run_697 |
| scrapy#27 | blame | 4 | $0.0646 | 1 | Y | Y | submit_findings | 16.4 | run_698 |
| scrapy#31 | blame | 4 | $0.0935 | 2 | Y | Y | submit_findings | 27.1 | run_700 |
| scrapy#36 | blame | 4 | $0.0582 | 0 | N | N | submit_findings | 24.2 | run_702 |
| scrapy#40 | blame | 4 | $0.0837 | 1 | Y | Y | submit_findings | 26.3 | run_703 |
| spacy#5 | blame | 6 | $0.0482 | 0 | N | N | submit_findings | 55.3 | run_706 |
| thefuck#8 | blame | 3 | $0.0279 | 0 | N | N | submit_findings | 9.8 | run_708 |
| thefuck#12 | blame | 3 | $0.0577 | 0 | N | N | submit_findings | 24.0 | run_709 |
| thefuck#15 | blame | 5 | $0.0540 | 1 | Y | Y | submit_findings | 15.4 | run_711 |
| thefuck#20 | blame | 4 | $0.0664 | 3 | Y | Y | submit_findings | 31.4 | run_712 |
| thefuck#21 | blame | 7 | $0.0969 | 2 | Y | Y | submit_findings | 31.1 | run_714 |
| thefuck#23 | blame | 4 | $0.0771 | 2 | Y | Y | submit_findings | 28.5 | run_716 |
| thefuck#25 | blame | 5 | $0.0556 | 1 | Y | Y | submit_findings | 16.7 | run_719 |
| thefuck#26 | blame | 5 | $0.0623 | 2 | Y | Y | submit_findings | 19.9 | run_720 |
| thefuck#28 | blame | 4 | $0.0670 | 0 | N | N | submit_findings | 24.0 | run_721 |
| thefuck#32 | blame | 4 | $0.0438 | 0 | N | N | submit_findings | 10.0 | run_725 |
| tornado#5 | blame | 3 | $0.0339 | 0 | N | N | submit_findings | 12.1 | run_727 |
| tornado#11 | blame | 10 | $0.1852 | 5 | Y | N | submit_findings | 82.5 | run_729 |
| tornado#12 | blame | 4 | $0.0688 | 2 | Y | N | submit_findings | 21.4 | run_736 |
| tqdm#6 | blame | 4 | $0.0582 | 0 | N | N | submit_findings | 16.4 | run_740 |
| tqdm#7 | blame | 4 | $0.0588 | 1 | Y | N | submit_findings | 22.2 | run_742 |

**Summary:** 70 entries, total cost $4.8626, total turns 328, file-hit 28/70, line-hit 15/70.
