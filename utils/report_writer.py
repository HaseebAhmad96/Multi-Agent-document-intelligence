import os
import json
from datetime import datetime
from rich.console import Console
import config

console = Console()

def SaveSessionReport(sessionLog: list, threadId: str):
    
    os.makedirs(config.reportsFolder, exist_ok = True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    fileName = f"session_{threadId}_{timestamp}.json"
    filePath = os.path.join(config.reportsFolder, fileName)

    report = {
        "thread_id": threadId,
        "generated_at": timestamp,
        "total_turns": len(sessionLog),
        "log": sessionLog,
    }

    with open(filePath, "w", encoding = "utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii = False)

    console.print(f"\n[green]Report saved:[/green] {filePath}")

def BuildLogEntry(question: str, answer: str, sources: list, inputSafe: bool, outputSafe: bool, safetyNotes: str) -> dict:
    
    return {
        "timestamp": datetime.now().isoformat(),
        "question": question,
        "answer": answer,
        "sources_cited": sources,
        "safety": {
            "input_safe": inputSafe,
            "output_safe": outputSafe,
            "notes": safetyNotes,
        },
    }