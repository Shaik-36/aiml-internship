"""
The two chat models this app can run with.

Both implement LangChain's BaseChatModel, so the chain in rag.py is identical
either way. It asks for a model and gets one. It does not know or care which,
and that is the point of the interface.

  DemoChat   no key needed. Quotes the documents it was given. Honest about
             being extractive rather than generative.
  GroqChat   a real model. Needs GROQ_API_KEY, which lives in the backend
             environment and is never sent to the browser.
"""

from __future__ import annotations

import os
import re
from typing import Any, List, Optional

import httpx
from langchain_core.callbacks import CallbackManagerForLLMRun
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatResult

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_MODEL = "openai/gpt-oss-120b"
NO_ANSWER = "I could not find anything about that in the project documentation."


class ModelUnavailable(RuntimeError):
    """The real model could not be reached or refused us. Carries a readable reason."""


def _last_human_text(messages: List[BaseMessage]) -> str:
    for message in reversed(messages):
        if message.type == "human":
            return str(message.content)
    return str(messages[-1].content) if messages else ""


class DemoChat(BaseChatModel):
    """
    Answers by quoting the retrieved documentation, with no model involved.

    It exists so the app works the minute you clone it. It is deliberately
    simple and deliberately labelled, so nobody mistakes what they are seeing
    for a language model. If the retrieved context does not contain the
    answer, it says so rather than guessing, which is the behaviour you want
    from the real one too.
    """

    @property
    def _llm_type(self) -> str:
        return "demo-extractive"

    def _generate(
        self,
        messages: List[BaseMessage],
        stop: Optional[List[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs: Any,
    ) -> ChatResult:
        prompt = _last_human_text(messages)

        # The prompt template puts the retrieved text between these markers.
        block = re.search(r"<context>(.*?)</context>", prompt, re.S)
        context = block.group(1).strip() if block else ""

        if not context:
            text = f"[demo mode] {NO_ANSWER}"
        else:
            # Quote the first couple of passages rather than inventing prose.
            passages = [p.strip() for p in context.split("\n\n---\n\n") if p.strip()]
            quoted = "\n\n".join(passages[:2])
            text = (
                "[demo mode] Answering by quoting the documentation directly, "
                "because no API key is set.\n\n" + quoted
            )

        return ChatResult(generations=[ChatGeneration(message=AIMessage(content=text))])


class GroqChat(BaseChatModel):
    """A real chat model. Every failure comes back as a sentence, never a stack trace."""

    api_key: str
    model: str = DEFAULT_MODEL
    temperature: float = 0.0
    timeout: float = 45.0

    @property
    def _llm_type(self) -> str:
        return "groq"

    def _generate(
        self,
        messages: List[BaseMessage],
        stop: Optional[List[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs: Any,
    ) -> ChatResult:
        role_of = {"human": "user", "ai": "assistant", "system": "system"}
        payload = {
            "model": self.model,
            "temperature": self.temperature,
            "max_tokens": 600,
            "messages": [
                {"role": role_of.get(m.type, "user"), "content": str(m.content)}
                for m in messages
            ],
        }
        try:
            response = httpx.post(
                GROQ_URL,
                json=payload,
                headers={"Authorization": f"Bearer {self.api_key}"},
                timeout=self.timeout,
            )
        except httpx.TimeoutException:
            raise ModelUnavailable("the model took too long to answer. Try again.")
        except httpx.HTTPError as err:
            raise ModelUnavailable(f"could not reach the model API: {err}")

        if response.status_code in (401, 403):
            raise ModelUnavailable("the model rejected the key. Check GROQ_API_KEY.")
        if response.status_code == 429:
            raise ModelUnavailable("rate limited. Wait a minute and try again.")
        if response.status_code >= 400:
            raise ModelUnavailable(f"the model API returned {response.status_code}")

        try:
            content = response.json()["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError, ValueError):
            raise ModelUnavailable("the model replied in a shape I did not expect")

        return ChatResult(generations=[ChatGeneration(message=AIMessage(content=content))])


def build_model() -> BaseChatModel:
    """Pick a model from the environment. This is the only place that decides."""
    key = os.environ.get("GROQ_API_KEY", "").strip()
    if key:
        return GroqChat(api_key=key, model=os.environ.get("CHAT_MODEL", DEFAULT_MODEL))
    return DemoChat()
