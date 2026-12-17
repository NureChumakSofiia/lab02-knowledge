import chromadb
import pytest

from kb.embedder import HashEmbedder
from kb.indexer import index_vault
from kb.store import EmbedderMismatch, KnowledgeStore


def test_index_then_search(vault, store):
    report = index_vault(vault, store)
    assert report.added == 6
    assert store.count() == report.chunks
    hits = store.search("useMemo результат обчислення перерахування залежності", k=4)
    assert any(h.path == "Продуктивність/useMemo.md" for h in hits)


def test_incremental_reindex(vault, store):
    initial = index_vault(vault, store)
    calls = store.embedder.calls
    report = index_vault(vault, store)
    assert report.unchanged == 6 and report.chunks == 0
    assert store.embedder.calls == calls

    path = vault / "Продуктивність/useMemo.md"
    path.write_text(path.read_text(encoding="utf-8") + "\nНовий абзац.\n", encoding="utf-8")
    (vault / "Стан і хуки/useEffect.md").unlink()
    report = index_vault(vault, store)
    assert (report.updated, report.deleted, report.unchanged) == (1, 1, 4)
    assert store.embedder.calls == calls + 1
    assert store.count() < initial.chunks
    assert "Стан і хуки/useEffect.md" not in store.indexed_hashes()


def test_filter_by_tag(vault, store):
    index_vault(vault, store)
    hits = store.search("обчислення", k=4, tag="performance")
    assert hits and all(h.path.startswith("Продуктивність/") for h in hits)


def test_embedder_mismatch(tmp_path):
    client = chromadb.PersistentClient(path=str(tmp_path / "db"))
    KnowledgeStore(HashEmbedder(dim=256), "test_models", client=client)
    with pytest.raises(EmbedderMismatch):
        KnowledgeStore(HashEmbedder(dim=128), "test_models", client=client)
