from __future__ import annotations

from typing import Dict


def estimate_speech_metrics(text: str, duration_ms: int) -> Dict[str, float]:
    duration_min = max(duration_ms / 60000.0, 0.001)
    char_count = len(text.strip())
    speech_rate = char_count / duration_min
    punctuation_count = sum(text.count(mark) for mark in "，。！？,.!?；;")
    pause_ratio = min(1.0, punctuation_count / max(char_count, 1) * 12)

    if duration_ms <= 0:
        pause_score = 0.0
    else:
        pause_score = round(min(1.0, 0.5 + pause_ratio), 2)

    confidence_score = 1.0
    if speech_rate < 160:
        confidence_score = max(0.45, speech_rate / 160)
    elif speech_rate > 520:
        confidence_score = max(0.5, 1.0 - min(0.5, (speech_rate - 520) / 400))

    return {
        "char_count": float(char_count),
        "speech_rate_cpm": round(speech_rate, 2),
        "pause_score": pause_score,
        "confidence_score": round(confidence_score, 2),
    }
