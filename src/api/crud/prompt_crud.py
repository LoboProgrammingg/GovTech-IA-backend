import json
from typing import List, Optional

from ..schemas.prompt import Prompt

PROMPTS_FILE = "prompts.json"
_prompts_cache: dict[str, Prompt] = {}


def _load_prompts():
    global _prompts_cache
    try:
        with open(PROMPTS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            _prompts_cache = {item["name"]: Prompt(**item) for item in data}
    except (FileNotFoundError, json.JSONDecodeError):
        _prompts_cache = {}


def _save_prompts():
    try:
        with open(PROMPTS_FILE, "w", encoding="utf-8") as f:
            json.dump(
                [prompt.dict() for prompt in _prompts_cache.values()], f, indent=2
            )
    except IOError:
        pass


def get_prompt_by_name(name: str) -> Optional[Prompt]:
    if not _prompts_cache:
        _load_prompts()
    return _prompts_cache.get(name)


def get_prompts() -> List[Prompt]:
    if not _prompts_cache:
        _load_prompts()
    return list(_prompts_cache.values())


def create_prompt(prompt: Prompt) -> Prompt:
    if not _prompts_cache:
        _load_prompts()
    _prompts_cache[prompt.name] = prompt
    _save_prompts()
    return prompt


def update_prompt(name: str, prompt_update: Prompt) -> Optional[Prompt]:
    if not _prompts_cache:
        _load_prompts()
    if name not in _prompts_cache:
        return None
    _prompts_cache[name] = prompt_update
    _save_prompts()
    return prompt_update


def delete_prompt(name: str) -> bool:
    if not _prompts_cache:
        _load_prompts()
    if name in _prompts_cache:
        del _prompts_cache[name]
        _save_prompts()
        return True
    return False
