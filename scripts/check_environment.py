import sys
import torch
import transformers
import chromadb
import sentence_transformers
print("Python:", sys.version.split()[0])
print("PyTorch:", torch.__version__)
print("CUDA available:", torch.cuda.is_available())
if torch.cuda.is_available():
    print("GPU:", torch.cuda.get_device_name(0))
print("Transformers:", transformers.__version__)
print("ChromaDB:", chromadb.__version__)
print("Sentence Transformers:", sentence_transformers.__version__)
