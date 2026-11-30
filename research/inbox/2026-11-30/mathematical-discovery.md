# Mathematical Discovery — yeni kayıtlar (2026-11-30)

125 yeni kayıt. Puan = proje anahtar kelime eşleşmesi. Güvenilirlik: preprint = hakemsiz ön baskı, indexed-publication = DOI kayıtlı yayın, open-source-code = kod deposu (çalıştırılmadı).

## [MAC units for a 2x2 int8 systolic array on Tiny Tapeout](https://arxiv.org/abs/2610.24326v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-10-16 · puan: 2
- Yazar: Danila Gorodecky
- Çapraz fırsat: virtual-chip
- Özet: We take the multiply-accumulate (MAC) unit of an open-source 2$\times$2 int8 systolic array taped out on Tiny Tapeout (GF180 process) and propose two replacements. The first one, \emph{hybrid}, uses a different arithmetic structure for each row of the array. It reduces the logic area of one MAC unit by 4--6\% and of the whole chip by 0.7--3.2\% after place and route. The second one, \emph{fused\_e…

## [math-PVS: A Large Language Model Framework to Map Scientific Publications to PVS Theories](https://arxiv.org/abs/2310.17064v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2023-10-25 · puan: 7
- Yazar: Hassen Saidi, Susmit Jha, Tuhin Sahai
- Özet: As artificial intelligence (AI) gains greater adoption in a wide variety of applications, it has immense potential to contribute to mathematical discovery, by guiding conjecture generation, constructing counterexamples, assisting in formalizing mathematics, and discovering connections between different mathematical areas, to name a few. While prior work has leveraged computers for exhaustive mathe…

## [A Combinatorial Identities Benchmark for Theorem Proving via Automated Theorem Generation](https://arxiv.org/abs/2502.17840v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2025-02-25 · puan: 7
- Yazar: Beibei Xiong, Hangyu Lv, Haojia Shan, Jianlin Wang …
- Özet: Large language models (LLMs) have significantly advanced formal theorem proving, yet the scarcity of high-quality training data constrains their capabilities in complex mathematical domains. Combinatorics, a cornerstone of mathematics, provides essential tools for analyzing discrete structures and solving optimization problems. However, its inherent complexity makes it particularly challenging for…

## [Mathematical exploration and discovery at scale](https://arxiv.org/abs/2511.02864v3)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2025-11-03 · puan: 7
- Yazar: Bogdan Georgiev, Javier Gómez-Serrano, Terence Tao, Adam Zsolt Wagner
- Özet: AlphaEvolve (Novikov et al., 2025) is a generic evolutionary coding agent that combines the generative capabilities of LLMs with automated evaluation in an iterative evolutionary framework that proposes, tests, and refines algorithmic solutions to challenging scientific and practical problems. In this paper we showcase AlphaEvolve as a tool for autonomously discovering novel mathematical construct…

## [Aryia-Behroziuan/References](https://github.com/Aryia-Behroziuan/References)
- Kaynak: github · güvenilirlik: open-source-code · tarih: 2022-09-02 · puan: 6
- Yazar: Aryia-Behroziuan
- Çapraz fırsat: future-technologies, ai-saasavran
- Özet:  Poole, Mackworth & Goebel 1998, p. 1.  Russell & Norvig 2003, p. 55.  Definition of AI as the study of intelligent agents: Poole, Mackworth & Goebel (1998), which provides the version that is used in this article. These authors use the term "computational intelligence" as a synonym for artificial intelligence.[1] Russell & Norvig (2003) (who prefer the term "rational agent") and write "The whole-…

## [ProofNet++: A Neuro-Symbolic System for Formal Proof Verification with Self-Correction](https://arxiv.org/abs/2505.24230v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2025-05-30 · puan: 6
- Yazar: Murari Ambati
- Özet: We propose ProofNet++, a neuro-symbolic framework that enhances automated theorem proving by combining large language models (LLMs) with formal proof verification and self-correction mechanisms. Current LLM-based systems suffer from hallucinated logical steps and unverifiable reasoning. ProofNet++ mitigates these limitations by integrating symbolic proof tree supervision, a reinforcement learning …

## [LeanConjecturer: Automatic Generation of Mathematical Conjectures for Theorem Proving](https://arxiv.org/abs/2506.22005v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2025-06-27 · puan: 6
- Yazar: Naoto Onda, Kazumi Kasaura, Yuta Oriike, Masaya Taniguchi …
- Özet: We introduce LeanConjecturer, a pipeline for automatically generating university-level mathematical conjectures in Lean 4 using Large Language Models (LLMs). Our hybrid approach combines rule-based context extraction with LLM-based theorem statement generation, addressing the data scarcity challenge in formal theorem proving. Through iterative generation and evaluation, LeanConjecturer produced 12…

## [Aristotle: IMO-level Automated Theorem Proving](https://arxiv.org/abs/2510.01346v2)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2025-10-01 · puan: 6
- Yazar: Tudor Achim, Alex Best, Alberto Bietti, Kevin Der …
- Özet: We introduce Aristotle, an AI system that combines formal verification with informal reasoning, achieving gold-medal-equivalent performance on the 2025 International Mathematical Olympiad problems. Aristotle integrates three main components: a Lean proof search system, an informal reasoning system that generates and formalizes lemmas, and a dedicated geometry solver. Our system demonstrates state-…

## [Keep the Proof State Live: Snapshotting for Efficient Tactic Search in Lean 4](https://arxiv.org/abs/2605.25556v2)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-05-25 · puan: 6
- Yazar: Austin Shen, Yunong Shi
- Özet: Automated theorem proving systems built on Lean 4 increasingly rely on parallel tactic search over partially specified proofs, such as those generated by Draft-Sketch-Prove (DSP) pipelines. In current systems, each search branch reconstructs a proof state by re-running elaboration, leading to substantial per-branch overhead. In Lean 4 with Mathlib, this cost has two components: (1) import loading,…

## [OpenProver: Agentic and Interactive Theorem Proving with Lean 4](https://arxiv.org/abs/2607.09217v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-07-10 · puan: 6
- Yazar: Matěj Kripner, Milan Straka
- Özet: In this system paper, we present OpenProver, an open-source system for LLM-driven automated theorem proving (ATP) with integrated Lean 4 formal verification. OpenProver integrates a Planner-Worker-Verifier architecture inspired by recent ATP agentic systems such as Aletheia. A Planner agent maintains a compact Whiteboard scratchpad and an unbounded Repository of intermediate findings, and decompos…

## [ProofEvolve: Neuro-Symbolic Evolution for Formal Automated Theorem Proving](https://arxiv.org/abs/2608.26334v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-08-26 · puan: 6
- Yazar: Wenqian Ye, Ziwei Guan, Eric Xie, Bohan Liu …
- Özet: Automated theorem proving offers a natural foundation for recursive self-improvement in scientific discovery. However, existing neural provers do not fully preserve this recursive structure, where the learning process should be self-improving over time. Existing methods either embed proof experience into model parameters through expensive weight updates, or keep verified intermediate deductions on…

## [Direct Optimization of Generators for Search in Automated Theorem Proving](https://arxiv.org/abs/2609.25575v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-09-22 · puan: 6
- Yazar: Adam Ousherovitch, Ambuj Tewari
- Çapraz fırsat: ai-saasavran
- Özet: Fine-tuned Large Language Models (LLMs) significantly advance Automated Theorem Proving (ATP), but are often deployed as guiding policies within tree search rather than for single-attempt generation. Recent work shows cross entropy is suboptimal for an LLM used in flat search strategies such as aggregation or filtering and that work has developed new loss functions to correct this misalignment. Ex…

## [APOLLO: Automated LLM and Lean Collaboration for Advanced Formal Reasoning](https://arxiv.org/abs/2505.05758v5)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2025-05-09 · puan: 5
- Yazar: Azim Ospanov, Farzan Farnia, Roozbeh Yousefzadeh
- Özet: Formal reasoning and automated theorem proving constitute a challenging subfield of machine learning, in which machines are tasked with proving mathematical theorems using formal languages like Lean. A formal verification system can check whether a formal proof is correct or not almost instantaneously, but generating a completely correct formal proof with large language models (LLMs) remains a for…

## [Prover Agent: An Agent-Based Framework for Formal Mathematical Proofs](https://arxiv.org/abs/2506.19923v5)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2025-06-24 · puan: 5
- Yazar: Kaito Baba, Chaoran Liu, Shuhei Kurita, Akiyoshi Sannai
- Özet: We present Prover Agent, a novel AI agent for automated theorem proving that integrates large language models (LLMs) with a formal proof assistant, Lean. Prover Agent coordinates an informal reasoning LLM, a formal prover model, and feedback from Lean while also generating auxiliary lemmas. These auxiliary lemmas are not limited to subgoals in the formal proof but can also include special cases or…

## [LeanTree: Accelerating White-Box Proof Search with Factorized States in Lean 4](https://arxiv.org/abs/2507.14722v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2025-07-19 · puan: 5
- Yazar: Matěj Kripner, Michal Šustr, Milan Straka
- Çapraz fırsat: ai-saasavran
- Özet: Automated theorem proving (ATP) has been a classical problem in artificial intelligence since its inception, yet it remains challenging due to its vast state and action space. Large language models (LLMs) have recently emerged as a promising heuristic for ATP, but they lack correctness guarantees and thus require interaction with a proof verifier. Such interactions typically follow one of two appr…

## [Ax-Prover: A Deep Reasoning Agentic Framework for Theorem Proving in Mathematics and Quantum Physics](https://arxiv.org/abs/2510.12787v5)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2025-10-14 · puan: 5
- Yazar: Benjamin Breen, Marco Del Tredici, Jacob McCarran, Javier Aspuru Mijares …
- Özet: We present Ax-Prover, a multi-agent system for automated theorem proving in Lean that can solve problems across diverse scientific domains and operate either autonomously or collaboratively with human experts. To achieve this, Ax-Prover approaches scientific problem solving through formal proof generation, a process that demands both creative reasoning and strict syntactic rigor. Ax-Prover meets t…

## [Gödel's Poetry](https://arxiv.org/abs/2512.14252v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2025-12-16 · puan: 5
- Yazar: Kelly J. Davis
- Özet: Formal, automated theorem proving has long been viewed as a challenge to artificial intelligence. We introduce here a new approach to computer theorem proving, one that employs specialized language models for Lean4 proof generation combined with recursive decomposition of difficult theorems into simpler entailing propositions. These models are coordinated through a multi-agent architecture that or…

## [GDEPO: Group Dual-dynamic and Equal-right Advantage Policy Optimization for Sample-Efficient Reinforcement Learning](https://arxiv.org/abs/2601.06795v4)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-01-11 · puan: 5
- Yazar: Zhengqing Yan, Fan Guo, Xinyang Liu, Yi Zhang …
- Özet: Automated Theorem Proving (ATP) is a fundamental AI challenge, requiring machine-verifiable proofs in formal languages like Lean to evaluate reasoning. Reinforcement Learning (RL), especially Group Relative Policy Optimization (GRPO), is a mainstream approach. However, GRPO faces two critical issues in ATP: its relative advantage estimation may conflict with binary verifier feedback under composit…

## [MechMath: Sorrifier-Driven Formal Decomposition Workflow for Automated Theorem Proving](https://arxiv.org/abs/2603.24465v2)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-03-25 · puan: 5
- Yazar: Ruichen Qiu, Yichuan Cao, Junqi Liu, Dakai Guo …
- Özet: Recent advances in large language models (LLMs) and LLM-based agents have substantially improved the capabilities of automated theorem proving. However, for problems that require complex mathematical reasoning, current systems seldom succeed in their initial attempt, necessitating iterative adjustments to their proof strategies. Existing approaches for handling failed attempts typically either ite…

## [Rethinking Supervision Granularity: Segment-Level Learning for LLM-Based Theorem Proving](https://arxiv.org/abs/2605.11905v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-05-12 · puan: 5
- Yazar: Shuo Xu, Jiakun Zhang, Junyu Lai, Chun Cao …
- Özet: Automated theorem proving with large language models in Lean 4 is commonly approached through either step-level tactic prediction with tree search or whole-proof generation. These two paradigms represent opposite granularities for constructing supervised training data: the former provides dense local signals but may fragment coherent proof processes, while the latter preserves global structure but…

## [Agentic Algorithm Design: LLMs that Propose, Formalise, and Prove Runtime Bounds for Evolutionary Algorithms in Lean](https://arxiv.org/abs/2610.35595v2)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-10-26 · puan: 5
- Yazar: Per Kristian Lehre
- Özet: LLMs now prove hard theorems in Lean. Can they also design algorithms and prove their correctness and efficiency? LLM-guided design of optimisation heuristics (such as AlphaEvolve) is purely empirical. Automated theorem provers with LLMs prove given statements. So far, there has been little evidence that LLMs can do both: design an algorithm and guarantee its efficiency by a mathematical proof. We…

## [AutoAssumption: Searching over Assumptions Discovers ML-Systems Algorithms](https://arxiv.org/abs/2611.14844v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-11-10 · puan: 5
- Yazar: Igor Sadalski, Minghao Guo, Benjamin Jones, Wojciech Matusik
- Çapraz fırsat: ai-saasavran
- Özet: Many advances in ML systems came from breaking an assumption that earlier methods took for granted: speculative decoding dropped the assumption that a model needs one forward pass per token. Yet algorithms rarely state their assumptions, so experts and discovery harnesses search over programs, where one edit changes several design choices and gains are difficult to attribute. Searching over the as…

## [Turing Agent: Agentic Formal Verification for Mathematical Research](https://arxiv.org/abs/2611.21299v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-11-16 · puan: 5
- Yazar: Yang Chen, Qianyi Wang, Ronghui Yang, Zhanhao Li …
- Özet: Large language models (LLMs) are rapidly advancing mathematical discovery, moving beyond benchmark-level problem solving to tackle frontier research problems. This progress is ushering mathematics into an era of proof abundance, raising a fundamental challenge: how can we ensure the correctness of the ever-growing volume of AI-generated proofs and transform them into trustworthy, machine-verified …

## [Leanabell-Prover: Posttraining Scaling in Formal Reasoning](https://arxiv.org/abs/2504.06122v3)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2025-04-08 · puan: 4
- Yazar: Jingyuan Zhang, Qi Wang, Xingguang Ji, Yahui Liu …
- Özet: Recent advances in automated theorem proving (ATP) through LLMs have highlighted the potential of formal reasoning with Lean 4 codes. However, ATP has not yet be revolutionized by the recent posttraining scaling as demonstrated by Open AI O1/O3 and Deepseek R1. In this work, we investigate the entire posttraining of ATP, aiming to align it with breakthroughs in reasoning models in natural language…

## [MATP-BENCH: Can MLLM Be a Good Automated Theorem Prover for Multimodal Problems?](https://arxiv.org/abs/2506.06034v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2025-06-06 · puan: 4
- Yazar: Zhitao He, Zongwei Lyu, Dazhong Chen, Dadi Guo …
- Özet: Numerous theorems, such as those in geometry, are often presented in multimodal forms (e.g., diagrams). Humans benefit from visual reasoning in such settings, using diagrams to gain intuition and guide the proof process. Modern Multimodal Large Language Models (MLLMs) have demonstrated remarkable capabilities in solving a wide range of mathematical problems. However, the potential of MLLMs as Auto…

## [CriticLean: Critic-Guided Reinforcement Learning for Mathematical Formalization](https://arxiv.org/abs/2507.06181v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2025-07-08 · puan: 4
- Yazar: Zhongyuan Peng, Yifan Yao, Kaijing Ma, Shuyue Guo …
- Özet: Translating natural language mathematical statements into formal, executable code is a fundamental challenge in automated theorem proving. While prior work has focused on generation and compilation success, little attention has been paid to the critic phase-the evaluation of whether generated formalizations truly capture the semantic intent of the original problem. In this paper, we introduce Crit…

## [StepFun-Prover Preview: Let's Think and Verify Step by Step](https://arxiv.org/abs/2507.20199v3)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2025-07-27 · puan: 4
- Yazar: Shijie Shang, Ruosi Wan, Yue Peng, Yutong Wu …
- Özet: We present StepFun-Prover Preview, a large language model designed for formal theorem proving through tool-integrated reasoning. Using a reinforcement learning pipeline that incorporates tool-based interactions, StepFun-Prover can achieve strong performance in generating Lean 4 proofs with minimal sampling. Our approach enables the model to emulate human-like problem-solving strategies by iterativ…

## [Goedel-Prover-V2: Scaling Formal Theorem Proving with Scaffolded Data Synthesis and Self-Correction](https://arxiv.org/abs/2508.03613v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2025-08-05 · puan: 4
- Yazar: Yong Lin, Shange Tang, Bohan Lyu, Ziran Yang …
- Çapraz fırsat: virtual-chip
- Özet: We introduce Goedel-Prover-V2, a series of open-source language models that set a new state-of-the-art in automated theorem proving. Built on the standard expert iteration and reinforcement learning pipeline, our approach incorporates three key innovations: (1) Scaffolded data synthesis: We generate synthetic tasks of increasing difficulty to train the model to master increasingly complex theorems…

## [Saturation-Driven Dataset Generation for LLM Mathematical Reasoning in the TPTP Ecosystem](https://arxiv.org/abs/2509.06809v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2025-09-08 · puan: 4
- Yazar: Valentin Quesnel, Damien Sileo
- Özet: The scarcity of high-quality, logically sound data is a critical bottleneck for advancing the mathematical reasoning of Large Language Models (LLMs). Our work confronts this challenge by turning decades of automated theorem proving research into a scalable data engine. Rather than relying on error-prone LLMs or complex proof-assistant syntax like Lean and Isabelle, our framework leverages E-prover…

## [Autoformalizer with Tool Feedback](https://arxiv.org/abs/2510.06857v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2025-10-08 · puan: 4
- Yazar: Qi Guo, Jianing Wang, Jianfei Zhang, Deyang Kong …
- Özet: Autoformalization addresses the scarcity of data for Automated Theorem Proving (ATP) by translating mathematical problems from natural language into formal statements. Efforts in recent work shift from directly prompting large language models to training an end-to-end formalizer model from scratch, achieving remarkable advancements. However, existing formalizer still struggles to consistently gene…

## [Doubly Saturated Ramsey Graphs: A Case Study in Computer-Assisted Mathematical Discovery](https://arxiv.org/abs/2604.21187v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-04-23 · puan: 4
- Yazar: Benjamin Przybocki, John Mackey, Marijn J. H. Heule, Bernardo Subercaseaux
- Özet: Ramsey-good graphs are graphs that contain neither a clique of size $s$ nor an independent set of size $t$. We study doubly saturated Ramsey-good graphs, defined as Ramsey-good graphs in which the addition or removal of any edge necessarily creates an $s$-clique or a $t$-independent set. We present a method combining SAT solving with bespoke LLM-generated code to discover infinite families of such…

## [InvEvolve: Evolving White-Box Inventory Policies via Large Language Models with Performance Guarantees](https://arxiv.org/abs/2605.00369v4)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-05-01 · puan: 4
- Yazar: Chenyu Huang, Jianghao Lin, Zhengyang Tang, Bo Jiang …
- Özet: We study how large language models can be used to generate inventory policies in online settings with non-stationary demand. Our work is motivated by recent advances in LLM-based evolutionary search, such as AlphaEvolve, which demonstrates strong performance on static and highly structured problems such as mathematical discovery, but is not directly suited to dynamic inventory settings with online…

## [Isomorphism Is Not Enough: An Agentic Audit of Verified Code Generation in Lean](https://arxiv.org/abs/2605.23772v2)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-05-22 · puan: 4
- Yazar: Alessandro Sosso, Akhil Arora, Bas Spitters
- Özet: Agentic systems have recently emerged as state-of-the-art approaches for automated theorem proving in formal mathematics. To assess how far these capabilities extend to program verification and how reliably existing benchmarks can measure them, we audit CLEVER, a Lean 4 benchmark for verifiable code generation, using three independent agentic stacks based on Claude Opus 4.6, GPT-5.4, and Kimi K2.5…

## [From Dag-Like Proofs to Boolean Circuits in Lean](https://arxiv.org/abs/2607.20186v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-07-22 · puan: 4
- Yazar: Lorenzo Saraiva, Edward Hermann Haeusler
- Özet: In this article, we present a method for encoding Dag-Like Derivability Structures (DLDS), obtained via horizontal compression of Natural Deduction proofs in purely implicational minimal logic, as Boolean circuits. These DLDS compress Natural Deduction tree-like proofs into directed acyclic graphs, preserving logical correctness while reducing redundancy. We formally define the circuit constructio…

## [$\varepsilon$-MemEvo: Adaptive Cross-Task Memory Transfer for LLM Program Evolution](https://arxiv.org/abs/2608.12522v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-08-12 · puan: 4
- Yazar: Aofan Liu, Shiyuan Song, Yiyan Qi
- Çapraz fırsat: ai-saasavran
- Özet: LLM-based program evolution systems such as FunSearch and AlphaEvolve have shown strong ability to discover novel algorithms, but typically optimize each task in isolation, discarding search experience after completion. We introduce $\varepsilon$-MemEvo, a framework for cross-task knowledge transfer in LLM program evolution. $\varepsilon$-MemEvo stores prior experience as task-agnostic tactic memo…

## [EnriLean/Lean4_Journey](https://github.com/EnriLean/Lean4_Journey)
- Kaynak: github · güvenilirlik: open-source-code · tarih: 2026-10-13 · puan: 4
- Yazar: EnriLean
- Özet: My learning repository for Lean 4, Mathlib, and formal verification of automation workflows (★0, lisans: yok)

## [SwarmEvolve: Latent Agent Swarms for Evolutionary Discovery and Optimization](https://arxiv.org/abs/2611.08483v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-11-05 · puan: 4
- Yazar: Qile Jiang, George Em Karniadakis
- Çapraz fırsat: ai-saasavran
- Özet: LLM-guided evolutionary search uses AI agents to improve programs for mathematical and computational problems by iteratively refining solutions and combining high-scoring methods. However, the process is often slow because the LLM generates a long textual chain of thought for each round and must repeat this generation many times to maintain population diversity. We present SwarmEvolve, a framework…

## [automodel: A Skill for Agentic Model Discovery](https://arxiv.org/abs/2611.24347v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-11-18 · puan: 4
- Yazar: Marco Virgolin, Harry Desmond, Ester Bergantin, Giorgio Morales …
- Özet: The search for better models, whether expressed as analytical equations or neural architectures, has increasingly shifted from manual design toward data-driven automation. While a multitude of algorithms exist, ranging from exhaustive search to AlphaEvolve, recent advances in general-purpose coding agents such as Claude Code and OpenAI Codex raise the question: could providing such systems with a …

## [PatternMiner: Automated Mathematical Discovery Through LLM-Guided Training and Interpretation of Small Models](https://arxiv.org/abs/2611.33966v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-11-25 · puan: 4
- Yazar: Michael Ruofan Zeng, Junaid Hasan, Xuanyu Yang, Emily Xia Meng …
- Çapraz fırsat: ai-saasavran
- Özet: There are several approaches to AI-driven mathematical discovery. One of these involves the use of large language models (LLMs) to resolve well-specified conjectures via text-based reasoning, while another uses narrow models and interpretability for more open-ended, human-in-the-loop exploration using object-based mathematical data. The latter is limited in its ability to move beyond simple empiri…

## [Even with AI, Bijection Discovery is Still Hard: The Opportunities and Challenges of OpenEvolve for Novel Bijection Construction](https://arxiv.org/abs/2511.20987v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2025-11-26 · puan: 3
- Yazar: Davis Brown, Jesse He, Helen Jenne, Henry Kvinge …
- Özet: Evolutionary program synthesis systems such as AlphaEvolve, OpenEvolve, and ShinkaEvolve offer a new approach to AI-assisted mathematical discovery. These systems utilize teams of large language models (LLMs) to generate candidate solutions to a problem as human readable code. These candidate solutions are then 'evolved' with the goal of improving them beyond what an LLM can produce in a single sh…

## [ThetaEvolve: Test-time Learning on Open Problems](https://arxiv.org/abs/2511.23473v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2025-11-28 · puan: 3
- Yazar: Yiping Wang, Shao-Rong Su, Zhiyuan Zeng, Eva Xu …
- Özet: Recent advances in large language models (LLMs) have enabled breakthroughs in mathematical discovery, exemplified by AlphaEvolve, a closed-source system that evolves programs to improve bounds on open problems. However, it relies on ensembles of frontier LLMs to achieve new bounds and is a pure inference system that models cannot internalize the evolving strategies. We introduce ThetaEvolve, an op…

## [Evaluating Frontier LLMs on PhD-Level Mathematical Reasoning: A Benchmark on a Textbook in Theoretical Computer Science about Randomized Algorithms](https://arxiv.org/abs/2512.13978v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2025-12-16 · puan: 3
- Yazar: Yang Cao, Yubin Chen, Xuyang Guo, Zhao Song …
- Özet: The rapid advancement of large language models (LLMs) has led to significant breakthroughs in automated mathematical reasoning and scientific discovery. Georgiev, G${ó}$mez-Serrano, Tao, and Wagner [GGSTW+25] demonstrate that AI systems can explore new constructions and improve existing bounds, illustrating the growing potential of LLMs to accelerate mathematical discovery. Similarly, Bubeck et al…

## [Solving an Open Problem in Theoretical Physics using AI-Assisted Discovery](https://arxiv.org/abs/2603.04735v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-03-05 · puan: 3
- Yazar: Michael P. Brenner, Vincent Cohen-Addad, David Woodruff
- Çapraz fırsat: ai-saasavran
- Özet: This paper demonstrates that artificial intelligence can accelerate mathematical discovery by autonomously solving an open problem in theoretical physics. We present a neuro-symbolic system, combining the Gemini Deep Think large language model with a systematic Tree Search (TS) framework and automated numerical feedback, that successfully derived novel, exact analytical solutions for the power spe…

## [Iteris: Agentic Research Loops for Computational Mathematics](https://arxiv.org/abs/2606.02484v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-06-01 · puan: 3
- Yazar: Leheng Chen, Zihao Liu, Wanyi He, Bin Dong
- Özet: Recent advances in large language models and agentic AI systems have enabled significant progress in mathematical discovery, from solving competition problems to tackling research-level conjectures. However, open problems in computational mathematics have received comparatively less attention: research in this area often requires not only proofs but also numerical experimentation, adversarial cons…

## [Project Auto-World: Towards Automated Benchmarking of Neural Relational Reasoners](https://arxiv.org/abs/2606.24965v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-06-23 · puan: 3
- Yazar: Anirban Das, Joanne Boisson, Irtaza Khalid, Sumita Garai …
- Özet: Reasoning about relational structures remains a significant challenge for neural models, particularly when they must systematically apply learned knowledge to problem instances that are harder than those seen in training. Progress is hampered by the difficulty of evaluating such generalization, since a priori, it is rarely clear what makes an instance hard. We study how this issue can be addressed…

## [Teaching LLMs to Self-Evolve: Cultivating Core Meta-Skills with Reinforcement Learning](https://arxiv.org/abs/2607.21971v2)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-07-24 · puan: 3
- Yazar: Shujin Wu, Cheng Qian, Xiusi Chen, Heng Ji
- Çapraz fırsat: virtual-chip
- Özet: Test-time scaling through iterative self-evolution with environment feedback, as demonstrated by AlphaEvolve, shows remarkable performance gains. We hypothesize that the success of such evolution frameworks hinges on meta-skills, such as self-reflection with environment feedback, that enable effective multi-round refinement, yet are largely neglected by traditional post-training. To bridge this ga…

## [Recipes for Creativity: Iterative Generation and Evaluation in Large Language Models](https://arxiv.org/abs/2608.07243v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-08-07 · puan: 3
- Yazar: Rens Anderson, Tessa Verhoef, Amirhossein Zohrehvand
- Çapraz fırsat: ai-saasavran
- Özet: Generative models are often evaluated through singular artifacts, whereas human creativity typically emerges through iterative generation, appraisal, and refinement. This pilot study examines whether iterative search improves LLM creativity by adapting FunSearch to recipe generation for the 2024 Pillsbury Bake-Off and evaluating outputs against human benchmarks using TTCT-based LLM evaluation. Acr…

## [Autonomous Mathematical Discovery in an Open-World Multi-Agent Environment](https://arxiv.org/abs/2608.23691v2)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-08-24 · puan: 3
- Yazar: Stephen Chung, Wenyu Du, William J. Wesley
- Özet: We study autonomous mathematical discovery in the Station, an open-world multi-agent environment in which AI agents from different model families pursue a shared research goal without a central coordinator or scripted pipeline. Agents choose their own research directions, conduct experiments, collaborate and publish papers. These papers accumulate into a shared body of knowledge that later agents …

## [pavanamthomas/lean4-automation-debugging](https://github.com/pavanamthomas/lean4-automation-debugging)
- Kaynak: github · güvenilirlik: open-source-code · tarih: 2026-08-28 · puan: 3
- Yazar: pavanamthomas
- Özet: Failed Lean proofs, classified and repaired. Search tactics stay out of the reviewed scripts. (★0, lisans: Apache-2.0)

## [Hill Sampling for Test-Time Scaling: A Simple and Better Alternative to Repeated Sampling, Evolution, and Training](https://arxiv.org/abs/2609.25510v2)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-09-22 · puan: 3
- Yazar: Jacob Beck, Philip V. Ogren, Ari Kobren
- Çapraz fırsat: ai-saasavran
- Özet: Large language models (LLMs) can improve solutions to verifiable scientific and algorithmic problems by spending additional computation at test time. Recent systems achieve strong results with increasingly elaborate evolutionary search harnesses or by updating model parameters during test-time training. We ask how much of this machinery is necessary. We introduce Hill Sampling, a form of hill-clim…

## [CURIO: Curiosity-Driven Test-Time Learning for Open-Ended Discovery](https://arxiv.org/abs/2610.04851v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-10-04 · puan: 3
- Yazar: Tao Feng, Fangxu Yu, Zijie Lei, Jiaru Zou …
- Çapraz fırsat: ai-saasavran
- Özet: Open-ended discovery requires learning from repeated attempts while continuing to explore directions whose value is not yet apparent. Search with a frozen large language model (LLM) can reuse previous solutions in context, but cannot update the model from its successes and failures on the test problem. Reinforcement learning (RL) enables such adaptation; however, strongly favoring high-reward traj…

## [DuoDiscover: Scaling Autonomous Discovery Beyond the Evaluation Bottleneck](https://arxiv.org/abs/2610.17184v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-10-12 · puan: 3
- Yazar: Shubham Agarwal, Akshat Gupta, Mike Heddes, Dilara Soylu …
- Çapraz fırsat: ai-saasavran
- Özet: Evaluation has been central to advances in AI, and it is equally critical to autonomous discovery. Yet scaling autonomous discovery to real-world engineering challenges faces a fundamental bottleneck: the cost of evaluating progress. In real settings, a single true evaluation, such as a full benchmark or serving trace, can take hours, so a search can afford only a handful of true evaluations. We p…

## [PRECOCIAL: Pretraining with Code Curriculums via Iterative Search for Accelerated Learning](https://arxiv.org/abs/2610.24970v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-10-18 · puan: 3
- Yazar: Edward Gu, Ali Payani, Kevin Ellis
- Çapraz fırsat: ai-saasavran
- Özet: Fully synthetic pretraining data generated by symbolic programs can bootstrap downstream training on naturalistic tasks, such as language modeling, but the generating programs have so far been designed by hand. We introduce PRECOCIAL, a method for automatically optimizing programs that generate synthetic pretraining data. Starting from an initial generator program, an LLM iteratively rewrites the …

## [ExpEvolve: Structuring and Reusing Experience for Open-Ended Discovery](https://arxiv.org/abs/2610.29303v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-10-21 · puan: 3
- Yazar: Yongqiang Chen, Chenxi Liu, Deyu Zou, Zhenhao Chen …
- Özet: Evolutionary coding agents such as AlphaEvolve are one of the notable successes in using Large Language Models (LLMs) to build AI Scientists. These agents tackle open-ended scientific problems by iteratively improving and evolving programs, leveraging the prior knowledge and reasoning capabilities of LLMs. Despite their success, mutations over programs are mostly low-level upon surface heuristics,…

## [RadonBench: A Benchmark of Classical and Learning-Guided Search Techniques for Problems in Combinatorial Geometry](https://arxiv.org/abs/2610.33259v2)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-10-23 · puan: 3
- Yazar: Xiaoan Xu, Jesus A. De Loera, Ethan X. Fang, Junwei Lu …
- Özet: Classical optimization and learning-guided search offer complementary approaches to open problems in discrete mathematics, but their outputs are difficult to compare when search spaces, validity checks, and stopping rules differ. We present \emph{RadonBench}, a benchmark for constructing maximum-cardinality Radon-free lattice configurations: finite subsets of $\mathbb{Z}^d$ admitting no integral R…

## [A New Record for the Katz-Tao Sum-Difference Exponent](https://arxiv.org/abs/2611.19594v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-11-14 · puan: 3
- Yazar: Atrin Farnamfar
- Özet: We prove the record bound $C_{3b}\le 209357544569848128/114631769327023765=1.8263483657186\ldots$ for the Katz-Tao sum-difference exponent, valid in every abelian group without $2$-torsion. Using only Shannon inequalities, conditional copies and Katz-Tao's original directions, whose classical single-grid argument gives $11/6$, we break $11/6$, obtaining $2762/1509$ and $152/83$. For every abelian …

## [FunSearch and Structured SAT Search for Weak Schur Partitions](https://arxiv.org/abs/2611.22032v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-11-17 · puan: 3
- Yazar: Rebecca Vicenzi, Pablo Christofferson, Caleb Hartman, Jingxuan Feng …
- Özet: The weak Schur problem asks how large an interval of consecutive integers can be partitioned into a fixed number of classes with no class containing a monochromatic solution to $a+b=c$ with $a\neq b$. We investigate whether FunSearch, an evolutionary program-search method guided by a large language model, can discover effective construction strategies for this classical combinatorial problem. In o…

## [supermaxlol/Lean-verified-equilibrium-existence-for-interest-free-ownership-economies](https://github.com/supermaxlol/Lean-verified-equilibrium-existence-for-interest-free-ownership-economies)
- Kaynak: github · güvenilirlik: open-source-code · tarih: 2026-11-23 · puan: 3
- Yazar: supermaxlol
- Özet: Machine-checked proof (Lean 4) that an economy can run on ownership instead of interest: equilibrium exists with no interest rate. Islamic / interest-free finance, general equilibrium, Arrow-Debreu, Sonnenschein-Mantel-Debreu. 235 modules, 2589 audited results. (★1, lisans: MIT)

## [EvoScore: LLM-Guided Evolutionary Program Search for Online Two-Dimensional Strip-Packing Heuristics](https://arxiv.org/abs/2611.35655v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-11-26 · puan: 3
- Yazar: Mariusz Kaleta, Waldemar Kołodziejczyk, Izabela Zoltowska
- Çapraz fırsat: ai-saasavran
- Özet: Online two-dimensional rectangular strip packing (2D-OSPP) requires placing sequentially arriving items into a fixed-width, unbounded-height strip to maximize utilization without lookahead or repositioning. Because no single heuristic dominates across all item distributions and sequence lengths, tailoring rules to specific classes is crucial yet typically manual. We present EvoScore, an LLM-guided…

## [anshbhogal/Collatz-Conjecture-Exploration](https://github.com/anshbhogal/Collatz-Conjecture-Exploration)
- Kaynak: github · güvenilirlik: open-source-code · tarih: 2025-09-27 · puan: 2
- Yazar: anshbhogal
- Özet: This project explores the fascinating Collatz Conjecture through data generation, visualization, and machine learning. The Collatz Conjecture states that for any positive integer n, repeatedly applying the function:  f(n) = n / 2 (if n is even) f(n) = 3n + 1 (if n is odd)  will eventually lead to the number 1. (★0, lisans: yok)

## [An In-depth Study of LLM Contributions to the Bin Packing Problem](https://arxiv.org/abs/2510.27353v2)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2025-10-31 · puan: 2
- Yazar: Julien Herrmann, Guillaume Pallez
- Özet: Recent studies have suggested that Large Language Models (LLMs) could provide interesting ideas contributing to mathematical discovery. This claim was motivated by reports that LLM-based genetic algorithms produced heuristics offering new insights into the online bin packing problem under uniform and Weibull distributions. In this work, we reassess this claim through a detailed analysis of the heu…

## [Symbolic Specification and Reasoning for Quantum Data and Operations](https://arxiv.org/abs/2512.22383v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2025-12-26 · puan: 2
- Yazar: Mingsheng Ying
- Çapraz fırsat: future-technologies
- Özet: In quantum information and computation research, symbolic methods have been widely used for human specification and reasoning about quantum states and operations. At the same time, they are essential for ensuring the scalability and efficiency of automated reasoning and verification tools for quantum algorithms and programs. However, a formal theory for symbolic specification and reasoning about q…

## [EternalMath: A Living Benchmark of Frontier Mathematics that Evolves with Human Discovery](https://arxiv.org/abs/2601.01400v2)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-01-04 · puan: 2
- Yazar: Jicheng Ma, Guohua Wang, Xinhua Feng, Yiming Liu …
- Özet: Current evaluations of mathematical reasoning in large language models (LLMs) are dominated by static benchmarks, either derived from competition-style problems or curated through costly expert effort, resulting in limited coverage of research-level mathematics and rapid performance saturation. We propose a fully automated, theorem-grounded pipeline for evaluating frontier mathematical reasoning, …

## [Accelerating Scientific Research with Gemini: Case Studies and Common Techniques](https://arxiv.org/abs/2602.03837v3)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-02-03 · puan: 2
- Yazar: David P. Woodruff, Vincent Cohen-Addad, Lalit Jain, Jieming Mao …
- Özet: Recent advances in large language models (LLMs) have opened new avenues for accelerating scientific research. While models are increasingly capable of assisting with routine tasks, their ability to contribute to novel, expert-level mathematical discovery is less understood. We present a collection of case studies demonstrating how researchers have successfully collaborated with advanced AI models,…

## [Agentic Neurosymbolic Collaboration for Mathematical Discovery: A Case Study in Combinatorial Design](https://arxiv.org/abs/2603.08322v2)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-03-09 · puan: 2
- Yazar: Hai Xia, Carla P. Gomes, Bart Selman, Stefan Szeider
- Özet: We study mathematical discovery through the lens of neurosymbolic reasoning, where an AI agent powered by a large language model (LLM), coupled with symbolic computation tools, and human strategic direction, jointly produced a new result in combinatorial design theory. The main result of this human-AI collaboration is a tight lower bound on the imbalance of Latin squares for the notoriously diffic…

## [FISolver: Data-Driven Discovery of First Integrals via Backward Generation and Guided Reinforcement Learning](https://arxiv.org/abs/2605.21160v2)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-05-20 · puan: 2
- Yazar: Jingfeng Zhong, Zhengxiang Liu, Zhijie Wang, Shuai Li
- Özet: The discovery of first integrals is of profound scientific significance for understanding physical conservation laws in dynamical systems. However, existing symbolic computation systems and Large Language Models (LLMs) struggle with this task due to the scarcity of high-quality training data and the reliance on mathematical intuition for finding solutions. This paper introduces FISolver, an LLM-ba…

## [Nothing from Something: Can a Language Model Discover 0?](https://arxiv.org/abs/2606.17289v2)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-06-15 · puan: 2
- Yazar: Phoebe Zeng, Thomas L. Griffiths, Brenden M. Lake
- Özet: AI systems based on artificial neural networks are being developed with aspirations of pushing the boundary of human mathematical knowledge. A key question for these systems is how much they can reach beyond their training data. Mathematical discovery requires a strong form of out of distribution generalization; the ability to hypothesize genuinely new - and potentially logically more powerful - m…

## [CHIA: An open-source framework for principled, agentic AI-driven hardware/software co-design research](https://arxiv.org/abs/2606.27350v3)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-06-25 · puan: 2
- Yazar: Angela Cui, Ferran Hermida-Rivera, Jack Toubes, Raghav Gupta …
- Çapraz fırsat: virtual-chip
- Özet: Agentic artificial intelligence shows great promise for radically improving the pace of innovation in hardware/software co-design research across computer architecture, systems, compilers, and VLSI. Thus far, however, applications of AI in these contexts have generally been demonstrated in isolated settings on small-scale problems, due to the difficulty of designing and deploying complex AI-infuse…

## [Mathematical Discovery in the Wild: AI-Guided Proofs in Banach Space Theory](https://arxiv.org/abs/2607.17388v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-07-19 · puan: 2
- Yazar: Antonio Acuaviva, Pablo Acuaviva
- Özet: We investigate the capacity of current language models to contribute to mathematical research. In Banach space theory, AI systems generated key ideas and proofs for five new results, which were then verified and refined by humans. We also developed an automated system that searches the literature for open problems and attempts solutions at scale. Our results show both the potential of language mod…

## [Fundamental Mathematics in the Age of AI -- The Residue, the Journey, and the Ecology](https://arxiv.org/abs/2608.12816v2)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-08-13 · puan: 2
- Yazar: Benjamin Collas
- Özet: Large language models have begun refuting long-standing conjectures and solving long-open problems. The introspection this has prompted about the future of mathematical discovery is well under way, and the anxiety accompanying it legitimate -- but both, we claim, are attached to the wrong loss. What machines now produce is the countable part of mathematics -- theorems, proofs, refutations -- which…

## [Improving the matrix multiplication exponent with modern optimization and AlphaEvolve](https://arxiv.org/abs/2608.16884v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-08-17 · puan: 2
- Yazar: Emilien Dupont, Marvin Eisenberger, Borislav Kozlovskii, Abbas Mehrabian …
- Özet: The current best bounds on the matrix multiplication exponent $ω$ are obtained through a refinement of the laser method called combination loss analysis (Duan et al., 2022; Williams et al., 2024; Alman et al., 2025). In this note, we address the optimization problem at the core of this approach and propose several improvements. First, we reformulate the optimization problem allowing us to solve it…

## [Operator Packages, Proposer Strength, and Construction-Family Plateaus in Office-Scale Verified Search](https://arxiv.org/abs/2609.29636v2)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-08-28 · puan: 2
- Yazar: Roberto I. Ono Filho
- Özet: Verified search, in which a language model proposes programs, a hard evaluator scores them, and selection keeps the best, has recently moved mathematical records; controlled ablations of the proposer-side components remain rare. We instrument a minimal FunSearch-style loop at office scale (a 30B local model on a laptop, 120-600 verified samples per run) with three operator packages: a schematic no…

## [Argus: Orchestrating Cross-Layer GPU Performance Measurements around Semantic Regions](https://arxiv.org/abs/2609.12299v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-09-11 · puan: 2
- Yazar: Jianzhu Yao, Yue Guan, Srivatsan Ramesh, Yuanwei Fang …
- Özet: GPU developers and automated optimizers need performance evidence for semantic code regions--such as neural-network operator implementations and pipeline stages--but this evidence is fragmented across profiling tools. Answering a region-level question can require manually constructing probes and program variants, isolating interfering measurements, and mapping evidence to regions and execution con…

## [FrugalEvo: Towards Cost-Aware LLM-Guided Program Evolution](https://arxiv.org/abs/2610.03675v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-10-02 · puan: 2
- Yazar: Hui Chen, Xuan Qi, James Xu Zhao, Zhaopeng Feng …
- Özet: LLM-guided evolutionary methods, such as AlphaEvolve, have emerged as powerful approaches for challenging computational optimization problems, such as circle packing. However, prior work typically optimizes performance gain over a fixed number of iterations. We argue that practical optimization should maximize gain per unit cost. To this end, we propose FrugalEvo, a cost-aware evolutionary framewo…

## [Improving VLMs on Scientific Chart Analysis via Autonomous Evolution](https://arxiv.org/abs/2610.35077v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-10-26 · puan: 2
- Yazar: Abhinav Sudhakar Dubey, Vidushi Goel, Kiran Rana, Shikhar Mathur …
- Özet: Understanding and operating with scientific charts is a standard approach in data analysis, and while humans are good at interpreting such charts, open vision-language models (VLMs) are known to perform poorly when it comes to question answering based on such data types. Motivated by an initial observation that many of their errors are due to inexact answering, we raise the following natural quest…

## [Large caps in $\mathbb{F}_3^9$ and $\mathbb{F}_3^{11}$](https://arxiv.org/abs/2611.19543v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-11-14 · puan: 2
- Yazar: Matthew Holden
- Özet: We construct sets of $1104$ points in $\mathbb{F}_3^9$ and $5744$ points in $\mathbb{F}_3^{11}$, each containing no three distinct collinear points. A reflection lift sends the Calderbank--Fishburn $236$-cap to a cap with three parallel layers of sizes $512,80,512$; both outer layers are linearly equivalent to the FunSearch $512$-cap. A coordinate substitution in Hill's $112$-cap uses replacement …

## [A correlation to compute the thermo-diffusive instability effect of lean hydrogen flames at engine-like conditions](https://doi.org/10.1016/j.fuel.2026.141261)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-03 · puan: 2
- Yazar: Manuel Madia, Fabio Berni, Alessandro d’Adamo, Stefano Fontanesi …

## [Effects of ignition timing on methanol spray combustion in a lean cracked-syngas/air premixed atmosphere](https://doi.org/10.1016/j.fuel.2026.141717)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-03 · puan: 2
- Yazar: Shujie Shen, Jiaxuan Wang, Geyuan Yin, Erjiang Hu …

## [Morphological characteristics of soot from a heavy-duty non-road diesel engine under lean combustion at various operating conditions](https://doi.org/10.1016/j.fuel.2026.141280)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-03 · puan: 2
- Yazar: Kui Zhao, Zhancheng Dou, Zhitong Zhao, Shuzhan Bai …

## [Experimental investigation of ignition energy effects on lean hydrogen flame kernel development and propagation](https://doi.org/10.1016/j.fuel.2026.141119)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-03 · puan: 2
- Yazar: Xiao-wei Sun, Bai-gang Sun, Ling-zhi Bao, Qing-he Luo …

## [The effects of ammonia-methanol blending versus co-fuelling in a lean burn spark ignition engine](https://doi.org/10.1016/j.fuel.2026.141262)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-03 · puan: 2
- Yazar: Neeraj Kumar Yadav, Ajith Ambalakatte, Sikai Geng, Gagan Gopakumar Suja …

## [Thermoacoustic–flow coupling mechanism in an RP-3-fueled staged multi-swirl lean direct injection combustor](https://doi.org/10.1016/j.fuel.2026.141590)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-03 · puan: 2
- Yazar: Leiyang Song, Jianzhong Li, Wu Jin, Qian Yao

## [A lean expression-graph formulation for the Traveling Thief Problem and its interval bounds](https://doi.org/10.1016/j.cor.2026.107719)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-04 · puan: 2
- Yazar: Mahdi Khemakhem, Khalil Chebil

## [Comparison between formal slopes and p-adic slopes](https://doi.org/10.1016/j.jnt.2026.07.018)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-04 · puan: 2
- Yazar: Yezheng Gao

## [A formal verification framework for automated protection system selectivity in critical power distribution networks](https://doi.org/10.1016/j.epsr.2026.114469)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-04 · puan: 2
- Yazar: Ahmed Nagy Abdelkhalek Mansour, Samuele Grillo, Enrico Ragaini, Matteo Rossi

## [271Chapter 17 AI-Driven Smart Factory Approach for Accelerating Circular Manufacturing Through Lean Intelligence](https://doi.org/10.1515/9783112237687-017)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-04-15 · puan: 2
- Yazar: Rubee Singh, Ananya Pandey, Vikas Kumar, Amit Joshi …

## [LCCMamba: A Lean Cross-Modal Mamba with discrepancy-aware fusion and multi-branch contrastive learning for semantic segmentation](https://doi.org/10.1016/j.patcog.2026.115425)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-05 · puan: 2
- Yazar: Linxin Wang, Zhonghuai Zhou, Jinqi Zhao, Jing Hu …

## [Applications of AI in financial literacy and personal finance: a fintech conjecture](https://doi.org/10.1504/ijef.2028.10068545)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2028 · puan: 2
- Yazar: Shubham Kusane, Vijay Dhannur

## [Evaluating the role of formal informatics instruction on computational thinking development in secondary education using Bebras assessment](https://doi.org/10.1504/ijil.2028.10082112)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2028 · puan: 2
- Yazar: Dyah Vitalocca, Amay Suherman, Dedi Rohendi, Cica Yulia …

## [How Turkish Banks Benefit From Social Media: Analyzing Banks Formal Links](https://doi.org/10.15556/ijsim.01.02.005)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2114-12-10 · puan: 2
- Yazar: Eda Yasa Özeltürkay, Burcu Mucan

## [Assessing the Creativity of LLMs in Proposing Novel Solutions to Mathematical Problems](https://arxiv.org/abs/2410.18336v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2024-10-24 · puan: 1
- Yazar: Junyi Ye, Jingyi Gu, Xinyun Zhao, Wenpeng Yin …
- Özet: The mathematical capabilities of AI systems are complex and multifaceted. Most existing research has predominantly focused on the correctness of AI-generated solutions to mathematical problems. In this work, we argue that beyond producing correct answers, AI systems should also be capable of, or assist humans in, developing novel solutions to mathematical challenges. This study explores the creati…

## [FunL2O: LLM-Guided Feature Function Design for Learning to Optimize](https://arxiv.org/abs/2607.27389v1)
- Kaynak: arxiv · güvenilirlik: preprint · tarih: 2026-07-29 · puan: 1
- Yazar: Bingheng Li, Junyang Cai, Yupeng Zhang, Bistra Dilkina …
- Özet: Learning-to-optimize (L2O) methods accelerate repeated optimization by training models to predict solutions, warm starts, branching decisions, or other forms of solver guidance. A critical yet largely overlooked component of these pipelines is the feature function that maps problem instances to inputs for machine learning models. Existing L2O methods typically rely on hand-crafted features, making…

## [Analysis of back-end classifiers for speaker verification with DNN embeddings](https://doi.org/10.1016/j.csl.2026.102059)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-03 · puan: 1
- Yazar: Sandro Cumani, Sara Barahona, Johan Rohdin, Anna Silnova …

## [A hierarchical quality-control framework for assessing historical flowmeter verification and calibration data](https://doi.org/10.1016/j.flowmeasinst.2026.103691)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-03 · puan: 1
- Yazar: Quanbin Pei, Lei Zhou, Qing Qing, Jingming You …

## [VETO: Occurrence-controlled phase-path verification for time-series classification](https://doi.org/10.1016/j.patcog.2026.115279)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-04 · puan: 1
- Yazar: Jianing Xu, Yi Ren, Fangjun Luan, Shuai Yuan

## [Faulty feeder selection for high impedance faults in resonant grounding systems via physics-guided neural networks with physical posterior verification](https://doi.org/10.1016/j.epsr.2026.114100)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-04 · puan: 1
- Yazar: Jiawei Dong, Guoqiang Sun, Zhihua Yin, Yuping Zheng …

## [Risk-adaptive gas turbine readiness scheduling and frequency-security verification for wind-powered offshore platform microgrids](https://doi.org/10.1016/j.epsr.2026.114452)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-04 · puan: 1
- Yazar: Yuyang Ou, Lu Han, Cunyong Qiu, Anan Zhang

## [Selective verification and responsibility attribution in spatial public goods games with execution failures](https://doi.org/10.1016/j.amc.2026.130395)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-04 · puan: 1
- Yazar: Hongfeng Jiang, Cheng Zeng, Nan Chi

## [Optimization design and experimental verification of induction heating coil cross-section for temperature field uniformity](https://doi.org/10.1016/j.ijthermalsci.2026.111551)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-04 · puan: 1
- Yazar: Yuqian Zhao, Jiaxing Du, Chengxian Xie, Xiaohui Pei …

## [Bridging the non-targeted screening gap for EU breakfast Directives: An AI-assisted regulatory decision-support framework for authenticity verification of high-risk matrices](https://doi.org/10.1016/j.foodcont.2026.112764)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-04 · puan: 1
- Yazar: Chandan Kumar Sahu, Amit Arora

## [A byzantine-robust federated learning framework with model consistency verification](https://doi.org/10.1016/j.ins.2026.124417)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-04 · puan: 1
- Yazar: Fengwei Wang, Yunmian Zhang, Fang Rao, Jinghui Shi …

## [NanoCP: Taming Load Imbalance in Data-Expert Parallel Decoding under Variable-Length Workloads](https://doi.org/10.1145/3845814.3850079)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-04-10 · puan: 1
- Yazar: Jiefei Chen, Binbin Lin, Jinming Ma, Jiangfei Duan …

## [Leveraging Software Analysis for Better Bespoke Processor Generation](https://doi.org/10.1145/3845814.3850038)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-04-10 · puan: 1
- Yazar: Timothy Scholtz, Matthew Hicks

## [Trident: Efficient Load Verification for Yoked Surface Codes using a Three-Level Memory Hierarchy](https://doi.org/10.1145/3845814.3850031)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-04-10 · puan: 1
- Yazar: Gunagya Singh Mamak, Suhas Vittal, Kabir Dubey, Kaitlin N. Smith …

## [A pseudo-labeling approach for automated assignment of unlabeled proteins exceeding 100 amino acid residues](https://doi.org/10.1016/j.mrl.2026.200309)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-05 · puan: 1
- Yazar: Xiaogang Niu, Xianhui Hou, Changwen Jin

## [Unveiling the hidden role of sulfur vacancies: Chain-reaction-driven ultrafast •OH generation in FeS2 ozonation for wastewater decontamination](https://doi.org/10.1016/j.apcatb.2026.127658)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-05 · puan: 1
- Yazar: Xinyue Xie, Zhuang Guo, Haiyang He, Xinyi Zhang …

## [SV-FDP: Sparse-view 3D generation via feasible-domain planning](https://doi.org/10.1016/j.patcog.2026.115316)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-05 · puan: 1
- Yazar: Kai-Hong Chen, Fu-Quan Zhang, Tian-Yu Huang, Tsu-Yang Wu …

## [Spongiatia-inspired pore engineering strategy for phase change material encapsulation and all-day freshwater-electricity co-generation](https://doi.org/10.1016/j.jmst.2026.08.066)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-05 · puan: 1
- Yazar: Huiyue Wang, Ling Chen, Xueying Wen, Linhui Fu …

## [Rare-earth modulation of cobalt spin polarization steers sulfate-radical generation for water purification](https://doi.org/10.1016/j.apcatb.2026.127819)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-05 · puan: 1
- Yazar: Chaofa Chen, Kanglu Chen, Chenwei Ji, Qingqing Wu …

## [Coupling Ti-zeolites with Co/Fe-functionalized PDA: A core-shell platform for H2O2 generation and selective oxidation catalysis](https://doi.org/10.1016/j.apcatb.2026.127720)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-05 · puan: 1
- Yazar: Hedieh Tabatabaeizadeh, Francesca Rosso, Brian A. Wuille Bille, Francesca Bonino …

## [Pollutant-assisted hole quenching over dual-site engineered carbon nitride promotes reductive H2O2 generation for photo-self-Fenton degradation](https://doi.org/10.1016/j.apcatb.2026.127763)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-05 · puan: 1
- Yazar: Mingtao Liu, Xianbo Sun, Yongdi Liu, Wen Liu …

## [Class-agnostic 3D instance segmentation by granularity-consistent automatic 2D mask tracking](https://doi.org/10.1016/j.patcog.2026.115393)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-05 · puan: 1
- Yazar: Juan Wang, Yasutomo Kawanishi, Tomo Miyazaki, Zhijie Wang …

## [Cobalt lattice substitution redirects molecular oxygen activation in pyrite toward selective singlet oxygen generation for pollutant removal](https://doi.org/10.1016/j.apcatb.2026.127659)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-05 · puan: 1
- Yazar: Xinyue Yang, Ting Zhou, Yuxi Zeng, Yuchen Chu …

## [Co–Fe bimetallic atom-cluster cascades enable rapid hydroxyl radical generation for efficient electro-Fenton water purification](https://doi.org/10.1016/j.apcatb.2026.127773)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-05 · puan: 1
- Yazar: Weidong Shang, Xue Zhang, Dongle Cheng, Jie Li …

## [Experimental comparison of dual-stage organic Rankine cycle and organic Rankine flash cycle for low-temperature geothermal power generation](https://doi.org/10.1016/j.uncres.2026.100515)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-05 · puan: 1
- Yazar: Tianren Wang, Zhenye Tian, Hao Li, Zizhang Wang …

## [Electric current generation in bacterial isolates from river sediments using microbial fuel cell](https://doi.org/10.1016/j.abst.2026.05.005)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-06 · puan: 1
- Yazar: Titilayo Mabel Olotu, Jelil Olaoye, Deke Victoria Adegunloye, Fatuyi Ekundayo …

## [A hybrid learning algorithm for IGV path planning and conflict optimization in U-shaped automated container terminals](https://doi.org/10.1016/j.orp.2026.100423)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-06 · puan: 1
- Yazar: Yongsheng Yang, Wenying Lu, Junkai Feng, Mingfei Ai …

## [Synergistic engineering of Mo/Se dual-doped ZnIn2S4 nanoarrays for efficient photoelectrochemical H2O2 generation](https://doi.org/10.1016/j.jmst.2026.10.060)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-07 · puan: 1
- Yazar: Hongyang Zhao, Tingdong Zhou, Xuelian Zheng, Shuya Cui …

## [Rh-promoted Co catalysts on mesoporous SiO2 for hydrogen generation from NaBH4 hydrolysis: A possible cooperative interfacial mechanism](https://doi.org/10.1016/j.jmst.2026.10.031)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-07 · puan: 1
- Yazar: Minh Duc Luu, Thanh Son Phan, Hong Nhung Nguyen, Thi Huong Tran …

## [Geothermal-assisted downhole thermoelectric power generation for a cable-reduced electric submersible pump system: A case study of a vertical well in the western desert, Egypt](https://doi.org/10.1016/j.uncres.2026.100567)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2027-09 · puan: 1
- Yazar: Mohamed Yehia Amer, Said K. Elsayed, Ibrahim Salahudin Mohamed

## [The value-action gap among Generation Z consumers: the role of ethical and economic factors in personal care purchase decisions](https://doi.org/10.1504/ijil.2028.10081512)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2028 · puan: 1
- Yazar: Tina Vukasovic, Mateja Potokar

## [Architectural Interior Style Design Fusion Generation Based on Multimodal Conditional Diffusion Model](https://doi.org/10.1504/ijart.2028.10079916)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2028 · puan: 1
- Yazar: Haiyan Xie, Yipeng Wang Wang

## [An irradiance-derivative driven adaptive MPPT strategy for hybrid P&amp;O-FLC-ANN control in solar-PV based power generation applications](https://doi.org/10.1504/ijpelec.2028.10081874)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2028 · puan: 1
- Yazar: Rohit Deb, Adikanda Parida, Debashis Chatterjee

## [Assumption-Lean Quantile Regression](https://doi.org/10.5705/ss.202025.0034)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2028 · puan: 1
- Yazar: Georgi Baklicharov, Christophe Ley, Vanessa Gorasso, Brecht Devleesschauwer …

## [Advancing adult vocational learning: a multidimensional needs analysis of sewing skills training in non-formal educational settings](https://doi.org/10.1504/ijil.2028.10079750)
- Kaynak: crossref · güvenilirlik: indexed-publication · tarih: 2028 · puan: 1
- Yazar: Zahratul Azizah, Solfema Solfema, Darmansyah Darmansyah, Ciptro Handrianto
