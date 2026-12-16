
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.gemini_extractor import extract_commitment

conversation = """
OTHER: Can you help with the event?
ME: Maybe, let me think about it.
"""

result = extract_commitment(conversation)

print("Conversation:")
print(conversation)

print("\nGemini Extraction:")
for key, value in result.items():
    print(f"{key}: {value}")


print("\nFull JSON:")
import json
from pathlib import Path
Path("tests/arabic_result.json").write_text(
    json.dumps(result, indent=2, ensure_ascii=False),
    encoding="utf-8"
)