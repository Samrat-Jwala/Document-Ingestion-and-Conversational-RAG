
from app.services.llm_service import llm_service


class QueryRewritingService:

    def rewrite(
        self,
        query: str,
        history: list[dict],
    ) -> str:

        return llm_service.rewrite_query(
            query=query,
            history=history,
        )


query_rewriting_service = QueryRewritingService()
