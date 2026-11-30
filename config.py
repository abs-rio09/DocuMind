"""Central settings for DocuMind — change models/sizes here only."""
CHAT_MODEL = "gemini-3.5-flash-lite"
EMBED_MODEL = "models/gemini-embedding-001"
CHUNK_SIZE = 1000       # characters per chunk
CHUNK_OVERLAP = 200     # shared characters between neighbouring chunks
CHROMA_DIR = "chroma_db"
TOP_K = 4               # chunks retrieved per question
MAX_RETRIES = 2         # total Gemini chat attempts (1 = no retry), so errors show fast
