"""Audit the FloorplanQA 1.2.0 index and rescore its saved evaluations offline."""

import json
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "data" / "floorplan_qa_v1"
SPLITS = ("clean", "adversarial", "corruption")
PROMPT_LABELS = {"bedroom", "bathroom", "kitchen", "living_room", "office"}
RUNS = (
    "nvidia_clean_700.json",
    "nvidia_adversarial_700.json",
    "vlm_stratified.json",
    "meta_adversarial.json",
    "nvm_adversarial.json",
)


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def print_dataset(index, meta):
    split_counts = Counter(split for split, _ in index)
    expected_counts = {**split_counts, "total": len(index)}
    if meta["counts"] != expected_counts or set(split_counts) != set(SPLITS):
        raise ValueError("Dataset split counts disagree with meta.json")

    clean_ids = {floorplan_id for split, floorplan_id in index if split == "clean"}
    adversarial_ids = {floorplan_id for split, floorplan_id in index if split == "adversarial"}
    if clean_ids & adversarial_ids:
        raise ValueError("Clean and adversarial splits share floorplan IDs")
    for (split, floorplan_id), row in index.items():
        if split == "corruption":
            source = index.get(("clean", floorplan_id))
            if source is None or source["ground_truth"] != row["ground_truth"]:
                raise ValueError(f"Corruption has no matching clean label for {floorplan_id}")

    print(f"FloorplanQA {meta['dataset_version']}")
    print(f"{len(index)} samples, {len(clean_ids | adversarial_ids)} distinct floorplan IDs")
    print()
    print("| Split | Samples | Majority label | Majority accuracy | Uniform five-label chance |")
    print("| --- | ---: | --- | ---: | ---: |")
    for split in SPLITS:
        labels = Counter(row["ground_truth"] for (name, _), row in index.items() if name == split)
        majority_label, correct = labels.most_common(1)[0]
        total = split_counts[split]
        chance = sum(labels[label] for label in PROMPT_LABELS) / (total * len(PROMPT_LABELS))
        print(f"| {split} | {total} | {majority_label} | {correct}/{total} ({correct / total:.1%}) | {chance:.1%} |")


def score_run(path, index):
    run = load_json(path)
    counts = defaultdict(Counter)
    seen = set()
    for prediction in run["predictions"]:
        split = prediction["split"]
        if split == "normal":
            # The archived NVIDIA runner records the layout type for both splits.
            split = "clean" if prediction["corruption_type"] == "none" else "corruption"
        key = (split, prediction["floorplan_id"])
        row = index.get(key)
        if row is None or key in seen:
            raise ValueError(f"{path.name}: unknown or duplicate prediction for {key}")
        seen.add(key)

        matching_fields = ("ground_truth", "difficulty", "region", "corruption_type")
        if any(prediction[field] != row[field] for field in matching_fields if field in prediction):
            raise ValueError(f"{path.name}: stored metadata disagrees with index for {key}")
        if "adversarial_strategy" in prediction and prediction["adversarial_strategy"] != row["subtype"]:
            raise ValueError(f"{path.name}: stored strategy disagrees with index for {key}")

        error = prediction["prediction"] == "error"
        correct = not error and prediction["prediction"] == row["ground_truth"]
        if prediction["correct"] != correct:
            raise ValueError(f"{path.name}: stored verdict disagrees with index for {key}")
        counts[split]["attempted"] += 1
        counts[split]["errors"] += error
        counts[split]["correct"] += correct
    return counts


def main():
    meta = load_json(DATASET / "meta.json")
    if meta["dataset_version"] != "1.2.0":
        raise ValueError("Expected the FloorplanQA 1.2.0 dataset")
    rows = load_json(DATASET / "dataset_index.json")
    index = {(row["split"], row["floorplan_id"]): row for row in rows}
    if len(index) != len(rows) or len({row["image_path"] for row in rows}) != len(rows):
        raise ValueError("Dataset index contains duplicate sample keys or image paths")
    print_dataset(index, meta)

    print()
    print("| Saved run | Split | Attempted | API errors | Correct / returned | Accuracy |")
    print("| --- | --- | ---: | ---: | ---: | ---: |")
    for name in RUNS:
        counts = score_run(ROOT / "results" / name, index)
        for split in SPLITS:
            if split in counts:
                totals = counts[split]
                returned = totals["attempted"] - totals["errors"]
                correct = totals["correct"]
                accuracy = f"{correct / returned:.1%}" if returned else "—"
                print(f"| {name} | {split} | {totals['attempted']} | {totals['errors']} | "
                      f"{correct}/{returned} | {accuracy} |")


if __name__ == "__main__":
    main()
