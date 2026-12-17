import shutil
from pathlib import Path

import chromadb
import pytest

from kb.embedder import HashEmbedder
from kb.indexer import index_vault
from kb.store import KnowledgeStore
from kb.tools import KnowledgeTools


@pytest.fixture
def vault(tmp_path):
    target = tmp_path / "vault"
    shutil.copytree(Path(__file__).parent / "vault", target)
    return target


@pytest.fixture
def store(tmp_path):
    client = chromadb.PersistentClient(path=str(tmp_path / "chroma"))
    return KnowledgeStore(HashEmbedder(), "test_kb", client=client)


@pytest.fixture
def tools(vault, store):
    index_vault(vault, store)
    return KnowledgeTools(store, vault, top_k=4, max_distance=0.9)
