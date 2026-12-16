class AdaptationEngine:
    def default_params(self) -> dict:
        return {"initiative": 0.5, "humor": 0.5, "formality": 0.5, "length": 0.5}

    def clamp(self, value: float, low: float, high: float) -> float:
        return max(low, min(high, value))

    def apply_feedback(self, params: dict, kind: str, value: float) -> dict:
        result = dict(params)
        key = {"tone": "humor", "length": "length", "style": "formality"}.get(kind, kind)
        if key in {"initiative", "humor", "formality", "length"}:
            low, high = (0.1, 0.9) if key == "initiative" else (0.0, 1.0)
            result[key] = round(self.clamp(float(result.get(key, 0.5)) + value * 0.1, low, high), 3)
        return result
