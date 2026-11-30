"""Day 16 - De D: tim lo hong do phu bi che boi anh gan trung.

Moi tham so do lay tu config.json (chot o buoc 1.2-1.4, xem docs/01_de_cuong.md).
Chay:  python poc.py
Sinh:  data_manifest.csv, evidence/quota.csv, evidence/observations.csv, evidence/pairs.csv,
       evidence/pairs_detail.csv, evidence/cell_summary.csv, evidence/clusters.csv,
       evidence/grouping_metrics.json, evidence/run_config.json,
       evidence/figures/*.png, evidence/pairs/*.jpg

Chay lai sau khi da dien cot near_duplicate trong evidence/pairs.csv: gia tri da dien
duoc giu nguyen, va grouping_metrics.json co them thong ke kiem bang mat.
"""
import argparse
import hashlib
import json
import pathlib
import platform
import random
from datetime import date

import imagehash
import matplotlib
import numpy as np
import pandas as pd
import PIL
from PIL import Image, ImageDraw
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
EVID = ROOT / "evidence"
FIG = EVID / "figures"
PAIR_DIR = EVID / "pairs"
S3 = "https://s3.eu-central-1.amazonaws.com/avg-kitti/raw_data"


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--config", default="config.json")
    p.add_argument("--rights-checked-by", default="HoangHaiDang")
    p.add_argument("--rights-checked-on", default="2026-11-30")
    p.add_argument("--access-date", default="2026-11-30")
    return p.parse_args()


class Cfg:
    def __init__(self, path):
        c = json.loads((ROOT / path).read_text(encoding="utf-8"))
        self.raw = c
        self.categories = c["coverage_axes"]["category"]
        self.conditions = c["coverage_axes"]["dieu_kien"]
        self.cell_fmt = c["cell_id_format"]
        self.target = int(c["target_per_cell"])
        self.hash_size = int(c["phash"]["hash_size"])
        self.threshold = int(c["phash"]["max_hamming"])
        assert c["phash"]["compare"] == "<="
        self.step = 1 if c["sampling"]["use_all_images"] else int(c["sampling"]["step"])
        self.n_expected = c["sampling"].get("n_images_expected")
        self.seed = int(c["seed"])
        self.audit = c["audit"]

    def cell(self, category, dieu_kien):
        return self.cell_fmt.format(category=category, dieu_kien=dieu_kien)

    def cells(self):
        return [self.cell(c, w) for c in self.categories for w in self.conditions]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_samples(cfg):
    labels = pd.read_csv(ROOT / "config" / "drive_labels.csv")
    rows = []
    for lab in labels.itertuples():
        img_dir = RAW / lab.drive_id[:10] / f"{lab.drive_id}_sync" / "image_02" / "data"
        frames = sorted(img_dir.glob("*.png"))[:: cfg.step]
        if not frames:
            raise SystemExit(f"Khong thay anh trong {img_dir}. Chay: python scripts/download_kitti.py")
        cell = cfg.cell(lab.category, lab.dieu_kien)
        if cell not in cfg.cells():
            cell = "unknown"
        for f in frames:
            rows.append({"sample_id": f"d{lab.drive_id[-4:]}_f{f.stem[-4:]}", "path": f,
                         "drive_id": lab.drive_id, "frame": int(f.stem), "cell_id": cell})
    df = pd.DataFrame(rows)
    if cfg.n_expected and len(df) != cfg.n_expected:
        print(f"CANH BAO: co {len(df)} anh, config.json ky vong {cfg.n_expected}")
    return df


def write_manifest(df, args):
    out = []
    for r in df.itertuples():
        out.append({
            "sample_id": r.sample_id,
            "source_name": "KITTI raw",
            "source_url": f"{S3}/{r.drive_id}/{r.drive_id}_sync.zip",
            "source_version": "raw_data synced+rectified, image_02",
            "source_item_id": f"{r.drive_id}_sync/image_02/data/{r.path.name}",
            "access_date": args.access_date,
            "license_ref": "CC BY-NC-SA 3.0",
            "rights_status": "allowed",
            "approved_use": "lab-phi-thuong-mai",
            "rights_checked_on": args.rights_checked_on,
            "rights_checked_by": args.rights_checked_by,
            "share_allowed": "yes",
            "transformations": "none",
            "checksum": "sha256:" + sha256(r.path),
            "role": "pool",
            "group_id": r.drive_id,
        })
    pd.DataFrame(out).to_csv(ROOT / "data_manifest.csv", index=False, encoding="utf-8")


def phash_matrix(df, cfg):
    bits = []
    for p in df["path"]:
        with Image.open(p) as im:
            bits.append(imagehash.phash(im, hash_size=cfg.hash_size).hash.flatten())
    H = np.array(bits, dtype=np.uint8)
    return (H[:, None, :] != H[None, :, :]).sum(-1)


