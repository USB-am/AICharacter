from app.core.adaptation.engine import AdaptationEngine
from app.core.adaptation.limits import AdaptationLimits


def test_adaptation_feedback_is_bounded():
    engine = AdaptationEngine()
    params = {"initiative": 0.85, "humor": 0.5, "formality": 0.5, "length": 0.5}
    changed = engine.apply_feedback(params, "style", 1.0)
    assert 0.0 <= changed["formality"] <= 1.0
    assert changed is not params


def test_adaptation_limits_preserve_hard_bounds():
    bounded = AdaptationLimits.apply({"initiative": 2.0, "humor": -1.0})
    assert bounded["initiative"] == 0.9
    assert bounded["humor"] == 0.0
