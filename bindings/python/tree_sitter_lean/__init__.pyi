from typing import Final

from typing_extensions import CapsuleType

HIGHLIGHTS_QUERY: Final[str]
INJECTIONS_QUERY: Final[str]
LOCALS_QUERY: Final[str]
FOLDS_QUERY: Final[str]
INDENTS_QUERY: Final[str]

def language() -> CapsuleType: ...