def cluster(D, threshold):
    """Union-find tren moi cap Hamming <= threshold = connected components."""
    _, labels = connected_components(csr_matrix(D <= threshold), directed=False)
    return labels


def cell_summary(df, cfg):
    rows = []
    for cell in cfg.cells():
        sub = df[df.cell_id == cell]
        n_img, n_clu, n_drv = len(sub), sub.cluster.nunique(), sub.drive_id.nunique()
        rows.append({
            "cell_id": cell,
            "so_anh_truoc_gop": n_img,
            "so_canh_sau_gop_phash": n_clu,
            "so_drive_doi_chieu": n_drv,
            "target": cfg.target,
            "thieu_theo_anh": max(0, cfg.target - n_img),
            "thieu_theo_canh_phash": max(0, cfg.target - n_clu),
            "thieu_theo_drive": max(0, cfg.target - n_drv),
        })
    s = pd.DataFrame(rows)
    s.to_csv(EVID / "cell_summary.csv", index=False, encoding="utf-8")
    return s


def frac(tu, mau):
    return {"tu": int(tu), "mau": int(mau)}


def grouping_metrics(df, D, cfg, summary):
    n = len(df)
    iu = np.triu_indices(n, 1)
    dv = df.drive_id.to_numpy(dtype=object)
    cv = df.cluster.to_numpy()
    same_drive = (dv[:, None] == dv[None, :])[iu]
    grouped = (cv[:, None] == cv[None, :])[iu]
    adj = []
    for _, g in df.groupby("drive_id"):
        idx = g.index.values
        adj += [D[a, b] for a, b in zip(idx[:-1], idx[1:])]
    adj = np.array(adj)
    n_cells = len(cfg.cells())
    m = {
        "N_img": int(n),
        "N_scene_phash": int(df.cluster.nunique()),
        "ty_le_gop": frac(n - df.cluster.nunique(), n),
        "so_o_dat_theo_anh": frac((summary.thieu_theo_anh == 0).sum(), n_cells),
        "so_o_dat_theo_canh_phash": frac((summary.thieu_theo_canh_phash == 0).sum(), n_cells),
        "so_o_dat_theo_drive": frac((summary.thieu_theo_drive == 0).sum(), n_cells),
        "tong_thieu_theo_anh": frac(summary.thieu_theo_anh.sum(), cfg.target * n_cells),
        "tong_thieu_theo_canh_phash": frac(summary.thieu_theo_canh_phash.sum(), cfg.target * n_cells),
        "tong_thieu_theo_drive": frac(summary.thieu_theo_drive.sum(), cfg.target * n_cells),
        "unknown": {"cell_id": int((df.cell_id == "unknown").sum()), "scene_id": 0},
        "doi_chieu_drive_id": {
            "so_drive": int(df.drive_id.nunique()),
            "so_cum_theo_drive": {d: int(g.cluster.nunique()) for d, g in df.groupby("drive_id")},
            "cum_tron_nhieu_drive": int((df.groupby("cluster").drive_id.nunique() > 1).sum()),
            "cap_cung_cum_khac_drive": frac((grouped & ~same_drive).sum(), grouped.sum()),
            "cap_cung_drive_khac_cum": frac((~grouped & same_drive).sum(), same_drive.sum()),
            "frame_lien_ke_vuot_nguong": frac((adj > cfg.threshold).sum(), len(adj)),
            "hamming_khac_drive_min": int(D[iu][~same_drive].min()) if (~same_drive).any() else None,
        },
        "tong_so_cap": int(len(grouped)),
        "cap_hamming_duoi_nguong": int((D[iu] <= cfg.threshold).sum()),
        "cap_cung_cum": int(grouped.sum()),
    }
    return m, D[iu][same_drive], D[iu][~same_drive]


def select_pairs(df, D, cfg):
    """Chon cap kiem bang mat dung theo config.json['audit']."""
    a = cfg.audit
    rng = random.Random(cfg.seed)
    n = len(df)
    clu = df.cluster.to_numpy()
    grouped, boundary, near = [], [], []
    lo_b, hi_b = a["boundary_band"]
    lo_n, hi_n = a["near_miss_band"]
    for i in range(n):
        for j in range(i + 1, n):
            if clu[i] == clu[j]:
                grouped.append((i, j))
            if lo_b <= D[i, j] <= hi_b:
                boundary.append((i, j))
            if lo_n <= D[i, j] <= hi_n:
                near.append((i, j))
    if len(grouped) <= a["all_grouped_pairs_if_at_most"]:
        g_pick = grouped
    else:
        g_pick = rng.sample(grouped, a["else_random_grouped_pairs"])
    n_pick = rng.sample(near, min(a["near_miss_sample"], len(near)))
    kinds = {}
    for name, lst in (("gop_ngau_nhien", g_pick), (f"bien_{lo_b}_{hi_b}", boundary),
                      (f"gan_nguong_{lo_n}_{hi_n}", n_pick)):
        for p in lst:
            kinds.setdefault(p, []).append(name)
    return [(i, j, "+".join(k)) for (i, j), k in sorted(kinds.items())]


