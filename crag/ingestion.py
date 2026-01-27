from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from qdrant_client import QdrantClient
from langchain_qdrant import QdrantVectorStore
from langchain_community.document_loaders import WebBaseLoader
from langchain_google_genai import GoogleGenerativeAIEmbeddings
import os
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
print("Using Google Generative AI API Key:", api_key is not None)
urls = [
    "https://lilianweng.github.io/posts/2023-06-23-agent/",
    "https://lilianweng.github.io/posts/2023-03-15-prompt-engineering/",
    "https://lilianweng.github.io/posts/2023-10-25-adv-attack-llm/",
]

docs = [WebBaseLoader(url, header_template={"User-Agent": "Mozilla/5.0"}).load() for url in urls]
docs_list = [item for sublist in docs for item in sublist]

text_splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
    chunk_size=250, chunk_overlap=30
)
doc_splits = text_splitter.split_documents(docs_list)

embeddings = GoogleGenerativeAIEmbeddings(api_key=api_key, model="models/gemini-embedding-001")

client = QdrantClient(host="localhost", port=6333)
vector_store = QdrantVectorStore.from_documents(
    doc_splits,
    embeddings,
    collection_name="rag-qdrant-google-genai",
    url="http://localhost:6333"
)

vector_search = QdrantVectorStore.from_existing_collection(
    collection_name="rag-qdrant-google-genai",
    embedding=embeddings,
    url="http://localhost:6333"
)


retriever = vector_search.as_retriever(search_kwargs={"k": 5})