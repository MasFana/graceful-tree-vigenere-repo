"""
End-to-end experiment for the original Graceful Tree Vigenere method.

Scope:
- Download public-domain plaintext datasets from Project Gutenberg.
- Preprocess text to A-Z only.
- Build several graceful trees.
- Compare Standard Vigenere vs original Graceful Tree Vigenere.
- Run decryption validation, randomness/statistical tests, cryptanalysis
  indicators, and runtime measurement.
- Save report-ready CSV tables and figures.

This file intentionally does not use the hybrid affine graph-walk variant.
"""

from __future__ import annotations

import csv
import hashlib
import math
import re
import time
import tracemalloc
import unicodedata
import urllib.request
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np


ROOT = Path(__file__).resolve().parent
OUT = ROOT
RAW_DIR = OUT / "dataset" / "raw"
PROCESSED_DIR = OUT / "dataset" / "processed"
RESULTS_DIR = OUT / "results"
FIG_DIR = OUT / "figures"

DATASET_SPECS = [
    {
        "id": "D1_1KB",
        "source": "Pride and Prejudice",
        "url": "https://www.gutenberg.org/files/1342/1342-0.txt",
        "size": 1024,
    },
    {
        "id": "D2_10KB",
        "source": "Pride and Prejudice",
        "url": "https://www.gutenberg.org/files/1342/1342-0.txt",
        "size": 10_240,
    },
    {
        "id": "D3_50KB",
        "source": "Moby Dick",
        "url": "https://www.gutenberg.org/files/2701/2701-0.txt",
        "size": 51_200,
    },
    {
        "id": "D4_100KB",
        "source": "Sherlock Holmes",
        "url": "https://www.gutenberg.org/files/1661/1661-0.txt",
        "size": 102_400,
    },
]

ENGLISH_FREQ = {
    "A": 0.0817, "B": 0.0149, "C": 0.0278, "D": 0.0425, "E": 0.1270,
    "F": 0.0223, "G": 0.0202, "H": 0.0609, "I": 0.0697, "J": 0.0015,
    "K": 0.0077, "L": 0.0402, "M": 0.0241, "N": 0.0675, "O": 0.0751,
    "P": 0.0193, "Q": 0.0010, "R": 0.0599, "S": 0.0633, "T": 0.0906,
    "U": 0.0276, "V": 0.0098, "W": 0.0236, "X": 0.0015, "Y": 0.0197,
    "Z": 0.0007,
}


def ensure_dirs() -> None:
    for path in [RAW_DIR, PROCESSED_DIR, RESULTS_DIR, FIG_DIR]:
        path.mkdir(parents=True, exist_ok=True)


def download_text(url: str, target: Path) -> str:
    if target.exists() and target.stat().st_size > 0:
        return target.read_text(encoding="utf-8", errors="ignore")
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 GracefulTreeVigenereResearch/1.0"},
    )
    with urllib.request.urlopen(req, timeout=45) as response:
        data = response.read()
    target.write_bytes(data)
    return data.decode("utf-8", errors="ignore")


def preprocess_text(raw: str) -> str:
    normalized = unicodedata.normalize("NFKD", raw)
    ascii_only = normalized.encode("ascii", errors="ignore").decode("ascii")
    return re.sub(r"[^A-Za-z]", "", ascii_only).upper()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def prepare_datasets() -> list[dict]:
    ensure_dirs()
    rows = []
    manifest_lines = []
    downloaded_cache: dict[str, str] = {}

    for spec in DATASET_SPECS:
        raw_name = spec["source"].lower().replace(" ", "_") + ".txt"
        raw_path = RAW_DIR / raw_name
        if spec["url"] not in downloaded_cache:
            downloaded_cache[spec["url"]] = download_text(spec["url"], raw_path)
        cleaned = preprocess_text(downloaded_cache[spec["url"]])
        size = int(spec["size"])
        if len(cleaned) < size:
            raise RuntimeError(
                f"Dataset {spec['id']} only has {len(cleaned)} cleaned chars; "
                f"need {size}."
            )
        text = cleaned[:size]
        out_path = PROCESSED_DIR / f"{spec['id']}.txt"
        out_path.write_text(text, encoding="utf-8")
        digest = sha256_text(text)
        manifest_lines.append(f"{digest}  processed/{spec['id']}.txt")
        rows.append({
            "dataset_id": spec["id"],
            "source": spec["source"],
            "url": spec["url"],
            "raw_chars": len(downloaded_cache[spec["url"]]),
            "processed_chars_available": len(cleaned),
            "final_chars": len(text),
            "sha256": digest,
            "path": str(out_path),
            "text": text,
        })

    (OUT / "dataset" / "manifest.sha256").write_text(
        "\n".join(manifest_lines) + "\n",
        encoding="utf-8",
    )
    write_csv(RESULTS_DIR / "dataset_manifest.csv", rows, exclude={"text"})
    return rows


