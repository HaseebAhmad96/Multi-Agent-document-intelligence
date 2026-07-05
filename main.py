import argparse
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

import config
from utils.document_loader import LoadDocumentsFromFolder, ChunkDocuments
from utils.vector_store import BuildVectorStore, LoadVectorStore
from utils.report_writer import SaveSessionReport, BuildLogEntry
from memory.short_term import GetCheckpointer
from memory.long_term import LoadLongTermMemory, AddToMemory, FormatMemoryContext

from agents.retriever_agent import SetVectorStore
from graph import BuildGraph

console = Console()

def PrintBanner():
    console.print(Panel.fit(
        "[bold cyan]LangGraph Multi-Agent Intelligence Terminal[/bold cyan]\n"
        "[dim]Supervisor · Retriever · Analyst · Writer · Safety[/dim]",
        border_style = "cyan",
    ))

def SetupVectorStore(rebuild: bool):
    
    chromaPath = Path(config.chromaPersistDir)

    if chromaPath.exists() and not rebuild:
        console.print("[cyan]Loading existing vector store...[/cyan]")
        return LoadVectorStore()

    console.print("[cyan]Building vector store from input documents...[/cyan]")
    docs = LoadDocumentsFromFolder(config.inputFolder)

    if not docs:
        console.print(
            f"[yellow]No documents found. Add PDF/TXT/CSV files to "
            f"'{config.inputFolder}/' and restart.[/yellow]"
        )
        return None

    chunks = ChunkDocuments(docs)
    return BuildVectorStore(chunks)

def HandleMemoryCommand(userInput: str, memoryData: dict) -> bool:
   
    lower = userInput.lower().strip()

    if lower.startswith("remember that "):
        fact = userInput[len("remember that "):].strip()
        AddToMemory(memoryData, "facts", fact)
        console.print(f"[green] Remembered:[/green] {fact}")
        
        return True

    if lower.startswith("i prefer "):
        pref = userInput[len("i prefer "):].strip()
        AddToMemory(memoryData, "preferences", pref)
        console.print(f"[green] Preference saved:[/green] {pref}")
        
        return True

    if lower == "show memory":
        console.print("[bold]Long-term memory:[/bold]")
        console.print(f"Facts: {memoryData.get('facts', [])}")
        console.print(f"Preferences: {memoryData.get('preferences', [])}")
        
        return True

    return False

def RunSession(threadId: str, compiledGraph, memoryData: dict) -> list:
    
    sessionLog = []
    graphConfig = {"configurable": {"thread_id": threadId}}

    console.print(f"\n[dim]Thread: [bold]{threadId}[/bold] | Commands: 'show memory', 'exit'[/dim]")

    memoryContext = FormatMemoryContext(memoryData)
    if memoryContext:
        console.print(f"[dim]Memory: {memoryContext[:100]}{'...' if len(memoryContext) > 100 else ''}[/dim]")

    while True:
        try:
            userInput = Prompt.ask("\n[bold cyan]You[/bold cyan]").strip()
            
        except (KeyboardInterrupt, EOFError):
            break

        if not userInput:
            continue

        if userInput.lower() in {"exit", "quit", "bye"}:
            break

        if HandleMemoryCommand(userInput, memoryData):
            memoryContext = FormatMemoryContext(memoryData)
            continue

        initialState: dict = {
            "messages": [{"role": "user", "content": userInput}],
            "userQuery": userInput,
            "retrievedChunks": [],
            "analysisResult": "",
            "finalAnswer": "",
            "inputSafe": True,
            "outputSafe": True,
            "safetyNotes": "",
            "nextAgent": "",
            "citedSources": [],
            "sessionLog": sessionLog,
            "memoryContext": memoryContext,
            "awaitingApproval": False,
            "approvalReason": "",
        }

        finalState = compiledGraph.invoke(initialState, config = graphConfig)

        sources = finalState.get("citedSources", [])
        if sources:
            console.print(f"\n[dim] Sources: {', '.join(sources)}[/dim]")

        safetyNotes = finalState.get("safetyNotes", "")
        if safetyNotes and safetyNotes != "All clear.":
            console.print(f"[yellow]\t Safety: {safetyNotes}[/yellow]")

        logEntry = BuildLogEntry(
            question = userInput,
            answer = finalState.get("finalAnswer", ""),
            sources = sources,
            inputSafe = finalState.get("inputSafe", True),
            outputSafe = finalState.get("outputSafe", True),
            safetyNotes = safetyNotes,
        )
        sessionLog.append(logEntry)

    return sessionLog

def Main():
    parser = argparse.ArgumentParser(description = "LangGraph Multi-Agent Terminal")
    parser.add_argument("--thread", default = config.defaultThreadId, help = "Session thread ID")
    parser.add_argument("--rebuild", action = "store_true", help = "Force rebuild of vector store")
    args = parser.parse_args()

    PrintBanner()

    vectorStore = SetupVectorStore(rebuild = args.rebuild)
    if vectorStore:
        SetVectorStore(vectorStore)

    checkpointer = GetCheckpointer()
    compiledGraph = BuildGraph(checkpointer)
    memoryData = LoadLongTermMemory()

    sessionLog = RunSession(
        threadId = args.thread,
        compiledGraph = compiledGraph,
        memoryData = memoryData,
    )

    if sessionLog:
        SaveSessionReport(sessionLog, args.thread)

    console.print("\n[bold cyan]Goodbye.[/bold cyan]")

if __name__ == "__main__":
    Main()