def save_pair_image(df, D, i, j, kind):
    a, b = df.loc[i], df.loc[j]
    name = f"{a.sample_id}__{b.sample_id}.jpg"
    ims = []
    for r in (a, b):
        with Image.open(r.path) as im:
            ims.append(im.convert("RGB").resize((621, 188)))
    canvas = Image.new("RGB", (621, 188 * 2 + 22), "white")
    canvas.paste(ims[0], (0, 22))
    canvas.paste(ims[1], (0, 22 + 188))
    ImageDraw.Draw(canvas).text(
        (4, 5), f"{a.sample_id} vs {b.sample_id} | hamming={D[i, j]} | {kind}", fill="black")
    canvas.save(PAIR_DIR / name, quality=85)
    return f"evidence/pairs/{name}"


def write_pairs(df, D, chosen):
    path = EVID / "pairs.csv"
    old = {}
    if path.exists():
        prev = pd.read_csv(path, dtype=str).fillna("")
        old = {(r.left_id, r.right_id): r.near_duplicate for r in prev.itertuples()}
    PAIR_DIR.mkdir(parents=True, exist_ok=True)
    for f in PAIR_DIR.glob("*.jpg"):
        f.unlink()
    rows, detail = [], []
    for i, j, kind in chosen:
        a, b = df.loc[i], df.loc[j]
        ref = save_pair_image(df, D, i, j, kind)
        grouped = "true" if a.cluster == b.cluster else "false"
        rows.append({"left_id": a.sample_id, "right_id": b.sample_id, "grouped": grouped,
                     "near_duplicate": old.get((a.sample_id, b.sample_id), ""), "reference": ref})
        detail.append({"left_id": a.sample_id, "right_id": b.sample_id, "loai": kind,
                       "hamming": int(D[i, j]), "cung_drive": a.drive_id == b.drive_id,
                       "khoang_cach_frame": abs(int(a.frame) - int(b.frame)) if a.drive_id == b.drive_id else None,
                       "grouped": grouped})
    p = pd.DataFrame(rows)
    p.to_csv(path, index=False, encoding="utf-8")
    d = pd.DataFrame(detail)
    d.to_csv(EVID / "pairs_detail.csv", index=False, encoding="utf-8")
    return p, d


def review_stats(pairs, detail):
    done = pairs.near_duplicate.isin(["true", "false"])
    if not done.any():
        return {"da_kiem": frac(0, len(pairs)), "ghi_chu": "chua dien near_duplicate trong evidence/pairs.csv"}
    rev = pairs[done].merge(detail[["left_id", "right_id", "loai"]], on=["left_id", "right_id"])
    g = rev.grouped == "true"
    nd = rev.near_duplicate == "true"
    out = {
        "da_kiem": frac(len(rev), len(pairs)),
        # Uoc luong khong lech: chi tinh tren mau cap gop chon ngau nhien (seed).
        "do_chinh_xac_gop_uoc_luong_mau_ngau_nhien": frac(
            (g & nd & rev.loai.str.contains("gop_ngau_nhien", regex=False)).sum(),
            (g & rev.loai.str.contains("gop_ngau_nhien", regex=False)).sum()),
        # Lech ve phia bien Hamming = 10 (chiem 460/528 cap); chi de mo ta, khong dung lam do chinh xac.
        "ty_le_trung_that_moi_cap_gop_da_kiem": frac((g & nd).sum(), g.sum()),
        "gop_sai_grouped_true_nd_false": frac((g & ~nd).sum(), g.sum()),
        "bo_sot_grouped_false_nd_true": frac((~g & nd).sum(), (~g).sum()),
        "theo_loai": {},
    }
    for kind in sorted({k for ks in rev.loai for k in ks.split("+")}):
        sub = rev[rev.loai.str.contains(kind, regex=False)]
        out["theo_loai"][kind] = {"near_duplicate_true": frac((sub.near_duplicate == "true").sum(), len(sub)),
                                  "grouped_true": int((sub.grouped == "true").sum())}
    return out


