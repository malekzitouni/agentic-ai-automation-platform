from pathlib import Path

SKILLS_DIRECTORY = Path(__file__).resolve().parent


def load_skill(skill_name: str) -> str:
    skill_path = SKILLS_DIRECTORY / skill_name / "SKILL.md"

    if not skill_path.exists():
        raise FileNotFoundError(
            f"Skill '{skill_name}' not found: {skill_path}"
        )

    return skill_path.read_text(encoding="utf-8")