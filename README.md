#  LangGraph Multi-Agent Intelligence Terminal

Built a supervisor-pattern multi-agent pipeline featuring sequential, parallel, conditional and iterative workflows, short/long-term memory, token streaming, human approval gates, safety checks and auto-generated audit reports - LangGraph, FastMCP,  LangSmith

---

## Architecture

```
User Input
    │
┌─────────────────┐
│  Supervisor     │  -- flags high-stakes -> Human Approval Gate
└────────┬────────┘
         │ (conditional route)
┌────────────────────────────────┐
│  PARALLEL                      │
│  ├─ Safety Agent (input check) │
│  └─ Retriever Agent            │
└────────────────┬───────────────┘
                 │ (conditional: blocked if unsafe)
         ┌───────────────┐
         │ Analyst Agent │
         └──────┬────────┘
                │
         ┌──────────────┐
         │ Writer Agent │ <-- retry (iterative) if output unsafe
         └──────┬───────┘
                │
       ┌─────────────────┐
       │ Safety Agent    │  (output hallucination check)
       └────────┬────────┘
                │
               END -> Session Report saved
```

### Workflow Types Demonstrated

Sequential: Supervisor -> Analyst -> Writer -> Safety 
Parallel: Input Safety + Retriever run together 
Conditional: Route after Supervisor (approval?), after output Safety (retry?) 
Iterative: Writer retries if output safety flags hallucination 

---

## Project Structure

```
langgraph-terminal/
├── main.py                  
├── graph.py                 
├── state.py                 
├── config.py                
├── .env                    
├── requirements.txt
│
├── agents/
│   ├── supervisor_agent.py  
│   ├── retriever_agent.py   
│   ├── analyst_agent.py     
│   ├── writer_agent.py      
│   └── safety_agent.py      
│
├── memory/
│   ├── short_term.py        
│   └── long_term.py         
│
├── tools/
│   ├── mcp_server.py        
│   └── mcp_client.py        
│
├── utils/
│   ├── document_loader.py  
│   ├── vector_store.py      
│   └── report_writer.py     
│
├── input_docs/              
├── reports/                 
├── chroma_db/               
└── checkpoints.db          
```

---

## Setup

### 1. Clone & create virtual environment
```bash
python -m venv venv
source venv/bin/activate        
pip install -r requirements.txt
```

### 2. Configure `.env`
```env
GROQ_API_KEY=your_groq_api_key_here
LANGCHAIN_API_KEY=your_langsmith_api_key_here   
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=langgraph-terminal
```

Get Groq API key free at: https://console.groq.com  
Get LangSmith key free at: https://smith.langchain.com

### 3. Add documents
Drop any `.pdf`, `.txt`, or `.csv` files into the `input_docs/` folder.

### 4. Run the MCP server (separate terminal)
```bash
python tools/mcp_server.py
```

### 5. Run the main app
```bash
python main.py
```

**Options:**
```bash
python main.py --thread my-project     # Named session (resumable)
python main.py --rebuild               # Re-embed all docs
```

---

## Usage

Once running, just type questions:
```
You: What are the main findings in the report?
You: Summarize the CSV data for Q3
```

### Special Commands
```
remember that I am a senior analyst     -> stored as a fact
I prefer bullet point answers           -> stored as preference
show memory                             -> view all stored memory
exit / quit                             -> end session + save report
```

### Human Approval Gate
Queries containing words like `delete`, `remove`, `clear database`, `send email`, etc. will pause and ask for your manual `yes/no` approval before proceeding.

---

## MCP Tools Available

`SummarizeText`: Extracts top N sentences from text 
`CountWords`: Returns word/sentence/char counts 

The MCP server must be running separately on `localhost:8765` (configurable via `.env`).

---

## Session Reports

After every session, a timestamped JSON report is saved to `reports/`:
```json
{
  "thread_id": "default-session",
  "generated_at": "20250628_143022",
  "total_turns": 5,
  "log": [
    {
      "timestamp": "...",
      "question": "...",
      "answer": "...",
      "sources_cited": ["report.pdf"],
      "safety": {
        "input_safe": true,
        "output_safe": true,
        "notes": "All clear."
      }
    }
  ]
}
```

---

## Memory System

Short-term: `checkpoints.db` (SQLite) -> Per thread ID, resumable 
Long-term: `long_term_memory.json` -> Across all sessions 

---

## Tech Stack

LLM: Groq `llama-3.3-70b-versatile` (free) 
Embeddings: `all-MiniLM-L6-v2` (local, free) 
Vector Store: ChromaDB (local) 
Agent Framework: LangGraph 
Memory: SQLite + JSON 
Document Loading: LangChain loaders 
MCP Tools: FastMCP 
Tracing: LangSmith 
Terminal UI: Rich 

---

## Notes

- All credentials are in `.env`, never hardcoded
- The embedding model runs **fully locally** (no API key needed)
- LangSmith tracing is optional; set `LANGCHAIN_TRACING_V2=false` to disable
- The MCP server must be started separately before the main app