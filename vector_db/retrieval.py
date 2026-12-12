from vector_db.config import pc, INDEX_NAME, NAMESPACE

index = pc.index(name=INDEX_NAME)

def search_policies(query: str) -> list:
    """Search RetailMart policies related to returns, replacements,
    refunds, warranties, shipping and membership benefits.

    Args:
        query: Natural language search query.
    """
    response = index.documents.search(
        namespace=NAMESPACE,
        top_k= 3,
        score_by=[
            {
                "type": "embed",
                "field": "chunk-text",
                "query": query
            }
        ],
        include_fields=["chunk-text", "source", "policy_type"]
    )

    results = []

    for match in response.matches:

        results.append({
            "score": match.score,
            "content": match.get("chunk-text"),
            "source": match.get("source"),
            "policy_type": match.get("policy_type")
        })

    return results