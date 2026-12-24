import json, re, sys
from pathlib import Path

p = Path(sys.argv[1])
data = json.loads(p.read_text())
chapters = data["chapters"]
assert len(chapters) == 7, "Expected seven chapters"
words = 0
for chapter in chapters:
    assert chapter["title"].strip()
    narration = chapter["narration"].strip()
    assert narration
    words += len(re.findall(r"\b[\w']+\b", narration))
print(f"{len(chapters)} chapters, {words} words")
print("Narration structure passed; audiovisual review still required.")
