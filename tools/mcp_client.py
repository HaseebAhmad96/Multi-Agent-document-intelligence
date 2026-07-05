# FastMCP's streamable-http transport accepts POST requests at /mcp/ with a standard MCP JSON-RPC body.

import httpx
import json
import config

def CallMcpTool(toolName: str, arguments: dict) -> str:
    
    url = f"http://localhost:{config.mcpServerPort}/mcp/"
    
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": toolName,
            "arguments": arguments,
        },
    }

    try:
        response = httpx.post(url, json = payload, headers = headers, timeout = 10)
        response.raise_for_status()
        data = response.json()
        
        content = data.get("result", {}).get("content", [])
        
        if content and isinstance(content, list):
            return content[0].get("text", str(data.get("result", "")))
        
        return str(data.get("result", "No result returned."))
    
    except httpx.ConnectError:
        return "[MCP] Server not reachable. Is tools/mcp_server.py running?"
    
    except Exception as e:
        return f"[MCP Error] {e}"

def SummarizeViaServer(text: str, maxSentences: int = 3) -> str:
    return CallMcpTool("SummarizeText", {"text": text, "maxSentences": maxSentences})

def CountWordsViaServer(text: str) -> str:
    return CallMcpTool("CountWords", {"text": text})