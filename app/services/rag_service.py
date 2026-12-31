
from sqlalchemy.orm import Session

from app.services.retrieval_service import retrieval_service
from app.services.context_service import context_service
from app.services.llm_service import llm_service
from app.services.conversation_service import conversation_service
from app.services.redis_service import redis_service
from app.services.booking_service import booking_service


class RAGService:

    AFFIRMATIVE = {
        "yes", "yes please", "confirm", "confirm it",
        "book it", "go ahead", "sure", "proceed",
        "i confirm",
    }

    NEGATIVE = {
        "no", "no thanks", "cancel", "cancel it",
        "do not book", "don't book",
    }

    def answer_question(
        self,
        query: str,
        conversation_id: str,
        top_k: int = 5,
        document_id: str | None = None,
        db: Session | None = None,
    ) -> dict:

        if not query.strip():
            raise ValueError("Question cannot be empty.")

        history = conversation_service.get_history(conversation_id)
        state = redis_service.get_booking_state(conversation_id)

        result = None

        # Continue an existing booking workflow.
        if state:
            status = state.get("_status")
            normalized = " ".join(query.lower().strip().split())

            if status == "awaiting_confirmation":
                if normalized in self.AFFIRMATIVE:
                    if db is None:
                        raise ValueError("Database session is required.")

                    result = booking_service.confirm_booking(
                        db=db,
                        conversation_id=conversation_id,
                        confirmed=True,
                    )

                elif normalized in self.NEGATIVE:
                    result = booking_service.confirm_booking(
                        db=db,
                        conversation_id=conversation_id,
                        confirmed=False,
                    )

                else:
                    result = booking_service.collect_details(
                        conversation_id=conversation_id,
                        message=query,
                        history=history,
                    )

            else:
                result = booking_service.collect_details(
                    conversation_id=conversation_id,
                    message=query,
                    history=history,
                )

        # Detect a new booking request.
        elif llm_service.detect_booking_intent(query, history):
            result = booking_service.collect_details(
                conversation_id=conversation_id,
                message=query,
                history=history,
            )

        # Normal RAG question.
        else:
            search_query = llm_service.rewrite_query(query, history)

            chunks = retrieval_service.retrieve(
                query=search_query,
                top_k=top_k,
                document_id=document_id,
            )

            context = context_service.build_context(chunks)

            if not chunks:
                answer = (
                    "I couldn't find relevant information "
                    "in the uploaded documents."
                )
            else:
                answer = llm_service.generate_response(
                    query=query,
                    context=context,
                    history=history,
                )

            result = {
                "status": "answered",
                "message": answer,
                "search_query": search_query,
                "sources": chunks,
            }

        # Store booking and RAG exchanges in the same chat history.
        conversation_service.add_exchange(
            conversation_id=conversation_id,
            user_message=query,
            assistant_message=result["message"],
        )

        return {
            "conversation_id": conversation_id,
            "question": query,
            "search_query": result.get("search_query", query),
            "answer": result["message"],
            "status": result["status"],
            "sources": result.get("sources", []),
        }


rag_service = RAGService()
