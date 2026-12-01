from backend.agents.classifier import analyze_comment 
comment = """
I ordered this product five days ago.
It still hasn't arrived and customer support
is not responding.
"""

result = analyze_comment(comment)


print("\nCUSTOMER FEEDBACK ANALYSIS")
print("--------------------------")

print("Sentiment:", result.sentiment)
print("Category:", result.category)
print("Priority:", result.priority)
print("Confidence:", result.confidence)
print("Summary:", result.summary)
