# Architecture notes
The Streamlit client sends requests to FastAPI. The conversation service retrieves products from persistent ChromaDB, then Qwen generates an evidence-grounded explanation. Product cards display metadata from retrieval rather than model-generated fields.

This starter uses in-memory conversation state and is intended for one API process. Before multi-worker or public production deployment, use shared session storage such as Redis/PostgreSQL, authentication, rate limits, monitoring, HTTPS, secret management, and recommendation evaluation.
