"""Tai cac drive KITTI raw (synced+rectified) va chi giai nen image_02 + oxts.

Dung: python scripts/download_kitti.py
KITTI raw: CC BY-NC-SA 3.0, chi dung phi thuong mai. Trang KITTI yeu cau dang ky tai khoan truoc khi tai.
"""
import pathlib
import urllib.request
import zipfile

DRIVES = ["2011_09_26_drive_0001", "2011_09_26_drive_0002", "2011_09_26_drive_0005"]
BASE = "https://s3.eu-central-1.amazonaws.com/avg-kitti/raw_data"
ROOT = pathlib.Path(__file__).resolve().parent.parent / "data"


def main():
    (ROOT / "zips").mkdir(parents=True, exist_ok=True)
    for d in DRIVES:
        url = f"{BASE}/{d}/{d}_sync.zip"
        zpath = ROOT / "zips" / f"{d}_sync.zip"
        if not zpath.exists():
            print("tai", url)
            urllib.request.urlretrieve(url, zpath)
        with zipfile.ZipFile(zpath) as z:
            names = [n for n in z.namelist()
                     if ("/image_02/" in n or "/oxts/" in n) and ".." not in n and not n.startswith("/")]
            z.extractall(ROOT / "raw", names)
        print(d, "ok")


if __name__ == "__main__":
    main()
