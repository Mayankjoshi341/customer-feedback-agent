from typing import Literal
from pydantic import BaseModel, Field

class CommentAnalysis(BaseModel):
    sentiment: Literal["positive", "negative", "neutral"]


    category: Literal[
        "delivery",
        "refund",
        "payment",
        "product_quality",
        "safety",
        "account",
        "general_feedback",
        "other"
    ]

    priority: Literal[
        "low",
        "medium",
        "high",
        "critical"
    ]

    confidence : float = Field(
        ge= 0.0,
            le = 1.0,
                description = "Confidence score of the analysis, ranging from 0.0 to 1.0")


class CustomerComment(BaseModel):
    comment_id: str
    customer_name: str
    comment: str
    source: Literal["product_review", "support_ticket"]
