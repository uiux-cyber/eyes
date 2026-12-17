"""His book finder: find passages of his own books and letters that speak to a question.

Built by build_book_finder.py into library/books.sqlite (the passages) and library/books-vectors.npy (one vector per
passage, made by the multilingual-e5-small model in models/multilingual-e5-small). Runs on the processor, offline.
The Will to Power (put together by others after his death) and the letters that come through his sister's edition are
left out unless asked for.

    from book_finder import BookFinder
    finder = BookFinder()
    for hit in finder.search("God is dead", k=3):
        print(hit["work"], hit["label"], hit["text"][:200])
"""
import os
import pathlib
import sqlite3

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

import numpy as np  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
MODEL_DIR = ROOT / "models" / "multilingual-e5-small"
DB_PATH = HERE / "books.sqlite"
VEC_PATH = HERE / "books-vectors.npy"
LEFT_OUT = ("will_to_power", "sister_edition")


class Encoder:
    """multilingual-e5-small on the processor: mean of the last layer over real tokens, then unit length."""

    def __init__(self, model_dir=MODEL_DIR, threads=None):
        import torch
        from transformers import AutoModel, AutoTokenizer

        if threads:
            torch.set_num_threads(threads)
        self.torch = torch
        self.tok = AutoTokenizer.from_pretrained(str(model_dir), local_files_only=True)
        self.model = AutoModel.from_pretrained(str(model_dir), local_files_only=True).eval()

    def encode(self, texts, kind, batch=32):
        prefix = {"query": "query: ", "passage": "passage: "}[kind]
        out = []
        with self.torch.inference_mode():
            for i in range(0, len(texts), batch):
                enc = self.tok([prefix + t for t in texts[i:i + batch]], padding=True, truncation=True,
                               max_length=512, return_tensors="pt")
                hidden = self.model(**enc).last_hidden_state
                mask = enc["attention_mask"].unsqueeze(-1).to(hidden.dtype)
                v = (hidden * mask).sum(1) / mask.sum(1)
                v = self.torch.nn.functional.normalize(v, dim=-1)
                out.append(v.numpy().astype(np.float32))
        return np.concatenate(out) if out else np.zeros((0, 384), np.float32)


class BookFinder:
    def __init__(self, db_path=DB_PATH, vec_path=VEC_PATH, encoder=None):
        con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        rows = con.execute("SELECT id, kind, file, work, label, year, flag, text FROM passages ORDER BY id").fetchall()
        con.close()
        self.rows = rows
        self.vectors = np.load(vec_path)
        if len(self.vectors) != len(rows):
            raise RuntimeError("the vectors do not match the passages; rebuild with build_book_finder.py")
        self.flags = np.array([r[6] for r in rows])
        self.encoder = encoder or Encoder()

    def search(self, question, k=5, include=()):
        """The k passages closest to the question. include may name 'will_to_power' and/or 'sister_edition'."""
        q = self.encoder.encode([question], "query")[0]
        scores = self.vectors @ q
        for flag in LEFT_OUT:
            if flag not in include:
                scores[self.flags == flag] = -np.inf
        best = np.argsort(-scores)[:k]
        hits = []
        for i in best:
            if not np.isfinite(scores[i]):
                continue
            pid, kind, file, work, label, year, flag, text = self.rows[i]
            hits.append({"id": pid, "kind": kind, "file": file, "work": work, "label": label, "year": year,
                         "flag": flag, "score": float(scores[i]), "text": text})
        return hits
