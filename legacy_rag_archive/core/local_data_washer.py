from __future__ import annotations

"""
Backward-compatible entry point for markdown denoising.

Use this script exactly like `washer.py`.

Examples:
  python RAG/core/local_data_washer.py --input-dir RAG/data/bronze_raw/frontend --output RAG/data/silver_clean/frontend_qa_database.json --domain frontend
  python RAG/core/local_data_washer.py --input-dir RAG/data/bronze_raw/java/java_qa --output RAG/data/silver_clean/java_qa_database.json --domain java
  python RAG/core/local_data_washer.py --input-dir RAG/data/bronze_raw/cybersec/cybersec_qa --output RAG/data/silver_clean/cybersec_qa_database.json --domain cybersec
"""

import sys
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from washer import main as washer_main


def main() -> None:
    washer_main()


if __name__ == "__main__":
    main()