def text_to_indices(text: str) -> list[int]:
    return [ord(c) - ord("A") for c in text if "A" <= c <= "Z"]


def indices_to_text(indices: list[int]) -> str:
    return "".join(chr((i % 26) + ord("A")) for i in indices)


def build_tree(n_nodes: int, tree_type: str) -> nx.Graph:
    if n_nodes < 1:
        raise ValueError("n_nodes must be >= 1")
    if tree_type == "star":
        tree = nx.star_graph(n_nodes - 1)
    elif tree_type == "path":
        tree = nx.path_graph(n_nodes)
    elif tree_type == "caterpillar":
        tree = nx.Graph()
        tree.add_nodes_from(range(n_nodes))
        spine_len = min(4, n_nodes)
        for i in range(spine_len - 1):
            tree.add_edge(i, i + 1)
        leaf_id = spine_len
        for spine in range(spine_len):
            for _ in range(2):
                if leaf_id < n_nodes:
                    tree.add_edge(spine, leaf_id)
                    leaf_id += 1
    elif tree_type == "balanced":
        tree = nx.Graph()
        tree.add_nodes_from(range(n_nodes))
        for child in range(1, n_nodes):
            tree.add_edge((child - 1) // 2, child)
    else:
        raise ValueError(f"Unknown tree_type: {tree_type}")
    if not nx.is_tree(tree):
        raise ValueError(f"{tree_type} did not produce a valid tree")
    return nx.convert_node_labels_to_integers(tree, ordering="sorted")


def graceful_labeling(tree: nx.Graph) -> dict[int, int]:
    if not nx.is_tree(tree):
        raise ValueError("Graceful labeling requires a tree")
    m = tree.number_of_edges()
    nodes = sorted(tree.nodes(), key=lambda v: (-tree.degree(v), v))
    label: dict[int, int] = {}
    used_vertices: set[int] = set()
    used_edges: set[int] = set()

    def backtrack(idx: int) -> bool:
        if idx == len(nodes):
            return verify_graceful(tree, label)[0]
        node = nodes[idx]
        candidates = list(range(m + 1))
        if idx == 0:
            candidates = [0, m] + [x for x in candidates if x not in (0, m)]
        for value in candidates:
            if value in used_vertices:
                continue
            new_edges = []
            conflict = False
            for nbr in sorted(tree.neighbors(node)):
                if nbr in label:
                    edge_label = abs(value - label[nbr])
                    if (
                        edge_label == 0
                        or edge_label in used_edges
                        or edge_label in new_edges
                    ):
                        conflict = True
                        break
                    new_edges.append(edge_label)
            if conflict:
                continue
            label[node] = value
            used_vertices.add(value)
            used_edges.update(new_edges)
            if backtrack(idx + 1):
                return True
            del label[node]
            used_vertices.remove(value)
            for edge_label in new_edges:
                used_edges.remove(edge_label)
        return False

    if not backtrack(0):
        raise RuntimeError("No graceful labeling found for this tree")
    return dict(label)


def verify_graceful(tree: nx.Graph, label: dict[int, int]) -> tuple[bool, list[int]]:
    m = tree.number_of_edges()
    edge_labels = [abs(label[u] - label[v]) for u, v in tree.edges()]
    valid = (
        len(label) == tree.number_of_nodes()
        and len(set(label.values())) == len(label)
        and all(0 <= value <= m for value in label.values())
        and set(edge_labels) == set(range(1, m + 1))
    )
    return valid, edge_labels


def preorder_traversal(tree: nx.Graph, root: int | None = None) -> list[int]:
    if root is None:
        root = max(tree.nodes(), key=lambda v: (tree.degree(v), -v))
    stack = [root]
    visited = set()
    order = []
    while stack:
        node = stack.pop()
        if node in visited:
            continue
        visited.add(node)
        order.append(node)
        children = sorted(
            [nbr for nbr in tree.neighbors(node) if nbr not in visited],
            reverse=True,
        )
        stack.extend(children)
    return order


class StandardVigenere:
    def __init__(self, key: str):
        self.name = f"Vigenere-{len(key)}"
        self.key_text = "".join(c for c in key.upper() if c.isalpha())
        if not self.key_text:
            raise ValueError("key must contain at least one alphabetic char")
        self.key_base = text_to_indices(self.key_text)

    def get_key(self, length: int) -> list[int]:
        return [self.key_base[i % len(self.key_base)] for i in range(length)]

    def encrypt(self, plaintext: str) -> tuple[str, list[int]]:
        p = text_to_indices(plaintext)
        key = self.get_key(len(p))
        return indices_to_text([(a + b) % 26 for a, b in zip(p, key)]), key

    def decrypt(self, ciphertext: str) -> str:
        c = text_to_indices(ciphertext)
        key = self.get_key(len(c))
        return indices_to_text([(a - b + 26) % 26 for a, b in zip(c, key)])


class GracefulTreeVigenere:
    def __init__(self, tree: nx.Graph, label: dict[int, int], config_id: str):
        self.name = f"GT-{config_id}"
        self.tree = tree
        self.label = label
        self.sequence = preorder_traversal(tree)
        self.key_base = [label[node] % 26 for node in self.sequence]

    def get_key(self, length: int) -> list[int]:
        return [self.key_base[i % len(self.key_base)] for i in range(length)]

    def encrypt(self, plaintext: str) -> tuple[str, list[int]]:
        p = text_to_indices(plaintext)
        key = self.get_key(len(p))
        return indices_to_text([(a + b) % 26 for a, b in zip(p, key)]), key

    def decrypt(self, ciphertext: str) -> str:
        c = text_to_indices(ciphertext)
        key = self.get_key(len(c))
        return indices_to_text([(a - b + 26) % 26 for a, b in zip(c, key)])


def shannon_entropy(text: str) -> float:
    n = len(text)
    freq = Counter(text)
    if n == 0:
        return 0.0
    return -sum((count / n) * math.log2(count / n) for count in freq.values())


def index_of_coincidence(text: str) -> float:
    n = len(text)
    if n <= 1:
        return 0.0
    freq = Counter(text)
    return sum(f * (f - 1) for f in freq.values()) / (n * (n - 1))


def chi_square_uniformity(text: str) -> tuple[float, bool]:
    n = len(text)
    if n == 0:
        return 0.0, False
    expected = n / 26
    freq = Counter(text)
    chi2 = sum((freq.get(c, 0) - expected) ** 2 / expected
               for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    return chi2, chi2 < 37.652


def chi_square_english(text: str) -> float:
    n = len(text)
    if n == 0:
        return 0.0
    freq = Counter(text)
    return sum(
        (freq.get(c, 0) - ENGLISH_FREQ[c] * n) ** 2 / (ENGLISH_FREQ[c] * n)
        for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        if ENGLISH_FREQ[c] > 0
    )


def serial_correlation(text: str, lag: int = 1) -> float:
    values = np.array(text_to_indices(text), dtype=float)
    if len(values) <= lag:
        return 0.0
    a = values[:-lag]
    b = values[lag:]
    if np.std(a) == 0 or np.std(b) == 0:
        return 1.0
    return float(np.corrcoef(a, b)[0, 1])


def autocorrelation_peak(text: str, max_lag: int = 128) -> tuple[int, float]:
    if len(text) < 2:
        return 0, 0.0
    best_lag, best_rate = 1, 0.0
    for lag in range(1, min(max_lag, len(text) - 1) + 1):
        pairs = len(text) - lag
        rate = sum(1 for i in range(pairs) if text[i] == text[i + lag]) / pairs
        if rate > best_rate:
            best_lag, best_rate = lag, rate
    return best_lag, best_rate


def kasiski_repetitions(text: str, min_len: int = 3, max_len: int = 5) -> dict:
    repetitions = 0
    all_gaps = []
    repeated_ngrams = []
    for size in range(min_len, max_len + 1):
        positions: dict[str, list[int]] = {}
        for i in range(len(text) - size + 1):
            positions.setdefault(text[i:i + size], []).append(i)
        for ngram, pos in positions.items():
            if len(pos) > 1:
                repetitions += 1
                repeated_ngrams.append(ngram)
                all_gaps.extend(pos[i + 1] - pos[i] for i in range(len(pos) - 1))
    gcd_value = 0
    for gap in all_gaps:
        gcd_value = gap if gcd_value == 0 else math.gcd(gcd_value, gap)
    return {
        "repeated_ngrams": repetitions,
        "gap_count": len(all_gaps),
        "gap_gcd": gcd_value,
        "sample": ",".join(repeated_ngrams[:5]),
    }


def key_period_leakage(key: list[int], max_period: int = 128) -> tuple[int, float]:
    if len(key) < 2:
        return 0, 0.0
    best_period, best_rate = 1, 0.0
    for period in range(1, min(max_period, len(key) - 1) + 1):
        pairs = len(key) - period
        rate = sum(1 for i in range(pairs) if key[i] == key[i + period]) / pairs
        if rate > best_rate:
            best_period, best_rate = period, rate
    return best_period, best_rate


def bit_balance_deviation(text: str) -> float:
    values = text_to_indices(text)
    if not values:
        return 0.0
    ones = 0
    total = 0
    for value in values:
        for shift in range(5):
            ones += (value >> shift) & 1
            total += 1
    return abs((ones / total) - 0.5)


def avalanche_metrics(method, plaintext: str, base_cipher: str,
                      max_positions: int = 64) -> tuple[float, float]:
    if not plaintext:
        return 0.0, 0.0
    positions = np.linspace(
        0,
        len(plaintext) - 1,
        num=min(max_positions, len(plaintext)),
        dtype=int,
    )
    ratios = []
    spans = []
    for pos in positions:
        chars = list(plaintext)
        chars[pos] = chr(((ord(chars[pos]) - ord("A") + 1) % 26) + ord("A"))
        mutated_cipher, _ = method.encrypt("".join(chars))
        diffs = [
            i for i, (a, b) in enumerate(zip(base_cipher, mutated_cipher))
            if a != b
        ]
        ratios.append(len(diffs) / len(base_cipher))
        spans.append(max(diffs) - min(diffs) + 1 if diffs else 0)
    return float(np.mean(ratios)), float(np.mean(spans))


def runtime_ms(method, plaintext: str, repeat: int = 30) -> tuple[float, float]:
    enc_times = []
    dec_times = []
    cipher = ""
    for _ in range(repeat):
        t0 = time.perf_counter()
        cipher, _ = method.encrypt(plaintext)
        enc_times.append((time.perf_counter() - t0) * 1000)
        t0 = time.perf_counter()
        method.decrypt(cipher)
        dec_times.append((time.perf_counter() - t0) * 1000)
    return float(np.mean(enc_times)), float(np.mean(dec_times))


def memory_kib(method, plaintext: str) -> tuple[float, float]:
    """Measure peak Python allocations during one encrypt and decrypt call."""
    tracemalloc.start()
    cipher, _ = method.encrypt(plaintext)
    _, enc_peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    tracemalloc.start()
    method.decrypt(cipher)
    _, dec_peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return enc_peak / 1024, dec_peak / 1024


def recover_key_from_known_plaintext(plaintext: str, ciphertext: str) -> list[int]:
    p = text_to_indices(plaintext)
    c = text_to_indices(ciphertext)
    return [(b - a + 26) % 26 for a, b in zip(p, c)]


def chosen_plaintext_leakage(method) -> dict:
    period = len(method.key_base)
    sample_len = period * 3
    chosen = {
        "A": "A" * sample_len,
        "B": "B" * sample_len,
        "C": "C" * sample_len,
    }
    expected_key = method.get_key(sample_len)
    outputs = {}
    recovery_rates = []

    for label, plaintext in chosen.items():
        cipher, _ = method.encrypt(plaintext)
        recovered_key = recover_key_from_known_plaintext(plaintext, cipher)
        match_rate = sum(
            1 for a, b in zip(recovered_key, expected_key) if a == b
        ) / sample_len
        recovery_rates.append(match_rate)
        outputs[f"chosen_{label}_cipher_prefix"] = cipher[:60]
        outputs[f"chosen_{label}_key_recovery_rate"] = match_rate

    return {
        "method": method.name,
        "key_period": period,
        "key_base": method.key_base,
        "sample_length": sample_len,
        "known_plaintext_key_recovery_rate": float(np.mean(recovery_rates)),
        "chosen_plaintext_leaks_key": all(rate == 1.0 for rate in recovery_rates),
        **outputs,
    }


@dataclass
class TreeConfig:
    config_id: str
    tree_type: str
    n_nodes: int


TREE_CONFIGS = [
    TreeConfig("S5", "star", 5),
    TreeConfig("P6", "path", 6),
    TreeConfig("C10", "caterpillar", 10),
    TreeConfig("B15", "balanced", 15),
]


def write_csv(path: Path, rows: list[dict], exclude: set[str] | None = None) -> None:
    exclude = exclude or set()
    if not rows:
        return
    fieldnames = [key for key in rows[0].keys() if key not in exclude]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row[key] for key in fieldnames})


