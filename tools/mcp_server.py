# Run in a separate terminal: python tools/mcp_server.py

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastmcp import FastMCP
import config

mcp = FastMCP("LocalTools")

@mcp.tool()
def SummarizeText(text: str, maxSentences: int = 3) -> str:
    
    sentences = [s.strip() for s in text.replace("\n", " ").split(".") if s.strip()]
    selected = sentences[:maxSentences]
    
    return ". ".join(selected) + "." if selected else text

@mcp.tool()
def CountWords(text: str) -> dict:
    
    words = text.split()
    sentences = [s for s in text.split(".") if s.strip()]
    
    return {
        "word_count": len(words),
        "sentence_count": len(sentences),
        "char_count": len(text),
    }

if __name__ == "__main__":
    
    print(f"Starting MCP server on port {config.mcpServerPort}...")
    mcp.run(transport = "streamable-http", port = config.mcpServerPort)