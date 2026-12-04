---
layout: post
title: "How I Write a Machine Learning Abstract"
date: 2026-12-03
section: meta-research
---

*Brando Miranda — December 2026 · ~6 min read*

**TL;DR.** I start an abstract by writing down what I actually mean in six LaTeX comments. The two I care about most are the assumption the reader comes in with and the idea I want them to leave with. Then I owe them a reason to change their mind. In our *Mirage* paper, we could give them a pretty good one. We kept the model's answers fixed, changed how we graded them, and watched an apparent jump in ability disappear.

---

I was editing [my slides on how to write an abstract](https://docs.google.com/presentation/d/1XoQ24_KofQUOeSxLE_lNVjYAw0lMtsm9spF6ertwL7s/edit?slide=id.g2dc59faafd3_0_189#slide=id.g2dc59faafd3_0_189) when I got stuck on my own fourth instruction. “Make it concrete.” Make *what* concrete? And if step 2 sets up the bit and step 3 flips it, which one am I calling the bit flip? These were my slides. I felt like I should know what my own pronoun meant.

I want a reader to come away knowing what the paper adds to what we know or can do. Michael Bernstein teaches [research contributions in Stanford CS197](https://web.stanford.edu/class/cs197/lectures/cs197-02-research-contribution.pdf#page=9) by asking which assumption the closest prior work makes and what happens if you change it. Think of the assumption as 0 and your alternative as 1. **The [bit flip](https://youtu.be/nB4P4B6QszY?t=444) is the transition from 2 to 3 (0 → 1).** In step 4, *it* is the alternative I just proposed in step 3. Now I have to tell you enough about it that you can picture how it would work.

## The six comments I start with

Here's my adaptation of that idea for a machine learning abstract. I keep these six questions next to my draft.

1. **Motivate the problem**<br>
   What goes wrong, and why does it matter?
2. **State the prior assumption (set up bit, 0)**<br>
   What does the closest prior work take for granted?
3. **Offer the alternative (new bit, 1)**<br>
   What do you propose or show instead?
4. **Make the alternative/new bit/1 concrete**<br>
   What did you build, model, or measure?
5. **Give the evidence**<br>
   What did you compare, and what did you find?
6. **Broader Implications**<br>
   What do these findings mean for research or practice?

In LaTeX, a line starting with `%` stays in the source and disappears from the paper. Great. I can write one blunt note per move about what I really mean. It can be a little unhinged. Something like `% Same damn answers. How did the model lose an ability while I was changing the grading code?` I can work with that. I know what to hold fixed. I know what to change.

Then I ask AI to turn each comment into one precise sentence in the active voice. I check the comparison, the metric, and every number against the paper. I pay particular attention to the verbs. If I gave it “can produce the jump” and it gives me back “explains every jump,” I keep my verb.

## Our Mirage abstract, comments and all

The example I use is our NeurIPS 2023 paper, [*Are Emergent Abilities of Large Language Models a Mirage?*](https://arxiv.org/abs/2304.15004), by Rylan Schaeffer, Brando Miranda (me), and Sanmi Koyejo. Picture a graph with model size along the bottom. The smaller models get a question wrong, then a larger model gets it right. The fun question is whether something happened all at once *inside the model*. Here's our full arXiv abstract. I added the six comments so you can read the argument underneath the prose.

<style>
.mirage-abstract pre, .mirage-abstract code,
.post-content .language-bibtex pre, .post-content .language-bibtex code {
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  line-height: 1.55;
}
.mirage-abstract .highlight .c {
  display: inline-block;
  width: 100%;
  margin-top: .8em;
  color: #64364f;
  font-style: normal;
  font-weight: 600;
}
</style>

<div class="mirage-abstract" markdown="1">

```tex
\begin{abstract}
% CS197 move 1 - Motivate the problem: Why do some abilities seem to show up all at once?
Recent work claims that large language models display emergent abilities, abilities not present in smaller-scale models that are present in larger-scale models.
% CS197 move 2 - State the prior assumption (set up bit, 0): Did the model suddenly gain an ability?
What makes emergent abilities intriguing is two-fold: their sharpness, transitioning seemingly instantaneously from not present to present, and their unpredictability, appearing at seemingly unforeseeable model scales.
% CS197 move 3 - Offer the alternative (new bit, 1): Same answers, different metric. Where did the jump go?
Here, we present an alternative explanation for emergent abilities: that for a particular task and model family, when analyzing fixed model outputs, emergent abilities appear due to the researcher's choice of metric rather than due to fundamental changes in model behavior with scale.
% CS197 move 4 - Make the alternative/new bit/1 concrete: Which metrics make a jump appear?
Specifically, nonlinear or discontinuous metrics produce apparent emergent abilities, whereas linear or continuous metrics produce smooth, continuous predictable changes in model performance.
% CS197 move 5 - Give the evidence: Does this hold for language and vision tasks?
We present our alternative explanation in a simple mathematical model, then test it in three complementary ways: we (1) make, test and confirm three predictions on the effect of metric choice using the InstructGPT/GPT-3 family on tasks with claimed emergent abilities; (2) make, test and confirm two predictions about metric choices in a meta-analysis of emergent abilities on BIG-Bench; and (3) show to choose metrics to produce never-before-seen seemingly emergent abilities in multiple vision tasks across diverse deep networks.
% CS197 move 6 - Broader Implications: What should we check before calling an ability new?
Via all three analyses, we provide evidence that alleged emergent abilities evaporate with different metrics or with better statistics, and may not be a fundamental property of scaling AI models.
\end{abstract}
```

</div>

Notice what we left implicit. Our second sentence describes how sharp and unpredictable the jump *looks*. The assumption, that the jump marks the arrival of a new ability, is what makes that observation interesting. We let the reader supply it. The third sentence introduces another explanation. The fourth tells you which kinds of scoring rules ought to produce which kinds of curves. That's what “concrete” bought us. You could now run an experiment that would embarrass us if we were wrong.

I like to pull the **advance** and the **evidence** apart when I'm editing. What can you see differently after reading our paper? A scoring rule can turn gradual improvement into an apparent jump. Why believe us? On four tasks from the Beyond the Imitation Game Benchmark (BIG-Bench), we took the same predictions from the LaMDA language models and scored them two ways. Grading only the top choice gave us apparent jumps. Scoring the probabilities assigned to the choices with the Brier score made those jumps disappear. You can see both curves in [Figure 6](https://proceedings.neurips.cc/paper_files/paper/2023/file/adc98a266f45005c403b8311ca7e8bd7-Paper-Conference.pdf#page=8).

[Figure 5](https://proceedings.neurips.cc/paper_files/paper/2023/file/adc98a266f45005c403b8311ca7e8bd7-Paper-Conference.pdf#page=7) answers a different question. Of 67 hand-labeled cases of apparent emergence on BIG-Bench, 51 used multiple-choice grading and 11 used exact string matching. That's 62 of 67 (92.5%) using one of two scoring rules. The count tells us where reported jumps clustered. To see whether changing the score removes a jump in a particular case, we have to go back to the predictions and rescore them.

## How I get from a comment to a sentence

Imagine a colleague asks, “What did you do, and what did you find?” Read these two versions out loud. Both are teaching examples I use in the slides.

**First draft**

> The same answers were scored using two metrics. A sudden jump in performance was observed with only one of them.

**Revision**

> We scored the same answers two ways. Only one metric showed a sudden jump in performance.

I'd actually say the second one to a colleague. “We scored” tells you who made the choice that the whole paper turns on. And I'd keep “the same answers” even if I were fighting a word limit. Cut those three words and you lose the control that makes the comparison interesting.

For an abstract I give each move a sentence or two, usually aiming for one paragraph of about 150 words if the venue allows it. For an introduction I can give each move a paragraph. That's where I have room to explain *why* someone sensible would have made the old assumption. My own preference is to close with a short list of the contributions I want a reader to remember. When I ask for feedback, I like hearing which ones actually stuck. In *Mirage* we put the list one sentence earlier so the last line could say what the findings mean. I like how [Jennifer Widom puts it](https://cs.stanford.edu/people/widom/paper-writing.html#abstract). Give the reader the problem, the approach, and what the paper contributes, with very little runway.

When I get stuck writing the evidence comment, I use [vectoring]({{ '/2026/04/16/vectoring-in-research.html' | relative_url }}) to ask which missing comparison puts my argument most at risk. For *Mirage*, I'd want to know whether the jump survives a change of metric. Then I think about [velocity]({{ '/2026/04/16/velocity-in-research.html' | relative_url }}) and ask how quickly I can find out by rescoring the answers we already saved.

If you're staring at an empty abstract, try writing just comments 2, 3, and 5. What would a reasonable reader believe coming in? What might they believe going out? Which figure would you pull up if they said, “Okay, show me”? Once I can answer those, “make it concrete” is a much easier instruction to follow.

## Appendix (optional)

### What Sanmi cut from my VeriBench-DT draft

I use a 30-second test on myself. I read the title and abstract, look away, and ask, *What did I just learn?* That's my version of a Feynman test. If I can say the answer in plain language, I know whether I want to read the paper. When I write, I try to give somebody else the same chance.

Here's where my own writing failed that test. In [an early abstract for VeriBench-DT](https://docs.google.com/presentation/d/1XoQ24_KofQUOeSxLE_lNVjYAw0lMtsm9spF6ertwL7s/edit#slide=id.g3c54cf6e2b3_0_0), I opened with three ways benchmarks for translating code into formal mathematics could go wrong. I had good reasons for distinguishing them. Unfortunately, the hook was down on line seven. Sanmi Koyejo got there in his first sentence.

> Current autoformalization systems for code often successfully prove theorems that are semantically disconnected from the source code they intend to verify.

You can have a perfectly good proof about the wrong program. Now I want to know how you'd catch that. In our draft, the idea was to run the original Python program and its translation into Lean, a language with a proof assistant, on the same inputs and compare their outputs. That's *differential testing* (DT). A single disagreement can expose a bad translation. Agreement on a finite set of tests leaves open what happens on other inputs.

Sanmi also named the *multiplicative evaluation metric* in the abstract. My version made you wait for the body to learn what kind of metric we meant. And he gave the failure a name I can actually remember, *verification hallucinations* — correct proofs of incorrect specifications. Where I'd left `[key finding]`, he left a sentence shaped like the comparison a reader would want, proof success at X% versus end-to-end success at Y%. **N, X, and Y were placeholders in these drafts.** Now I knew exactly which measurements I needed to fill in that sentence.

Then there's the ending. Mine wanted credit “for the first time” for something “genuinely trustworthy.” Sanmi gave the reader a direction for the work, from proving an isolated theorem to checking whether that proof says anything about the software somebody runs. I prefer his close. The cut I miss is the explanation of how we intended to get good data. My draft made room for agent-generated examples, human curation with a rubric, and scoring by execution. Sanmi kept a brief mention of large language model (LLM) judges and kept the shared-input test. What got squeezed out was the case for why I'd trust the dataset and why I wanted the programs themselves to settle the comparison.

Here are both old drafts if you want to try the 30-second read yourself. The claims and placeholders below are the wording we were editing. In particular, where the drafts say “verify behavioral equivalence,” the test described there checks agreement only on the inputs it runs.

<details>
<summary>My longer draft</summary>
<blockquote><p>Current autoformalization benchmarks either verify the formal model in isolation, perform one-way translations without validating against the original specifications, or ignore the source code entirely—in all cases, no rigorous connection is established between the original program and its formal counterpart. This reflects a pervasive assumption that end-to-end verification means proving properties of the formal model alone, yet without grounding back to the original code, verification guarantees do not transfer to the software that developers actually write and deploy. We introduce VeriBench-DT, a benchmark and evaluation framework that closes this gap by requiring agentic autoformalization to be validated end-to-end—connecting original Python programs to their Lean 4 formalizations through differential testing, where both implementations are executed against shared input–output test suites to verify behavioral equivalence. Concretely, we contribute a curated dataset of Python–Lean 4 program pairs, a novel metric grounded in differential testing, and an evaluation protocol that measures whether AI agents can produce formal models whose behavior provably aligns with the original code. Our benchmark ensures data quality through state-of-the-art AI agentic generation paired with rigorous human curation with a high quality rubric, and our metric relies on trustworthy symbolic test execution rather than LLM-based judges. We evaluate N state-of-the-art agents and find [key finding—e.g., that even the best agents fail to achieve end-to-end alignment on X% of tasks]. VeriBench-DT enables the AI research community to assess, for the first time, whether today's AI agents can deliver genuinely trustworthy code verification for programs written in languages developers actually use.</p></blockquote>
</details>

<details>
<summary>Sanmi’s shorter draft</summary>
<blockquote><p>Current autoformalization systems for code often successfully prove theorems that are semantically disconnected from the source code they intend to verify. We introduce VeriBench-DT, a benchmark that enforces end-to-end grounding by validating agent-generated Lean 4 formalizations against original Python programs via differential testing. Unlike existing benchmarks that rely on static translation checks or LLM-based judges, VeriBench-DT executes both the source (Python) and the target (Lean) on shared inputs to verify behavioral equivalence. We contribute a curated dataset of N Python–Lean pairs and a novel multiplicative evaluation metric that exposes <em>verification hallucinations</em>—cases where agents produce correct proofs for incorrect specifications. Evaluation of state-of-the-art agents reveals a critical gap: while models achieve X% success on formal proof generation, their end-to-end reliability drops to Y% when grounded against original code execution. VeriBench-DT provides the necessary tooling to measure and close this gap, moving autoformalization from isolated theorem proving to trustworthy software verification.</p></blockquote>
</details>

### What I borrow from Nature

I can follow the opening of [Nature's annotated example](https://www.nature.com/documents/nature-summary-paragraph.pdf) without knowing what kinesin-5 is. [Lukas Kapitein and colleagues](https://www.nature.com/articles/nature03503) start with a cell dividing. Then they narrow the question to a motor protein and show how it slides two of the cell's tiny structural tubes against each other. By the end I'm back on familiar ground. The protein is a target for cancer drugs, so being able to measure what it does could matter to people developing those drugs. That's what I want moves 1 and 6 to do for someone outside my field.

The middle goes in a different order. Nature asks for the result first, then how it compares with previous thinking or what it adds to existing knowledge. There's room to combine method and evidence. In my recipe I put the old assumption up front so you can feel it change. Here the authors identify a gap in what was known about the motor. I'd leave that as a gap. Making up a belief for them to overturn would make the science harder to understand.

---

*If you'd like to cite this post*

```bibtex
@misc{miranda2026abstract,
  author = {Miranda, Brando},
  title  = {How I Write a Machine Learning Abstract},
  year   = {2026},
  month  = {December},
  howpublished = {\url{https://cs.stanford.edu/people/brando9/2026/12/03/how-i-write-a-machine-learning-abstract.html}},
  note   = {Blog post}
}
```

## Acknowledgments

Thanks to Michael Bernstein for the way he teaches research contributions in Stanford CS197, and to Arpita Singhal for adapting his slides in the linked lecture. Thanks to my coauthors Rylan Schaeffer and Sanmi Koyejo for the work on *Mirage*, and to Sanmi for the VeriBench-DT edit I keep coming back to.
