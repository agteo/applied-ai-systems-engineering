"""Optional CPU run. Only the three action-token output rows receive a LoRA update."""

import argparse
import hashlib
import json
import platform
import resource
import sys
from pathlib import Path
from time import perf_counter, process_time

import torch
import transformers
from safetensors.torch import load_file, save_file
from transformers import AutoModelForCausalLM, AutoTokenizer

from .data import LABELS, dataset, decision, export, metrics, prompt, retrieve

MODEL = "HuggingFaceTB/SmolLM2-135M-Instruct"
REVISION = "12fd25f77366fa6b3b4b768ec3050bf629380bac"
CONTROLS = [
    ("Which is a fruit? A apple B chair C road", 0),
    ("Which is blue on a clear day? A grass B sky C coal", 1),
    ("Which number is largest? A 1 B 2 C 9", 2),
    ("Which animal barks? A dog B cat C fish", 0),
    ("Two plus two? A 1 B 4 C 5", 1),
    ("Which is a day? A green B cold C Monday", 2),
]


def fit(train, dev, head, path):
    x, y = train
    dx, dy = dev
    a = torch.nn.Parameter(torch.randn(2, head.size(1)) * 0.01)
    b = torch.nn.Parameter(torch.zeros(3, 2))
    optimizer = torch.optim.AdamW([a, b], lr=0.01)
    history = []
    best = float("inf")
    for step in range(1, 101):
        optimizer.zero_grad()
        loss = torch.nn.functional.cross_entropy(x @ (head + b @ a).T, y)
        loss.backward()
        optimizer.step()
        with torch.no_grad():
            dev_loss = torch.nn.functional.cross_entropy(
                dx @ (head + b @ a).T, dy
            ).item()
            history.append([step, loss.item(), dev_loss])
            if dev_loss < best:
                save_file({"A": a, "B": b}, str(path), metadata={"revision": REVISION})
                best = dev_loss
    adapter = load_file(str(path))
    return head + adapter["B"] @ adapter["A"], history


def run(out, local):
    start = perf_counter()
    cpu_start = process_time()
    out.mkdir(parents=True, exist_ok=False)
    torch.manual_seed(42)
    torch.set_num_threads(4)
    splits = dataset()
    manifest = export(splits, out)
    if local:
        digest = hashlib.sha256()
        with (local / "model.safetensors").open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                digest.update(chunk)
        if (
            digest.hexdigest()
            != "5af571cbf074e6d21a03528d2330792e532ca608f24ac70a143f6b369968ab8c"
        ):
            raise ValueError("unexpected model weights")
    source = local or MODEL
    tokenizer = AutoTokenizer.from_pretrained(source, revision=REVISION)
    model = AutoModelForCausalLM.from_pretrained(
        source, revision=REVISION, use_safetensors=True
    ).eval()
    model.requires_grad_(False)
    tokens = [
        tokenizer.encode(" " + letter, add_special_tokens=False) for letter in "ABC"
    ]
    if any(len(t) != 1 for t in tokens):
        raise ValueError("need single decision tokens")
    base = model.lm_head.weight[[t[0] for t in tokens]].clone()

    def encode(text):
        ids = tokenizer.apply_chat_template(
            [{"role": "user", "content": text}],
            add_generation_prompt=True,
            return_tensors="pt",
        )
        ids = torch.cat(
            [
                ids,
                torch.tensor([tokenizer.encode("Answer:", add_special_tokens=False)]),
            ],
            1,
        )
        return model.model(ids, use_cache=False).last_hidden_state[0, -1], ids.numel()

    def features(rows):
        return (
            torch.stack([encode(prompt(r["facts"]))[0] for r in rows]),
            torch.tensor([LABELS.index(r["trace"]["answer"]) for r in rows]),
        )

    feature_start = perf_counter()
    train, dev = features(splits["train"]), features(splits["dev"])
    path = out / "adapter.safetensors"
    before = perf_counter()
    adapted, log = fit(train, dev, base, path)
    fit_seconds = perf_counter() - before
    report = {
        "model": MODEL,
        "revision": REVISION,
        "manifest": manifest,
        "python": platform.python_version(),
        "hardware": platform.machine(),
        "system": platform.system(),
        "torch": torch.__version__,
        "transformers": transformers.__version__,
        "feature_seconds": before - feature_start,
        "fit_seconds": fit_seconds,
        "seed": 42,
        "rank": 2,
        "lr": 0.01,
        "threads": torch.get_num_threads(),
        "precision": str(base.dtype),
        "trainable_parameters": 2 * (base.size(1) + 3),
        "setup_and_train_cpu_seconds": process_time() - cpu_start,
        "adapter_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "best_step": min(log, key=lambda row: row[2])[0],
        "external_api_usd": 0,
    }
    (out / "loss.json").write_text(json.dumps(log))
    controls = torch.stack([encode(q)[0] for q, _ in CONTROLS])
    expected = torch.tensor([a for _, a in CONTROLS])
    old = (controls @ base.T).argmax(1)
    for method in ("prompt", "retrieval", "lora"):
        head = adapted if method == "lora" else base
        current = (controls @ head.T).argmax(1)
        scores = report[method] = {
            "controls": ["ABC"[i] for i in current.tolist()],
            "controls_correct": int((current == expected).sum()),
            "controls_lost": int(((old == expected) & (current != expected)).sum()),
        }
        for name in ("test", "challenge"):
            rows = splits[name]
            predictions = []
            tokens_used = 0
            before = perf_counter()
            for row in rows:
                facts = row["facts"]
                examples = (
                    retrieve(facts, splits["train"]) if method == "retrieval" else ()
                )
                hidden, n = encode(prompt(facts, examples))
                tokens_used += n
                predictions.append(LABELS[int((head @ hidden).argmax())])
            elapsed = perf_counter() - before
            scores[name] = dict(
                metrics(rows, predictions),
                predictions=predictions,
                mean_ms=1000 * elapsed / len(rows),
                input_tokens=tokens_used,
            )
    report["decision"] = decision(report)
    report["total_cpu_seconds"] = process_time() - cpu_start
    report["wall_seconds"] = perf_counter() - start
    report["peak_rss_mib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (
        1048576 if sys.platform == "darwin" else 1024
    )
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(out / "report.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--local", type=Path, help="Offline snapshot of pinned model")
    args = parser.parse_args()
    run(args.out, args.local)
