import math
import re
from collections import Counter
from typing import Dict, Iterable, List


def tokenize(text: str) -> List[str]:
    text = text.lower()
    # 中文按 2 字滑窗 + 英文数字词混合，适合轻量演示；生产建议替换为 embedding。
    english = re.findall(r"[a-zA-Z0-9_]+", text)
    chinese_chars = re.findall(r"[一-鿿]", text)
    chinese_bigrams = ["".join(chinese_chars[i:i+2]) for i in range(max(0, len(chinese_chars)-1))]
    return english + chinese_chars + chinese_bigrams


def tfidf_search(query: str, docs: List[Dict], top_k: int = 5) -> List[Dict]:
    if not docs:
        return []

    tokenized_docs = [tokenize(d.get("title", "") + " " + d.get("content", "")) for d in docs]
    query_tokens = tokenize(query)
    if not query_tokens:
        return []

    df = Counter()
    for tokens in tokenized_docs:
        for token in set(tokens):
            df[token] += 1

    n = len(docs)
    query_counter = Counter(query_tokens)
    scored = []

    for doc, tokens in zip(docs, tokenized_docs):
        tf = Counter(tokens)
        score = 0.0
        for token, q_count in query_counter.items():
            if token not in tf:
                continue
            idf = math.log((n + 1) / (df[token] + 1)) + 1
            score += (tf[token] / max(1, len(tokens))) * idf * q_count

        if score > 0:
            scored.append({**doc, "score": round(score, 6)})

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_k]
