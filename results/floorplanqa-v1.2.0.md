# FloorplanQA 1.2.0 results

These tables use the [committed 1.2.0 index](../data/floorplan_qa_v1/dataset_index.json). Recompute them offline using the [reproduction guide](../docs/reproduction_guide.md).

## Full-split baselines

The majority baseline always predicts the most frequent label in the split. Uniform chance is the expected accuracy from guessing among the five labels offered by the stored evaluation prompts. The index also labels 11 clean samples and five corrupted samples as `closet`, so uniform chance is slightly below 20% on those splits.

| Split | Samples | Majority label | Majority accuracy | Uniform five-label chance |
| --- | ---: | --- | ---: | ---: |
| clean | 2185 | kitchen | 642/2185 (29.4%) | 19.9% |
| adversarial | 1000 | living_room | 285/1000 (28.5%) | 20.0% |
| corruption | 1000 | kitchen | 294/1000 (29.4%) | 19.9% |

## Saved vision-language model results

The script matches each record to the current index by split and floorplan ID and checks its label and available metadata. Accuracy is the fraction correct among returned responses. API errors are shown separately. These runs use subsets of the dataset, and some use different selection procedures. The files identify the provider but do not record a model revision or image checksum for each request.

| Saved run | Split | Attempted | API errors | Correct / returned | Accuracy |
| --- | --- | ---: | ---: | ---: | ---: |
| [NVIDIA nominal clean](nvidia_clean_700.json) | clean | 467 | 0 | 111/467 | 23.8% |
| [NVIDIA nominal clean](nvidia_clean_700.json) | corruption | 233 | 0 | 38/233 | 16.3% |
| [NVIDIA adversarial 700](nvidia_adversarial_700.json) | adversarial | 700 | 0 | 195/700 | 27.9% |
| [Meta clean](vlm_stratified.json) | clean | 200 | 0 | 70/200 | 35.0% |
| [Meta adversarial](meta_adversarial.json) | adversarial | 200 | 1 | 88/199 | 44.2% |
| [NVIDIA adversarial 200](nvm_adversarial.json) | adversarial | 200 | 3 | 58/197 | 29.4% |

The nominally clean NVIDIA run’s original 149/700 total combines 111 clean successes and 38 corruption successes. The table counts each row under its actual dataset split. Treat the two subset scores as descriptive.

## Earlier analyses

The [archived Gemini run](gemini_stratified_400.json) records 92 correct out of 216 returned responses, with 184 API errors over 400 attempts. Its sample IDs do not appear in the 1.2.0 index. The [earlier prompt ablation](ablation_results.json) also uses different IDs. The [research draft](../docs/research_paper.md) and [earlier baseline summary](baselines/baseline_summary.csv) are retained as research records. Use the tables above for the 1.2.0 snapshot.
