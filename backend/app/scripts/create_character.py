import argparse
import asyncio
import json

from app.api.character.models import Character
from app.database import async_session


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", required=True)
    parser.add_argument("--city")
    parser.add_argument("--country")
    parser.add_argument("--traits", default="{}")
    parser.add_argument("--friends", default="[]")
    args = parser.parse_args()

    async def create():
        async with async_session() as db:
            character = Character(
                name=args.name,
                bio="",
                city=args.city or "",
                country=args.country or "",
                locale="ru-RU",
                traits=json.loads(args.traits),
                baseline_mood={"valence": 0.0, "arousal": 0.6},
                friends=json.loads(args.friends),
                adaptation_params={"initiative": 0.5, "humor": 0.5, "formality": 0.5, "length": 0.5},
                prompt_version=1,
            )
            db.add(character)
            await db.commit()
            await db.refresh(character)
            print(character.id)

    asyncio.run(create())


if __name__ == "__main__":
    main()