def build_methods() -> tuple[list[dict], list[object]]:
    tree_rows = []
    methods: list[object] = [
        StandardVigenere("UNEJ"),
        StandardVigenere("KRIPTOGRAFI"),
    ]
    for cfg in TREE_CONFIGS:
        tree = build_tree(cfg.n_nodes, cfg.tree_type)
        label = graceful_labeling(tree)
        valid, edge_labels = verify_graceful(tree, label)
        traversal = preorder_traversal(tree)
        tree_rows.append({
            "config_id": cfg.config_id,
            "tree_type": cfg.tree_type,
            "n_nodes": cfg.n_nodes,
            "n_edges": tree.number_of_edges(),
            "graceful_valid": valid,
            "labels": dict(sorted(label.items())),
            "edge_labels_sorted": sorted(edge_labels),
            "preorder": traversal,
            "key_base": [label[node] % 26 for node in traversal],
        })
        methods.append(GracefulTreeVigenere(tree, label, cfg.config_id))
    write_csv(RESULTS_DIR / "tree_configurations.csv", tree_rows)
    return tree_rows, methods


def evaluate_dataset(methods: list[object], dataset: dict) -> list[dict]:
    plaintext = dataset["text"]
    rows = []
    baseline_entropy = shannon_entropy(plaintext)
    baseline_ic = index_of_coincidence(plaintext)
    baseline_chi_english = chi_square_english(plaintext)
    for method in methods:
        cipher, key = method.encrypt(plaintext)
        recovered = method.decrypt(cipher)
        enc_ms, dec_ms = runtime_ms(method, plaintext)
        enc_mem_kib, dec_mem_kib = memory_kib(method, plaintext)
        chi2, chi_pass = chi_square_uniformity(cipher)
        ac_lag, ac_peak = autocorrelation_peak(cipher)
        period, period_rate = key_period_leakage(key)
        kasiski = kasiski_repetitions(cipher)
        avalanche_ratio, avalanche_span = avalanche_metrics(method, plaintext, cipher)
        rows.append({
            "dataset_id": dataset["dataset_id"],
            "source": dataset["source"],
            "text_length": len(plaintext),
            "method": method.name,
            "decrypt_ok": recovered == plaintext,
            "plaintext_entropy": baseline_entropy,
            "plaintext_ic": baseline_ic,
            "plaintext_chi2_english": baseline_chi_english,
            "cipher_entropy": shannon_entropy(cipher),
            "cipher_ic": index_of_coincidence(cipher),
            "chi2_uniform": chi2,
            "chi2_uniform_pass_005": chi_pass,
            "chi2_english": chi_square_english(cipher),
            "serial_corr_lag1": serial_correlation(cipher, lag=1),
            "autocorr_peak_lag": ac_lag,
            "autocorr_peak_rate": ac_peak,
            "key_period_guess": period,
            "key_period_match_rate": period_rate,
            "kasiski_repeated_ngrams": kasiski["repeated_ngrams"],
            "kasiski_gap_count": kasiski["gap_count"],
            "kasiski_gap_gcd": kasiski["gap_gcd"],
            "bit_balance_deviation": bit_balance_deviation(cipher),
            "avalanche_changed_ratio": avalanche_ratio,
            "avalanche_propagation_span": avalanche_span,
            "encrypt_ms_mean": enc_ms,
            "decrypt_ms_mean": dec_ms,
            "encrypt_peak_memory_kib": enc_mem_kib,
            "decrypt_peak_memory_kib": dec_mem_kib,
        })
    return rows


