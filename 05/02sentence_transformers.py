from sentence_transformers import SentenceTransformer
from pathlib import Path

"""
pip install -U sentence-transformers

https://www.sbert.net/
"""

txtPath1 = Path("workspace/a.txt")
txtPath2 = Path("workspace/b.txt")
txt1 = txtPath1.read_text()
txt2 = txtPath2.read_text()
sentences_1: list[str] = txt1.split("\n")
sentences_2: list[str] = txt2.split("\n")
model = SentenceTransformer("bge-large-zh-v1.5")
embeddings_1 = model.encode(sentences_1, normalize_embeddings=True)
embeddings_2 = model.encode(sentences_2, normalize_embeddings=True)
similarity = embeddings_1 @ embeddings_2.T
print(similarity)
