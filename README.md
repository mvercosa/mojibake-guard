# Mojibake Guard

A small Python 3.10+ guard for catching common encoding damage before you send text to an API or save it to a file. It uses only the standard library.

On Windows, a program writing to a redirected stream can use the system code page, often Windows-1252 (cp1252). Reading those bytes as UTF-8 can turn accents into replacement characters, as in `promo��o`. Reading UTF-8 bytes as Windows-1252 can produce text such as `cafÃ©`. Even if that damaged text is later saved as valid UTF-8, the guard can still flag it.

## Use from Python

Copy `mojibake_guard.py` next to your script. Validate your data before serializing or sending it.

```python
import json
from mojibake_guard import ensure_clean

payload = {"messages": [{"text": "Promoção até amanhã"}]}
ensure_clean(payload)
body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
```

`ensure_clean` checks strings, dictionary keys and values, and items in lists and tuples. It raises `ValueError` on the first issue it finds. Character offsets are zero-based and relative to the affected string. Error messages omit the input text.

## Use in a terminal

```text
python mojibake_guard.py message.txt
python -m unittest -v
```

Omit the filename or pass `-` to read UTF-8 bytes from standard input. The CLI scans the literal contents of the text, so use the Python API to check parsed JSON strings that may contain escapes. Exit status is 0 for clean input, 1 for an encoding issue, and 2 for an input error.

Read and write text files with an explicit `encoding="utf-8"`. For Python pipes, set `PYTHONIOENCODING=utf-8` before starting the producer when you control its environment. The guard detects replacement characters and patterns consistent with UTF-8 decoded as Windows-1252. Some valid character combinations can match these patterns and other types of damage can pass. Repair the encoding at the source and review flagged text.

[Leia em português](README.pt-BR.md) · [MIT License](LICENSE)
