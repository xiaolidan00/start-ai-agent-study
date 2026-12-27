from sentence_transformers import SentenceTransformer
from pathlib import Path

"""
pip install -U sentence-transformers

https://www.sbert.net/
"""
txtPath2 = Path("workspace/b.txt")
txt2 = txtPath2.read_text()
queries = ["这还不香？", "太天真了"]
passages: list[str] = txt2.split("\n")
instruction = "为这个句子生成表示以用于检索相关文章："

model = SentenceTransformer("bge-large-zh-v1.5")
q_embeddings = model.encode(
    [instruction + q for q in queries], normalize_embeddings=True
)
p_embeddings = model.encode(passages, normalize_embeddings=True)
scores = q_embeddings @ p_embeddings.T
print(scores)
