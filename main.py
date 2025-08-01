import streamlit as st  # Add this import at the top
import torch
import numpy as np
import requests
from sentence_transformers import SentenceTransformer, util
from index import stored_questions, stored_embeddings, stored_responses  

# loading the model......
print("Loading SentenceTransformer model...")
model = SentenceTransformer("sentence-transformers/all-mpnet-base-v2")

# stored_embeddings is a tensor
stored_embeddings = torch.tensor(stored_embeddings)


def search_web(query):
    """Fetches top search results and returns relevant snippets only."""
    API_KEY = st.secrets["google"]["API_KEY"]
    SEARCH_ENGINE_ID = st.secrets["google"]["SEARCH_ENGINE_ID"]
    
    url = f"https://www.googleapis.com/customsearch/v1?q={query}&key={API_KEY}&cx={SEARCH_ENGINE_ID}"
    response = requests.get(url)
    
    if response.status_code != 200:
        return "Error: Unable to fetch search results."
    
    data = response.json()
    if "items" not in data:
        return "No relevant information found on the web."
    
    results = []
    for item in data.get("items", [])[:3]: 
        title = item.get("title", "No Title")
        snippet = item.get("snippet", "No Snippet Available")
        link = item.get("link", "")
        results.append(f"**{title}**\n{snippet}\n[Read more]({link})\n")
    
    return "\n".join(results) if results else "No relevant information found."


def classify_and_respond(user_input):
    """Classifies query and returns an appropriate response."""
    user_input = user_input.strip().lower()
    user_embedding = model.encode(user_input, convert_to_tensor=True)
    
    similarities = util.pytorch_cos_sim(user_embedding, stored_embeddings)[0].cpu().numpy()
    best_match_idx = np.argmax(similarities)
    best_match_score = similarities[best_match_idx]
    
    print(f"DEBUG: Best match = {stored_questions[best_match_idx]}, Score = {best_match_score:.2f}")
    
    if best_match_score >= 0.7:
        # web_result = search_web(user_input)
        return f"{stored_responses[best_match_idx]} "
    
    elif 0.4 <= best_match_score < 0.7:
        web_result = search_web(user_input)
        return f"Looks like the knowledge DB lacks the info ,but here are some info : \n {web_result}"
    
    else:
        groundwater_keywords = ["water", "aquifer", "hydrogeology", "groundwater"]
        if any(keyword in user_input for keyword in groundwater_keywords):
            web_result = search_web(user_input)
            return f" No knowledge base match\n Looking into the external source : \n {web_result}"
        else:
            return "I only answer questions related to groundwater !!!"
