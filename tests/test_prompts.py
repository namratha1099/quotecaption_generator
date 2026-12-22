import pytest

from app.prompt_builder import PROMPTS_DIR, PromptBuilder
from app.schemas import GenerateRequest

ALL_VERSIONS = sorted(p.stem for p in PROMPTS_DIR.glob("v*.txt"))


@pytest.mark.parametrize("version", ALL_VERSIONS)
@pytest.mark.parametrize("voice", ["calm", "bold", "poetic"])
def test_every_prompt_version_builds(version, voice):
    system, user = PromptBuilder(version).build(GenerateRequest(theme="rain", voice=voice))
    assert "$" not in system            # every placeholder was filled in
    assert "JSON" in system             # the output format rule is still there
    assert "Theme: rain" in user
