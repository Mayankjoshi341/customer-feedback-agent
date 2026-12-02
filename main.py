from backend.agents.workflow import feedback_agent

while True:
    comment = input("Enter a customer comment: ")
    source = input("Enter the source : ")

    customer_comment = {
        "comment_id": "REV-001",
        "customer_name": "Rahul",
        "comment": comment,
        "source": source,

        "analysis": None,
        "ai_response": "",
        "status": ""
    }

    result = feedback_agent.invoke(customer_comment)

    print("\nCUSTOMER FEEDBACK AGENT")
    print("=" * 40)

    print("Customer:", result["customer_name"])
    print("Comment:", result["comment"])

    print("\nAI ANALYSIS")
    print(result["analysis"].model_dump())

    print("\nGENERATED RESPONSE")
    print(result["ai_response"])

    print("\nWORKFLOW STATUS")
    print(result["status"])
