import os
import re

SKILLS_DIR = os.path.join(os.path.dirname(__file__), "../skills")

def load_skill(skill_name: str) -> str:
    skill_path = os.path.join(SKILLS_DIR, skill_name, "SKILL.md")
    if not os.path.exists(skill_path):
        raise FileNotFoundError(f"Skill file not found: {skill_path}")
    with open(skill_path, "r") as f:
        return f.read()

def list_skills() -> list:
    return [
        name for name in os.listdir(SKILLS_DIR)
        if os.path.isdir(os.path.join(SKILLS_DIR, name))
    ]

def get_skill_metadata(skill_name: str) -> dict:
    content = load_skill(skill_name)
    metadata = {"name": skill_name, "description": "", "triggers": ""}

    frontmatter = re.search(r"^---\n(.*?)\n---", content, re.DOTALL)
    if frontmatter:
        for line in frontmatter.group(1).split("\n"):
            if line.startswith("description:"):
                metadata["description"] = line.partition(":")[2].strip()
            if "triggers:" in line:
                metadata["triggers"] = line.partition(":")[2].strip()
    return metadata

def build_skills_context() -> str:
    skills = list_skills()
    # ADDED
    print(type(skills))
    lines = []
    for skill in skills:
        try:
            meta = get_skill_metadata(skill)
            lines.append(f"- {meta['name']}: {meta['description']} (triggers: {meta['triggers']})")
        except:
            lines.append(f"- {skill}: (metadata not found)")
    return "\n".join(lines)