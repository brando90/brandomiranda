---
layout: post
title: "Karpathy's Recipe, Before You Fine-Tune"
date: 2026-12-05
section: ml
---

*Brando Miranda — December 2026 · ~9 min read*

**TL;DR.** I turned [Andrej Karpathy's 2019 training recipe](https://karpathy.github.io/2019/04/25/recipe/) into [`ml-training-recipe`, a skill for coding agents](https://github.com/brando90/agents-config/tree/main/skills/ml-training-recipe). Karpathy starts by looking at examples and making a small model behave in ways he can predict. For a language-model fine-tune, I also want to see the exact prompt, the answer the model generated, and the answer the grader counted. In our Putnam reproduction, the same fine-tuned checkpoint gained accuracy on the original problems under one evaluation setup and lost accuracy under another.

---

## What I took from Karpathy's 2019 recipe

Suppose a coding agent tells me the training loss went down. What could still be wrong? One of Karpathy's examples is a next-token model with an off-by-one error. The input accidentally includes the token the model is supposed to predict. A falling loss is exactly what I'd expect from that bug, too.

In [*A Recipe for Training Neural Networks*](https://karpathy.github.io/2019/04/25/recipe/), Karpathy starts by reading the data. He looks for duplicates, bad labels, and cues he could use to predict the answer himself. Then he builds the whole path from input to evaluation with a simple model and a baseline. One test I like is to set every input to zero. If the model does just as well, what was it learning from the input?

His next step is to make a model overfit. He gives it enough capacity to fit the training data and checks whether it can. First, try a single small batch. Fix the random seed, turn off augmentation, and look at each prediction next to its label. When fitting the training set, he uses a constant learning rate and gives Adam at $$3 \times 10^{-4}$$ as an early baseline. Once a model can fit the training set, he moves on to regularization, then tunes hyperparameters on validation data. His last step is to see what a longer run or a combination of models can still buy.

I want the agent to write down an expected loss *before* it runs anything. For a classifier that starts by giving each of $$C$$ classes equal probability, cross-entropy starts at $$\ln C$$. When I fine-tune a pretrained language model, my reference is its own loss on the same text, scored over the same tokens. Guessing uniformly is a different starting point.

## What I ask the agent to show me

The [skill instructions](https://github.com/brando90/agents-config/blob/main/skills/ml-training-recipe/SKILL.md) tell the agent to copy a [blank check log](https://github.com/brando90/agents-config/blob/main/skills/ml-training-recipe/assets/check-log.md) into the experiment and fill it as it goes. Each row gets an observation, a path to the evidence, and a pass, fail, or reason to skip. Here are three rows I'd want to read before trusting a fine-tune.

| Check | What I ask to see |
|---|---|
| Exact evaluation input (D4) | Show me a prompt **after** the chat template has added role markers and newlines, immediately before the model call. |
| One-batch overfit (S10) | Train on a handful of examples. Show me the training loss and the predictions beside their labels. |
| No-update control (L3) | First evaluate the base checkpoint twice. Then set the learning rate to zero and run the same items through the fine-tuning pipeline. Compare the scores item by item and investigate differences larger than the ordinary run-to-run variation. |

A failed prerequisite stops the run. The [checklist](https://github.com/brando90/agents-config/blob/main/skills/ml-training-recipe/references/checklist.md) says which rows apply and what counts as passing before the agent can regularize or start a search. For generated answers I also want a hand check. I take one saved output, extract the answer myself, and compare it with what the grader recorded. A beautifully falling loss tells me nothing about a grader that read the wrong answer.

I borrowed the file layout from [Pedro Cattori's skills repo](https://github.com/pcattori/skills). His [`skill-write` guide](https://github.com/pcattori/skills/blob/main/skill-write/SKILL.md) follows the [Agent Skills specification](https://agentskills.io/specification). The short instructions go in `SKILL.md`, the [notes on language-model training](https://github.com/brando90/agents-config/blob/main/skills/ml-training-recipe/references/llm-era.md) go in `references/`, and the reusable log goes in `assets/`. My first instruction can be as simple as “Before you sweep the learning rate, show me the completed no-update row.”

## What Karpathy's later work adds

**Look inside the network when the loss looks plausible.** In his [Zero to Hero course](https://karpathy.ai/zero-to-hero.html), Karpathy builds a character predictor. In [*makemore*, part 3](https://www.youtube.com/watch?v=P6sfmUTpUmc&t=334), the model has 27 possible next characters. Uniform guesses would give a loss of about 3.3. The initial loss is 27. Karpathy fixes that, then finds a second problem the loss no longer reveals. Many hidden units produce values near the flat ends of the tanh activation function, where the gradient is tiny. He plots which units saturate on which examples. A solid column would mean one unit saturates on every example in that batch. [Watch him read the plot.](https://www.youtube.com/watch?v=P6sfmUTpUmc&t=1110)

He also tracks how far each weight tensor moves. He divides the standard deviation of its update by the standard deviation of its weights. For this run with stochastic gradient descent, he uses roughly one part in a thousand as a guide. With AdamW, an optimizer that adapts the step for each parameter, I ask the agent to log the update the optimizer actually applies and investigate layers moving much faster than their neighbors. [Karpathy defines the ratio](https://www.youtube.com/watch?v=P6sfmUTpUmc&t=6029) and [explains the scale](https://www.youtube.com/watch?v=P6sfmUTpUmc&t=6801).

**Write down what one optimizer step means.** In his [GPT-2 reproduction](https://www.youtube.com/watch?v=l8pRSuU81PU&t=3355), Karpathy starts with the familiar check. A uniform guess among 50,257 tokens gives a loss of about 10.82, and the model starts near 11. Once it can [memorize a single batch](https://www.youtube.com/watch?v=l8pRSuU81PU&t=3655), his final training loop processes 524,288 tokens per update. They needn't all fit in memory at once. He processes smaller batches, divides each loss by the number of batches being accumulated, then clips the combined gradient norm at 1.0. He logs the norm before clipping and the learning rate actually applied. A spike in the gradients still shows up in his log. [Batch calculation](https://github.com/karpathy/build-nanogpt/blob/6104ab1b53920f6e2159749676073ff7d815c1fa/train_gpt2.py#L324-L331) and [optimizer step](https://github.com/karpathy/build-nanogpt/blob/6104ab1b53920f6e2159749676073ff7d815c1fa/train_gpt2.py#L486-L516).

The details depend on the run. Each transformer block adds twice to the running representation, once through attention and once through its feed-forward network. Karpathy [scales those contributions at initialization](https://www.youtube.com/watch?v=l8pRSuU81PU&t=4646) to control how the variance of the running representation grows with depth. His training loop uses [bfloat16 for selected forward operations](https://www.youtube.com/watch?v=l8pRSuU81PU&t=6205), a 16-bit format with the same exponent width as float32. These are choices I want recorded alongside the [learning-rate schedule](https://github.com/karpathy/build-nanogpt/blob/6104ab1b53920f6e2159749676073ff7d815c1fa/train_gpt2.py#L349-L364).

**Give the loss a second check.** On HellaSwag, Karpathy [scores four possible endings](https://www.youtube.com/watch?v=l8pRSuU81PU&t=12757) and picks the one with the [lowest mean loss per ending token](https://github.com/karpathy/build-nanogpt/blob/6104ab1b53920f6e2159749676073ff7d815c1fa/train_gpt2.py#L258-L275). That gives him an accuracy to track alongside validation loss. In [llm.c](https://github.com/karpathy/llm.c/blob/f1e2ace651495b74ae22d45d1723443fd00ecd3a/README.md#L97-L114), the question is whether a new trainer computes the same thing. He compares its predictions before softmax and its losses on a fixed batch with a PyTorch reference, including the loss at each of ten training steps. In [nanochat](https://github.com/karpathy/nanochat), the question is how to compare models that split text into different tokens. He reports [bits per byte](https://github.com/karpathy/nanochat/blob/92d63d4e8bb4df75c3b71618f31ddde2378b2bcd/nanochat/loss_eval.py#L9-L25), which gives both models a common unit on the same text, and [samples from the same prompts](https://github.com/karpathy/nanochat/blob/92d63d4e8bb4df75c3b71618f31ddde2378b2bcd/scripts/base_train.py#L455-L473) so he can read what changes.

One example from [*Deep Dive into LLMs like ChatGPT*](https://www.youtube.com/watch?v=7xTGNNLPyMI&t=6440) changes how I inspect fine-tuning targets. Two answers to an arithmetic problem are both correct. One gives the price of an apple immediately. The other works out the cost of the oranges, subtracts it from the total, and then gives the price. In the second version, each intermediate result is available when the model predicts the next token. [Karpathy walks through the difference.](https://www.youtube.com/watch?v=7xTGNNLPyMI&t=6721) When my training examples change how much work the model writes down, I want the output lengths beside the accuracy.

## What changes when I fine-tune a language model

**Save the prompt the model actually sees.** A chat template turns a list of messages into one string, complete with role markers, spaces, and newlines. I render one example through both the training and evaluation code and compare the prefix up to the first answer token. Then I score held-out problems in each format I expect people to use. In few-shot tests, [Sclar et al.](https://arxiv.org/abs/2310.11324) found a median accuracy spread of 7.5 percentage points across model and example-count settings. On one task, changing only the format moved Llama-2-13B by up to 76 points. The [Tülu 3 team](https://arxiv.org/abs/2411.15124) made the format choice explicit during reinforcement learning. Their grade-school math prompts used eight worked examples, and their competition math prompts used three, following their evaluation formats.

**Inspect what contributes to the loss.** When I train a model to answer a user, the question is context and the assistant's answer is the training target. I print one example with each token next to its label. The user tokens should be masked out of the loss. The assistant's end-of-turn token should still contribute to the loss, so the model gets practice stopping. The [Smol Training Playbook](https://huggingfacetb-smol-training-playbook.hf.space/) shows this in its chat template. In [Hugging Face's supervised fine-tuning trainer](https://huggingface.co/docs/trl/sft_trainer), assistant-only loss is an option for conversational data. Prompt–completion datasets already default to loss on the completion.

**Inspect what each token can see.** Packing puts several examples into one training sequence. An end token marks where the first example ends. An attention mask determines whether the second example can read the first. [Zhao et al.](https://arxiv.org/abs/2402.13991) found that blocking attention across unrelated documents improved pretraining results in their experiments. I print a packed example and check the boundary in both the tokens and the mask.

**Sweep the learning rate for the parameters you actually train.** Low-rank adaptation (LoRA) keeps the original weight matrix fixed and learns an update factored into two smaller matrices. In [John Schulman's experiments with Thinking Machines](https://thinkingmachines.ai/blog/lora/), the best learning rate for high-rank LoRA was about ten times the full fine-tuning rate. They scaled the adapter update by $$32/r$$, where $$r$$ is its rank. I use that result to choose rates to try, then pick one on held-out development data.

**Save the lengths alongside the scores.** [Renjie Luo and colleagues](https://arxiv.org/abs/2506.07712) trained small models on worked solutions with long chains of reasoning. With limited training data, answers got longer while math accuracy fell. Two models stayed below their original accuracy even at 220,000 examples. In our Putnam run, answers got shorter. I want to see which happened before I interpret an accuracy change.

**Keep two kinds of test problems.** One asks whether an improvement transfers. [Zhang et al.](https://arxiv.org/abs/2405.00332) commissioned fresh grade-school math problems to match GSM8K in style and difficulty. Some models scored about eight percentage points lower on this new set, GSM1k. I reserve such examples before I pick a checkpoint. The other asks what the model lost. [Yun Luo and colleagues](https://arxiv.org/abs/2308.08747) found that successive rounds of instruction tuning could erode earlier capabilities. For a math model, I can measure that by running the same outside problems before and after training. One option is the [500 MATH problems that Lightman et al. held out](https://arxiv.org/abs/2305.20050) when training their reward models.

## Appendix: What the Putnam-AXIOM rerun taught me

In [Section 3.4 of our Putnam-AXIOM paper](https://proceedings.mlr.press/v267/gulati25a.html), we deliberately trained on problems and solutions from the Putnam mathematics competition. Would the model still solve a variation if we changed the problem? The published 7-billion-parameter (7B) model went from 23% to 80% correct on 100 originals and from 12% to 33% on their variations. Eric Chen recovered the original evaluation code. The final 7B checkpoint and its second-round training settings were lost. The [December reproduction verdict](https://github.com/brando90/putnam-axiom/blob/e862d47be81253147b975b324d636edd85d86e8c/README.md#appendix-reproduction-of-the-sec-34-fine-tuning-result-dec-2026) records what we recovered. We did not reproduce the published pair.

Here is what happened when we put the *same* new 7B LoRA adapter through three evaluations. We trained this adapter on the full text of the problem and solution. The training template ends at the same `Solution:` prefix the model saw in training. Eric’s recovered evaluation gives no worked examples and changes the spacing around the problem. Our reconstruction of the four-example evaluation changes the instructions, too. Eric’s pipeline also merges the adapter into the model and uses a different inference-library version and 16-bit numerical format. [Prompts, outputs and score table](https://github.com/brando90/putnam-axiom/blob/e862d47be81253147b975b324d636edd85d86e8c/REPRODUCTION.md#eval-prompt-formats-and-why-they-matter)

Each row gives the change from base to fine-tuned accuracy, in percentage points, under one evaluation.

| Evaluation | Originals | Variations |
|---|---:|---:|
| Training template | +40.7 [+32.0, +49.0] | −2.0 [−6.7, +2.7] |
| Eric’s pipeline | −3.3 [−11.0, +4.0] | −0.9 [−5.6, +3.7] |
| Four examples | −10.7 [−16.3, −5.0] | −7.3 [−13.3, −1.7] |

For scale, accuracy on the originals went from 15.7% to 56.3% in the training template and from 21.7% to 11.0% with four examples. The table gives changes computed before rounding. Brackets are 95% paired bootstrap intervals from 10,000 resamples of the 100 problem IDs. For Eric’s evaluation, we also resampled the three evaluation seeds and used five variations per original. The other rows use one variation per original. Their intervals average over the three observed seeds and hold them fixed when resampling problems. These intervals can be too narrow, especially where a training-template run reused one seed across requests. None of the intervals measures variation across independent training runs. [Seed-resampled estimates for Eric’s pipeline](https://github.com/brando90/putnam-axiom/blob/e14e502c8c6e3978c9a6994305f77b0a436733ec/experiments/04_sec34_ft_provenance_and_repro_100matched_start_04Dec2026/expt_v1/results/A10_P_two_level_CIs_05Dec2026.md)

On Putnam 2020 A2, the fine-tuned model opened with the words of the training solution and gave the correct answer under the training template. With four examples it gave a malformed final answer. On that trial the base model hit the token limit without a boxed answer in the training template and answered correctly with four examples. Across originals and variations, median output length fell from 2,048 tokens to 713 in the training template and to 366 with four examples. The four-example evaluation sometimes let the model continue into a demonstration problem and graded the last boxed answer it wrote. Three demonstrations were themselves among the scored originals. My hypothesis is that the training prefix helps retrieve a memorized solution. These evaluations also differ in their stopping rules, so the comparison alone can’t tell me which part of the prompt cues recall. [Sanity checks](https://github.com/brando90/putnam-axiom/blob/e862d47be81253147b975b324d636edd85d86e8c/docs/reproduction/SANITY_CHECKS.md)

When we applied the skill to the reproduction, we found a problem with the variations. Three of the 500 released **problem texts** exactly match their training originals. The historical generator could pick the letter it was supposed to replace. Only one of those copies appears in the first variation set. Removing it changes the training-template estimate for variations from −2.0 points to −2.4 [−7.1, +2.4]. The increase we saw on the originals still has no detectable counterpart on their variations. [Leakage audit](https://github.com/brando90/putnam-axiom/blob/e862d47be81253147b975b324d636edd85d86e8c/docs/reproduction/VARIATION_LEAKAGE_AUDIT.md)

In Eric’s evaluation, our 14-billion-parameter (14B) adapter gained 15.7 points on originals [+7.3, +24.0], with a variation change of +0.7 [−4.0, +5.1]. Eric’s surviving checkpoint was also a 14B adapter. The published result used 7B. The 12-05-2026 repository update still lists results as pending for the training-template rerun with a separate seed per request, the test of the prompt prefix, the wider learning-rate sweep, the reasoning-preserving fine-tune, and the two-round rebuild. [Reproduction status](https://github.com/brando90/putnam-axiom/blob/e862d47be81253147b975b324d636edd85d86e8c/REPRODUCTION.md)

The [filled check log](https://github.com/brando90/putnam-axiom/blob/e862d47be81253147b975b324d636edd85d86e8c/docs/reproduction/check-log_exp04_12-05-2026.md) records a failed gate. We found near-duplicate problems, correlated evaluation seeds, and a stopping rule that fired after the learning rate had almost vanished. A separate 1.5-billion-parameter model had passed the one-batch check by reproducing all four training solutions. If I’d only asked the agent for that loss curve and the score on the originals, I’d have missed all three.

---

*If you'd like to cite this post*

```bibtex
@misc{miranda2026recipe,
  author = {Miranda, Brando},
  title  = {Karpathy's Recipe, Before You Fine-Tune},
  year   = {2026},
  month  = {December},
  howpublished = {\url{https://cs.stanford.edu/people/brando9/2026/12/05/karpathys-recipe-before-you-finetune.html}},
  note   = {Blog post}
}
```

## Acknowledgments

Thanks to Andrej Karpathy for the recipe and for showing the debugging work in his lectures and code. Thanks to Pedro Cattori for the skill layout. I’m grateful to my [Putnam-AXIOM coauthors](https://arxiv.org/abs/2508.08292) Aryan Gulati, Eric Chen, Emily Xia, Kai Fronsdal, Bruno De Moraes Dumont, Elyas Obbad, and Sanmi Koyejo. Eric ran the original fine-tunes and recovered the evaluation code.
