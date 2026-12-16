class AdaptationLimits:
    LIMITS = {
        "initiative": (0.1, 0.9),
        "humor": (0.0, 1.0),
        "formality": (0.0, 1.0),
        "length": (0.0, 1.0),
    }

    @classmethod
    def apply(cls, params: dict) -> dict:
        bounded = {}
        for key, (low, high) in cls.LIMITS.items():
            bounded[key] = max(low, min(high, float(params.get(key, (low + high) / 2))))
        return bounded
