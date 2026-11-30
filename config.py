"""Central settings for DocuMind — change models/sizes here only."""
CHAT_MODEL = "gemini-2.5-flash"
EMBED_MODEL = "models/gemini-embedding-001"
CHUNK_SIZE = 1000       # characters per chunk
CHUNK_OVERLAP = 200     # shared characters between neighbouring chunks
CHROMA_DIR = "chroma_db"
