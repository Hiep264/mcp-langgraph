from typing import Dict, Any
from graph.state import GraphState
from ingestion import retriever

def retrieve(state: GraphState) -> Dict[str, Any]:
    """Retrieve relevant documents based on the current question in the graph state."""
    print("----RETRIEVE NODE EXECUTED----")
    question = state["question"]
    documents = retriever.get_relevant_documents(question)
    return {"documents": documents, "question": question}