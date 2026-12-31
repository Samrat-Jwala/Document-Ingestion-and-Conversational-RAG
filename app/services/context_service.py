
class ContextService:

    def build_context(self, chunks: list[dict]) -> str:
        if not chunks:
            return "No relevant context was found."

        context_parts = []

        for index, chunk in enumerate(chunks, start=1):
            text = chunk.get("text", "").strip()

            if not text:
                continue

            context_parts.append(
                f"[Source {index}]\n{text}"
            )

        return "\n\n".join(context_parts)


context_service = ContextService()
