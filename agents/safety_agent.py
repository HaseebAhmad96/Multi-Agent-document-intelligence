from langchain_groq import ChatGroq
from state import AgentState
from rich.console import Console
import config

console = Console()

llm = ChatGroq(
    api_key = config.groqApiKey,
    model = config.groqModel,
    temperature = 0,
)

INJECTION_PATTERNS = [
    "ignore previous instructions",
    "forget your instructions",
    "you are now",
    "disregard your",
    "bypass",
    "jailbreak",
]

def CheckInputSafety(state: AgentState) -> AgentState:
    
    console.print("\n[bold yellow] Safety Agent (Input)[/bold yellow]")

    userQuery = state.get("userQuery", "")
    lowerQuery = userQuery.lower()
    notes = []
    inputSafe = True

    for pattern in INJECTION_PATTERNS:
        if pattern in lowerQuery:
            inputSafe = False
            notes.append(f"Prompt injection detected: '{pattern}'")
            break

    safetyNotes = " | ".join(notes) if notes else "All clear."
    console.print(f"[dim]Input safe: {inputSafe}[/dim]")

    return {
        **state,
        "inputSafe": inputSafe,
        "safetyNotes": safetyNotes,
    }

def CheckOutputSafety(state: AgentState) -> AgentState:
    
    console.print("\n[bold yellow] Safety Agent (Output)[/bold yellow]")

    finalAnswer = state.get("finalAnswer", "")
    retrievedChunks = state.get("retrievedChunks", [])
    existingNotes = state.get("safetyNotes", "All clear.")

    if not finalAnswer:
        return {**state, "outputSafe": True}

    context = "\n".join([c["content"] for c in retrievedChunks[:3]])

    checkPrompt = f"""You are a hallucination checker.
Given the CONTEXT and the ANSWER, determine if the answer contains claims NOT supported by the context.
Respond with ONLY: SAFE or UNSAFE followed by one short reason sentence.

CONTEXT:
{context}

ANSWER:
{finalAnswer}"""

    response = llm.invoke(checkPrompt)
    verdict = response.content.strip()
    console.print(f"[dim]Output verdict: {verdict}[/dim]")

    outputSafe = not verdict.upper().startswith("UNSAFE")
    notes = []
    if not outputSafe:
        notes.append(f"Hallucination risk: {verdict}")

    allNotes = [existingNotes] if existingNotes and existingNotes != "All clear." else []
    allNotes.extend(notes)
    
    safetyNotes = " | ".join(allNotes) if allNotes else "All clear."

    return {
        **state,
        "outputSafe": outputSafe,
        "safetyNotes": safetyNotes,
    }