def plot_entropy_ic(rows: list[dict]) -> None:
    d4 = [row for row in rows if row["dataset_id"] == "D4_100KB"]
    methods = [row["method"] for row in d4]
    entropy = [row["cipher_entropy"] for row in d4]
    ic = [row["cipher_ic"] for row in d4]
    x = np.arange(len(methods))

    fig, axes = plt.subplots(1, 2, figsize=(13, 5), facecolor="white")
    axes[0].bar(x, entropy, color="#5B8DEF")
    axes[0].axhline(math.log2(26), color="#2E7D32", linestyle="--", linewidth=1)
    axes[0].set_title("Ciphertext Entropy (D4 100KB)")
    axes[0].set_ylabel("bits/char")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(methods, rotation=30, ha="right")
    axes[0].grid(axis="y", alpha=0.25)

    axes[1].bar(x, ic, color="#F2994A")
    axes[1].axhline(1 / 26, color="#2E7D32", linestyle="--", linewidth=1)
    axes[1].set_title("Index of Coincidence (D4 100KB)")
    axes[1].set_ylabel("IC")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(methods, rotation=30, ha="right")
    axes[1].grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "entropy_ic_d4.png", dpi=160)
    plt.close(fig)


def plot_tree_configurations() -> None:
    fig, axes = plt.subplots(2, 2, figsize=(12, 9), facecolor="white")
    axes = axes.ravel()

    for ax, cfg in zip(axes, TREE_CONFIGS):
        tree = build_tree(cfg.n_nodes, cfg.tree_type)
        label = graceful_labeling(tree)
        traversal = preorder_traversal(tree)
        if cfg.tree_type == "path":
            pos = {node: (idx, 0) for idx, node in enumerate(sorted(tree.nodes()))}
        elif cfg.tree_type == "star":
            pos = nx.spring_layout(tree, seed=11)
        else:
            pos = nx.spring_layout(tree, seed=7, k=1.4)

        edge_labels = {
            (u, v): abs(label[u] - label[v])
            for u, v in tree.edges()
        }
        traversal_rank = {node: i + 1 for i, node in enumerate(traversal)}
        node_colors = [traversal_rank[node] for node in tree.nodes()]

        nx.draw_networkx_edges(tree, pos, ax=ax, width=1.6, edge_color="#9AA4B2")
        nx.draw_networkx_nodes(
            tree,
            pos,
            ax=ax,
            node_color=node_colors,
            cmap="viridis",
            node_size=850,
            edgecolors="#263238",
            linewidths=1,
        )
        nx.draw_networkx_labels(
            tree,
            pos,
            ax=ax,
            labels={node: f"v{node}\nf={label[node]}" for node in tree.nodes()},
            font_size=8,
            font_weight="bold",
            font_color="white",
        )
        nx.draw_networkx_edge_labels(
            tree,
            pos,
            ax=ax,
            edge_labels=edge_labels,
            font_size=7,
            bbox={"boxstyle": "round,pad=0.15", "fc": "white", "ec": "#CBD5E1"},
        )
        ax.set_title(
            f"{cfg.config_id}: {cfg.tree_type}, n={cfg.n_nodes}\n"
            f"preorder={traversal}",
            fontsize=10,
            fontweight="bold",
        )
        ax.axis("off")

    fig.suptitle("Graceful Tree Configurations and Preorder Traversal", fontsize=14)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "tree_configurations.png", dpi=170)
    plt.close(fig)


