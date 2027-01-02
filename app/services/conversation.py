from collections import defaultdict
from threading import RLock
from app.core.config import get_settings
from app.services.retriever import ProductRetriever
from app.services.generator import QwenGenerator

class ConversationService:
    def __init__(self):
        self.cfg = get_settings()
        self.retriever = ProductRetriever()
        self.generator = QwenGenerator()
        self.sessions = defaultdict(lambda: {"messages": [], "last_products": []})
        self.lock = RLock()

    def recommend(self, session_id, query, top_k=5):
        with self.lock:
            session = self.sessions[session_id]
            history = session["messages"][-self.cfg.max_history_messages:]
            previous_user = [m["content"] for m in history if m["role"] == "user"][-2:]
            retrieval_query = " ".join(previous_user + [query]) if previous_user and len(query.split()) <= 8 else query
            products = self.retriever.search(retrieval_query, top_k)
            if not products and session["last_products"]:
                products = session["last_products"][:top_k]

            rating_terms = ("highest rating", "highest rated", "best rated", "highest customer rating")
            if products and any(term in query.lower() for term in rating_terms):
                rated = [p for p in (session["last_products"] or products)
                          if p.get("rating") is not None
                          and float(p["rating"]) >= 0]
                if rated:
                        highest = max(float(p["rating"]) for p in rated)
                        products = [p for p in rated if float(p["rating"]) == highest]
                        answer = f"{', '.join(p['title'] for p in products)} has the highest catalogue rating among these results ({highest:.1f}/5)."
                else:
                    answer = "The available catalogue records do not contain usable ratings for comparison."
            else:
                answer = self.generator.generate(query, products, history)

            session["messages"].extend([
                {"role": "user", "content": query},
                {"role": "assistant", "content": answer}
            ])
            if products:
                session["last_products"] = products
            return {"session_id": session_id, "query": query, "answer": answer,
                    "products": products, "conversation_turns": len(session["messages"]) // 2}

    def reset(self, session_id):
        with self.lock:
            self.sessions.pop(session_id, None)
