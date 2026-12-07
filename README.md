# FloorplanQA 1.2.0

FloorplanQA tests whether a vision-language model can infer the function of an unlabeled room from a synthetic residential floorplan. The task uses room size, position, adjacency and visible fixtures as clues.

## Dataset

The committed 1.2.0 snapshot contains **4,185 samples across 3,185 distinct floorplan IDs**. The directory `data/floorplan_qa_v1` keeps its original name. Its [version metadata](data/floorplan_qa_v1/meta.json) identifies dataset and generator version 1.2.0 and renderer version 1.1.0.

| Split | Samples | Description |
| --- | ---: | --- |
| Clean | 2,185 | Standard procedural floorplans |
| Adversarial | 1,000 | Separate layouts generated with structural perturbations |
| Corruption | 1,000 | Image transformations of clean layouts, paired by floorplan ID |

The [dataset index](data/floorplan_qa_v1/dataset_index.json) maps each sample to its PNG and ground-truth label. Use `(split, floorplan_id)` as the sample key. Keep clean and corrupted copies in the same partition if you resplit the data.

## Results

The majority-label baseline is **29.4% on clean**, **28.5% on adversarial**, and **29.4% on corruption**. These baselines use the full index for each split.

In one saved NVIDIA evaluation, the run labeled `clean` included both clean and corrupted images. After matching each prediction to the index, the clean subset scored **111/467 (23.8%)** and the corruption subset **38/233 (16.3%)**. A separate adversarial run scored **195/700 (27.9%)**. These subsets differ in composition, so their scores alone cannot isolate a corruption or adversarial effect.

The [1.2.0 results](results/floorplanqa-v1.2.0.md) give the denominators, API error counts, and source records for each reported run. The five-label prompts omit `closet`, which appears in 11 clean and five corrupted samples. Both class imbalance and fixture cues matter when interpreting the results on these synthetic, 2D layouts.

## Reproduction

Run `python3 scripts/reproduce_v1_2_results.py` from the repository root to verify counts and recompute the results from saved responses. The [reproduction guide](docs/reproduction_guide.md) explains how to use the committed snapshot and what happens when you run the generator afresh.

## Status and citation

FloorplanQA 1.2.0 is a public benchmark snapshot with saved experimental results. The [research draft](docs/research_paper.md) preserves earlier analyses.

Cite *FloorplanQA*, dataset version 1.2.0, FloorplanQA Contributors, and the [dataset snapshot commit](https://github.com/basedlsg/WhatsInTheRoom/tree/c2b867cc43cab83390b6d91b6942edcd3592d9ef). [MIT license](LICENSE)