def plot_metric_heatmaps(rows: list[dict]) -> None:
    methods = ["Vigenere-4", "Vigenere-11", "GT-S5", "GT-P6", "GT-C10", "GT-B15"]
    datasets = ["D1_1KB", "D2_10KB", "D3_50KB", "D4_100KB"]
    metric_specs = [
        ("cipher_entropy", "Entropy", "viridis", ".4f"),
        ("cipher_ic", "Index of Coincidence", "magma_r", ".5f"),
        ("chi2_uniform", "Chi-square Uniform", "YlOrRd", ".0f"),
        ("encrypt_ms_mean", "Encryption Runtime (ms)", "Blues", ".2f"),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(15, 10), facecolor="white")
    axes = axes.ravel()

    for ax, (metric, title, cmap, fmt) in zip(axes, metric_specs):
        data = np.array([
            [
                float(next(
                    row for row in rows
                    if row["method"] == method and row["dataset_id"] == dataset
                )[metric])
                for dataset in datasets
            ]
            for method in methods
        ])
        im = ax.imshow(data, aspect="auto", cmap=cmap)
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_xticks(np.arange(len(datasets)))
        ax.set_xticklabels(datasets, rotation=25, ha="right")
        ax.set_yticks(np.arange(len(methods)))
        ax.set_yticklabels(methods)
        for i in range(len(methods)):
            for j in range(len(datasets)):
                ax.text(j, i, format(data[i, j], fmt),
                        ha="center", va="center", fontsize=8,
                        color="white" if data[i, j] > data.mean() else "black")
        fig.colorbar(im, ax=ax, shrink=0.78)

    fig.suptitle("End-to-End Metric Heatmaps Across Datasets", fontsize=14)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "metric_heatmaps.png", dpi=170)
    plt.close(fig)


