from typing import TypedDict, Literal

from langgraph.graph import StateGraph , START , END

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

from backend.agents.classifier import analyze_comment
from backend.agents.schemas import CommentAnalysis

from backend.agents.response_generator import generate_response

from langgraph.types import interrupt
# 1. Define shared graph state

class FeedbackState(TypedDict):
    comment_id : str
    customer_name : str
    comment : str
    source : str

    analysis : CommentAnalysis
    ai_response : str
    status : str
    approved_response: str 
# 2. Initialize Gemini for response generation

import os

model = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
    temperature=0,
)

# 3. Node: Analyze customer comment

def classify_node(state: FeedbackState):

    analysis = analyze_comment(state["comment"])
    return {
        "analysis": analysis
    }

# 4. Node: Generate customer response

def response_node(state: FeedbackState):

    response = generate_response(
        comment=state["comment"],
        analysis=state["analysis"],
        source=state["source"]
    )

    return {
        "ai_response": response
    }

# 5. Conditional routing: Decide risk


def route_by_risk(state: FeedbackState) -> Literal["auto_reply", "human_review"]:

    analysis = state["analysis"]

    safe_to_auto_reply = (
        analysis.sentiment == "positive" and
        analysis.category == "general_feedback" and
        analysis.priority == "low" and
        analysis.confidence >= 0.85
    )

    if safe_to_auto_reply:
        return "auto_reply"
    else:
        return "human_review"

# 6. Node: Mark for automatic reply

def auto_reply_node(state: FeedbackState):
    return {
        "status": "auto_reply_ready"
    }

# 7. Node: Send to human review

def human_review_node(state: FeedbackState):

    decision = interrupt({
        "message": "Human approval required",
        "comment_id": state["comment_id"],
        "customer_comment": state["comment"],
        "ai_response": state["ai_response"],
        "analysis": state["analysis"].model_dump()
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
# 8. Define the workflow graph
def build_feedback_agent(checkpointer):
    graph = StateGraph(FeedbackState)

    graph.add_node("classify", classify_node)

    graph.add_node("generate_response", response_node)

    graph.add_node("auto_reply", auto_reply_node)

    graph.add_node("human_review", human_review_node)


    graph.add_edge(START, "classify")

    graph.add_edge("classify", "generate_response")

    graph.add_conditional_edges(
        "generate_response",
        route_by_risk,
        {
            "auto_reply": "auto_reply",
            "human_review": "human_review"
        }
    )

    graph.add_edge("auto_reply", END)
    graph.add_edge("human_review", END)

    # 9. Compile graph
    return graph.compile(checkpointer=checkpointer)