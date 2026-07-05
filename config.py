import os
from dotenv import load_dotenv

load_dotenv()

groqApiKey = os.getenv("GROQ_API_KEY")
langchainApiKey = os.getenv("LANGCHAIN_API_KEY")

os.environ["LANGCHAIN_TRACING_V2"] = os.getenv("LANGCHAIN_TRACING_V2", "true")
os.environ["LANGCHAIN_ENDPOINT"] = os.getenv("LANGCHAIN_ENDPOINT", "https://api.smith.langchain.com")
os.environ["LANGCHAIN_PROJECT"] = os.getenv("LANGCHAIN_PROJECT", "langgraph-terminal")
os.environ["LANGCHAIN_API_KEY"] = langchainApiKey or ""

inputFolder = os.getenv("INPUT_FOLDER", "input_docs")
reportsFolder = os.getenv("REPORTS_FOLDER", "reports")
chromaPersistDir = os.getenv("CHROMA_PERSIST_DIR", "chroma_db")

groqModel = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
groqTemperature = float(os.getenv("GROQ_TEMPERATURE", "0.3"))

chunkSize = int(os.getenv("CHUNK_SIZE", "1000"))
chunkOverlap = int(os.getenv("CHUNK_OVERLAP", "150"))
retrieverTopK = int(os.getenv("RETRIEVER_TOP_K", "4"))

defaultThreadId = os.getenv("THREAD_ID", "default-session")
mcpServerPort = int(os.getenv("MCP_SERVER_PORT", "8765"))