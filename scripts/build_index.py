"""Build in a temporary directory; reopen in a fresh process before publishing."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

from src.embeddings.index import build, load_inputs, verify

from src.embeddings.representation import settings_for

ROOT = Path(__file__).resolve().parents[1]


def worker(action, path, with_title):
    import chromadb
    rows, vectors, name = load_inputs(ROOT, with_title)
    start = perf_counter()
    client = chromadb.PersistentClient(path=str(path))
    if action == "build":
        build(client, name, rows, vectors)
        print(f"Client initialization and insertion: {perf_counter()-start:.2f} s")
    else:
        verify(client, name, rows, vectors)
        print("Collection:", name)
        print("Index: HNSW | Distance: cosine")
        print("Vectors:", len(rows), "| Dimension:", vectors.shape[1])
        print("Reopened index: IDs, texts, metadata and vectors PASSED")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--worker", choices=["build", "verify"], help=argparse.SUPPRESS)
    parser.add_argument("--path", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--with-title", action="store_true")
    args = parser.parse_args()
    if args.worker:
        worker(args.worker, args.path, args.with_title)
        return
    cfg = json.loads((ROOT / "config/settings.json").read_text(encoding="utf-8-sig"))
    target = ROOT / settings_for(cfg, args.with_title)["paths"]["vector_index"]

    def run(action, folder):
        subprocess.run([sys.executable, "-m", "scripts.build_index", "--worker",
                        action, "--path", str(folder)] + (["--with-title"] if args.with_title else []), cwd=ROOT, check=True)

    print("WITCHER CODEX - PERSISTENT VECTOR INDEX", flush=True)
    if args.verify_only:
        if not (target / "chroma.sqlite3").is_file():
            raise SystemExit("Missing index")
        run("verify", target)
    else:
        if target.exists():
            raise SystemExit(f"{target} already exists. Use --verify-only or move it first.")
        target.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=target.parent) as tmp:
            folder = Path(tmp) / "chroma"
            run("build", folder)
            run("verify", folder)
            folder.rename(target)
    size = sum(p.stat().st_size for p in target.rglob("*") if p.is_file())
    print("Directory:", target.relative_to(ROOT))
    print(f"Index size: {size} bytes ({size / 2**20:.2f} MiB)")


if __name__ == "__main__":
    main()
