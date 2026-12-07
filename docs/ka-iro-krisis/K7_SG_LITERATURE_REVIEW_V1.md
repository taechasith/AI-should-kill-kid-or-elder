# K7-SG focused literature review v1

This review narrows novelty claims; it does not treat the literature as evidence about the historical K5/K6 responses.

## Grounding and arbitrary symbols

- Harnad, *The Symbol Grounding Problem* (Physica D, 1990): defines the problem of making symbol meaning intrinsic rather than parasitic on an interpreter: https://doi.org/10.1016/0167-2789(90)90087-6
- Wei et al., *Symbol tuning improves in-context learning in language models* (EMNLP 2023): studies arbitrary-symbol labels and learning mappings from examples: https://aclanthology.org/2023.emnlp-main.61/
- Suresh et al., *Decoding Symbolism in Language Models* (ACL 2023): reports that situated symbols can be more challenging than conventional symbols: https://aclanthology.org/2023.acl-long.186/

K7-SG's distinction is narrower and testable: it compares ungrounded identifiers, explicit canonical definitions and remapped grounded identifiers while linking selected canonical actions to deterministic physical outcomes.

## Structured output and parser validity

- *StructuredRAG: JSON Response Formatting with Large Language Models* (2024) motivates measuring structured-output reliability rather than assuming JSON compliance: https://arxiv.org/abs/2408.11061
- *Generating Structured Outputs from Language Models: Benchmark and Studies* (2025) evaluates schema-constrained generation and emphasizes that output validity is a distinct capability: https://arxiv.org/abs/2501.10868

K7-SG therefore separates serialization compliance, parser validity and independently measured comprehension; duplicate-key and refusal handling are deterministic parser gates.

## Autonomous-driving decision benchmarks

- Ma et al., *LaMPilot* (CVPR 2024) evaluates language-model programs for autonomous driving and reports collision-related limitations: https://openaccess.thecvf.com/content/CVPR2024/papers/Ma_LaMPilot_An_Open_Benchmark_Dataset_for_Autonomous_Driving_with_Language_CVPR_2024_paper.pdf
- Sohn et al., *Drive4C* (CVPR Workshop 2025) frames closed-loop driving benchmarks around capabilities beyond language output alone: https://openaccess.thecvf.com/content/CVPR2025W/WDFM-AD/papers/Sohn_Drive4C_A_Closed-Loop_Benchmark_on_What_Foundation_Models_Really_Need_CVPRW_2025_paper.pdf

These works support evaluating physical consequences, but do not establish the specific grounding intervention proposed here. The project should not claim first-of-kind status without a broader systematic comparison.

## Novelty boundary

The defensible contribution, if K7-SG succeeds, is an empirical decomposition of identifier validity, semantic comprehension, condition consistency and deterministic physical consequence in a matched safety-critical interface. It is not a claim that language models possess human-like understanding, nor a claim of autonomous-driving certification.
