
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command

from backend.agents.workflow import build_feedback_agent


with SqliteSaver.from_conn_string("feedback_checkpoints.db") as checkpointer:

    feedback_agent = build_feedback_agent(checkpointer)

    # ---------------------------------
    # TEST 1: Low-risk product review
    # ---------------------------------

    print("\n========== TEST 1 ==========")

    review_config = {
        "configurable": {
            "thread_id": "REVIEW-001"
        }
    }

    review_input = {
        "comment_id": "REVIEW-001",
        "customer_name": "Rahul",
        "comment": "I love this product. The quality is excellent!",
        "source": "product_review",
        "status": "processing",
        "approved_response": ""
    }

    review_result = feedback_agent.invoke(
        review_input,
        config=review_config
    )

    print("Status:", review_result["status"])
    print("AI Response:", review_result["ai_response"])


    # ---------------------------------
    # TEST 2: Payment complaint
    # ---------------------------------

    print("\n========== TEST 2 ==========")

    ticket_config = {
        "configurable": {
            "thread_id": "TICKET-001"
        }
    }

    ticket_input = {
        "comment_id": "TICKET-001",
        "customer_name": "Amit",
        "comment": "My payment was deducted but my order was not placed.",
        "source": "support_ticket",
        "status": "processing",
        "approved_response": ""
    }

    paused_result = feedback_agent.invoke(
        ticket_input,
        config=ticket_config
    )

    print("Paused result:", paused_result)

    # Human approves the generated response

    approved_result = feedback_agent.invoke(
        Command(resume={"action": "approve"}),
        config=ticket_config
    )

    print("\nAfter approval:")
    print("Status:", approved_result["status"])
    print("Approved response:", approved_result["approved_response"])
