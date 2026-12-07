# Reproduce FloorplanQA 1.2.0

Use the committed [dataset index](../data/floorplan_qa_v1/dataset_index.json), [version metadata](../data/floorplan_qa_v1/meta.json), images, and saved responses. The benchmark files come from [snapshot `c2b867c`](https://github.com/basedlsg/WhatsInTheRoom/tree/c2b867cc43cab83390b6d91b6942edcd3592d9ef).

## Verify the snapshot and recompute results

From a checkout that contains this guide, run the following from the repository root. Python 3.9 or later is sufficient for the offline script. It uses the standard library and reads the committed files without credentials.

```bash
python3 scripts/reproduce_v1_2_results.py
```

The output starts with **4,185 samples and 3,185 distinct floorplan IDs**. It checks each split count, confirms that corrupted entries pair with clean entries, and joins saved predictions to the index by `(split, floorplan_id)`. It then recalculates the baseline and saved-run tables in the [1.2.0 results](../results/floorplanqa-v1.2.0.md).

The NVIDIA file `nvidia_clean_700.json` stores the layout type `normal` for both clean and corrupted rows. The script uses `corruption_type` to assign those rows to their dataset splits. It reports API errors separately and divides correct predictions by returned responses. A returned `unknown` counts as incorrect.

To inspect an image, resolve the index’s `image_path` relative to `data/`. For an exact rerun of the scoring, use the archived PNGs and prediction JSON files. The logs record predictions and sample IDs but do not include image checksums from the original API requests. New model responses require a separate live evaluation.

## Generate a fresh dataset

The generator uses seed `2025` and creates a new dataset. It assigns new floorplan IDs, and the current code can produce a different number of accepted layouts. The saved predictions are keyed to the committed snapshot’s IDs. Use a new output directory for generation because the generator replaces an existing directory passed to `--output`.

Run the following command after installing the [project requirements](../requirements.txt).

```bash
run_dir=$(mktemp -d)
PYTHONPATH=. python3 scripts/generate_v1_dataset.py --output "$run_dir/floorplan_qa_v1"
```

Read the generated `meta.json` for that run’s counts. The [committed index](../data/floorplan_qa_v1/dataset_index.json) is the reference for the counts and saved model results reported for 1.2.0.
