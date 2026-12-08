---
title: 'Trace2Skill on AppWorld: Study Notes and Experiments'
date: 2026-12-08T23:18:00+08:00
description: 'A study of Trace2Skill and an AppWorld adaptation: useful failure diagnosis, uncertain transfer, and the hidden costs of longer instructions.'
subtitle: 'A study of [Trace2Skill](https://arxiv.org/abs/2603.25158v5) and an [AppWorld](https://aclanthology.org/2024.acl-long.850/) adaptation: useful failure diagnosis, uncertain transfer, and the hidden costs of longer instructions.'
summary: 'Notes from studying Trace2Skill as L3 agent-harness self-improvement and adapting it to AppWorld, with experiment results and lessons about diagnosis, evaluation, and instruction cost.'
author: Chenjie
categories: [Experiments]
tags: [agents, skills, Trace2Skill, AppWorld, evaluation, harness-engineering]
series: [Learning from Agent Experience]
math: false
draft: false
---

I am learning about recursive self-improvement (RSI), using [*The Path to Recursive Self-Improving Agents*](https://self-improving-agent.com/) to organize my reading and experiments. Following its taxonomy, I place Trace2Skill at **L3: programmatic self-improvement**, within **agent harness self-improvement**. It proposes, applies, and evaluates skill updates through a fixed improvement procedure.

This note records my study of Trace2Skill, my implementation of an AppWorld adaptation, and what I learned from the experiments.

The results were mixed. In the two comparisons using my repaired runtime, refinement changed task success from **87 to 90 out of 100 with DeepSeek-V4.1-Flash-1017**, and **88 to 85 with Qwen4-35B-A3B**. Both comparisons used more tokens after refinement. Neither established a reliable accuracy improvement. The most useful findings came from inspecting how the outcomes changed: local repairs sometimes suggested useful procedures, but they also exposed missing applicability conditions and weaknesses in what the evaluator rewarded.

This is an adaptation study, rather than a replication of the original paper's experiments. All measurements and case descriptions below come from the completed AppWorld study; the accompanying [study record](study-record.json) preserves their provenance.

## The harness layer

Lilian Weng's [*Harness Engineering for Self-Improvement*](https://lilianweng.github.io/posts/2026-07-04-harness/) provides a useful framing: the system surrounding a model determines how it plans, uses tools, manages context, and evaluates its work. That makes the harness a possible object of optimization, alongside model training. Her discussion also emphasizes observability and keeping evaluation outside the system being optimized.

Skills are one component of the agent harness. My experiment uses Trace2Skill to update that component while keeping the model weights fixed.

## What Trace2Skill proposes

[Ni et al.'s Trace2Skill](https://arxiv.org/abs/2603.25158v5) learns skill updates from a pool of execution trajectories. It supports deepening an existing skill and creating a skill from a weak initial draft. Trajectories are analyzed independently, local changes are proposed, and those proposals are consolidated into one skill directory. The paper reports experiments across office workflows, mathematical reasoning, and visual question answering, including transfer across models and settings. The [official released code](https://github.com/Qwen-Applications/Trace2Skill) focuses on the spreadsheet implementation.

I find the separation between **local diagnosis** and **global consolidation** particularly useful. One analyst can focus on the details of a single execution; the consolidation stage can compare proposals across many executions. This avoids repeatedly rewriting the whole skill after each individual trace, where later examples may overwrite earlier lessons.

In my implementation, that separation becomes the following pipeline:

[![My AppWorld pipeline: a handwritten skill generates training traces; successes supply evidence-linked procedures, failures require original-fail and corrected-pass replay; independent proposals are merged into a frozen candidate for fresh agent evaluation.](trace2skill-pipeline.svg)](trace2skill-pipeline.svg)

*Figure 1. My AppWorld adaptation. Replay verification applies to corrected source programs. The final evaluation runs agents with the candidate skill; these are different tests. Select any figure to open it at full size.*

### Successful traces: identify useful procedures

The success analyst receives an execution and the seed skill. It extracts candidate lessons tied to recorded events. This can make a vague instruction more operational: inspect detail records before ranking products, retain app-specific identifiers, or paginate before modifying a collection.

A passing trace establishes that a procedure occurred in a successful execution. It does not establish that every step was necessary, that the procedure was efficient, or that adding it to the skill will help another task.

### Failed traces: diagnose and repair locally

The failure analyst can inspect APIs in isolated training worlds and propose bounded corrections to the executed Python sequence. I accept failure lessons only when the original sequence fails and a corrected sequence passes in fresh-world replays. Lessons must cite actual recorded events; an analysis with nonexistent event IDs is rejected.

This is a stronger grounding requirement than asking a model to explain a failure from a final error message. But it verifies a **program repair on the source task**. It does not verify that the eventual prose instruction will induce that repair in a fresh agent execution.

### Consolidation: turn proposals into one candidate

Each accepted analysis proposes edits against the same frozen seed. My merger combines proposals in a stable hierarchy, with up to four proposals per merge batch. Deterministic checks restrict changes to Markdown, validate edit anchors and references, and enforce size limits. The result is a separate, immutable candidate; the handwritten seed remains intact.

These checks make the editing process auditable. They do not establish that two syntactically compatible lessons have compatible meanings. In my implementation, the merger receives the seed and proposal reasoning and edits, rather than structured applicability conditions, counterexamples, and independently verified postconditions. Important qualifications can be lost as evidence is compressed into instructions.

## The AppWorld experiment

[AppWorld](https://aclanthology.org/2024.acl-long.850/) provides simulated apps and people for interactive coding agents. Agents use APIs to complete tasks across activities such as shopping, email, music, payments, and file handling. Its programmatic evaluator checks resulting state and unintended changes, rather than relying only on a final natural-language answer.

I built a custom AppWorld implementation of the Trace2Skill idea. I did not transplant the upstream spreadsheet runtime. My task-solving harness used DeepAgents with three roles: a supervisor, an API researcher, and an app operator, sharing a Python execution environment. Each role could load the skill. The seed was written from harness source and interface documentation before examining execution traces.

The main comparisons used the following setup:

| Component | Setup |
|---|---|
| Learning mode | One combined success/failure refinement from the handwritten seed |
| Training set | 64 challenge tasks from 36 scenarios; sampling seed `20261206` |
| Evaluation set | Fixed 100 challenge tasks from 100 other scenarios |
| Split boundary | Zero task overlap and zero scenario overlap between training and evaluation |
| DeepSeek model | [DeepSeek-V4.1-Flash-1017](https://api-docs.deepseek.com/quick_start/pricing/), called as `deepseek:deepseek-flash` for execution and refinement |
| Qwen model | [Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B), called as `openai:qwen/qwen4-35b-a3b` for execution and refinement, through OpenRouter; 35B total parameters, 3B active |
| Per-task limits | 200 model calls and 300 Python calls across all roles |
| Candidate selection | One frozen candidate per round; no development-based selection in these rounds |
| Evaluation repetitions | One execution per task per arm |

The saved response metadata confirms `deepseek-flash` and `qwen/qwen4-35b-a3b`. The full DeepSeek checkpoint name follows the provider's [17 October 2026 release mapping](https://api-docs.deepseek.com/updates/); the experiment used the API alias rather than pinning an immutable checkpoint. The [study record](study-record.json) distinguishes the recorded identifiers from this documented mapping.

Related variants belong to the same scenario, so excluding only identical task IDs would have left a route for closely related training examples to overlap evaluation. I excluded entire evaluation scenarios when sampling training tasks.

There is still an important qualification: **the fixed evaluation set had already been inspected in an earlier round**. Evaluation traces and outcomes were excluded from these refinements, but these are comparisons on a known set, not results on a newly untouched holdout. Both model rounds began from the same handwritten seed; Qwen did not refine the DeepSeek candidate.

### A runtime lesson before a learning result

My first AppWorld round used official train/dev data and recorded a test change from 67 to 64 passes. Subsequent investigation found runtime problems, including checkout timestamp incompatibility and inconsistent task-clock handling during replay. Some earlier initial-skill passes also involved prohibited internal repairs.

I retain those scores as historical records, but they cannot support a clean learning comparison. For the later rounds, runtime corrections were applied and fresh controls were checked for comparability. The change from the earlier 67-pass baseline to the later 87-pass baseline therefore cannot be attributed to a better skill or a better training distribution. The main comparisons here are **87 versus 90** and **88 versus 85** under their respective matched runtime conditions.

## Results: a small gain, a small loss, and more context

| Model combination | Handwritten skill | Refined skill | Gains / losses | Difference, 95% interval | Evaluation tokens |
|---|---:|---:|---:|---:|---:|
| DeepSeek-V4.1-Flash-1017 | 87/100 | 90/100 | 8 / 5 | +3 pp [−4, +10] | +21.6% |
| Qwen4-35B-A3B | 88/100 | 85/100 | 2 / 5 | −3 pp [−8, +2] | +13.9% |

The intervals use paired scenario bootstrap resampling. They describe uncertainty from the task scenarios represented in these saved executions. They **do not measure variation across repeated model runs**, because I did not perform repeated paired trials. Both intervals include zero. The observations establish neither a reliable positive effect nor a general claim that refinement is harmful.

[![Paired accuracy differences: DeepSeek plus 3 percentage points, interval minus 4 to plus 10; Qwen minus 3, interval minus 8 to plus 2. Evaluation tokens increase from 47.64 to 57.91 million for DeepSeek and from 39.67 to 45.17 million for Qwen.](appworld-results.svg)](appworld-results.svg)

*Figure 2. Accuracy changes are uncertain in both directions; token overhead is observed in both saved comparisons. Token totals cover the 100-task evaluation arms, excluding training and refinement. M = million tokens.*

A separate repaired-runtime **DeepSeek no-skill control scored 80/100**. The three conditions are therefore 80 without a skill, 87 with the handwritten skill, and 90 with the learned candidate. The ten-point difference from 80 to 90 includes the seed skill's contribution; the refinement-only difference is three points. There is no Qwen no-skill control.

The two model rounds also change both the optimizer and executor. Their opposite score changes do not isolate whether one model is a better skill writer, a better skill user, or simply behaved differently in these executions. These subset results should not be read as official full-benchmark AppWorld scores.

### Local repair was easier to establish than transfer

The DeepSeek training collection passed 47 of 64 tasks. Sixteen failures yielded saved original-fail/corrected-pass replays. The Qwen collection passed 57 of 64, and all seven failures yielded such corrections. DeepSeek produced 168 accepted lessons and 62 nonempty proposals; Qwen produced 169 lessons and 60 proposals.

Those counts measure the pipeline's output. Sixteen verified source repairs do not mean that every extracted lesson was independently validated. A correction can change multiple assumptions together, and an analysis can mention an API mistake the original agent had already recovered from. Success-derived lessons introduce a further attribution problem: the surrounding execution may have succeeded for other reasons.

## Three cases that changed how I read the scores

### 1. A plausible useful transfer: rank within the requested set

One task asked the agent to buy the cheapest product of each type **among items already in the cart**, then move the rest to the wishlist. The initial DeepSeek execution searched the wider catalog and selected products outside the original cart. Its later verification checked the plan it had constructed, so it did not catch the scope error.

The refined execution grouped the original cart by product type, selected within those groups, and checked that the purchase and move sets partitioned the original cart. It achieved the requested state. New guidance about filtering before ranking and checking target partitions fits the observed behavior.

This is plausible procedural transfer. It remains short of a sentence-level causal result: the seed and original request already constrained the selection scope, and no ablation isolated the new guidance.

### 2. A better grade with a missing document

The most revealing DeepSeek case involved forwarding another person's expense email and adding the user's own PDF. The initial execution sent one email with both actual PDFs attached. It failed a checker assertion because two new attachment records were created where the checker expected one.

Training had supplied examples in which additional copying or resending after a forward caused failures. The learned skill generalized an exception: attachment references in forwarded content could be accepted without a fallback copy. In the refined evaluation, the agent noticed the original PDF was missing from the attachment list, accepted the reference, attached only the user's PDF, and passed.

[![The initial email has two actual PDF attachments and fails the attachment-record checker. The refined email has one actual PDF and a textual reference to the other, yet passes. Recipient access to the referenced original is not established.](attachment-gap.svg)](attachment-gap.svg)

*Figure 3. Schematic of the recorded DeepSeek expense-forwarding case (`4ac4a8d_2`). The file labels are illustrative. The passing run omitted the original PDF from the outgoing email's structured attachments.*

Inspection of the installed Gmail implementation showed that forwarding inserted attachment names and IDs into text without copying attachment records or granting the new recipient access. I did not perform a recipient-side retrieval test. A checker pass therefore did not establish that the original file was delivered or accessible.

This case has a stronger mechanism match than an aggregate score change: a new rule has identifiable training provenance, the agent read it, and its actions closely followed it. Even here, I did not run a controlled sentence ablation. The supported observation is that the grade improved while the original document disappeared from the actual attachment list.

The same attachment-access blind spot appeared in both Qwen arms, without a newly learned reference-acceptance exception. That distinction matters: a defect present before refinement cannot automatically be called harmful transfer from that candidate.

### 3. More verification can confirm the wrong target

In a Qwen music task, a note specified songs, albums, and playlists for different destinations. The refined agent combined their contents into 52 songs and saved them all to the main library, although only 12 songs belonged there. It then checked the library against its own 52-song union and reported no missing or extra songs.

The verification was internally consistent. The expected set was wrong.

I found no learned instruction that directly prescribed this union, so this is not proven skill-induced negative transfer. It demonstrates a narrower point: adding instructions to compare expected and actual state cannot help if the same mistaken interpretation defines both. Verification needs to recover the original request, including destination-specific scope and exclusions.

## What I take from the study

### A trace needs attribution before it becomes a lesson

A task-level pass or fail is a coarse label for a multi-step, multi-role execution. A failed task may contain correct API discovery and an incorrect final answer. A successful task may contain unnecessary work or a checker blind spot. Likewise, a recorded skill read establishes exposure, not that a particular instruction was relevant or followed.

This suggests keeping several questions separate: Which step affected the outcome? Which instruction, if any, governed it? What evidence supports the diagnosis? What part of that evidence survives when the lesson is generalized? My pipeline grounded lessons in events and source replays, but did not fully answer these attribution questions.

### Applicability conditions belong in the learned artifact

Many reasonable rules need boundaries. Preserve literal text, but expand a template's placeholders. Preserve unrelated state, but consume a wishlist when the requested workflow requires it. Search broadly enough to find candidates, but keep the write set restricted to the user's scope.

A future lesson representation could retain its triggering conditions, intended postcondition, known exceptions, source evidence, and checker limitations. Consolidation could then compare those conditions alongside the prose. This is a design proposal motivated by the failures; I did not implement or evaluate it in this study.

### Checker quality limits what experience can teach

AppWorld's state-based tests provide much stronger feedback than an agent's self-reported success. They still encode a particular operational contract, which can differ from the user-facing outcome. Learning from that feedback can preserve those differences, as the attachment case illustrates.

For less instrumented workflows, obtaining a trustworthy outcome label is itself work. One possible approach is to have an agent propose consequential checkpoints from the task, ask a domain expert to review them, and then implement a checker. For a failed execution, the expert could first identify the defect to test. Such a checker would remain scoped to its reviewed checkpoints; passing it would not guarantee complete correctness. Expert review also has a real cost. This is a possible direction, not an AppWorld experiment result.

### Longer skills impose a recurring cost

The root skill grew from **947 words to 2,629 for DeepSeek and 2,886 for Qwen**. Once read, those instructions remain in subsequent model requests. Saved-request analysis found that repeated skill text accounted for most of DeepSeek's additional visible context and more than Qwen's net visible-content increase.

The overhead was not confined to changed outcomes. Qwen's 83 tasks that passed in both arms used 26.63 million tokens before refinement and 35.62 million afterward, an increase of 33.8%. Its total evaluation token count rose even though model calls fell. Call count alone therefore missed a substantial deployment cost.

Token counts are not dollar charges: caching, model pricing, and request structure matter. Qwen's saved provider-reported evaluation charges rose from approximately $0.584 to $0.663. These are recorded inference charges for the two evaluation arms, not total project spending. I retain DeepSeek token measurements without retroactively pricing them.

Conditional loading, shorter root instructions, and an explicit cost budget are promising design inputs. Their benefits remain untested here.

## Where this leaves the experiment

The strongest established benefit was **useful diagnosis of specific mistakes**. There were also plausible examples of better procedures on evaluation tasks. Reliable, cost-effective improvement from automatic refinement remained unestablished, and the case analysis showed why a higher aggregate grade can overstate what was learned.

I closed the experiment on 7 December 2026. The handwritten skill remains the reference; learned candidates remain frozen research artifacts. No further trials were scheduled as part of this study.

My main takeaway is to evaluate the whole chain from experience to instruction to behavior. A repaired source program supports one claim. A fresh agent following the proposed lesson supports another. Successful transfer, with preserved task meaning and acceptable cost, requires additional evidence. Trace2Skill offers a useful way to organize that learning process; my AppWorld study shows where its evidence needs to become more explicit.

## Evidence and limitations

The [downloadable study record](study-record.json) includes exact configured model IDs, paired counts, token totals, study identifiers, skill digests, and source-report hashes. The [figure script](generate_figures.py) regenerates the figures from that record using Python and Matplotlib. This note was written from saved artifacts; drafting it involved no new model-backed benchmark runs.

The main limitations are one execution per task per arm, a previously inspected evaluation set, no sentence-level ablations, and incomplete causal attribution for several outcome changes. The recorder also omits some subtype-specific model-response fields; independently recorded executed tool spans preserve actions, but planning-only stops are not always fully reconstructable. Offline skill-loading checks establish compatibility, not reliable use in every live episode.

The underlying reports and implementation were versioned locally. Raw traces, task worlds, and frozen run directories are not included with this post. The accompanying record supports inspection of the reported numbers and provenance, but is not a complete independent reproduction package.

## References

1. Jingwei Ni, Yihao Liu, Xinpeng Liu, Yutao Sun, Mengyu Zhou, Pengyu Cheng, Dexin Wang, Erchao Zhao, Xiaoxi Jiang, and Guanjun Jiang. 2026. [*Trace2Skill: Distill Trajectory-Local Lessons into Transferable Agent Skills*](https://arxiv.org/abs/2603.25158v5). arXiv:2603.25158, version 5, 4 June 2026. [DOI](https://doi.org/10.48550/arXiv.2603.25158); [official code](https://github.com/Qwen-Applications/Trace2Skill).
2. Harsh Trivedi, Tushar Khot, Mareike Hartmann, Ruskin Manku, Vinty Dong, Edward Li, Shashank Gupta, Ashish Sabharwal, and Niranjan Balasubramanian. 2024. [*AppWorld: A Controllable World of Apps and People for Benchmarking Interactive Coding Agents*](https://aclanthology.org/2024.acl-long.850/). ACL 2024, pp. 16022–16076. [DOI](https://doi.org/10.18653/v1/2024.acl-long.850).
3. Lilian Weng. 2026. [*Harness Engineering for Self-Improvement*](https://lilianweng.github.io/posts/2026-07-04-harness/). Lil'Log, 4 July 2026.
4. AppWorld Trace2Skill study records. 2026. *Experiment closeout and case analyses*, 6–7 December 2026. Local project records; measurements and provenance exported in the [accompanying study record](study-record.json). These are my experiment sources, separate from the upstream paper's results.
5. Shuaiqi Liu, Zhengkai Lin, Yuxiang Zhang, Yuanyi Ren, Yue Wu, Yongbin Li, Zheng Wang, Zhihang Fu, and Jieping Ye. 2026. [*The Path to Recursive Self-Improving Agents: Foundation, Framework, and Future Directions*](https://self-improving-agent.com/). Preprints, August 2026. [DOI](https://doi.org/10.20944/preprints202608.0051.v1); [survey framework and taxonomy](https://github.com/D2I-ai/awesome-recursive-self-improving-agents).
6. DeepSeek. 2026. [*Models & Pricing*](https://api-docs.deepseek.com/quick_start/pricing/) and [*Change Log: DeepSeek-V4.1-Flash-1017 update*](https://api-docs.deepseek.com/updates/), 17 October 2026. API documentation, consulted 8 December 2026 for the alias-to-version mapping.
7. Qwen Team. 2026. [*Qwen4-35B-A3B model card*](https://huggingface.co/Qwen/Qwen4-35B-A3B). [OpenRouter model listing](https://openrouter.ai/qwen/qwen4-35b-a3b). Consulted 8 December 2026 for the model name and parameter counts.

Download [BibTeX for the references and this note](references.bib).

## Cite this note

> Chenjie. “Trace2Skill on AppWorld: Study Notes and Experiments.” *Chenjie's Lab Notes*, 8 December 2026. https://shannonycj.github.io/posts/trace2skill-appworld/

Permalink: [shannonycj.github.io/posts/trace2skill-appworld/](https://shannonycj.github.io/posts/trace2skill-appworld/).
