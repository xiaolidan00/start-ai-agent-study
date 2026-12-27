from FlagEmbedding import FlagModel
from pathlib import Path

"""
pip install -U FlagEmbedding

FlagEmbedding 专注于检索增强型大规模语言模型
长上下文语言模型：激活信标
语言模型微调 ：LM-Cocktail
密集检索：BGE-M3，LLM 嵌入器，BGE 嵌入
重排序模型：BGE 重排序器
基准测试：C-MTEB
"""


txtPath1 = Path("workspace/a.txt")
txtPath2 = Path("workspace/b.txt")
txt1 = txtPath1.read_text()
txt2 = txtPath2.read_text()
sentences_1: list[str] = txt1.split("\n")
sentences_2: list[str] = txt2.split("\n")
model = FlagModel(
    "bge-large-zh-v1.5",
    query_instruction_for_retrieval="为这个句子生成表示以用于检索相关文章：",
    use_fp16=True,
)  # Setting use_fp16 to True speeds up computation with a slight performance degradation
embeddings_1 = model.encode(sentences_1)
embeddings_2 = model.encode(sentences_2)
similarity = embeddings_1 @ embeddings_2.T
print(similarity)

# for s2p(short query to long passage) retrieval task, suggest to use encode_queries() which will automatically add the instruction to each query
# corpus in retrieval task can still use encode() or encode_corpus(), since they don't need instruction
queries = ["这还不香？", "太天真了"]
q_embeddings = model.encode_queries(queries)
p_embeddings = embeddings_2
scores = q_embeddings @ p_embeddings.T
print(scores)
