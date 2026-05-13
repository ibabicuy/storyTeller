"""Story text chunker using LlamaIndex SentenceSplitter.

Settings.llm = None is set here at import time to prevent LlamaIndex from
instantiating a default OpenAI LLM. This MUST be set before any LlamaIndex
index construction call.
"""
from __future__ import annotations

import re

from llama_index.core import Settings
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.schema import Document, TextNode

# CRITICAL: disable LlamaIndex default LLM. Without this, VectorStoreIndex
# construction fails when OPENAI_API_KEY is not set (LlamaIndex defaults to OpenAI).
Settings.llm = None

_CHAPTER_RE = re.compile(
    r"^(chapter|part|book|section|prologue|epilogue|act)\s+[\divxlcIVXLC]+",
    re.IGNORECASE | re.MULTILINE,
)


def detect_section_label(full_text: str, char_offset_start: int) -> str | None:
    """Heuristic: look back up to 500 chars from chunk start for a chapter heading."""
    preceding = full_text[max(0, char_offset_start - 500) : char_offset_start]
    matches = list(_CHAPTER_RE.finditer(preceding))
    return matches[-1].group(0).strip() if matches else None


def chunk_story_text(
    text: str,
    chunk_size: int = 512,
    chunk_overlap: int = 64,
) -> list[TextNode]:
    """Split story text into TextNodes with section metadata.

    Uses LlamaIndex SentenceSplitter (token-based, tiktoken).
    Each node gets: chunk_index, char_offset_start, char_offset_end, section_label.
    """
    doc = Document(text=text)
    splitter = SentenceSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    nodes: list[TextNode] = splitter.get_nodes_from_documents([doc])

    for i, node in enumerate(nodes):
        start = node.start_char_idx if node.start_char_idx is not None else 0
        end = node.end_char_idx if node.end_char_idx is not None else len(node.text)
        node.metadata["chunk_index"] = i
        node.metadata["char_offset_start"] = start
        node.metadata["char_offset_end"] = end
        node.metadata["section_label"] = detect_section_label(text, start)

    return nodes
