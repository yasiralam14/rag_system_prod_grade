from __future__ import annotations

import re
from dataclasses import dataclass

TOKEN_RE = re.compile(r"\S+")


@dataclass(frozen=True)
class ModelPrice:
    model: str
    input_per_million: float
    output_per_million: float


@dataclass(frozen=True)
class CostEstimate:
    model: str
    input_tokens: int
    output_tokens: int
    estimated_cost_usd: float


DEFAULT_PRICES = {
    "deepseek/deepseek-v4-flash:free": ModelPrice(
        model="deepseek/deepseek-v4-flash:free",
        input_per_million=0.0,
        output_per_million=0.0,
    ),
    "openai/gpt-4o-mini": ModelPrice(
        model="openai/gpt-4o-mini",
        input_per_million=0.15,
        output_per_million=0.60,
    ),
}


class CostEstimator:
    def __init__(self, prices: dict[str, ModelPrice] | None = None):
        self.prices = prices or DEFAULT_PRICES

    def estimate(self, *, model: str, prompt: str, completion: str) -> CostEstimate:
        input_tokens = approximate_tokens(prompt)
        output_tokens = approximate_tokens(completion)
        price = self.prices.get(model, ModelPrice(model, 0.0, 0.0))
        cost = (
            input_tokens / 1_000_000 * price.input_per_million
            + output_tokens / 1_000_000 * price.output_per_million
        )
        return CostEstimate(
            model=model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            estimated_cost_usd=round(cost, 8),
        )


def approximate_tokens(text: str) -> int:
    # A conservative portfolio estimate: split words, then add punctuation overhead.
    word_count = len(TOKEN_RE.findall(text))
    return max(1, int(word_count * 1.25))
