---
layout: paper
title: "Training History Reverses Observed Difficulty on a Fixed Addition Task"
citation_title: "Training History Reverses Observed Difficulty on a Fixed Addition Task"
citation_authors:
  - "Miranda, Brando"
display_authors:
  - "Brando Miranda"
citation_publication_date: "2026/12/09"
citation_doi: "10.25740/ch271dp8385"
citation_institution: "Stanford University"
citation_pdf_path: "/papers/training-history-reverses-observed-difficulty/Training-History-Reverses-Observed-Difficulty-Brando-Miranda.pdf"
paper_slug: "training-history-reverses-observed-difficulty"
pdf_filename: "Training-History-Reverses-Observed-Difficulty-Brando-Miranda.pdf"
sdr_druid: "ch271dp8385"
---

A measured score confounds what a task demands with what a learner has practiced. Accounts of difficulty often treat the resulting ranking as a property of the item. On exact addition of two three-digit integers, changing only the training mixture reverses which items look harder. The test items, the exact-sum checker, and the addition algorithm stay fixed. The learners are small two-hidden-layer networks, and an independent starting-loss probe forecasts later loss. Answer-matched training gives a 25.30-point no-carry lead [23.14, 27.26] and a 24.58-point two-carry lead [22.88, 26.19]. That probe cuts joint held-out loss error by 47.20% [42.88, 53.08] after heterogeneous pretraining, and by 36.22% [32.45, 40.51] when carry rates are also matched. Under one shared warmup the same probe adds 3.48% [1.12, 6.24], below a prespecified 10% line. In the feedforward studies, online code length and verifiable-reward gains reverse with history as well. Frozen gates still fail: the first study drops control accuracy by 6.08 points, a later two-carry pool reaches 81.09% [79.51, 82.88] against an 85% line, and an additive utility law changes pooled error by −15.78% [−35.91, 3.15]. The headroom bound in experiments/archive/09_headroom_bounded_rlvr_utility_law/ is supported, with a 73.72% [70.43, 77.26] relative reduction in joint root mean squared error, but probe features inside that bound are not established, at 8.10% [2.52, 14.39]. On causal autoregressive transformers with a calibrated 300-step pretraining horizon, pure compositional difficulty reversal replicates across all widths (15.7-point leads), and probed difficulty reduces joint held-out prequential adaptation description length error by 18.84% [5.88, 34.16], but the online-code reversal and the remediation gate are not established there. The measurements cover this addition task and these networks. They do not show that difficulty is mostly data for language models or public benchmarks.
