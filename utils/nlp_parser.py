"""NLP-based command parsing for better intent understanding."""
from typing import Dict, List, Optional
from pathlib import Path

from utils.logger import setup_logger

logger = setup_logger(__name__)


class NLPParser:
    """Parse commands using spaCy NLP."""

    def __init__(self):
        """Initialize NLP parser."""
        self.nlp = None
        self._load_model()

    def _load_model(self):
        """Load spaCy model with fallback."""
        try:
            import spacy
            self.nlp = spacy.load("en_core_web_sm")
            logger.info("NLP model loaded successfully")
        except ImportError:
            logger.warning(
                "spaCy not installed. Install with: pip install spacy")
            self.nlp = None
        except OSError:
            logger.warning(
                "spaCy model not found. Download with: python -m spacy download en_core_web_sm")
            self.nlp = None

    def is_available(self) -> bool:
        """Check if NLP is available."""
        return self.nlp is not None

    def parse(self, user_input: str) -> Dict:
        """
        Parse user input with NLP.

        Returns:
            dict with: action, files, paths, entities, tokens
        """
        if not self.is_available():
            return self._fallback_parse(user_input)

        try:
            doc = self.nlp(user_input)

            actions = [token.lemma_ for token in doc if token.pos_ == "VERB"]

            files = []
            for token in doc:
                if any(token.text.endswith(ext) for ext in
                       ['.py', '.js', '.ts', '.txt', '.json', '.md', '.yaml', '.yml', '.java', '.cpp']):
                    files.append(token.text)

            paths = []
            for chunk in doc.noun_chunks:
                text = chunk.text
                if '/' in text or '\\' in text or text.startswith('~'):
                    paths.append(text)

            entities = {
                'files': files,
                'paths': paths,
                'actions': actions,
                'numbers': [token.text for token in doc if token.like_num],
                'nouns': [token.text for token in doc if token.pos_ == "NOUN"]
            }

            return {
                'action': actions[0] if actions else None,
                'files': files,
                'paths': paths,
                'entities': entities,
                'tokens': [token.text for token in doc],
                'pos_tags': [(token.text, token.pos_) for token in doc]
            }

        except Exception as e:
            logger.error(f"NLP parsing error: {e}")
            return self._fallback_parse(user_input)

    def _fallback_parse(self, user_input: str) -> Dict:
        """Fallback parsing without NLP."""
        tokens = user_input.split()

        files = [t for t in tokens if any(t.endswith(ext) for ext in
                 ['.py', '.js', '.txt', '.json', '.md'])]

        return {
            'action': tokens[0] if tokens else None,
            'files': files,
            'paths': [],
            'entities': {'files': files},
            'tokens': tokens,
            'pos_tags': []
        }

    def extract_intent(self, user_input: str) -> str:
        """
        Extract high-level intent from user input.

        Returns:
            Intent label like 'create_file', 'read_file', 'analyze', etc.
        """
        parsed = self.parse(user_input)
        user_lower = user_input.lower()
        action = parsed.get('action') or ''
        action = action.lower() if action else ''

        if action in ['create', 'make', 'new'] or 'create' in user_lower:
            if parsed.get('files'):
                return 'create_file'

        if action in ['read', 'show', 'display', 'open'] or any(kw in user_lower for kw in ['read', 'show', 'open']):
            if parsed.get('files'):
                return 'read_file'

        if action in ['write', 'save', 'update'] or any(kw in user_lower for kw in ['write', 'save']):
            return 'write_file'

        if action in ['find', 'search', 'grep']:
            return 'search'

        if action in ['analyze', 'check', 'scan']:
            return 'analyze'

        if 'bug' in user_lower or 'error' in user_lower:
            return 'find_bugs'

        if 'cd' in user_lower or 'change directory' in user_lower:
            return 'change_dir'

        return 'general_query'
