import os
from pathlib import Path

MODEL_NAME = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
DEFAULT_INDEX = os.getenv("DEFAULT_INDEX", "flat")
MAX_CPU_THREADS = max(1, int(os.getenv("OMP_NUM_THREADS", os.cpu_count() or 4)))
CORPUS_PATH = Path(__file__).parent / "data" / "corpus.json"
INDEX_DIR = Path(os.getenv("INDEX_DIR", Path(__file__).parent / "data" / "indexes"))
PERSIST_INDEXES = os.getenv("PERSIST_INDEXES", "true").lower() == "true"
RESULT_COLUMNS = ["Rank", "Similarity Score", "Category", "Rating", "Year", "Text"]
