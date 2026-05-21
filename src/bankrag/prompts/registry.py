from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PromptSpec:
    name: str
    version: str
    system: str
    user_template: str
    required_variables: set[str]

    @property
    def prompt_id(self) -> str:
        return f"{self.name}:{self.version}"

    def render_user(self, **variables: str) -> str:
        missing = self.required_variables - variables.keys()
        if missing:
            raise ValueError(f"Missing prompt variables: {', '.join(sorted(missing))}")
        return self.user_template.format(**variables)


class PromptRegistry:
    def __init__(self, prompts: list[PromptSpec]):
        self._prompts = {prompt.prompt_id: prompt for prompt in prompts}

    def get(self, name: str, version: str = "v1") -> PromptSpec:
        prompt_id = f"{name}:{version}"
        if prompt_id not in self._prompts:
            raise KeyError(f"Prompt not registered: {prompt_id}")
        return self._prompts[prompt_id]

    def list_prompt_ids(self) -> list[str]:
        return sorted(self._prompts)


def default_prompt_registry() -> PromptRegistry:
    return PromptRegistry(
        [
            PromptSpec(
                name="filing_rag_answer",
                version="v1",
                system=(
                    "You are a banking analyst copilot. Answer only from provided filing "
                    "context. Cite every filing claim with bracket citations like [1]. "
                    "If evidence is insufficient, state the limitation plainly."
                ),
                user_template="Question: {question}\n\nFiling context:\n{context}",
                required_variables={"question", "context"},
            ),
            PromptSpec(
                name="risk_memo",
                version="v1",
                system=(
                    "You write concise credit and liquidity risk memos for banking analysts. "
                    "Use only supplied evidence, separate facts from interpretation, and "
                    "keep unsupported claims out of the memo."
                ),
                user_template=(
                    "Analyst question:\n{question}\n\nFindings:\n{findings}\n\n"
                    "Structured metrics:\n{metrics}\n\nCitations:\n{citations}"
                ),
                required_variables={"question", "findings", "metrics", "citations"},
            ),
            PromptSpec(
                name="sql_explanation",
                version="v1",
                system=(
                    "Explain structured banking metrics to analysts. Do not invent numbers; "
                    "only summarize rows returned by validated SQL."
                ),
                user_template="Question: {question}\n\nSQL:\n{sql}\n\nRows:\n{rows}",
                required_variables={"question", "sql", "rows"},
            ),
        ]
    )