def plot_period_leakage(rows: list[dict]) -> None:
    d4 = [row for row in rows if row["dataset_id"] == "D4_100KB"]
    methods = [row["method"] for row in d4]
    leakage = [row["key_period_match_rate"] for row in d4]
    autocorr = [row["autocorr_peak_rate"] for row in d4]
    x = np.arange(len(methods))
    width = 0.38

    fig, ax = plt.subplots(figsize=(11, 5), facecolor="white")
    ax.bar(x - width / 2, leakage, width, label="Key period match")
    ax.bar(x + width / 2, autocorr, width, label="Cipher autocorr peak")
    ax.set_title("Period Leakage Indicators (D4 100KB)")
    ax.set_ylabel("match rate")
    ax.set_ylim(0, 1.05)
    ax.set_xticks(x)
    ax.set_xticklabels(methods, rotation=30, ha="right")
    ax.legend()
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "period_leakage_d4.png", dpi=160)
    plt.close(fig)


def plot_cryptanalysis_indicators(rows: list[dict]) -> None:
    d4 = [row for row in rows if row["dataset_id"] == "D4_100KB"]
    methods = [row["method"] for row in d4]
    x = np.arange(len(methods))

    fig, axes = plt.subplots(2, 2, figsize=(14, 9), facecolor="white")

    axes[0, 0].bar(x, [row["kasiski_repeated_ngrams"] for row in d4],
                   color="#EF4444")
    axes[0, 0].set_title("Kasiski Repeated N-grams")
    axes[0, 0].set_ylabel("count")

    axes[0, 1].bar(x, [row["key_period_match_rate"] for row in d4],
                   color="#8B5CF6")
    axes[0, 1].set_title("Key Period Match Rate")
    axes[0, 1].set_ylim(0, 1.05)

    axes[1, 0].bar(x, [row["autocorr_peak_rate"] for row in d4],
                   color="#F59E0B")
    axes[1, 0].set_title("Cipher Autocorrelation Peak")
    axes[1, 0].set_ylim(0, 0.08)

    axes[1, 1].bar(x, [row["avalanche_propagation_span"] for row in d4],
                   color="#10B981")
    axes[1, 1].set_title("Avalanche Propagation Span")
    axes[1, 1].set_ylim(0, 3)

    for ax in axes.ravel():
        ax.set_xticks(x)
        ax.set_xticklabels(methods, rotation=30, ha="right")
        ax.grid(axis="y", alpha=0.25)

    fig.suptitle("Cryptanalysis Indicators on D4 100KB", fontsize=14)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "cryptanalysis_indicators_d4.png", dpi=170)
    plt.close(fig)


