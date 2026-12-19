from backend.app.schemas import ExtractorOutput
from ._base import ask
def run(text): return ask("extractor", text, ExtractorOutput)
