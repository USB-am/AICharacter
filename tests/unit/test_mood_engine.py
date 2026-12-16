from app.core.mood.engine import MoodEngine


def test_mood_clamping():
    engine = MoodEngine()
    assert engine.clamp(3.0, -2.0, 2.0) == 2.0
    assert engine.clamp(-3.0, 0.0, 2.0) == 0.0


def test_mood_decay_moves_toward_baseline():
    engine = MoodEngine()
    result = engine.decay(current=2.0, baseline=0.0, elapsed_hours=4.0)
    assert abs(result - 1.0) < 0.001
