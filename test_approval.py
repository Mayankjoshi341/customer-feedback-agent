
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command

from backend.routes.approvals import build_approval_graph


with SqliteSaver.from_conn_string("approval_checkpoints.db") as checkpointer:

    approval_graph = build_approval_graph(checkpointer)

    config = {
        "configurable": {
            "thread_id": "REVIEW-001"
        }
    }

    # Start approval workflow
    initial_state = {
        "comment": "My payment was deducted but my order was not placed.",
        "ai_response": "We understand your concern. Our support team will look into this.",
        "status": "pending_human_review",
        "approved_response": ""
    }

    paused_result = approval_graph.invoke(
        initial_state,
        config=config
    )

    print("PAUSED WORKFLOW:")
    print(paused_result)

    # Resume after human approval
    resumed_result = approval_graph.invoke(
        Command(resume={"action": "approve"}),
        config=config
    )

    print("\nRESUMED WORKFLOW:")
    print(resumed_result)
