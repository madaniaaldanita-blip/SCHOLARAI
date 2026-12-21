"""
Membuat 3 grafik visualisasi hasil evaluasi 4 metode SCHOLARAI untuk Bab IV & dokumentasi Madania.
Membaca hasil eksak dari evaluation/evaluation_results.json.
"""

import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

EVAL_DIR = Path(__file__).resolve().parent
RESULTS_JSON = EVAL_DIR / "evaluation_results.json"
CHARTS_DIR = EVAL_DIR / "charts"

plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial"]
plt.rcParams["axes.edgecolor"] = "#CBD5E1"
plt.rcParams["axes.linewidth"] = 0.9


def main():
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    with open(RESULTS_JSON, encoding="utf-8") as f:
        data = json.load(f)

    methods = data["methods"]
    short_names = [
        "Rule-Based\nFiltering Only",
        "TF-IDF Cosine\nOnly",
        "Hybrid 1\n(Filtering-First)",
        "Hybrid 2\n(Cosine-First)",
    ]
    colors = ["#64748B", "#DC2626", "#0B2E5B", "#0284C7"]

    # --- CHART 1: Klasifikasi & Ranking Metrics ---
    fig, ax = plt.subplots(figsize=(11.5, 5.8), dpi=200)
    metric_keys = [
        ("accuracy_pct", "Accuracy"),
        ("precision_pct", "Precision"),
        ("recall_pct", "Recall"),
        ("f1_score_pct", "F1-Score"),
        ("precision_at_3_pct", "Precision@3"),
        ("recall_at_3_pct", "Recall@3"),
    ]
    x = np.arange(len(metric_keys))
    width = 0.19

    for idx, m in enumerate(methods):
        vals = [m[k] for k, _ in metric_keys]
        offset = (idx - 1.5) * width
        bars = ax.bar(x + offset, vals, width, label=short_names[idx].replace("\n", " "), color=colors[idx], zorder=3)
        for b in bars:
            h = b.get_height()
            ax.text(
                b.get_x() + b.get_width() / 2.0,
                h + 1.1,
                f"{h:.1f}",
                ha="center",
                va="bottom",
                fontsize=7.3,
                fontweight="bold" if idx == 2 else "normal",
                color="#0F172A",
            )

    ax.set_ylim(0, 114)
    ax.set_ylabel("Nilai Metrik (%)", fontsize=10.5, fontweight="bold", color="#0F172A")
    ax.set_title(
        "Perbandingan Kinerja Klasifikasi & Peringkat Top-3 pada 4 Metode Rekomendasi\n(Dataset Uji Terkontrol: 40 Profil x 12 Beasiswa = 480 Pasangan)",
        fontsize=12,
        fontweight="bold",
        color="#0B2E5B",
        pad=14,
    )
    ax.set_xticks(x)
    ax.set_xticklabels([lbl for _, lbl in metric_keys], fontsize=10, fontweight="bold", color="#1E293B")
    ax.grid(axis="y", linestyle="--", alpha=0.45, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.10), ncol=4, frameon=False, fontsize=9)
    plt.tight_layout()
    c1 = CHARTS_DIR / "chart_01_perbandingan_metrik.png"
    plt.savefig(c1, dpi=200, bbox_inches="tight")
    plt.close()

    # --- CHART 2: 2x2 Confusion Matrix ---
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 8.2), dpi=200)
    titles = [
        f"1. Rule-Based Filtering Only\n(Acc={methods[0]['accuracy_pct']:.2f}%, F1={methods[0]['f1_score_pct']:.2f}%)",
        f"2. TF-IDF Cosine Similarity Only\n(Acc={methods[1]['accuracy_pct']:.2f}%, F1={methods[1]['f1_score_pct']:.2f}%)",
        f"3. Hybrid 1: Filtering-First 60:40 [Utama]\n(Acc={methods[2]['accuracy_pct']:.2f}%, F1={methods[2]['f1_score_pct']:.2f}%)",
        f"4. Hybrid 2: Cosine-First 40:60\n(Acc={methods[3]['accuracy_pct']:.2f}%, F1={methods[3]['f1_score_pct']:.2f}%)",
    ]
    cmaps = ["Blues", "Reds", "GnBu", "PuBu"]

    for idx, ax in enumerate(axes.flat):
        m = methods[idx]
        cm = np.array([[m["TP"], m["FN"]], [m["FP"], m["TN"]]])
        labels_cm = np.array([
            [f"TP\n{m['TP']}", f"FN\n{m['FN']}"],
            [f"FP\n{m['FP']}", f"TN\n{m['TN']}"],
        ])
        ax.imshow(cm, cmap=cmaps[idx], vmin=0, vmax=410)
        for r in range(2):
            for c in range(2):
                val = cm[r, c]
                txt_color = "white" if val > 220 else "#0F172A"
                ax.text(c, r, labels_cm[r, c], ha="center", va="center", fontsize=12, fontweight="bold", color=txt_color)
        ax.set_xticks([0, 1])
        ax.set_yticks([0, 1])
        ax.set_xticklabels(["Prediksi: Layak", "Prediksi: Tidak"], fontsize=9.5)
        ax.set_yticklabels(["Aktual: Layak", "Aktual: Tidak"], fontsize=9.5)
        ax.set_title(titles[idx], fontsize=10.5, fontweight="bold", color="#0B2E5B" if idx == 2 else "#1E293B", pad=10)

    fig.suptitle(
        "Confusion Matrix 4 Metode Evaluasi SCHOLARAI (Total 480 Pasangan Uji)",
        fontsize=13,
        fontweight="bold",
        color="#0B2E5B",
        y=0.99,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    c2 = CHARTS_DIR / "chart_02_confusion_matrix_4_metode.png"
    plt.savefig(c2, dpi=200, bbox_inches="tight")
    plt.close()

    # --- CHART 3: MAE/RMSE (Error) & Latency ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.0, 4.9), dpi=200)

    x_m = np.arange(len(methods))
    w2 = 0.34
    mae_vals = [m["mae_100"] for m in methods]
    rmse_vals = [m["rmse_100"] for m in methods]

    b1 = ax1.bar(x_m - w2 / 2, mae_vals, w2, label="MAE (skala 0-100)", color="#0B2E5B", zorder=3)
    b2 = ax1.bar(x_m + w2 / 2, rmse_vals, w2, label="RMSE (skala 0-100)", color="#14B8A6", zorder=3)
    for b in list(b1) + list(b2):
        h = b.get_height()
        ax1.text(b.get_x() + b.get_width() / 2, h + 1.0, f"{h:.2f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold")
    ax1.set_ylim(0, 60)
    ax1.set_xticks(x_m)
    ax1.set_xticklabels(short_names, fontsize=8.8)
    ax1.set_ylabel("Nilai Error (Makin Kecil Makin Akurat)", fontsize=9.5, fontweight="bold")
    ax1.set_title("Akurasi Skor Kesesuaian (MAE & RMSE)", fontsize=11, fontweight="bold", color="#0B2E5B", pad=10)
    ax1.grid(axis="y", linestyle="--", alpha=0.45, zorder=0)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=False, fontsize=8.8)

    lat_vals = [m["avg_latency_ms"] for m in methods]
    b3 = ax2.bar(x_m, lat_vals, 0.52, color=colors, zorder=3)
    for idx, b in enumerate(b3):
        h = b.get_height()
        div_txt = f"{h:.2f} ms\n(Div {methods[idx]['diversity_unique_top3']}/12)"
        ax2.text(b.get_x() + b.get_width() / 2, h + 1.5, div_txt, ha="center", va="bottom", fontsize=8.2, fontweight="bold")
    ax2.set_ylim(0, max(lat_vals) * 1.25)
    ax2.set_xticks(x_m)
    ax2.set_xticklabels(short_names, fontsize=8.8)
    ax2.set_ylabel("Latensi Rata-Rata (ms/profil)", fontsize=9.5, fontweight="bold")
    ax2.set_title("Latensi Komputasi & Keragaman Top-3", fontsize=11, fontweight="bold", color="#0B2E5B", pad=10)
    ax2.grid(axis="y", linestyle="--", alpha=0.45, zorder=0)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    plt.tight_layout()
    c3 = CHARTS_DIR / "chart_03_mae_rmse_latency.png"
    plt.savefig(c3, dpi=200, bbox_inches="tight")
    plt.close()

    print("Charts generated:", c1, c2, c3)


if __name__ == "__main__":
    main()
