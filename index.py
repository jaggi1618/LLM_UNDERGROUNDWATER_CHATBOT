# import mysql.connector
import numpy as np
import pickle
import torch
from sentence_transformers import SentenceTransformer, util

# embedding model -- SentenceTransformer

# model = SentenceTransformer('paraphrase-MiniLM-L6-v2')  -- old model 
print(f'initializing the model.....')
model = SentenceTransformer("sentence-transformers/all-mpnet-base-v2")

# embedded data loading 
with open("groundwater_qa.pkl", "rb") as f:
    data = pickle.load(f)

stored_questions = data["stored_questions"]
stored_embeddings = torch.tensor(data["stored_embeddings"])  # Convert NumPy back to tensor
stored_responses = data["stored_responses"]

print("Model and data loaded successfully!")

