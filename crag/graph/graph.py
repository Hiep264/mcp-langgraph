from dotenv import load_dotenv
from langgraph.graph import START, END, StateGraph
from graph.consts import WEBSEARCH, GENERATE, GRADE_DOCUMENTS, RETRIEVE
from graph.nodes import generate, grade_documents, retrieve, web_search
from graph.state import GraphState
load_dotenv()

def decide_to_generate(state):
    print("Deciding whether to generate based on web_search flag:", state["web_search"])
    if state["web_search"]:
        print("Web search is enabled; skipping generation.")
        return WEBSEARCH
    else:
        print("Web search is disabled; proceeding to generate.")
        return GENERATE
    
workflow = StateGraph(GraphState)
workflow.add_node(RETRIEVE, retrieve)
workflow.add_node(GRADE_DOCUMENTS, grade_documents)
workflow.add_node(GENERATE, generate)
workflow.add_node(WEBSEARCH, web_search)

workflow.set_entry_point(RETRIEVE)
workflow.add_edge(RETRIEVE, GRADE_DOCUMENTS)
workflow.add_conditional_edges(
    GRADE_DOCUMENTS,
    decide_to_generate,
    {
        GENERATE: GENERATE,
        WEBSEARCH: WEBSEARCH
    }
)
workflow.add_edge(WEBSEARCH, GENERATE)
workflow.add_edge(GENERATE, END)

app = workflow.compile()
app.get_graph().draw_mermaid_png(output_file_path="graph/graph.png")