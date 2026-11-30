---
layout: post
title: "Why Optimizing Correlation Can Break Automated Judges — and What Squared Error Recovers"
date: 2026-11-30
section: ml
---

*Brando Miranda — November 2026 · ~8 min read*

**TL;DR.** Why optimize correlation or covariance for an artificial intelligence (AI) judge to predict human rating probabilities? Pearson correlation discards scale and offset, so a judge can rank items perfectly while getting every rating wrong. For a fixed target with positive variance, minimizing mean squared error (MSE) maximizes the predictive coefficient of determination ($$R^2$$). The conditional mean is the best unrestricted scalar prediction in expectation. Summing squared errors on category or threshold indicators gives the Brier score or ranked probability score (RPS), each minimized in expectation only by the true distribution. The proper-score fit beat the Pearson fit on held-out loss on five datasets.

---

In a purposive sample of 40 sources validating large language model judges against humans, 12 of 14 graded-score sources led with correlation. Of 25 sources that trained, tuned, or selected judges on human data, nine reported maximizing agreement or correlation. Four explicitly maximized correlation.

On three sheets of scratch paper, I asked what these objectives identify with infinite data and a perfect optimizer. Checking the argument in [Lean 4](https://lean-lang.org), a proof assistant, showed me where I’d gone wrong on four steps.

## Why maximizing covariance pushes scores to the extremes

Consider finitely many items with positive probability and a finite rating scale. Let $$f(X)$$ be the judge’s scalar prediction for item $$X$$ and $$Y$$ a human rating. Write $$m(x)=\mathbb{E}[Y\mid X=x]$$ for the conditional mean and abbreviate $$f(X),m(X)$$ to $$f,m$$. Averaging over ratings given the item gives

$$\operatorname{Cov}(f,Y)=\mathbb{E}[f(m-\mathbb{E}[m])].$$

If a forecast has positive covariance with ratings and we can multiply it by any positive constant, covariance has no finite maximum. If we can choose any prediction in $$[0,B]$$ at each item, a maximizer predicts $$B$$ where the item mean exceeds the overall mean and zero below it (any value at ties). For four equally likely items with means $$(1,2,3,4)$$ on a 0–5 scale, predicting the means gives covariance $$5/4$$; predicting $$(0,0,5,5)$$ doubles it to $$5/2$$.

## Pearson correlation erases scale and offset

In my scratch notes, I wrote that zero correlation gave zero error after standardization. Suppose prediction and rating both have positive variance. Write $$\mu_f,\mu_Y$$ for the population means and $$\sigma_f,\sigma_Y$$ for the standard deviations. With standardized values $$Z_f=(f-\mu_f)/\sigma_f$$ and $$Z_Y=(Y-\mu_Y)/\sigma_Y$$, Pearson correlation $$r$$ satisfies

$$\mathbb{E}[(Z_f-Z_Y)^2]=2(1-r).$$

So $$r=0$$ gives standardized MSE 2, and only $$r=1$$ gives zero. With sample standard deviations (divisor $$n-1$$) and MSE averaged over the same $$n$$ pairs, the right side gains a factor of $$(n-1)/n$$.

Because Pearson standardizes the judge first, it survives every positive rescaling $$a>0$$ and every real shift $$b$$:

$$r(af+b,Y)=r(f,Y).$$

When $$m(X)$$ varies, Lean shows the maximizers over all nonconstant real-valued predictions are precisely $$a\,m(x)+b$$ for $$a>0$$ and real $$b$$. The truthful mean is one of them. Spearman rank correlation leaves even more slack: on nonnegative scales, $$(m(x)+1)^3$$ ranks item means perfectly, and ordinary least squares (OLS) recalibration missed the means in 8,208 of 10,763 simulated finite laws — exactly those with more than two distinct means.

Does that hurt real judges? We pre-registered two fits to the same five frozen judges’ forecasts. One optimized Pearson correlation between predicted and observed item means. The other optimized a proper score. We split groups in half for training and testing. Earlier experiments used these ratings, but each fit saw only training items. Test loss averages individual-rating losses within items, then weights items equally.

We used Brier on three natural language inference (NLI) datasets from ChaosNLI. Two have three unordered categories, Stanford NLI (SNLI) and matched Multi-Genre NLI (MNLI-m). Renumbering those categories can change Pearson. Abductive NLI (alphaNLI) has two choices. For Diversity in Conversational AI Evaluation for Safety (DICES), we treated No, Unsure, and Yes as ordered responses and used normalized RPS.

The proper-score fit had lower held-out loss on **all five sets** (Holm-adjusted $$p\approx0.010$$ each). Yet the Pearson fit had higher test correlation on MNLI-m (0.8849 versus 0.8694) and DICES-350 (0.5818 versus 0.5494). On both, it hit the implementation’s temperature ceiling $$\tau=e^4\approx54.60$$, flattening its probabilities. Its skill against the training-frequency baseline was $$-0.0287$$ for Brier on MNLI-m and $$-0.1528$$ for normalized RPS on DICES-350.

On the 300 held-out MNLI-m items, the Pearson fit scored 0.6577 Brier against 0.5242 for the Brier fit, a gap of $$+0.1335$$ (95% interval $$[+0.1187,+0.1484]$$). When choosing just one frozen judge, both criteria picked the same one on each set.

## Why minimizing MSE maximizes predictive $$R^2$$

My scratch notes dropped the first term on the right, the squared mean offset.

$$\begin{aligned}\mathbb{E}[(f-Y)^2] &= (\mu_f-\mu_Y)^2 + \sigma_f^2 + \sigma_Y^2 \\ &\quad -2\operatorname{Cov}(f,Y).\end{aligned}$$

Two independent draws from the same nonconstant distribution have matching means and zero covariance. Their expected squared difference is $$2\operatorname{Var}(Y)>0$$. The pairing matters even when the marginals agree.

Predictive $$R^2(f,Y)=1-\mathrm{MSE}(f,Y)/\operatorname{Var}(Y)$$ puts this error on a scale set by the target. With fixed positive target variance, lower MSE is equivalent to higher $$R^2$$. Negative $$R^2$$ means losing to the constant target mean.

For positive predictor and target variances, two penalties separate $$R^2$$ from squared Pearson correlation $$r^2$$. Lean checks the identity after clearing denominators on finite tables of integer values with nonnegative integer weights and positive total weight.

$$R^2=r^2-\frac{(\mu_f-\mu_Y)^2}{\sigma_Y^2}-\left(\frac{\sigma_f}{\sigma_Y}-r\right)^2.$$

Both penalties are squares, so $$R^2\le r^2$$. The first measures the mean offset. The second measures how the prediction spread compares with what the correlation warrants. Equality holds if and only if the means match and the OLS slope of rating on prediction is one — $$\operatorname{Cov}(f,Y)=\operatorname{Var}(f)$$ — so the two scores can still agree when ratings are noisy.

For uniform $$Y\in\lbrace-1,1\rbrace$$, predicting $$3Y$$ keeps $$r^2=1$$ while $$R^2=-3$$. For uniform $$Y\in\lbrace0,2\rbrace$$, predicting $$2Y+5$$ keeps $$r^2=1$$ while $$R^2=-36$$.

[![Panel A shows perfect correlation even as distortion lowers R squared. Panel B shows lower held-out loss for the proper-score fit on all five datasets. After recalibration, only the binary interval crosses zero.]({{ site.baseurl }}assets/corr_cov_mse_r2/r2_vs_corr_and_real_judges.png)]({{ site.baseurl }}assets/corr_cov_mse_r2/r2_vs_corr_and_real_judges.png)

*Figure 1. A. At zero offset, $$R^2$$ peaks at scale $$a=1$$ and crosses zero at $$a=2$$. B. Both series subtract the proper-score fit’s loss on the same test items. Positive favors that fit. Squares show the Pearson fit after training-set OLS. We clipped its predicted means just inside the rating range, tilted probabilities toward them, then applied a $$10^{-6}$$ probability floor. Both original fits used five mixture logits and a log temperature, eight fixed Nelder–Mead starts, and at most 3,000 iterations per start, without a global optimality guarantee. Bars give paired 95% percentile confidence intervals (2,000 bootstrap draws, resampling shared images on SNLI and items elsewhere). Two-sided bootstrap p-values use Holm’s adjustment across ten comparisons.*

I also thought properness required zero error at the truth. Expected scalar MSE separates into

$$\begin{aligned}\mathbb{E}[(f-Y)^2] &= \mathbb{E}[(f-m)^2] \\ &\quad +\mathbb{E}[\operatorname{Var}(Y\mid X)].\end{aligned}$$

Among unrestricted scalar predictions, only $$f=m$$ on every positive-probability item minimizes this risk. If raters disagree on such an item, the minimum is positive. If the judge and human independently sample the true rating distribution given each item, expected squared error is twice the average conditional variance. Always outputting the mean incurs that variance just once, if that mean is an allowed prediction for each item.

## When scalar MSE is enough — and when you need Brier or RPS

For binary ratings $$Y\in\lbrace0,1\rbrace$$, the mean is the probability of rating 1, and scalar MSE on that probability is half the two-class Brier score. On 1,965 simulated binary laws with nonconstant means, population OLS on a known Pearson maximizer recovered the means exactly, and decoding each as a Bernoulli probability attained the Brier and RPS optimum. On 200 held-out alphaNLI items, OLS fitted on training items followed by the probability tilt narrowed the Brier gap from $$+0.0109$$ to $$+0.0011$$ (95% interval $$[-0.0017,+0.0038]$$, adjusted $$p\approx0.421$$). Either fit could have a small advantage.

On $$\lbrace0,1,2\rbrace$$, consider polarized $$(1/2,0,1/2)$$ and unanimous $$(0,1,0)$$ forecasts. Both predict a mean of 1 and earn identical scalar MSE against the **same** ratings. They disagree completely about the middle rating. Even the best decoder restricted to the true mean missed the full distribution on all 821 simulated laws constructed with such ties.

After recalibration, held-out losses remained higher on the pre-registered split of each three-level set. The gaps were $$+0.0213$$ and $$+0.0309$$ Brier on SNLI and MNLI-m, and $$+0.0061$$ and $$+0.0099$$ normalized RPS on the DICES-990 subset and DICES-350, respectively (adjusted $$p\approx0.010$$ each).

How can squared error distinguish the two forecasts? Change what the judge predicts. Number the $$K\ge 2$$ levels from 0 to $$K-1$$.

1. **Unordered categories.** Compare each forecast probability $$q_k$$ with the one-hot indicator $$\mathbf{1}\lbrace Y=k\rbrace$$ and sum the squared errors. This gives the Brier score. If $$p^{*}_k$$ is the true probability of category $$k$$ for this item, the expected excess over reporting the truth is $$\sum_k(q_k-p^{*}_k)^2$$.
2. **Ordered categories.** At each threshold $$k$$ from 0 through $$K-2$$, compare the forecast cumulative probability $$Q_k$$ with $$\mathbf{1}\lbrace Y\le k\rbrace$$. Summing gives RPS, with expected excess $$\sum_k(Q_k-P^{*}_k)^2$$, where $$P^{*}_k$$ is the true cumulative probability. Averaging over the $$K-1$$ thresholds gives the normalized RPS used on DICES.

Each excess is zero only at the true distribution. One independent rating per item gives an unbiased loss for evaluating a fixed forecast, even though a single observation cannot reveal all the probabilities. Just as $$R^2$$ compares MSE to the target mean, the reported skill $$1-\mathrm{Risk}(q)/\mathrm{Risk}(\bar p)$$ compares the two losses on the same test ratings. The baseline $$\bar p$$ uses pooled training-set rating frequencies with a small probability floor. Its test loss is positive, so negative skill means the judge did worse.

## What I would optimize

I would report Pearson for linear association and Spearman for rank agreement. To predict a mean, I would minimize MSE. To predict rating probabilities, I would train and test on Brier or RPS. Code and Lean proofs are in the [public repository](https://github.com/brando90/judges-dont-need-psychometrics-or-corr), and I explore rating collection costs in [The Bitter Judges Lesson](https://cs.stanford.edu/people/brando9/2026/11/25/bitter-judges-lesson.html).

**TLDR-end:** Pearson measures linear association and is insensitive to shifts and positive rescaling. Scalar MSE keeps both to pin down the mean. Brier and RPS apply squared error to category or threshold indicators to pin down the distribution. On five public human-rating datasets, fitting by those proper scores beat Pearson correlation on held-out loss.

---

*If you'd like to cite this post:*

```bibtex
@misc{miranda2026corrbreaksjudges,
  author = {Miranda, Brando},
  title  = {Why Optimizing Correlation Can Break Automated Judges — and What Squared Error Recovers},
  year   = {2026},
  month  = {November},
  howpublished = {\url{https://cs.stanford.edu/people/brando9/2026/11/30/why-optimizing-correlation-breaks-ai-judges.html}},
  note   = {Blog post}
}
```