def plot_runtime(rows: list[dict]) -> None:
    methods = sorted({row["method"] for row in rows})
    fig, ax = plt.subplots(figsize=(11, 5), facecolor="white")
    for method in methods:
        subset = sorted(
            [row for row in rows if row["method"] == method],
            key=lambda row: row["text_length"],
        )
        ax.plot(
            [row["text_length"] for row in subset],
            [row["encrypt_ms_mean"] for row in subset],
            marker="o",
            label=method,
        )
    ax.set_title("Encryption Runtime Scaling")
    ax.set_xlabel("plaintext length")
    ax.set_ylabel("mean encryption time (ms)")
    ax.set_xscale("log")
    ax.grid(alpha=0.25)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "runtime_scaling.png", dpi=160)
    plt.close(fig)


def plot_resource_usage(rows: list[dict]) -> None:
    d4 = [row for row in rows if row["dataset_id"] == "D4_100KB"]
    methods = [row["method"] for row in d4]
    x = np.arange(len(methods))
    width = 0.36

    fig, axes = plt.subplots(1, 2, figsize=(14, 5), facecolor="white")
    axes[0].bar(x, [row["encrypt_ms_mean"] for row in d4], color="#2563EB")
    axes[0].set_title("Encryption Time (D4 100KB)")
    axes[0].set_ylabel("mean time (ms)")

    axes[1].bar(
        x - width / 2,
        [row["encrypt_peak_memory_kib"] for row in d4],
        width,
        label="encrypt",
        color="#059669",
    )
    axes[1].bar(
        x + width / 2,
        [row["decrypt_peak_memory_kib"] for row in d4],
        width,
        label="decrypt",
        color="#D97706",
    )
    axes[1].set_title("Peak Python Memory (D4 100KB)")
    axes[1].set_ylabel("KiB")
    axes[1].legend()

    for ax in axes:
        ax.set_xticks(x)
        ax.set_xticklabels(methods, rotation=30, ha="right")
        ax.grid(axis="y", alpha=0.25)

    fig.suptitle("Resource Usage Indicators", fontsize=14)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "resource_usage_d4.png", dpi=160)
    plt.close(fig)


