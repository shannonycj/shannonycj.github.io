---
title: 'Trace2Skill on AppWorld: Study Notes and Experiments'
date: 2026-12-08T23:18:00+08:00
description: 'Notes on an AppWorld adaptation of Trace2Skill. The procedure refines an initial skill. Two comparisons did not show a reliable accuracy change, and both used more tokens.'
subtitle: 'Notes on an [AppWorld](https://aclanthology.org/2024.acl-long.850/) adaptation of [Trace2Skill](https://arxiv.org/abs/2603.25158v5). The procedure refines an initial skill. Two comparisons did not show a reliable accuracy change, and both used more tokens.'
summary: 'An AppWorld adaptation of Trace2Skill. Refinement starts from an initial skill. The DeepSeek and Qwen comparisons did not show a reliable accuracy change, and both used more tokens.'
author: Chenjie
categories: [Experiments]
tags: [agents, skills, Trace2Skill, AppWorld, evaluation, harness-engineering]
series: [Learning from Agent Experience]
math: false
draft: false
---

I am learning about recursive self-improvement (RSI), using [*The Path to Recursive Self-Improving Agents*](https://self-improving-agent.com/) to organize my reading and experiments. Following its taxonomy, Trace2Skill should be at **L3: programmatic self-improvement**. It proposes, applies, and evaluates skill updates through a **fixed** improvement procedure (that's why it's not L4-recursive).

This note records my study of Trace2Skill, my implementation of an AppWorld adaptation, and what I learned from the experiments.

In the two comparisons, refinement changed task success from **87 to 90 out of 100 with DeepSeek-V4.1-Flash-1017**, and **88 to 85 with Qwen4-35B-A3B**.
- Both comparisons used more tokens after refinement.
- Neither established a reliable accuracy improvement.

**This is an adaptation study, rather than a replication of the original paper's experiments.**

## The harness layer

Lilian Weng's [*Harness Engineering for Self-Improvement*](https://lilianweng.github.io/posts/2026-07-04-harness/) provides a useful framing: agent = foundation model(s) + harness. That makes the harness a possible object of optimization, alongside model training. Her discussion also emphasizes observability and keeping evaluation outside the system being optimized.

Skills are one component of the agent harness. My experiment uses Trace2Skill to update that component while keeping the model weights fixed.

## What Trace2Skill proposes

[Ni et al.'s Trace2Skill](https://arxiv.org/abs/2603.25158v5) learns skill updates from a pool of execution trajectories. The paper describes two starting points: deepening a human-written skill, and revising a weak draft generated from the model's parametric knowledge. Trajectories are analyzed independently, local changes are proposed, and those proposals are consolidated into one skill directory. The paper reports experiments across office workflows, mathematical reasoning, and visual question answering, including transfer across models and settings. The [official released code](https://github.com/Qwen-Applications/Trace2Skill) focuses on the spreadsheet implementation.

The procedure separates **local diagnosis** from **global consolidation**. Diagnosis inspects one execution and proposes local changes from that trace. Consolidation compares proposals from many executions and merges them into one skill directory. Each trace contributes a proposal; it does not rewrite the skill by itself.

In my implementation, that split is the following pipeline. It still uses one initial skill.

[![My AppWorld pipeline: an initial skill generates training traces; successes supply evidence-linked procedures, failures require original-fail and corrected-pass replay; independent proposals are merged into a frozen candidate for fresh agent evaluation.](trace2skill-pipeline.svg)](trace2skill-pipeline.svg)

*Figure 1. My AppWorld adaptation. Replay checks whether a corrected program passes on the source task. The final evaluation is a new agent run with the candidate skill.*

### The method refines one initial skill

Trace2Skill refines a skill. It does not create one. Both modes start from an initial skill, S_0. What the paper calls skill creation still begins from a draft written from parametric knowledge, and that draft is the S_0. Without an S_0, the procedure has nothing to update.

Requiring one S_0 is a strong assumption, and it limits practical use. The method treats the tasks as associated with that skill: one S_0 is what solves them. A collection of tasks may instead belong to a library of skills. Which skill a task belongs to, and which skill a trace should update, then have to be decided. Boundary detection and causal attribution are part of that decision. My AppWorld run does not do that. It updates one initial skill.

### Successful traces: extract candidate lessons

The success analyst receives an execution and the seed skill. It extracts candidate lessons tied to recorded events, such as inspecting detail records before ranking products, retaining app-specific identifiers, or paginating before modifying a collection.

**A successful trace does not show that an extracted lesson was necessary, useful, or part of what made the run succeed.** The lesson is only something written down from events in a passing execution. The task may have succeeded for other reasons.

### Failed traces: diagnose and repair locally

The failure analyst can inspect APIs in isolated training worlds and propose bounded corrections to the executed Python sequence. Failure lessons are accepted only when the original sequence fails and a corrected sequence passes in fresh-world replays. Lessons must cite actual recorded events; an analysis with nonexistent event IDs is rejected.

The replay accepts the lesson when a corrected program passes on the source task. It does not check whether the prose instruction produces that repair in a fresh agent run. The lesson is also local. It can fix the task under analysis and harm other tasks, and neither the failure analyst nor the merger sees that risk. A proposal can be written too generally: it repairs the current task, then causes failures on other tasks that would not have happened without it.

### Consolidation: turn proposals into one candidate

Each accepted analysis proposes edits against the same frozen seed. My merger combines proposals in a stable hierarchy, with up to four proposals per merge batch. Deterministic checks restrict changes to Markdown, validate edit anchors and references, and enforce size limits. The result is a separate, immutable candidate; the initial skill remains intact.

The merger receives the seed and the proposed edits, not the original task or trace. The same lesson can be worded in more than one way, and the merger may not recognize those proposals as duplicates. It also cannot determine the boundary of a proposal. A proposal can fix the task it came from and harm other tasks, and nothing in the merger's input shows where that proposal stops applying.

## The AppWorld experiment

[AppWorld](https://aclanthology.org/2024.acl-long.850/) provides simulated apps and people for interactive coding agents. Agents use APIs to complete tasks across activities such as shopping, email, music, payments, and file handling. Its programmatic evaluator checks resulting state and unintended changes, rather than relying only on a final natural-language answer.

I built a custom AppWorld implementation of the Trace2Skill idea. I did not transplant the upstream spreadsheet runtime. My task-solving harness used [DeepAgents](https://docs.langchain.com/oss/python/deepagents/overview) with three roles: a supervisor, an API researcher, and an app operator, sharing a Python execution environment. Each role could load the skill. Codex drafted the initial skill with GPT 6.1 Sol High from AppWorld's APIs, documentation, and tasks. The draft did not use execution traces.

The main comparisons used the following setup:

| Component | Setup |
|---|---|
| Learning mode | One combined success/failure refinement from the initial skill |
| Training set | 64 challenge tasks from 36 scenarios; sampling seed `20261206` |
| Evaluation set | Fixed 100 challenge tasks from 100 other scenarios |
| Split boundary | Zero task overlap and zero scenario overlap between training and evaluation |
| DeepSeek model | [DeepSeek-V4.1-Flash-1017](https://api-docs.deepseek.com/quick_start/pricing/), called as `deepseek:deepseek-flash` for execution and refinement |
| Qwen model | [Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B), called as `openai:qwen/qwen4-35b-a3b` for execution and refinement, through OpenRouter; 35B total parameters, 3B active |
| Per-task limits | 200 model calls and 300 Python calls across all roles |
| Candidate selection | One frozen candidate per round; no development-based selection in these rounds |
| Evaluation repetitions | One execution per task per arm |

### The first round is not a learning result

My first AppWorld round used official train/dev data and recorded a test change from 67 to 64 passes. Subsequent investigation found runtime problems, including checkout timestamp incompatibility and inconsistent task-clock handling during replay. Some earlier initial-skill passes also involved prohibited internal repairs.

I kept those scores. They are not a learning comparison, because the runtime was wrong. I corrected the runtime and checked new controls before the later rounds. The change from the earlier 67-pass baseline to the later 87-pass baseline cannot be attributed to a better skill or a better training distribution. The main comparisons here are **87 versus 90** and **88 versus 85** under their respective matched runtime conditions.

## Results

| Model combination | Initial skill | Refined skill | Gains / losses | Difference, 95% interval | Evaluation tokens |
|---|---:|---:|---:|---:|---:|
| DeepSeek-V4.1-Flash-1017 | 87/100 | 90/100 | 8 / 5 | +3 pp [−4, +10] | +21.6% |
| Qwen4-35B-A3B | 88/100 | 85/100 | 2 / 5 | −3 pp [−8, +2] | +13.9% |

The intervals use paired scenario bootstrap resampling over the tasks in these executions. They **do not measure variation across repeated model runs**, because I did not repeat the trials. Both intervals include zero.

[![Paired accuracy differences: DeepSeek plus 3 percentage points, interval minus 4 to plus 10; Qwen minus 3, interval minus 8 to plus 2. Evaluation tokens increase from 47.64 to 57.91 million for DeepSeek and from 39.67 to 45.17 million for Qwen.](appworld-results.svg)](appworld-results.svg)

*Figure 2. Paired accuracy change and evaluation-token change. Token totals are the 100-task evaluation arms, excluding training and refinement. M = million tokens.*

A separate repaired-runtime **DeepSeek no-skill control scored 80/100**. The three conditions are therefore 80 without a skill, 87 with the initial skill, and 90 with the learned candidate. The ten-point difference from 80 to 90 includes the seed skill's contribution; the refinement-only difference is three points.

### Training repairs

The DeepSeek training collection passed 47 of 64 tasks. Sixteen failures yielded saved original-fail/corrected-pass replays. The Qwen collection passed 57 of 64, and all seven failures yielded such corrections. DeepSeek produced 168 accepted lessons and 62 nonempty proposals; Qwen produced 169 lessons and 60 proposals.

16 verified source repairs do not mean that every extracted lesson was checked on its own. A correction can change several assumptions at once, and an analysis can mention an API mistake the original agent had already recovered from.

## Three cases

### 1. Rank within the cart

One task asked the agent to buy the cheapest product of each type **among items already in the cart**, then move the rest to the wishlist. The initial DeepSeek execution searched the wider catalog and selected products outside the original cart. Its later verification checked the plan it had constructed, so it did not catch the scope error.

The refined execution grouped the original cart by product type, selected within those groups, and checked that the purchase and move sets partitioned the original cart. It achieved the requested state. New guidance about filtering before ranking and checking target partitions fits the observed behavior.

The seed and the original request already restricted selection to the cart. I did not remove the new guidance and rerun the task, so I cannot tell whether that guidance caused the change.

### 2. A better grade with a missing document

The most revealing DeepSeek case involved forwarding another person's expense email and adding the user's own PDF. The initial execution sent one email with both actual PDFs attached. It failed a checker assertion because two new attachment records were created where the checker expected one.

Training had supplied examples in which additional copying or resending after a forward caused failures. The learned skill generalized an exception: attachment references in forwarded content could be accepted without a fallback copy. In the refined evaluation, the agent noticed the original PDF was missing from the attachment list, accepted the reference, attached only the user's PDF, and passed. I did not test that sentence on its own.

[![The initial email has two actual PDF attachments and fails the attachment-record checker. The refined email has one actual PDF and a textual reference to the other, yet passes. Recipient access to the referenced original is not established.](attachment-gap.svg)](attachment-gap.svg)

*Figure 3. Schematic of the recorded DeepSeek expense-forwarding case (`4ac4a8d_2`). The file labels are illustrative. The passing run omitted the original PDF from the outgoing email's structured attachments.*

Inspection of the installed Gmail implementation showed that forwarding inserted attachment names and IDs into text without copying attachment records or granting the new recipient access. I did not perform a recipient-side retrieval test. A checker pass therefore did not establish that the original file was delivered or accessible.

The same attachment gap appeared in both Qwen runs. Those runs did not add this exception. The missing attachment was already possible before this refinement.

### 3. The music task checked the wrong list

In a Qwen music task, a note specified songs, albums, and playlists for different destinations. The refined agent combined their contents into 52 songs and saved them all to the main library, although only 12 songs belonged there. It then checked the library against its own 52-song union and reported no missing or extra songs.

The verification was internally consistent. The expected set was wrong.

I did not find a learned instruction that told the agent to build this 52-song union. The check compared the library with the list the agent had just made, so it could not catch the mistake.

## What I take from the study

### A pass or fail does not name the responsible step

A task-level pass or fail covers a multi-step, multi-role execution. A failed task may include a correct API call and a wrong final answer. A successful task may include steps that were not needed, or a checker that missed the failure. A record that the skill was read shows that the text was in context. It does not show that a particular instruction was followed.

### The refined skills were longer and used more tokens

The root skill grew from **947 words to 2,629 for DeepSeek and 2,886 for Qwen**. Once read, those instructions remain in subsequent model requests. Saved-request analysis found that repeated skill text accounted for most of DeepSeek's additional visible context and more than Qwen's net visible-content increase.

Qwen's 83 tasks that passed in both arms used 26.63 million tokens before refinement and 35.62 million afterward, an increase of 33.8%. Its total evaluation token count rose even though model calls fell.

Token counts are not the provider bill. Caching, model price, and request shape also matter. Qwen's recorded evaluation charges rose from about $0.584 to $0.663. That is the inference charge for the two evaluation arms, not the whole project.

## Where this leaves the experiment

DeepSeek went from 87 to 90, and Qwen from 88 to 85. Both intervals include zero, and both evaluations used more tokens. In the expense-forwarding case, the checker score improved while the original PDF was left out of the attachments.

I closed the experiment on 7 December 2026. The initial skill is still the reference.

## limitations

DeepSeek and Qwen leave limited room for a skill to raise the score. DeepSeek scores 80/100 with no skill. With the initial skill, DeepSeek scores 87 and Qwen scores 88.

The main limitations are one execution per task per arm, a previously inspected evaluation set, no sentence-level ablations, and incomplete causal attribution for several outcome changes. The recorder also omits some subtype-specific model-response fields; independently recorded executed tool spans preserve actions, but planning-only stops are not always fully reconstructable. Offline skill-loading checks establish compatibility, not reliable use in every live episode.

The underlying reports and implementation were versioned locally. Raw traces, task worlds, and frozen run directories are not included with this post.

## References

1. Jingwei Ni, Yihao Liu, Xinpeng Liu, Yutao Sun, Mengyu Zhou, Pengyu Cheng, Dexin Wang, Erchao Zhao, Xiaoxi Jiang, and Guanjun Jiang. 2026. [*Trace2Skill: Distill Trajectory-Local Lessons into Transferable Agent Skills*](https://arxiv.org/abs/2603.25158v5). arXiv:2603.25158, version 5, 4 June 2026. [DOI](https://doi.org/10.48550/arXiv.2603.25158); [official code](https://github.com/Qwen-Applications/Trace2Skill).
2. Harsh Trivedi, Tushar Khot, Mareike Hartmann, Ruskin Manku, Vinty Dong, Edward Li, Shashank Gupta, Ashish Sabharwal, and Niranjan Balasubramanian. 2024. [*AppWorld: A Controllable World of Apps and People for Benchmarking Interactive Coding Agents*](https://aclanthology.org/2024.acl-long.850/). ACL 2024, pp. 16022–16076. [DOI](https://doi.org/10.18653/v1/2024.acl-long.850).
3. Lilian Weng. 2026. [*Harness Engineering for Self-Improvement*](https://lilianweng.github.io/posts/2026-07-04-harness/). Lil'Log, 4 July 2026.
4. AppWorld Trace2Skill study records. 2026. *Experiment closeout and case analyses*, 6–7 December 2026. Local project records; measurements and provenance exported in the [accompanying study record](study-record.json).
5. Shuaiqi Liu, Zhengkai Lin, Yuxiang Zhang, Yuanyi Ren, Yue Wu, Yongbin Li, Zheng Wang, Zhihang Fu, and Jieping Ye. 2026. [*The Path to Recursive Self-Improving Agents: Foundation, Framework, and Future Directions*](https://self-improving-agent.com/). Preprints, August 2026. [DOI](https://doi.org/10.20944/preprints202608.0051.v1); [survey framework and taxonomy](https://github.com/D2I-ai/awesome-recursive-self-improving-agents).
6. DeepSeek. 2026. [*Models & Pricing*](https://api-docs.deepseek.com/quick_start/pricing/) and [*Change Log: DeepSeek-V4.1-Flash-1017 update*](https://api-docs.deepseek.com/updates/), 17 October 2026. API documentation, consulted 8 December 2026 for the alias-to-version mapping.
7. Qwen Team. 2026. [*Qwen4-35B-A3B model card*](https://huggingface.co/Qwen/Qwen4-35B-A3B). [OpenRouter model listing](https://openrouter.ai/qwen/qwen4-35b-a3b). Consulted 8 December 2026 for the model name and parameter counts.

## Citation

Cited as:

> Chenjie. (Dec 2026). "Trace2Skill on AppWorld: Study Notes and Experiments". Chenjie's Lab Notes.
> https://shannonycj.github.io/posts/trace2skill-appworld/.

Or

```bibtex
@article{chenjie2026trace2skill,
  title   = "Trace2Skill on AppWorld: Study Notes and Experiments",
  author  = "Chenjie",
  journal = "shannonycj.github.io",
  year    = "2026",
  month   = "Dec",
  url     = "https://shannonycj.github.io/posts/trace2skill-appworld/"
}
```
