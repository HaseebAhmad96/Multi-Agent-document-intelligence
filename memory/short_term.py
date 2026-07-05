from langgraph.checkpoint.sqlite import SqliteSaver
import sqlite3

def GetCheckpointer() -> SqliteSaver:
   
    conn = sqlite3.connect("checkpoints.db", check_same_thread = False)
    checkpointer = SqliteSaver(conn)
    
    return checkpointer