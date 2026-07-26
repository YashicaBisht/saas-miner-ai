import json
import math
import uuid
from sqlalchemy.orm import Session
from google import genai
from database import VectorEmbedding

# Pure Python Cosine Similarity
def cosine_similarity(v1, v2):
    dot_product = sum(x * y for x, y in zip(v1, v2))
    magnitude1 = math.sqrt(sum(x * x for x in v1))
    magnitude2 = math.sqrt(sum(y * y for y in v2))
    if magnitude1 == 0 or magnitude2 == 0:
        return 0.0
    return dot_product / (magnitude1 * magnitude2)

# Get Gemini Embedding


def get_embedding(text: str, api_key: str) -> list:
    try:
        client = genai.Client(api_key=api_key)

        response = client.models.embed_content(
            model="gemini-embedding-001",
            contents=[text]
        )

        return response.embeddings[0].values

    except Exception as e:
        print(f"Error generating embedding: {e}")
        return [0.1] * 3072

# Add texts to the vector store
def add_texts(db: Session, creator_profile_id: str, texts: list[str], source_url: str, api_key: str):
    for t in texts:
        if not t.strip():
            continue
        emb = get_embedding(t, api_key)
        emb_str = ",".join(map(str, emb))
        
        db_emb = VectorEmbedding(
            id=str(uuid.uuid4()),
            creatorProfileId=creator_profile_id,
            text=t,
            embedding=emb_str,
            sourceUrl=source_url
        )
        db.add(db_emb)
    db.commit()

# Search vector store for relevant texts
def search_vectors(db: Session, creator_profile_id: str, query: str, api_key: str, k: int = 4) -> list[dict]:
    query_emb = get_embedding(query, api_key)
    if not query_emb:
        return []
        
    embeddings = db.query(VectorEmbedding).filter(VectorEmbedding.creatorProfileId == creator_profile_id).all()
    
    results = []
    for item in embeddings:
        try:
            item_emb = list(map(float, item.embedding.split(",")))
            score = cosine_similarity(query_emb, item_emb)
            results.append({
                "text": item.text,
                "score": score,
                "sourceUrl": item.sourceUrl
            })
        except Exception as e:
            print(f"Error parsing embedding {item.id}: {e}")
            continue
            
    # Sort by score descending
    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:k]
