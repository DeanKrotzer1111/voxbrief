"""Semantic search service using ChromaDB and OpenAI embeddings."""

from __future__ import annotations

import logging
from typing import Any

import chromadb
import openai
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.config import settings
from backend.app.models.meeting import Meeting
from backend.app.models.transcript import Transcript, TranscriptSegment
from backend.app.schemas.search import SearchResult

logger = logging.getLogger(__name__)


class SearchService:
    """Provides semantic search across meeting transcripts using vector embeddings."""

    def __init__(self) -> None:
        self.openai_client = openai.AsyncOpenAI(api_key=settings.openai_api_key)
        self._chroma_client: chromadb.ClientAPI | None = None
        self._collection: chromadb.Collection | None = None

    @property
    def chroma_client(self) -> chromadb.ClientAPI:
        if self._chroma_client is None:
            self._chroma_client = chromadb.PersistentClient(
                path=settings.chroma_persist_dir
            )
        return self._chroma_client

    @property
    def collection(self) -> chromadb.Collection:
        if self._collection is None:
            self._collection = self.chroma_client.get_or_create_collection(
                name="transcript_segments",
                metadata={"hnsw:space": "cosine"},
            )
        return self._collection

    async def get_embedding(self, text: str) -> list[float]:
        """Generate an embedding vector for the given text."""
        response = await self.openai_client.embeddings.create(
            model=settings.embedding_model,
            input=text,
        )
        return response.data[0].embedding

    async def index_transcript(self, db: AsyncSession, meeting_id: int) -> int:
        """Index all transcript segments for a meeting into the vector store."""
        result = await db.execute(
            select(Transcript).where(Transcript.meeting_id == meeting_id)
        )
        transcript = result.scalar_one_or_none()
        if transcript is None:
            return 0

        result = await db.execute(select(Meeting).where(Meeting.id == meeting_id))
        meeting = result.scalar_one()

        documents: list[str] = []
        metadatas: list[dict[str, Any]] = []
        ids: list[str] = []

        for segment in transcript.segments:
            if not segment.text.strip():
                continue
            documents.append(segment.text)
            metadatas.append(
                {
                    "meeting_id": meeting_id,
                    "meeting_title": meeting.title,
                    "speaker_label": segment.speaker_label,
                    "start_time": segment.start_time,
                    "end_time": segment.end_time,
                    "segment_id": segment.id,
                }
            )
            ids.append(f"meeting-{meeting_id}-seg-{segment.id}")

        if not documents:
            return 0

        # Generate embeddings in batches
        batch_size = 100
        all_embeddings: list[list[float]] = []
        for i in range(0, len(documents), batch_size):
            batch = documents[i : i + batch_size]
            response = await self.openai_client.embeddings.create(
                model=settings.embedding_model,
                input=batch,
            )
            all_embeddings.extend([d.embedding for d in response.data])

        self.collection.upsert(
            documents=documents,
            metadatas=metadatas,  # type: ignore[arg-type]
            ids=ids,
            embeddings=all_embeddings,
        )

        logger.info("Indexed %d segments for meeting %d", len(documents), meeting_id)
        return len(documents)

    async def search(
        self,
        query: str,
        meeting_id: int | None = None,
        limit: int = 10,
    ) -> list[SearchResult]:
        """Perform semantic search across indexed transcripts."""
        query_embedding = await self.get_embedding(query)

        where_filter: dict[str, Any] | None = None
        if meeting_id is not None:
            where_filter = {"meeting_id": meeting_id}

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=limit,
            where=where_filter,
            include=["documents", "metadatas", "distances"],
        )

        search_results: list[SearchResult] = []
        if results["documents"] and results["metadatas"] and results["distances"]:
            for doc, meta, dist in zip(
                results["documents"][0],
                results["metadatas"][0],
                results["distances"][0],
            ):
                search_results.append(
                    SearchResult(
                        meeting_id=meta["meeting_id"],
                        meeting_title=meta["meeting_title"],
                        segment_text=doc,
                        speaker_label=meta["speaker_label"],
                        start_time=meta["start_time"],
                        end_time=meta["end_time"],
                        relevance_score=1.0 - dist,  # cosine distance -> similarity
                    )
                )

        return search_results

    async def delete_meeting_index(self, meeting_id: int) -> None:
        """Remove all indexed segments for a given meeting."""
        try:
            self.collection.delete(where={"meeting_id": meeting_id})
        except Exception:
            logger.warning("Failed to delete index for meeting %d", meeting_id)


search_service = SearchService()
