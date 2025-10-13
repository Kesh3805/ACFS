"""
Text Preprocessing Layer
Handles cleaning, tokenization, and normalization for text analysis
"""
import re
import html
from typing import List, Dict, Optional, Tuple
from bs4 import BeautifulSoup
import unicodedata


class TextPreprocessor:
    """
    Comprehensive text preprocessing for forensic analysis
    
    Features:
    - HTML tag removal
    - Unicode normalization
    - Whitespace normalization
    - Special character handling
    - Length validation
    - Text cleaning
    """
    
    def __init__(
        self,
        min_length: int = 10,
        max_length: int = 10000,
        remove_urls: bool = True,
        remove_emails: bool = False,
        lowercase: bool = False
    ):
        """
        Initialize text preprocessor
        
        Args:
            min_length: Minimum acceptable text length
            max_length: Maximum acceptable text length
            remove_urls: Whether to remove URLs
            remove_emails: Whether to remove email addresses
            lowercase: Whether to convert to lowercase
        """
        self.min_length = min_length
        self.max_length = max_length
        self.remove_urls = remove_urls
        self.remove_emails = remove_emails
        self.lowercase = lowercase
        
        # Compile regex patterns
        self.url_pattern = re.compile(
            r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        )
        self.email_pattern = re.compile(
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        )
    
    def clean_html(self, text: str) -> str:
        """
        Remove HTML tags and decode HTML entities
        
        Args:
            text: Input text with potential HTML
            
        Returns:
            Cleaned text without HTML
        """
        # Parse HTML
        soup = BeautifulSoup(text, 'html.parser')
        
        # Extract text
        text = soup.get_text()
        
        # Decode HTML entities
        text = html.unescape(text)
        
        return text
    
    def normalize_unicode(self, text: str) -> str:
        """
        Normalize unicode characters
        
        Args:
            text: Input text
            
        Returns:
            Unicode-normalized text
        """
        # Normalize to NFC form
        text = unicodedata.normalize('NFC', text)
        
        return text
    
    def normalize_whitespace(self, text: str) -> str:
        """
        Normalize whitespace (remove extra spaces, tabs, newlines)
        
        Args:
            text: Input text
            
        Returns:
            Text with normalized whitespace
        """
        # Replace multiple spaces with single space
        text = re.sub(r'\s+', ' ', text)
        
        # Remove leading/trailing whitespace
        text = text.strip()
        
        return text
    
    def remove_special_patterns(self, text: str) -> str:
        """
        Remove URLs, emails, and other special patterns
        
        Args:
            text: Input text
            
        Returns:
            Text with patterns removed
        """
        if self.remove_urls:
            text = self.url_pattern.sub('[URL]', text)
        
        if self.remove_emails:
            text = self.email_pattern.sub('[EMAIL]', text)
        
        return text
    
    def preprocess(self, text: str) -> str:
        """
        Full preprocessing pipeline
        
        Args:
            text: Raw input text
            
        Returns:
            Cleaned and normalized text
        """
        # Remove HTML
        text = self.clean_html(text)
        
        # Normalize unicode
        text = self.normalize_unicode(text)
        
        # Remove special patterns
        text = self.remove_special_patterns(text)
        
        # Normalize whitespace
        text = self.normalize_whitespace(text)
        
        # Lowercase if needed
        if self.lowercase:
            text = text.lower()
        
        return text
    
    def validate_text(self, text: str) -> Tuple[bool, Optional[str]]:
        """
        Validate text length and content
        
        Args:
            text: Input text
            
        Returns:
            (is_valid, error_message)
        """
        if not text or not text.strip():
            return False, "Text is empty"
        
        if len(text) < self.min_length:
            return False, f"Text too short (min: {self.min_length} chars)"
        
        if len(text) > self.max_length:
            return False, f"Text too long (max: {self.max_length} chars)"
        
        return True, None
    
    def chunk_text(
        self,
        text: str,
        chunk_size: int = 512,
        overlap: int = 50
    ) -> List[str]:
        """
        Split long text into overlapping chunks
        
        Args:
            text: Input text
            chunk_size: Maximum tokens per chunk
            overlap: Number of overlapping tokens
            
        Returns:
            List of text chunks
        """
        words = text.split()
        chunks = []
        
        if len(words) <= chunk_size:
            return [text]
        
        start = 0
        while start < len(words):
            end = start + chunk_size
            chunk = ' '.join(words[start:end])
            chunks.append(chunk)
            start += (chunk_size - overlap)
        
        return chunks
    
    def get_text_stats(self, text: str) -> Dict:
        """
        Get text statistics
        
        Args:
            text: Input text
            
        Returns:
            Dictionary with text statistics
        """
        words = text.split()
        sentences = re.split(r'[.!?]+', text)
        
        stats = {
            'char_count': len(text),
            'word_count': len(words),
            'sentence_count': len([s for s in sentences if s.strip()]),
            'avg_word_length': sum(len(w) for w in words) / len(words) if words else 0,
            'avg_sentence_length': len(words) / len(sentences) if sentences else 0,
            'contains_urls': bool(self.url_pattern.search(text)),
            'contains_emails': bool(self.email_pattern.search(text))
        }
        
        return stats
    
    def detect_language_patterns(self, text: str) -> Dict:
        """
        Detect language-specific patterns
        
        Args:
            text: Input text
            
        Returns:
            Dictionary with detected patterns
        """
        patterns = {
            'has_capitalization': any(c.isupper() for c in text),
            'all_caps_ratio': sum(1 for c in text if c.isupper()) / len(text) if text else 0,
            'punctuation_count': sum(1 for c in text if c in '.,!?;:'),
            'digit_count': sum(1 for c in text if c.isdigit()),
            'special_char_count': sum(1 for c in text if not c.isalnum() and not c.isspace()),
        }
        
        return patterns


class AdvancedTextPreprocessor(TextPreprocessor):
    """
    Extended preprocessor with adversarial pattern detection
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Patterns that might indicate AI-humanization attempts
        self.ai_humanizer_patterns = [
            r'(?:um+|uh+|hmm+)',  # Filler words
            r'\b(?:like|you know|I mean)\b',  # Conversational markers
            r'[.,!?]{2,}',  # Repeated punctuation
        ]
    
    def detect_humanization_attempts(self, text: str) -> Dict:
        """
        Detect patterns that might indicate AI text humanization
        
        Args:
            text: Input text
            
        Returns:
            Dictionary with detected patterns
        """
        detections = {
            'filler_words_count': 0,
            'repeated_punctuation': 0,
            'suspicion_score': 0.0
        }
        
        for pattern in self.ai_humanizer_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if 'um|uh|hmm' in pattern:
                detections['filler_words_count'] = len(matches)
            elif '{2,}' in pattern:
                detections['repeated_punctuation'] = len(matches)
        
        # Calculate suspicion score
        total_indicators = (
            detections['filler_words_count'] +
            detections['repeated_punctuation']
        )
        
        word_count = len(text.split())
        detections['suspicion_score'] = min(total_indicators / max(word_count, 1) * 100, 100)
        
        return detections
    
    def preprocess_preserve_structure(self, text: str) -> Tuple[str, Dict]:
        """
        Preprocess while preserving structural information
        
        Args:
            text: Input text
            
        Returns:
            (cleaned_text, structure_info)
        """
        structure = {
            'original_length': len(text),
            'paragraph_count': len(text.split('\n\n')),
            'line_break_count': text.count('\n'),
            'quotes_count': text.count('"') + text.count("'")
        }
        
        cleaned = self.preprocess(text)
        
        return cleaned, structure
