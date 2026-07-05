from rich.console import Console
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
import config

console = Console()

embeddingModel = HuggingFaceEmbeddings(
    model_name = "all-MiniLM-L6-v2",
    model_kwargs = {"device": "cpu"},
)

def BuildVectorStore(chunks: list) -> Chroma:
    
    console.print("[cyan]Building vector store...[/cyan]")
    
    vectorStore = Chroma.from_documents(
        documents = chunks,
        embedding = embeddingModel,
        persist_directory = config.chromaPersistDir,
    )
    console.print(f"[green]Vector store ready ({len(chunks)} chunks).[/green]")
    return vectorStore

def LoadVectorStore() -> Chroma:
    
    vectorStore = Chroma(
        persist_directory = config.chromaPersistDir,
        embedding_function = embeddingModel,
    )
    return vectorStore

def RetrieveChunks(vectorStore: Chroma, query: str, topK: int = None) -> list:
    
    k = topK or config.retrieverTopK
    results = vectorStore.similarity_search_with_score(query, k = k)
    chunks = []
    
    for doc, score in results:
        
        chunks.append({
            "content": doc.page_content,
            "source": doc.metadata.get("source", "unknown"),
            "score": round(float(score), 4),
        })
    return chunks