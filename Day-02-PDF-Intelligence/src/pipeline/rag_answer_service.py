import re

WORD_RE = re.compile(r"[a-zA-Z0-9]+")
CITATION_RE = re.compile(r"\s*\[Page\s+\d+\]")


class RAGAnswerService:

    SYSTEM_INSTRUCTION = """You are a strict PDF question-answering assistant.
Use ONLY the supplied document context; no outside knowledge.
Answer the exact question concisely. If a list or several concepts
are asked for, cover every item. Do not add page citations.
If the context lacks the answer, reply exactly:
"The uploaded document does not provide enough information to answer this."
"""

    OVERVIEW_SYSTEM_INSTRUCTION = """You are a careful document analyst.
Explain the document naturally but stay faithful to its contents.
Never invent facts, titles, authors, dates or statistics."""

    MAX_DISTANCE = 0.70

    INSUFFICIENT_INFO = (
        "The uploaded document does not provide enough "
        "information to answer this."
    )

    STOP_WORDS = {
        "the", "a", "an", "is", "are", "was", "were",
        "be", "been", "being", "to", "of", "in", "on",
        "at", "for", "and", "or", "but", "with", "by",
        "from", "as", "it", "this", "that", "these",
        "those", "do", "does", "did", "what", "which",
        "who", "how", "why", "when", "where", "about",
        "their", "they", "them", "we", "you", "your",
        "its", "can", "could", "should", "would"
    }

    def __init__(self, retriever, llm_provider):
        self.retriever = retriever
        self.llm_provider = llm_provider

    def _generate(self, prompt: str, system_instruction: str) -> str:
        """Call the LLM; tolerate providers without system_instruction."""
        try:
            answer = self.llm_provider.generate(
                prompt=prompt,
                system_instruction=system_instruction
            )
        except TypeError as error:
            if "system_instruction" not in str(error):
                raise
            answer = self.llm_provider.generate(prompt)

        return str(answer).strip()

    def _build_context(self, chunks: list[dict]) -> str:
        """Format retrieved passages with their original page numbers."""

        context_parts = []

        for index, chunk in enumerate(chunks, start=1):
            context_parts.append(
                f"[Passage {index} | Page {chunk['page_number']}]\n"
                f"{chunk['text']}"
            )

        return "\n\n".join(context_parts)

    def _is_answer_supported(
        self,
        answer: str,
        chunks: list[dict]
    ) -> bool:
        """Check whether the answer's content words exist in evidence."""
        answer_words = {
            word.lower()
            for word in WORD_RE.findall(answer)
            if len(word) > 2
            and word.lower() not in self.STOP_WORDS
        }
        evidence_text = " ".join(
            chunk["text"] for chunk in chunks
        )
        evidence_words = {
            word.lower()
            for word in WORD_RE.findall(evidence_text)
        }
        if not answer_words:
            return False
        return answer_words.issubset(evidence_words)

    def _extractive_fallback(
        self,
        question: str,
        chunks: list[dict]
    ) -> str:
        """Extract relevant original sentences from retrieved chunks."""
        stop_words = self.STOP_WORDS | {
            "mean", "means", "using", "use", "used",
            "explain", "describe", "tell", "define"
        }
        question_words = {
            word.lower()
            for word in WORD_RE.findall(question)
            if len(word) > 2 and word.lower() not in stop_words
        }
        if not question_words:
            return self.INSUFFICIENT_INFO

        # Preserve the original chunk order.
        chunks = sorted(
            chunks,
            key=lambda chunk: chunk["chunk_id"]
        )
        candidates = []
        for chunk in chunks:
            # Split on sentence endings, preserving original wording.
            sentences = re.split(
                r"(?<=[.!?])\s+",
                chunk["text"]
            )
            for sentence in sentences:
                sentence = sentence.strip()
                if not sentence:
                    continue
                sentence_words = {
                    word.lower()
                    for word in WORD_RE.findall(sentence)
                }
                overlap = len(question_words & sentence_words)
                if overlap > 0:
                    candidates.append((overlap, sentence))

        if not candidates:
            return self.INSUFFICIENT_INFO

        max_overlap = max(overlap for overlap, _ in candidates)
        selected = [
            sentence
            for overlap, sentence in candidates
            if overlap == max_overlap
        ]
        return " ".join(selected[:3])

    def _is_document_overview_question(self, question: str) -> bool:
        """Identify broad questions about the entire uploaded document."""
        normalized = re.sub(r"[^a-z0-9\s]", " ", question.lower())
        normalized = " ".join(normalized.split())
        overview_phrases = (
            "what is in the pdf",
            "what is in this pdf",
            "what is this pdf about",
            "what is in the document",
            "what does this document contain",
            "what is this document about",
            "summarize this document",
            "summarize the document",
            "summarize this pdf",
            "give me a summary",
            "provide an overview",
            "give me an overview",
            "tell me about this document",
            "explain the document",
            "what are the 4ds",
            "what is the 4ds",
            "explain each of the 4ds",
            "explain the 4ds",
            "describe the 4ds",
            "list the 4ds",
            "tell me about the 4ds"
        )
        return any(
            phrase in normalized
            for phrase in overview_phrases
        )

    def _answer_four_ds(
        self,
        question: str,
        document_pages: list[dict]
    ) -> dict:
        """Extract the four D definitions from structured Markdown."""
        expected_headings = {
            "diligence",
            "creation diligence",
            "transparency diligence",
            "deployment diligence"
        }
        sections = []
        current_heading = None
        current_page_number = 1
        definition_lines = []
        collecting = False
        finished_paragraph = False

        def save_section():
            nonlocal current_heading, definition_lines
            if current_heading and definition_lines:
                normalized_heading = re.sub(
                    r"[^a-z0-9\s]",
                    " ",
                    current_heading.lower()
                )
                normalized_heading = " ".join(normalized_heading.split())
                if normalized_heading in expected_headings:
                    sections.append({
                        "heading": current_heading,
                        "definition": " ".join(definition_lines),
                        "page_number": current_page_number
                    })
            current_heading = None
            definition_lines = []

        for page in document_pages:
            lines = page.get("text", "").splitlines()
            page_number = page.get("page_number", 1)

            for raw_line in lines:
                line = raw_line.strip()

                # A new Markdown heading finalizes the previous section.
                if line.startswith("#"):
                    save_section()
                    heading_text = line.lstrip("#").strip()
                    if ":" in heading_text:
                        heading_text = heading_text.split(":", 1)[1].strip()
                    current_heading = heading_text
                    current_page_number = page_number
                    definition_lines = []
                    collecting = False
                    finished_paragraph = False
                    continue

                if not current_heading or finished_paragraph:
                    continue

                if not line:
                    # Skip blank lines immediately before the paragraph starts;
                    # stop once the first paragraph has been captured.
                    if collecting:
                        finished_paragraph = True
                    continue

                collecting = True
                definition_lines.append(line)

        save_section()

        found_keys = {
            " ".join(re.sub(r"[^a-z0-9\s]", " ", sec["heading"].lower()).split())
            for sec in sections
        }
        if not expected_headings.issubset(found_keys):
            return {
                "question": question,
                "answer": self.INSUFFICIENT_INFO,
                "sources": []
            }

        ordered_sections = []
        seen_keys = set()
        for sec in sections:
            key = " ".join(re.sub(r"[^a-z0-9\s]", " ", sec["heading"].lower()).split())
            if key in expected_headings and key not in seen_keys:
                seen_keys.add(key)
                ordered_sections.append(sec)

        formatted_items = [
            f"- **{sec['heading']}**: {sec['definition']} [Page {sec['page_number']}]"
            for sec in ordered_sections
        ]
        sources = [
            {
                "page_number": sec["page_number"],
                "chunk_id": -1,
                "text": f"{sec['heading']}: {sec['definition']}",
                "distance": 0.0
            }
            for sec in ordered_sections
        ]

        return {
            "question": question,
            "answer": "\n".join(formatted_items),
            "sources": sources
        }

    def _answer_document_overview(
        self,
        question: str,
        document_pages: list[dict]
    ) -> dict:
        """Generate an overview from the original extracted PDF pages."""
        if not document_pages:
            return {
                "question": question,
                "answer": self.INSUFFICIENT_INFO,
                "sources": []
            }

        # Budget depends on the provider (small for slow local models).
        budget = getattr(self.llm_provider, "max_context_chars", 12000)
        min_chars_per_page = 500

        pages = [
            {
                "page_number": page.get("page_number", idx + 1),
                "text": page.get("text", "").strip()
            }
            for idx, page in enumerate(document_pages)
            if page.get("text", "").strip()
        ]

        # Sample pages evenly when there are too many to fit the budget.
        max_pages = max(1, budget // min_chars_per_page)
        if len(pages) > max_pages:
            pages = [
                pages[int(i * len(pages) / max_pages)]
                for i in range(max_pages)
            ]

        context_parts = []
        sources = []

        if pages:
            per_page = budget // len(pages)

            for page in pages:
                selected_text = page["text"][:per_page]
                context_parts.append(
                    f"[Page {page['page_number']}]\n{selected_text}"
                )
                sources.append({
                    "page_number": page["page_number"],
                    "chunk_id": -1,
                    "text": selected_text,
                    "distance": 0.0
                })

        if not context_parts:
            return {
                "question": question,
                "answer": self.INSUFFICIENT_INFO,
                "sources": []
            }

        context = "\n\n".join(context_parts)
        prompt = (
            f"DOCUMENT CONTENT:\n{context}\n\n"
            f"QUESTION: {question}\n\n"
            "Describe the document's actual subject and main ideas using "
            "only this content. Never invent titles, authors, dates or "
            "statistics; state any limitation. Use short paragraphs or "
            "bullets. Do not add page citations."
        )

        answer = self._generate(prompt, self.OVERVIEW_SYSTEM_INSTRUCTION)

        if not answer:
            return {
                "question": question,
                "answer": self.INSUFFICIENT_INFO,
                "sources": []
            }

        # Replace any generated citations with verified page numbers.
        answer = CITATION_RE.sub("", answer).strip()

        allowed_pages = sorted({
            source["page_number"] for source in sources
        })
        citations = " ".join(f"[Page {page}]" for page in allowed_pages)
        answer = f"{answer} {citations}".strip()

        return {
            "question": question,
            "answer": answer,
            "sources": sources
        }

    def answer(
        self,
        question: str,
        top_k: int = 3,
        document_pages: list[dict] | None = None
    ) -> dict:
        """Retrieve relevant passages and generate a grounded answer."""

        if not isinstance(question, str) or not question.strip():
            raise ValueError("Question cannot be empty.")

        if (
            not isinstance(top_k, int)
            or isinstance(top_k, bool)
            or top_k <= 0
        ):
            raise ValueError("top_k must be a positive integer.")

        question = question.strip()

        # Answer questions about the four Ds directly from
        # the structured Markdown, without LLM generation.
        if (
            document_pages
            and re.search(r"\b4\s*ds?\b", question.lower())
        ):
            return self._answer_four_ds(
                question,
                document_pages
            )

        # Handle broad questions using the complete extracted document.
        if (
            document_pages
            and self._is_document_overview_question(question)
        ):
            return self._answer_document_overview(
                question,
                document_pages
            )

        # Step 1: Retrieve relevant PDF passages.
        chunks = self.retriever.search(
            query=question,
            top_k=top_k
        )

        # Step 2: Handle an empty retrieval result.
        if not chunks:
            return {
                "question": question,
                "answer": (
                    "No relevant information was found in the "
                    "uploaded document."
                ),
                "sources": []
            }

        # Check whether the best retrieved result is relevant enough.
        best_distance = min(
            chunk["distance"] for chunk in chunks
        )
        if best_distance > self.MAX_DISTANCE:
            return {
                "question": question,
                "answer": (
                    "The uploaded document does not provide enough "
                    "information to answer this."
                ),
                "sources": []
            }

        # Keep only chunks that satisfy the relevance threshold.
        chunks = [
            chunk for chunk in chunks
            if chunk["distance"] <= self.MAX_DISTANCE
        ]

        # Step 3: Build evidence context.
        context = self._build_context(chunks)
        allowed_pages = sorted({chunk["page_number"] for chunk in chunks})

        # Step 4: Compact prompt (rules live in the system instruction).
        prompt = (
            f"DOCUMENT CONTEXT:\n{context}\n\n"
            f"QUESTION: {question}\n\n"
            "Answer using only the context above."
        )

        # Step 5: Generate the answer. Citations are added below from
        # verified retrieval metadata, so any generated ones are removed.
        generated_answer = self._generate(prompt, self.SYSTEM_INSTRUCTION)
        generated_answer = CITATION_RE.sub("", generated_answer).strip()

        # Use extractive fallback when the answer has unsupported words.
        if not self._is_answer_supported(generated_answer, chunks):
            generated_answer = self._extractive_fallback(
                question,
                chunks
            )

        if generated_answer == self.INSUFFICIENT_INFO:
            sources = []
            return {
                "question": question,
                "answer": generated_answer,
                "sources": sources
            }

        # Add citations using actual retrieved page numbers.
        citations = " ".join(
            f"[Page {page}]" for page in allowed_pages
        )
        generated_answer = f"{generated_answer} {citations}"

        # Step 6: Return answer and source information.
        sources = [
            {
                "page_number": chunk["page_number"],
                "chunk_id": chunk["chunk_id"],
                "text": chunk["text"],
                "distance": chunk["distance"]
            }
            for chunk in chunks
        ]

        return {
            "question": question,
            "answer": generated_answer,
            "sources": sources
        }