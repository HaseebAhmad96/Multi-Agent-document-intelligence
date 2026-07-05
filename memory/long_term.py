import json
import os

MEMORY_FILE = "long_term_memory.json"

def LoadLongTermMemory() -> dict:
    
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r", encoding = "utf-8") as f:
            return json.load(f)
        
    return {"preferences": [], "facts": []}

def SaveLongTermMemory(memoryData: dict):
    
    with open(MEMORY_FILE, "w", encoding = "utf-8") as f:
        json.dump(memoryData, f, indent = 2)

def AddToMemory(memoryData: dict, entryType: str, content: str):
    
    if entryType in memoryData:
        if content not in memoryData[entryType]:
            memoryData[entryType].append(content)
            
    SaveLongTermMemory(memoryData)

def FormatMemoryContext(memoryData: dict) -> str:
    
    parts = []
    if memoryData.get("preferences"):
        parts.append("User preferences: " + "; ".join(memoryData["preferences"]))
        
    if memoryData.get("facts"):
        parts.append("Known facts about user: " + "; ".join(memoryData["facts"]))
        
    return "\n".join(parts) if parts else ""