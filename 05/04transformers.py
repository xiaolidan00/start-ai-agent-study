from transformers import AutoTokenizer, AutoModel
import torch
from pathlib import Path

"""

"""
txtPath2 = Path("workspace/b.txt")
txt2 = txtPath2.read_text()
# Sentences we want sentence embeddings for
sentences = txt2.split("\n")

# Load model from HuggingFace Hub
tokenizer = AutoTokenizer.from_pretrained("bge-large-zh-v1.5")
model = AutoModel.from_pretrained("bge-large-zh-v1.5")
model.eval()

# Tokenize sentences
encoded_input = tokenizer(sentences, padding=True, truncation=True, return_tensors="pt")
# for s2p(short query to long passage) retrieval task, add an instruction to query (not add instruction for passages)
# encoded_input = tokenizer([instruction + q for q in queries], padding=True, truncation=True, return_tensors='pt')

# Compute token embeddings
with torch.no_grad():
    model_output = model(**encoded_input)
    # Perform pooling. In this case, cls pooling.
    sentence_embeddings = model_output[0][:, 0]
# normalize embeddings
sentence_embeddings = torch.nn.functional.normalize(sentence_embeddings, p=2, dim=1)
print("Sentence embeddings:", sentence_embeddings)
