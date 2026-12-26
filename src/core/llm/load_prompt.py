from pathlib import Path

prompt_file = Path('src/core/llm/prompt.md')
SYSTEM_PROMPT = prompt_file.read_text(encoding='utf-8')