def run_pipeline() -> None:
    ensure_dirs()
    print("[1/5] Downloading and preprocessing datasets...")
    datasets = prepare_datasets()
    print(f"      Prepared {len(datasets)} datasets in {PROCESSED_DIR}")

    print("[2/5] Building graceful tree configurations...")
    tree_rows, methods = build_methods()
    for row in tree_rows:
        print(
            f"      {row['config_id']}: {row['tree_type']} "
            f"n={row['n_nodes']} valid={row['graceful_valid']}"
        )

    print("[3/5] Running encryption, validation, cryptanalysis, runtime, and memory tests...")
    all_rows = []
    for dataset in datasets:
        print(f"      Evaluating {dataset['dataset_id']} ({dataset['final_chars']} chars)")
        all_rows.extend(evaluate_dataset(methods, dataset))

    leakage_rows = [chosen_plaintext_leakage(method) for method in methods]

    print("[4/5] Saving tables...")
    write_csv(RESULTS_DIR / "evaluation_results.csv", all_rows)
    write_csv(RESULTS_DIR / "chosen_plaintext_leakage.csv", leakage_rows)

    summary_rows = [
        row for row in all_rows
        if row["dataset_id"] == "D4_100KB"
    ]
    write_csv(RESULTS_DIR / "summary_d4_100kb.csv", summary_rows)

    print("[5/5] Generating figures...")
    plot_tree_configurations()
    plot_metric_heatmaps(all_rows)
    plot_entropy_ic(all_rows)
    plot_period_leakage(all_rows)
    plot_cryptanalysis_indicators(all_rows)
    plot_runtime(all_rows)
    plot_resource_usage(all_rows)

    print("\nDone.")
    print(f"Outputs: {OUT}")
    print(f"Main results: {RESULTS_DIR / 'evaluation_results.csv'}")
    print(f"Chosen-plaintext leakage: {RESULTS_DIR / 'chosen_plaintext_leakage.csv'}")
    print(f"Summary: {RESULTS_DIR / 'summary_d4_100kb.csv'}")


if __name__ == "__main__":
    run_pipeline()
