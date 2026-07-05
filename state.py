from typing import TypedDict, Annotated, List, Optional
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    
    messages: Annotated[list, add_messages]

    userQuery: str

    retrievedChunks: List[dict]

    analysisResult: str

    finalAnswer: str

    inputSafe: bool
    outputSafe: bool
    safetyNotes: str

    nextAgent: str

    citedSources: List[str]

    sessionLog: List[dict]

    memoryContext: str

    awaitingApproval: bool
    approvalReason: str