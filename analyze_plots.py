"""Reproduce the available first-stage preprocessing and descriptive analysis."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent


def main():
    df = pd.read_excel(ROOT / "plots_corrected.xlsx")
    required = ["地块ID", "院落ID", "地块面积", "院落面积", "地块方位", "是否有住户"]
    df = df[required].copy()
    if df[required].isna().any().any() or df["地块ID"].duplicated().any():
        raise ValueError("输入数据有缺失或重复地块编号")
    if not set(df["是否有住户"].unique()).issubset({0, 1}):
        raise ValueError("住户状态必须为 0 或 1")
    yard_counts = df.groupby("院落ID")["地块ID"].transform("size")
    df["院落地块数"] = yard_counts
    df["方位编码"] = df["地块方位"].map({"南": 20, "北": 20, "东": 15, "西": 10})
    if df["方位编码"].isna().any():
        raise ValueError("发现未识别的地块方位")
    # Appendix: NumPy legacy RandomState reproduces np.random.seed(42) and np.random.normal.
    rng = np.random.RandomState(42)
    occupied = df["是否有住户"] == 1
    df["模拟心理价位"] = 0.0
    df.loc[occupied, "模拟心理价位"] = rng.normal(10, np.sqrt(2), size=int(occupied.sum()))
    yards = df.groupby("院落ID")["是否有住户"].sum()
    stats = {"plots": len(df), "yards": int(df["院落ID"].nunique()), "occupied_plots": int(occupied.sum()), "vacant_plots": int((~occupied).sum()), "fully_vacant_yards": int((yards == 0).sum()), "plot_408_area_m2": float(df.loc[df["地块ID"] == 408, "地块面积"].iloc[0])}
    out = ROOT
    out.mkdir(exist_ok=True)
    df.to_csv(out / "plots_preprocessed.csv", index=False, encoding="utf-8-sig")
    (out / "summary.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    fig, ax = plt.subplots(figsize=(6, 4))
    bars=ax.bar(["Occupied", "Vacant"], [stats["occupied_plots"], stats["vacant_plots"]], color=["#cf6b50", "#508d9b"])
    ax.bar_label(bars, padding=3); ax.set_ylabel("Number of plots"); ax.set_title("Plot occupancy in the competition dataset")
    ax.set_ylim(0, max(stats["occupied_plots"],stats["vacant_plots"])*1.18)
    fig.tight_layout(); fig.savefig(out / "occupancy.png", dpi=180); plt.close(fig)
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
