---
layout: paper
title: "Proposal: Expert Iteration for Machine Learning Based Theorem Provers via Complexity Minimization"
citation_title: "Proposal: Expert Iteration for Machine Learning Based Theorem Provers via Complexity Minimization"
citation_authors:
  - "Miranda, Brando"
display_authors:
  - "Brando Miranda"
citation_publication_date: "2023/04/04"
citation_doi: "10.25740/yp693rb7153"
citation_institution: "Stanford University"
citation_pdf_path: "/papers/expert-iteration-complexity-minimization-proposal/ML4TP___growing_paper___Learning_to_Prove_via_Complexity_Minimization___Position_Eval___Pos_Eval.pdf"
paper_slug: "expert-iteration-complexity-minimization-proposal"
pdf_filename: "ML4TP___growing_paper___Learning_to_Prove_via_Complexity_Minimization___Position_Eval___Pos_Eval.pdf"
sdr_druid: "yp693rb7153"
---

We present a research proposal for employing position evaluators to improve tactic prediction in theorem proving. We propose to train a position evaluator to predict proof length, using this to effectively train a tactic predictor to select tactics that result in shorter proofs, and thus, enhance the tactic selection process. 
    Additionally, we conjecture that position evaluators can be utilized to guide proof search. We will evaluate our models using the CoqGym dataset. 
    We plan to do this with continual learning as via expert iteration, refining the model's performance over time and data set.
    In this context, we propose to view Expert Iteration as alternating maximization and a meta-learning algorithm.
