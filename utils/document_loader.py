import os
from pathlib import Path
from rich.console import Console
from langchain_community.document_loaders import PyPDFLoader, TextLoader, CSVLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
import config

console = Console()

SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".csv"}

def LoadDocumentsFromFolder(folderPath: str) -> list:
    
    docs = []
    folder = Path(folderPath)

    if not folder.exists():
        folder.mkdir(parents=True)
        console.print(f"[yellow]Created input folder: {folderPath}[/yellow]")
        return docs

    files = [f for f in folder.iterdir() if f.suffix.lower() in SUPPORTED_EXTENSIONS]

    if not files:
        console.print(f"[yellow]No supported files found in '{folderPath}'.[/yellow]")
        return docs

    for filePath in files:
        loader = _GetLoader(filePath)
        
        if loader:
            try:
                loaded = loader.load()
                
                for doc in loaded:
                    doc.metadata["source"] = filePath.name
                    
                docs.extend(loaded)
                console.print(f"[green] Loaded:[/green] {filePath.name}")
                
            except Exception as e:
                console.print(f"[red] Failed to load {filePath.name}: {e}[/red]")

    return docs

def _GetLoader(filePath: Path):
    
    ext = filePath.suffix.lower()
    
    if ext == ".pdf":
        return PyPDFLoader(str(filePath))
    
    elif ext == ".txt":
        return TextLoader(str(filePath), encoding="utf-8")
    
    elif ext == ".csv":
        return CSVLoader(str(filePath))
    
    return None

def ChunkDocuments(docs: list) -> list:
    
    splitter = RecursiveCharacterTextSplitter(
        chunk_size = config.chunkSize,
        chunk_overlap = config.chunkOverlap,
    )
    chunks = splitter.split_documents(docs)
    console.print(f"[cyan]Chunked into {len(chunks)} segments.[/cyan]")
    
    return chunks