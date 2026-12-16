from app.core.llm.prompts import build_system_prompt


class Character:
    name = "Алекс"
    bio = "Собеседник"
    city = "Екатеринбург"
    country = "Россия"
    traits = {"humor": 0.7}
    friends = []


def test_prompt_has_required_sections_and_priority_order():
    prompt = build_system_prompt(
        Character(),
        {"valence": 0.2, "arousal": 0.8},
        ["Любит кофе"],
        ["Сегодня тепло"],
        ["Пользователь: привет"],
        "Имя: Иван",
        {"initiative": 0.5},
    )
    sections = [
        "[1] STATIC",
        "[2] DYNAMIC_MOOD",
        "[3] MEMORY_RAG",
        "[4] NEWS",
        "[5] HISTORY",
        "[6] USER_PROFILE",
        "[7] ADAPTATION",
    ]
    positions = [prompt.index(section) for section in sections]
    assert positions == sorted(positions)