def heatmap(summary, cfg, col, title, fname):
    mat = summary.set_index("cell_id")[col].reindex(cfg.cells()).values.reshape(
        len(cfg.categories), len(cfg.conditions))
    fig, ax = plt.subplots(figsize=(5.5, 4))
    ax.imshow(mat, cmap="Blues", vmin=0, vmax=max(1, mat.max()))
    for r in range(mat.shape[0]):
        for c in range(mat.shape[1]):
            v = mat[r, c]
            ax.text(c, r, str(v), ha="center", va="center",
                    color="white" if v > mat.max() / 2 else "black", fontsize=12)
    ax.set_xticks(range(len(cfg.conditions)), cfg.conditions)
    ax.set_yticks(range(len(cfg.categories)), cfg.categories)
    ax.set_title(title)
    fig.tight_layout()
    fig.savefig(FIG / fname, dpi=120)
    plt.close(fig)


def figures(df, summary, same_d, cross_d, cfg):
    FIG.mkdir(parents=True, exist_ok=True)
    for f in FIG.glob("*.png"):
        f.unlink()
    heatmap(summary, cfg, "so_anh_truoc_gop", "Truoc gop: so anh / o", "heatmap_truoc_gop.png")
    heatmap(summary, cfg, "so_canh_sau_gop_phash", "Sau gop pHash: so canh / o", "heatmap_sau_gop.png")
    heatmap(summary, cfg, "so_drive_doi_chieu", "Doi chieu: so drive / o", "heatmap_drive.png")
    heatmap(summary, cfg, "thieu_theo_canh_phash", f"So canh con thieu (target={cfg.target})",
            "heatmap_thieu_canh.png")

    per = df.groupby("drive_id").agg(anh=("sample_id", "size"), cum=("cluster", "nunique"))
    per["drive"] = 1
    fig, ax = plt.subplots(figsize=(7, 3.5))
    x = np.arange(len(per))
    for k, (col, lab) in enumerate([("anh", "So anh (baseline)"), ("cum", "So canh sau gop pHash"),
                                    ("drive", "So drive (doi chieu)")]):
        bars = ax.bar(x + (k - 1) * 0.27, per[col], 0.27, label=lab)
        ax.bar_label(bars, fontsize=8)
    ax.set_xticks(x, [d[-10:] for d in per.index])
    ax.set_ylabel("so luong")
    ax.legend(fontsize=8)
    ax.set_title("Dem theo anh vs sau gop vs drive")
    fig.tight_layout()
    fig.savefig(FIG / "bar_anh_cum_canh.png", dpi=120)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 3.5))
    bins = np.arange(0, cfg.hash_size ** 2 + 2) - 0.5
    ax.hist(same_d, bins=bins, alpha=0.6, density=True, label="cung drive")
    ax.hist(cross_d, bins=bins, alpha=0.6, density=True, label="khac drive")
    ax.axvline(cfg.threshold + 0.5, color="red", ls="--", label=f"nguong <= {cfg.threshold}")
    ax.set_xlabel("Khoang cach Hamming pHash")
    ax.set_ylabel("ti le cap")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / "hist_hamming.png", dpi=120)
    plt.close(fig)


def main():
    args = parse_args()
    cfg = Cfg(args.config)
    EVID.mkdir(exist_ok=True)
    df = load_samples(cfg)
    write_manifest(df, args)

    D = phash_matrix(df, cfg)
    df["cluster"] = cluster(D, cfg.threshold)

    pd.DataFrame({"cell_id": cfg.cells(), "target": cfg.target}).to_csv(
        EVID / "quota.csv", index=False, encoding="utf-8")
    df[["sample_id", "cell_id", "drive_id"]].rename(columns={"drive_id": "scene_id"}).to_csv(
        EVID / "observations.csv", index=False, encoding="utf-8")

    summary = cell_summary(df, cfg)
    metrics, same_d, cross_d = grouping_metrics(df, D, cfg, summary)
    pairs, detail = write_pairs(df, D, select_pairs(df, D, cfg))
    metrics["kiem_bang_mat"] = review_stats(pairs, detail)
    (EVID / "grouping_metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")
    df[["sample_id", "drive_id", "frame", "cluster"]].to_csv(EVID / "clusters.csv", index=False, encoding="utf-8")

    figures(df, summary, same_d, cross_d, cfg)
    run_cfg = {"config_file": args.config, "config": cfg.raw,
               "python": platform.python_version(), "imagehash": imagehash.__version__,
               "pillow": PIL.__version__, "numpy": np.__version__, "pandas": pd.__version__,
               "run_date": date.today().isoformat()}
    (EVID / "run_config.json").write_text(json.dumps(run_cfg, indent=2), encoding="utf-8")

    print(summary.to_string(index=False))
    print(json.dumps(metrics, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
