
from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import interrupt


class ApprovalState(TypedDict):
    comment: str
    ai_response: str
    status: str
    approved_response: str


def human_approval_node(state: ApprovalState):

    decision = interrupt({
        "message": "Review the AI-generated response",
        "customer_comment": state["comment"],
        "ai_response": state["ai_response"]
    })

    action = decision.get("action")

    if action == "approve":
        return {
            "status": "approved",
            "approved_response": state["ai_response"]
        }

    elif action == "edit":
        edited_response = decision.get("edited_response", "").strip()

        if not edited_response:
            raise ValueError("Edited response cannot be empty.")

        return {
            "status": "approved",
            "approved_response": edited_response
        }

    elif action == "reject":
        return {
            "status": "rejected",
            "approved_response": ""
        }

    raise ValueError("Invalid approval action.")


def build_approval_graph(checkpointer):

    builder = StateGraph(ApprovalState)

    builder.add_node("human_approval", human_approval_node)

    builder.add_edge(START, "human_approval")
    builder.add_edge("human_approval", END)

    return builder.compile(checkpointer=checkpointer)
