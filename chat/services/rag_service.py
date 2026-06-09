import re


class RAGService:
    """Lightweight MVP RAG service backed by a small in-memory vocabulary set."""

    def __init__(self):
        self._vocab_entries = [
            {
                "id": "vocab-001",
                "term": "虽然",
                "definition": "表示让步，常和“但是/可是”搭配使用。",
                "examples": ["虽然今天下雨，但是我还是去上课。"],
                "hsk_level": 3,
            },
            {
                "id": "vocab-002",
                "term": "但是",
                "definition": "转折连词，连接前后语义相反或有对比的内容。",
                "examples": ["这个菜很好吃，但是有点辣。"],
                "hsk_level": 2,
            },
            {
                "id": "vocab-003",
                "term": "一边",
                "definition": "表示两个动作同时进行，常用“一边……一边……”。",
                "examples": ["她一边听音乐，一边写作业。"],
                "hsk_level": 3,
            },
            {
                "id": "vocab-004",
                "term": "终于",
                "definition": "表示经过较长时间或努力后达到结果。",
                "examples": ["我终于学会骑自行车了。"],
                "hsk_level": 3,
            },
            {
                "id": "vocab-005",
                "term": "马上",
                "definition": "表示很快、立刻，动作即将发生。",
                "examples": ["老师马上就到教室了。"],
                "hsk_level": 2,
            },
            {
                "id": "vocab-006",
                "term": "已经",
                "definition": "表示动作或状态在说话前完成。",
                "examples": ["我已经吃过早饭了。"],
                "hsk_level": 2,
            },
            {
                "id": "vocab-007",
                "term": "刚才",
                "definition": "表示不久以前的时间。",
                "examples": ["我刚才给你打电话了。"],
                "hsk_level": 2,
            },
            {
                "id": "vocab-008",
                "term": "因为",
                "definition": "表示原因，常和“所以”搭配。",
                "examples": ["因为天气冷，所以我穿了外套。"],
                "hsk_level": 2,
            },
            {
                "id": "vocab-009",
                "term": "所以",
                "definition": "表示结果，常与“因为”呼应。",
                "examples": ["他生病了，所以今天没来。"],
                "hsk_level": 2,
            },
            {
                "id": "vocab-010",
                "term": "差不多",
                "definition": "表示程度、数量或时间接近。",
                "examples": ["我们差不多学了两个小时。"],
                "hsk_level": 3,
            },
        ]

    @staticmethod
    def _tokenize(text):
        if not text:
            return []
        return re.findall(r"[\u4e00-\u9fff]{1,4}|[a-zA-Z0-9]+", text.lower())

    def retrieve(self, query, filters=None, top_k=3):
        """Return the most relevant vocabulary entries for a learner query."""
        filters = filters or {}
        tokens = self._tokenize(query)
        if not tokens:
            return []

        hsk_level = filters.get("hsk_level")
        candidates = self._vocab_entries
        if hsk_level:
            candidates = [
                entry for entry in candidates if entry["hsk_level"] == hsk_level
            ]

        scored = []
        for entry in candidates:
            score = 0
            term = entry["term"].lower()
            definition = entry["definition"].lower()
            examples_text = " ".join(entry["examples"]).lower()

            if entry["term"] in query:
                score += 6

            for token in tokens:
                if token == term:
                    score += 5
                elif token in term:
                    score += 3
                if token in definition:
                    score += 2
                if token in examples_text:
                    score += 1

            if score > 0:
                with_score = dict(entry)
                with_score["score"] = score
                with_score["source"] = "seed_vocab_v1"
                scored.append(with_score)

        scored.sort(key=lambda item: item["score"], reverse=True)
        return scored[:top_k]

    @staticmethod
    def build_context(retrieved_items):
        """Format retrieval results as a compact system prompt supplement."""
        if not retrieved_items:
            return (
                "【RAG词汇知识】\n"
                "未命中内置词汇库。若问题超出上下文，请基于通用教学能力作答并明确说明。"
            )

        lines = [
            "【RAG词汇知识】以下词条来自内置词汇库，请优先基于这些信息回答：",
        ]
        for idx, item in enumerate(retrieved_items, start=1):
            example = item["examples"][0] if item.get("examples") else ""
            lines.append(
                f"{idx}. 词汇：{item['term']}（HSK{item['hsk_level']}）\n"
                f"   释义：{item['definition']}\n"
                f"   例句：{example}"
            )
        return "\n".join(lines)


rag_service = RAGService()
