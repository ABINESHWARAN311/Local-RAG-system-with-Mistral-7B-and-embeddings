import os
import logging
from pathlib import Path
from typing import List, Dict, Optional
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, AutoConfig, BitsAndBytesConfig
from config import LLM_MODEL, MAX_NEW_TOKENS, TEMPERATURE, TOP_P, QUANTIZATION, DEVICE

logger = logging.getLogger(__name__)


class LLMInterface:
    """Interface for local LLM inference with quantization support"""

    def __init__(self):
        self.device = DEVICE if torch.cuda.is_available() else "cpu"
        self.model = None
        self.tokenizer = None
        self.quantization = QUANTIZATION
        # Don't load model on init - lazy load when needed
        logger.info("LLM interface initialized (lazy loading)")

    def _ensure_model_loaded(self):
        """Lazy load the model when first needed"""
        if self.model is None:
            self._load_model()

    def _load_model(self):
        """Load LLM model with optional quantization"""
        try:
            logger.info(f"Loading LLM on {self.device}: {LLM_MODEL}")
            logger.info(f"Quantization: {self.quantization}")

            # For local models with tokenizer/model subfolders
            tokenizer_path = Path(LLM_MODEL) / "tokenizer"
            model_path = Path(LLM_MODEL) / "model"

            # Use appropriate path (local subfolder or HF path)
            tokenizer_load_path = tokenizer_path if tokenizer_path.exists() else Path(LLM_MODEL)
            model_load_path = model_path if model_path.exists() else Path(LLM_MODEL)

            logger.info(f"Loading tokenizer from: {tokenizer_load_path}")
            logger.info(f"Loading model from: {model_load_path}")

            self.tokenizer = self._load_tokenizer(tokenizer_load_path)

            # Configure quantization if needed
            model_kwargs = {
                "device_map": "auto",
                "trust_remote_code": True,
            }

            if self.quantization == "4bit" and self.device == "cuda":
                quantization_config = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_compute_dtype=torch.float16,
                    bnb_4bit_use_double_quant=True,
                    bnb_4bit_quant_type="nf4"
                )
                model_kwargs["quantization_config"] = quantization_config
                logger.info("Using 4-bit quantization")

            elif self.quantization == "8bit" and self.device == "cuda":
                model_kwargs["load_in_8bit"] = True
                logger.info("Using 8-bit quantization")

            # Local model roots may omit config.json if the weights were moved into a subfolder.
            # In that case, try to load config from the parent LLM_MODEL if available.
            if not (model_load_path / "config.json").exists():
                try:
                    model_kwargs["config"] = AutoConfig.from_pretrained(LLM_MODEL)
                    logger.info(f"Loaded model config from {LLM_MODEL}")
                except Exception as config_exc:
                    logger.warning(
                        f"Could not load config from {LLM_MODEL}: {config_exc}. "
                        "If using a local model path, ensure config.json exists in the model root."
                    )

            self.model = AutoModelForCausalLM.from_pretrained(
                model_load_path,
                **model_kwargs
            )

            logger.info("LLM model loaded successfully")

        except Exception as e:
            logger.error(f"Error loading LLM: {e}")
            raise

    def _load_tokenizer(self, tokenizer_load_path: Path):
        """Try standard AutoTokenizer, then fall back to local Mistral tokenizer support."""
        try:
            return AutoTokenizer.from_pretrained(tokenizer_load_path, trust_remote_code=True)
        except ValueError as e:
            if tokenizer_load_path.is_dir():
                tokenizer_file = None
                for candidate in ["tokenizer.model", "tokenizer.json"]:
                    candidate_path = tokenizer_load_path / candidate
                    if candidate_path.exists():
                        tokenizer_file = candidate_path
                        break

                if tokenizer_file is not None:
                    logger.info(f"Falling back to MistralCommonTokenizer using: {tokenizer_file}")
                    try:
                        from transformers.tokenization_mistral_common import MistralCommonTokenizer
                    except ImportError as import_err:
                        raise ImportError(
                            "Local Mistral tokenizer support requires `mistral-common[sentencepiece]`. "
                            "Install it with `pip install \"mistral-common[sentencepiece]\"`."
                        ) from import_err

                    return MistralCommonTokenizer(str(tokenizer_file))
            raise

    def generate_response(
        self,
        prompt: str,
        max_length: int = MAX_NEW_TOKENS,
        temperature: float = TEMPERATURE,
        top_p: float = TOP_P
    ) -> str:
        """
        Generate response from the LLM
        """
        try:
            inputs = self.tokenizer(prompt, return_tensors="pt", add_special_tokens=False)
            input_ids = inputs["input_ids"][0]

            # Keep the final part of the prompt so the question and end-of-context remain.
            max_input_tokens = max(self.tokenizer.model_max_length - max_length, 1)
            if len(input_ids) > max_input_tokens:
                logger.warning(
                    f"Prompt exceeds model max length ({self.tokenizer.model_max_length}). "
                    f"Truncating to last {max_input_tokens} tokens."
                )
                input_ids = input_ids[-max_input_tokens:]

            inputs = {
                "input_ids": input_ids.unsqueeze(0).to(self.device),
                "attention_mask": torch.ones((1, len(input_ids)), dtype=torch.long, device=self.device)
            }

            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=max_length,
                    temperature=temperature,
                    top_p=top_p,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id,
                    num_return_sequences=1,
                )

            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            # Remove the prompt from the response if the prompt is still present.
            if response.startswith(self.tokenizer.decode(inputs["input_ids"][0], skip_special_tokens=True)):
                prompt_text = self.tokenizer.decode(inputs["input_ids"][0], skip_special_tokens=True)
                response = response[len(prompt_text):].strip()
            return response

        except Exception as e:
            logger.error(f"Error generating response: {e}")
            raise

    def build_rag_prompt(
        self,
        query: str,
        context_docs: List[Dict],
        system_message: str = ""
    ) -> str:
        """
        Build RAG prompt with retrieved context
        """
        if not system_message:
            system_message = "You are a helpful AI assistant. Use the provided context to answer the question accurately and cite sources when appropriate."

        context_text = ""
        for i, doc in enumerate(context_docs, 1):
            source = doc.get("metadata", {}).get("document_name", f"Document {i}")
            page = doc.get("metadata", {}).get("page_num", "N/A")
            chunk_id = doc.get("metadata", {}).get("chunk_id", "N/A")
            similarity = doc.get("similarity_score", 0.0)

            context_text += f"\n[Source {i}] {source} (Page {page}, Chunk {chunk_id}, Similarity: {similarity:.2%})\n"
            context_text += f"{doc.get('text', '')}\n"
            context_text += "-" * 80

        prompt = f"""{system_message}

Context Information:
{context_text}

Question: {query}

Answer: Based on the provided context, """

        return prompt

    def chat_with_context(
        self,
        query: str,
        context_docs: List[Dict],
        max_length: int = MAX_NEW_TOKENS
    ) -> Dict:
        """
        Generate response using RAG context
        Returns: {answer, sources, metadata}
        """
        # Ensure model is loaded before using it
        self._ensure_model_loaded()

        try:
            prompt = self.build_rag_prompt(query, context_docs)
            answer = self.generate_response(prompt, max_length=max_length)

            # Extract sources
            sources = [
                {
                    "document": doc.get("metadata", {}).get("document_name", "Unknown"),
                    "page": doc.get("metadata", {}).get("page_num"),
                    "chunk_id": doc.get("metadata", {}).get("chunk_id"),
                    "similarity_score": doc.get("similarity_score"),
                }
                for doc in context_docs
            ]

            return {
                "answer": answer,
                "sources": sources,
                "context_used": len(context_docs),
                "prompt_length": len(prompt)
            }

        except Exception as e:
            logger.error(f"Error in chat_with_context: {e}")
            raise

    def get_model_info(self) -> Dict:
        """Get information about the loaded model"""
        if self.model is None:
            return {"status": "Model not loaded"}

        return {
            "model_name": LLM_MODEL,
            "device": self.device,
            "quantization": self.quantization,
            "model_parameters": sum(p.numel() for p in self.model.parameters()) if self.model else 0,
        }
