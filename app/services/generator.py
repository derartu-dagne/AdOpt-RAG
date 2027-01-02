
import threading
import torch

from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    BitsAndBytesConfig,
)

from app.core.config import get_settings


class QwenGenerator:
    """Product recommendation generator with optional Qwen inference."""

    def __init__(self):
        self.cfg = get_settings()

        # Model is not loaded during initialization.
        self.tokenizer = None
        self.model = None

        self.lock = threading.Lock()

    def _load(self):
        """Load Qwen only when LLM generation is enabled."""

        if not self.cfg.enable_llm:
            return

        if self.model is not None:
            return

        with self.lock:
            if self.model is not None:
                return

            cuda = (
                torch.cuda.is_available()
                and self.cfg.device != "cpu"
            )

            kwargs = {}

            if cuda:
                kwargs["device_map"] = "auto"

                if self.cfg.load_in_4bit:
                    try:
                        kwargs["quantization_config"] = BitsAndBytesConfig(
                            load_in_4bit=True,
                            bnb_4bit_quant_type="nf4",
                            bnb_4bit_use_double_quant=True,
                            bnb_4bit_compute_dtype=torch.float16,
                        )
                    except Exception:
                        kwargs["torch_dtype"] = torch.float16
                else:
                    kwargs["torch_dtype"] = torch.float16

            else:
                kwargs["torch_dtype"] = torch.float32

            self.tokenizer = AutoTokenizer.from_pretrained(
                self.cfg.llm_model
            )

            self.model = AutoModelForCausalLM.from_pretrained(
                self.cfg.llm_model,
                **kwargs,
            )

            if not cuda:
                self.model.to("cpu")

            self.model.eval()

    @staticmethod
    def fallback(query, products):
        """Generate a lightweight response without an LLM."""

        if not products:
            return (
                "I couldn't find suitable products in this catalogue. "
                "Try describing the product type, intended use, "
                "or preferred features."
            )

        names = "; ".join(
            p.get("title", "Untitled product")
            for p in products[:3]
        )

        return (
            f"I found {len(products)} catalogue matches for "
            f"'{query}'. Some options are: {names}. "
            "Check the product descriptions and catalogue ratings "
            "before deciding. This catalogue is not live inventory."
        )

    def generate(self, query, products, history=None):
        """
        Generate recommendations.

        ENABLE_LLM=false:
            Return a lightweight catalogue-grounded response.

        ENABLE_LLM=true:
            Generate a response using Qwen.
        """

        history = history or []

        # --------------------------------------------------
        # MODE 1: RETRIEVAL-ONLY
        # --------------------------------------------------

        if not self.cfg.enable_llm:
            return self.fallback(query, products)

        # --------------------------------------------------
        # MODE 2: LLM GENERATION
        # --------------------------------------------------

        try:
            self._load()

        except Exception as exc:
            return (
                self.fallback(query, products)
                + f" (Qwen generation unavailable: "
                  f"{type(exc).__name__}.)"
            )

        if self.model is None:
            return self.fallback(query, products)

        evidence = "\n\n".join(
            (
                f"Title: {p.get('title', '')}\n"
                f"Category: {p.get('category', '')}\n"
                f"Rating: {p.get('avg_rating', -1)}\n"
                f"Catalogue details: "
                f"{p.get('product_text', '')[:1000]}"
            )
            for p in products
        )

        previous = "\n".join(
            f"{m['role']}: {m['content']}"
            for m in history[-6:]
        )

        prompt = f"""
You are AdOpt-RAG, a conversational product recommendation assistant.

Use only the catalogue evidence.
Never invent price, specifications, ratings, stock, or links.
If evidence is insufficient, say so.
Be concise and answer the latest request.

Conversation:
{previous}

Customer request:
{query}

Catalogue evidence:
{evidence}

Recommendation:
"""

        inputs = self.tokenizer(
            prompt,
            return_tensors="pt",
            truncation=True,
            max_length=4500,
        )

        device = next(self.model.parameters()).device

        inputs = {
            key: value.to(device)
            for key, value in inputs.items()
        }

        with torch.inference_mode():
            output = self.model.generate(
                **inputs,
                max_new_tokens=self.cfg.max_new_tokens,
                do_sample=False,
                repetition_penalty=1.08,
                pad_token_id=self.tokenizer.eos_token_id,
            )

        response = self.tokenizer.decode(
            output[0][inputs["input_ids"].shape[1]:],
            skip_special_tokens=True,
        ).strip()

        return response or self.fallback(query, products)
