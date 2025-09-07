from qdrant_client import QdrantClient
from qdrant_client.http.models import VectorParams, PointStruct
from sentence_transformers import SentenceTransformer
import numpy as np
from data import datas

qdrant_client = QdrantClient(
    url="https://5aa06973-2c10-40db-a95b-9c692f4b1daf.us-west-2-0.aws.cloud.qdrant.io:6333", 
    api_key="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIn0.chmRJpqv2wkpZYZs_rzszRanElGEjHQpOC9hG6HALMU",
)

# Load embedding model
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

if not qdrant_client.collection_exists("users_collection"):
    qdrant_client.recreate_collection(
        collection_name="users_collection",
        vectors_config=VectorParams(size=384,  
        distance="Cosine"   # cosine similarity works best for embeddings
        )
    )

#=========================add to database====================#
def add_to_db(dataset):
    datas = dataset
    print(f'The type is: {type(datas)}')
    def extract_text(datas):

        if isinstance(datas, str):
            return datas
        elif isinstance(datas, dict):
            return ' '.join([extract_text(v) for v in datas.values()])
        elif isinstance(datas, list):
            return ' '.join([extract_text(v) for v in datas])  # <- corrected
        else:  # numbers, bool, etc.
            return str(datas)


    joint_sentences = []
    for sentence in datas:
        joint_sentences.append(extract_text(sentence))

    points = []
    for i, sentence in enumerate(joint_sentences):
        embedding = model.encode(sentence)
        points.append(
            PointStruct(
                id=i,
                vector=np.array(embedding, dtype=np.float32),
                payload = datas[i]
            )
        )
    qdrant_client.upsert(collection_name="users_collection", points=points)

add_to_db(datas)

#==================matching and comparing======================#

def extract_text(datas):

    if isinstance(datas, str):
        return datas
    elif isinstance(datas, dict):
        return ' '.join([extract_text(v) for v in datas.values()])
    elif isinstance(datas, list):
        return ' '.join([extract_text(v) for v in datas])  # <- corrected
    else:  # numbers, bool, etc.
        return str(datas)

def matching(my_info):
    new_user_text = extract_text(my_info)

    new_user_embedding = model.encode(new_user_text)

    results = qdrant_client.search(
        collection_name="users_collection",
        query_vector=np.array(new_user_embedding, dtype=np.float32),
        limit=1  # top 2 matches
    )

    all_output = []
    for r in results:
        all_output.append([r.payload, r.score])

    return all_output