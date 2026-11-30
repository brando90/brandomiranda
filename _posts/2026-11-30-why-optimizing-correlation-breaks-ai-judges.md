---
layout: post
title: "Optimizing Correlation Might Not Mean What You Think It Means"
date: 2026-11-30
section: ml
---

*Brando Miranda — November 2026 · ~11 min read*

**TL;DR.** A judge can miss every human rating by two points and still earn a perfect Pearson correlation. To predict the mean human rating, I’d minimize mean squared error (MSE). To predict how people will split across ratings, I’d score the probabilities themselves with the Brier score or, for ordered ratings, the ranked probability score (RPS).

---

If I choose an AI judge for its correlation with human ratings, what have I learned about its reliability or validity? On one test set, I could beat the higher-correlation forecast by giving every item the same probabilities. The fitted forecast’s predicted means barely moved, yet those small differences tracked the human means.

We chose 40 sources covering different ways to validate language model judges against humans. Of 14 on graded-score judges and metrics, 12 led with correlation. What about selection? Of the 25 sources that trained, tuned, or selected judges on human data, nine explicitly chose a configuration by agreement or correlation. Four of the nine used correlation.

On three sheets of scratch paper, I tried to work out what each objective would learn with infinite data and a perfect optimizer. [Lean 4](https://lean-lang.org), a proof assistant, helped me catch four mistakes. I’d misread zero correlation, dropped a term in squared error, confused matching distributions with matching draws, and assumed the right forecast had to earn zero loss.

## Why maximizing covariance pushes scores to the extremes

Suppose we have finitely many items, each with positive probability, and a finite rating scale. For a randomly chosen item $$X$$, let $$f=f(X)$$ be the judge’s prediction, $$Y$$ a human rating, and $$m=m(X)=\mathbb{E}[Y\mid X]$$ the item’s mean rating. Averaging over the possible ratings for each item gives

$$\operatorname{Cov}(f,Y)=\mathbb{E}[f(m-\mathbb{E}[m])].$$

If a forecast has positive covariance with ratings, allowing arbitrarily large positive rescalings makes covariance unbounded. Constrain each prediction to $$[0,B]$$ instead. A maximizer predicts $$B$$ for item means above the overall mean, zero below it, and any allowed value at a tie. For four equally likely items with means $$(1,2,3,4)$$ on a 0–5 scale, predicting the means gives covariance $$5/4$$. Predicting $$(0,0,5,5)$$ doubles it to $$5/2$$.

## Pearson correlation erases scale and offset

My first mistake was reading zero correlation as zero error after standardization. Suppose forecast and rating have means $$\mu_f,\mu_Y$$ and positive standard deviations $$\sigma_f,\sigma_Y$$. Standardize each by subtracting its mean and dividing by its standard deviation. For the resulting $$Z_f,Z_Y$$ and population Pearson correlation $$r$$,

$$\mathbb{E}[(Z_f-Z_Y)^2]=2(1-r).$$

So $$r=0$$ gives a standardized MSE of 2, and only $$r=1$$ gives zero. With sample standard deviations (divisor $$n-1$$) and MSE averaged over the same $$n$$ pairs, the right side gains a factor of $$(n-1)/n$$.

A two-point offset disappears when we subtract the mean. More generally, any offset $$b$$ and positive scale $$a$$ leave Pearson unchanged.

$$r(af+b,Y)=r(f,Y).$$

When the item mean varies, which nonconstant real-valued forecasts maximize Pearson? Lean gives the whole family, $$f(x)=a\,m(x)+b$$ with $$a>0$$. The true mean is one of them. Pearson gives me no way to pick it out.

Spearman correlation compares ranks. On a nonnegative scale, $$(m(x)+1)^3$$ puts the item means in exactly the right order. Fitting a straight line back to the means by ordinary least squares (OLS) failed to recover them in 8,208 of 10,763 simulated laws, exactly those with more than two distinct means.

## What zero squared error tells me

My second mistake was dropping the first term here, the squared difference between the means.

$$\begin{aligned}\mathbb{E}[(f-Y)^2] &= (\mu_f-\mu_Y)^2 + \sigma_f^2 \\ &\quad + \sigma_Y^2 - 2\operatorname{Cov}(f,Y).\end{aligned}$$

Third, I’d assumed that two draws with the same distribution must have covariance equal to their common variance. For independent draws from the same nonconstant distribution, covariance is zero and the expected squared difference is $$2\operatorname{Var}(Y)>0$$. The pairing matters.

What does zero error guarantee? Pair two ratings $$U,Y$$ on a finite table with nonnegative weights summing to one. Since every square is nonnegative, $$\mathbb{E}[(U-Y)^2]=0$$ forces $$U=Y$$ on every positive-weight row. Their distributions agree, as do all raw moments $$\mathbb{E}[U^k]=\mathbb{E}[Y^k]$$ for integers $$k\ge 0$$.

Even arbitrarily small positive error leaves room for different distributions. Keep $$Y$$ uniform on $$\lbrace-1,1\rbrace$$ and allow real-valued predictions. For every rational $$\delta>0$$, Lean checks two predictions paired with this target. Both have mean zero, variance $$1+2\delta^2$$, covariance 1 with $$Y$$, and MSE $$2\delta^2$$. Their Pearson correlations are identical, $$(1+2\delta^2)^{-1/2}$$, but their third raw moments are 0 and $$2\delta^3$$.

For a scalar forecast of a fresh human rating on item $$X$$, the expected squared error splits into two terms.

$$\begin{aligned}\mathbb{E}[(f-Y)^2] &= \mathbb{E}[(f-m)^2] \\ &\quad +\mathbb{E}[\operatorname{Var}(Y\mid X)].\end{aligned}$$

My fourth mistake was thinking I needed infinite data and zero loss to recover the truth. Over unrestricted scalar forecasts, the item mean $$f=m$$ uniquely minimizes expected squared error. Rater disagreement makes even that minimum positive. For a fair binary rating, a sample of one 0 and one 1 already gives the exact mean. Predicting it incurs squared error $$1/4$$ both times.

Now let the judge and the human independently draw labels given the item. Write $$\mu_q,S_q$$ for the judge’s conditional mean and variance, and $$V_Y$$ for the human’s conditional variance. The expected squared difference is $$\mathbb{E}[(\mu_q-m)^2+S_q+V_Y]$$. Sampling the true rating distribution costs $$2\mathbb{E}[V_Y]$$. Reporting the mean, when allowed, costs half that.

What if the judge must return a label? For a fair binary rating on $$\lbrace0,1\rbrace$$, every independently sampled binary label has expected squared error $$1/2$$, whatever probability the judge assigns to 1. On $$\lbrace0,1,2\rbrace$$, give two items equal weight and human rating probabilities $$(1/2,0,1/2)$$ and $$(0,1,0)$$. Always returning label 1 scores $$1/2$$ against the truthful sampler’s $$1$$.

## How much error is that in stars?

Suppose half the human ratings are one star and half are three. My judge predicts three and five stars, respectively. Is an MSE of 4 squared stars good? **Root mean squared error** ($$\mathrm{RMSE}=\sqrt{\mathrm{MSE}}$$) puts the error back in stars. Here it’s 2. Taking the square root *after* averaging preserves the MSE ranking.

**Predictive $$R^2$$**, the coefficient of determination, tells me what fraction of the squared error I removed compared with always predicting the target mean.

$$R^2=1-\frac{\mathrm{MSE}(f,Y)}{\operatorname{Var}(Y)}.$$

As long as the target variance is positive, minimizing MSE on the same targets maximizes predictive $$R^2$$. The constant in this formula is the evaluation mean $$\mu_Y$$. A mean estimated on training items can have a different test error.

For probability forecasts, choose a baseline $$b$$ with fixed positive expected loss. Then $$\mathrm{Skill}(q)=1-\mathrm{Risk}(q)/\mathrm{Risk}(b)$$, where risk is expected loss. A skill of 1 means zero loss, 0 matches the baseline, and negative skill means the baseline wins. A common positive denominator preserves forecast rankings, though a ratio estimated on test data can be biased.

I’d still report signed Pearson $$r$$ for a scalar prediction. With both variances positive, two penalties explain how a judge can have perfect correlation and still lose to the mean.

$$\begin{aligned}R^2 &= r^2-\frac{(\mu_f-\mu_Y)^2}{\sigma_Y^2} \\ &\quad -\left(\frac{\sigma_f}{\sigma_Y}-r\right)^2.\end{aligned}$$

Lean checks this identity after clearing denominators on finite tables of integers with nonnegative integer weights and positive total weight. The first penalty vanishes when the means match. The second vanishes when regressing ratings on forecasts gives slope one, $$\operatorname{Cov}(f,Y)=\operatorname{Var}(f)$$. So $$R^2\le r^2$$, with equality exactly when both conditions hold.

Back to the stars. Always predicting two stars has MSE 1. My judge has MSE 4, so $$R^2=-3$$ even though $$r=1$$. A pure change of scale can do just as badly. Predicting $$3Y$$ for equally likely $$Y=-1,+1$$ gives the same scores. For uniform $$Y\in\lbrace0,2\rbrace$$, predicting $$2Y+5$$ gives $$r^2=1$$ and $$R^2=-36$$.

Rater disagreement on items of positive probability caps population skill below 1. The best mean forecast still pays $$\mathbb{E}[\operatorname{Var}(Y\mid X)]$$. For Brier, the floor is $$1-\mathbb{E}[\sum_k p_k^{*}(X)^2]$$, where $$p_k^{*}(X)$$ is the human probability of label $$k$$. Estimating disagreement directly takes independent repeat ratings on representative items.

## When does getting the mean right give me the probabilities?

On $$\lbrace0,1\rbrace$$, the mean is the probability of rating 1. Scalar MSE on that probability is half the two-class Brier score. In all 1,965 simulated binary laws with nonconstant means, population OLS recovered the means from a known Pearson maximizer, attaining the Brier and RPS optimum.

On $$\lbrace0,1,2\rbrace$$, consider polarized $$(1/2,0,1/2)$$ and unanimous $$(0,1,0)$$ forecasts. Both predict a mean of 1 and earn identical scalar MSE against the **same** ratings. One rules out the middle rating. The other guarantees it. Even the best decoder restricted to the true mean missed the full distribution on all 821 simulated laws constructed with such ties.

How can squared error distinguish those two forecasts? Apply it to an event probability. Number the $$K\ge 2$$ levels from 0 to $$K-1$$.

1. **Unordered categories (multiclass Brier score).** Compare each forecast probability $$q_k$$ with the one-hot indicator $$\mathbf{1}\lbrace Y=k\rbrace$$ and sum the squared errors. With true category probabilities $$p^{*}_k$$, expected Brier loss for this item is $$\sum_k(q_k-p^{*}_k)^2 + (1-\sum_k (p^{*}_k)^2)$$. The disagreement floor is zero for a deterministic rating. Excess risk is zero only for $$q=p^{*}$$.
2. **Ordered categories (ranked probability score, RPS).** At thresholds $$k=0,\ldots,K-2$$, compare the forecast cumulative probability $$Q_k$$ with the indicator $$\mathbf{1}\lbrace Y\le k\rbrace$$. Sum their squared differences. The expected excess over the truthful forecast is $$\sum_k(Q_k-P^{*}_k)^2$$, where $$P^{*}_k$$ is the true cumulative probability. Dividing by $$K-1$$ gives the normalized RPS used on DICES.

Both scores are *strictly proper* because only the true probabilities minimize expected loss. One independent human rating per test item gives an unbiased estimate of a fixed forecast’s average raw risk on those items.

## What happened with five real judges?

We combined five frozen judges’ probability forecasts, fitting the mixture weights and a temperature that sharpened or flattened the probabilities. One fit optimized Pearson correlation between predicted and observed item means. The other minimized the dataset’s proper score. When we simply selected one frozen judge per dataset, both criteria picked the same one.

We used Brier on three ChaosNLI natural language inference (NLI) datasets. Stanford NLI (SNLI) and matched Multi-Genre NLI (MNLI-m) have three unordered categories. We coded them 0, 1, and 2 to compute item means for Pearson. Renumbering them can change the correlation. Abductive NLI (alphaNLI) has two choices. On the Diversity in Conversational AI Evaluation for Safety (DICES) datasets, DICES-350 and a DICES-990 subset, we treated No, Unsure, and Yes as ordered and used normalized RPS.

We preregistered a 50/50 split by group. SNLI items sharing an image stayed together. Elsewhere each item was its own group. Earlier experiments had used these ratings. Test loss gives each item equal weight after averaging over its ratings.

The proper-score fit had lower test loss on **all five sets** (Holm-adjusted $$p\approx0.010$$ each). On the 300 MNLI-m test items, the Pearson fit had the higher correlation (0.8849 versus 0.8694) and the worse Brier score (0.6577 versus 0.5242). That’s $$+0.1335$$ extra loss (95% interval $$[+0.1187,+0.1484]$$). On DICES-350 it also had the higher correlation (0.5818 versus 0.5494).

On both sets, the Pearson fit pushed the temperature to $$\tau=e^4\approx54.60$$, a ceiling we hadn’t preregistered. Its nearly flat probabilities lost to a constant forecast using pooled training frequencies with a small probability floor. Its skill was $$-0.0287$$ on MNLI-m and $$-0.1528$$ on DICES-350. That last number means 15.3% more loss than ignoring the item.

Could I rescue the Pearson fit by recalibrating its mean? We fitted OLS on training items and tilted the forecast probabilities toward the recalibrated mean. On 200 binary alphaNLI test items, the Brier gap shrank from $$+0.0109$$ to $$+0.0011$$ (95% interval $$[-0.0017,+0.0038]$$, adjusted $$p\approx0.421$$). Either fit could have a small advantage.

On the same split, recalibration left a gap on each three-level set. The Pearson fit incurred $$+0.0213$$ and $$+0.0309$$ extra Brier loss on SNLI and MNLI-m, and $$+0.0061$$ and $$+0.0099$$ extra normalized RPS loss on the DICES-990 subset and DICES-350 (adjusted $$p\approx0.010$$ each).

[![Panel A shows perfect correlation even as distortion lowers R squared. Panel B shows lower held-out loss for the proper-score fit on all five datasets. After recalibration, only the binary interval crosses zero.]({{ site.baseurl }}assets/corr_cov_mse_r2/r2_vs_corr_and_real_judges.png)]({{ site.baseurl }}assets/corr_cov_mse_r2/r2_vs_corr_and_real_judges.png)

*Figure 1. A. For equally likely $$Y=-1,+1$$ and $$f=aY+b$$ with $$a>0$$, Pearson stays at 1. With $$b=0$$, predictive $$R^2$$ peaks at $$a=1$$ and crosses zero at $$a=2$$. B. Dots show the Pearson fit’s test loss minus the proper-score fit’s. Squares show the gap after OLS, clipping means just inside the rating range, tilting probabilities, and applying a $$10^{-6}$$ floor. Each fit used eight fixed Nelder–Mead starts capped at 3,000 iterations, so a better optimum may exist. Bars are paired 95% percentile intervals from 2,000 bootstrap draws of test images on SNLI and test items elsewhere. Two-sided bootstrap p-values use Holm’s adjustment across ten comparisons.*

## What I would optimize

A judge that always adds two stars could repeat itself perfectly. To test repeatability, I’d score the same items again under the same conditions and measure how much the answers change.

For validity, I’d ask how well the judge predicts ratings from the people I care about. I’d score its forecasts as issued against fresh ratings from that population. I’d keep Pearson for linear association and Spearman for rank order. Neither tells me how many stars I missed.

The [code and Lean proofs](https://github.com/brando90/judges-dont-need-psychometrics-or-corr) are public. I discuss what those human ratings cost in [The Bitter Judges Lesson](https://cs.stanford.edu/people/brando9/2026/11/25/bitter-judges-lesson.html).

**TLDR-end:** For the mean rating, I’d train on squared error and report RMSE in stars. For rating probabilities, I’d use Brier or, when the order matters, RPS. Either way, the number I want beside the score is how much I gained over giving every item the same forecast.

---

*If you'd like to cite this post:*

```bibtex
@misc{miranda2026corrbreaksjudges,
  author = {Miranda, Brando},
  title  = {Optimizing Correlation Might Not Mean What You Think It Means},
  year   = {2026},
  month  = {November},
  howpublished = {\url{https://cs.stanford.edu/people/brando9/2026/11/30/why-optimizing-correlation-breaks-ai-judges.html}},
  note   = {Blog post}
}
```

## Acknowledgments

Thanks to the ChaosNLI and DICES annotators. Keeping their individual ratings made it possible to test forecasts of how people disagree.
