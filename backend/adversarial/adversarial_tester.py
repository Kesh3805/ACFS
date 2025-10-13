"""
Adversarial Testing for Image and Text Detection
Tests robustness against AI-humanization attempts and compression
"""
import numpy as np
import cv2
from PIL import Image, ImageFilter
from typing import Dict, List, Tuple
import io


class AdversarialImageTester:
    """
    Tests image detection robustness against various transformations
    
    Attacks:
    - JPEG compression (various quality levels)
    - Gaussian noise injection
    - Blur (Gaussian, motion)
    - Resizing and re-upscaling
    - Rotation
    - Color jittering
    """
    
    def __init__(self):
        """Initialize adversarial image tester"""
        pass
    
    def apply_jpeg_compression(
        self,
        image: Image.Image,
        quality: int = 75
    ) -> Image.Image:
        """
        Apply JPEG compression
        
        Args:
            image: Input PIL Image
            quality: JPEG quality (1-100, lower = more compression)
            
        Returns:
            Compressed image
        """
        buffer = io.BytesIO()
        image.save(buffer, format='JPEG', quality=quality)
        buffer.seek(0)
        compressed = Image.open(buffer)
        return compressed
    
    def add_gaussian_noise(
        self,
        image: Image.Image,
        std: float = 10.0
    ) -> Image.Image:
        """
        Add Gaussian noise to image
        
        Args:
            image: Input PIL Image
            std: Standard deviation of noise
            
        Returns:
            Noisy image
        """
        img_array = np.array(image, dtype=np.float32)
        
        # Generate noise
        noise = np.random.normal(0, std, img_array.shape)
        
        # Add noise
        noisy = img_array + noise
        
        # Clip values
        noisy = np.clip(noisy, 0, 255).astype(np.uint8)
        
        return Image.fromarray(noisy)
    
    def apply_gaussian_blur(
        self,
        image: Image.Image,
        radius: float = 2.0
    ) -> Image.Image:
        """
        Apply Gaussian blur
        
        Args:
            image: Input PIL Image
            radius: Blur radius
            
        Returns:
            Blurred image
        """
        return image.filter(ImageFilter.GaussianBlur(radius=radius))
    
    def apply_resize_attack(
        self,
        image: Image.Image,
        scale_factor: float = 0.5
    ) -> Image.Image:
        """
        Resize down and back up (lossy transformation)
        
        Args:
            image: Input PIL Image
            scale_factor: Scale to resize to (0-1)
            
        Returns:
            Resized image
        """
        original_size = image.size
        new_size = (int(image.width * scale_factor), int(image.height * scale_factor))
        
        # Resize down
        small = image.resize(new_size, Image.Resampling.LANCZOS)
        
        # Resize back up
        restored = small.resize(original_size, Image.Resampling.LANCZOS)
        
        return restored
    
    def apply_rotation(
        self,
        image: Image.Image,
        angle: float = 5.0
    ) -> Image.Image:
        """
        Rotate image and rotate back
        
        Args:
            image: Input PIL Image
            angle: Rotation angle in degrees
            
        Returns:
            Rotated image
        """
        # Rotate
        rotated = image.rotate(angle, expand=False, fillcolor=(255, 255, 255))
        
        # Rotate back (introduces interpolation artifacts)
        restored = rotated.rotate(-angle, expand=False, fillcolor=(255, 255, 255))
        
        return restored
    
    def apply_color_jitter(
        self,
        image: Image.Image,
        brightness: float = 0.2,
        contrast: float = 0.2,
        saturation: float = 0.2
    ) -> Image.Image:
        """
        Apply color jittering
        
        Args:
            image: Input PIL Image
            brightness: Brightness factor
            contrast: Contrast factor
            saturation: Saturation factor
            
        Returns:
            Jittered image
        """
        from PIL import ImageEnhance
        
        # Brightness
        enhancer = ImageEnhance.Brightness(image)
        image = enhancer.enhance(1.0 + brightness)
        
        # Contrast
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(1.0 + contrast)
        
        # Saturation
        enhancer = ImageEnhance.Color(image)
        image = enhancer.enhance(1.0 + saturation)
        
        return image
    
    def run_attack_suite(
        self,
        image: Image.Image
    ) -> Dict[str, Image.Image]:
        """
        Run all attacks on an image
        
        Args:
            image: Input PIL Image
            
        Returns:
            Dictionary of attack_name: transformed_image
        """
        attacks = {
            'original': image,
            'jpeg_high': self.apply_jpeg_compression(image, quality=95),
            'jpeg_medium': self.apply_jpeg_compression(image, quality=75),
            'jpeg_low': self.apply_jpeg_compression(image, quality=50),
            'gaussian_noise_light': self.add_gaussian_noise(image, std=5),
            'gaussian_noise_heavy': self.add_gaussian_noise(image, std=15),
            'gaussian_blur': self.apply_gaussian_blur(image, radius=2),
            'resize_attack': self.apply_resize_attack(image, scale_factor=0.5),
            'rotation': self.apply_rotation(image, angle=5),
            'color_jitter': self.apply_color_jitter(image)
        }
        
        return attacks


class AdversarialTextTester:
    """
    Tests text detection robustness against AI-humanization attempts
    
    Attacks:
    - Synonym replacement
    - Character substitution (homoglyphs)
    - Whitespace injection
    - Case alternation
    - Paraphrasing simulation
    - Filler word injection
    """
    
    def __init__(self):
        """Initialize adversarial text tester"""
        # Common homoglyphs (visually similar characters)
        self.homoglyphs = {
            'a': ['а', 'ɑ'],  # Cyrillic a, Latin alpha
            'e': ['е', ' е'],  # Cyrillic e
            'o': ['о', 'ο'],  # Cyrillic o, Greek omicron
            'p': ['р'],       # Cyrillic r
            'c': ['с'],       # Cyrillic s
        }
        
        # Filler words for humanization
        self.filler_words = [
            'um', 'uh', 'like', 'you know', 'I mean',
            'basically', 'actually', 'honestly'
        ]
    
    def apply_homoglyph_substitution(
        self,
        text: str,
        substitution_rate: float = 0.05
    ) -> str:
        """
        Replace characters with visually similar homoglyphs
        
        Args:
            text: Input text
            substitution_rate: Fraction of characters to replace
            
        Returns:
            Text with homoglyphs
        """
        chars = list(text)
        n_substitutions = int(len(chars) * substitution_rate)
        
        import random
        positions = random.sample(range(len(chars)), min(n_substitutions, len(chars)))
        
        for pos in positions:
            char = chars[pos].lower()
            if char in self.homoglyphs:
                # Randomly pick a homoglyph
                homoglyph = random.choice(self.homoglyphs[char])
                # Preserve case
                if chars[pos].isupper():
                    homoglyph = homoglyph.upper()
                chars[pos] = homoglyph
        
        return ''.join(chars)
    
    def inject_whitespace(
        self,
        text: str,
        injection_rate: float = 0.02
    ) -> str:
        """
        Inject zero-width spaces and extra whitespace
        
        Args:
            text: Input text
            injection_rate: Fraction of positions to inject
            
        Returns:
            Text with whitespace
        """
        import random
        
        chars = list(text)
        n_injections = int(len(chars) * injection_rate)
        
        positions = random.sample(range(len(chars)), min(n_injections, len(chars)))
        
        # Zero-width space character
        zwsp = '\u200b'
        
        for pos in sorted(positions, reverse=True):
            chars.insert(pos, zwsp)
        
        return ''.join(chars)
    
    def inject_filler_words(
        self,
        text: str,
        filler_count: int = 3
    ) -> str:
        """
        Inject filler words to simulate humanization
        
        Args:
            text: Input text
            filler_count: Number of filler words to inject
            
        Returns:
            Text with filler words
        """
        import random
        
        sentences = text.split('.')
        
        for _ in range(min(filler_count, len(sentences))):
            if sentences:
                idx = random.randint(0, len(sentences) - 1)
                filler = random.choice(self.filler_words)
                sentences[idx] = f"{sentences[idx]} {filler}"
        
        return '.'.join(sentences)
    
    def apply_case_alternation(
        self,
        text: str,
        pattern: str = 'random'
    ) -> str:
        """
        Alternate character case
        
        Args:
            text: Input text
            pattern: 'random', 'alternating', or 'sentence'
            
        Returns:
            Text with altered case
        """
        import random
        
        if pattern == 'random':
            chars = [c.upper() if random.random() > 0.5 else c.lower() for c in text]
            return ''.join(chars)
        elif pattern == 'alternating':
            chars = [c.upper() if i % 2 == 0 else c.lower() for i, c in enumerate(text)]
            return ''.join(chars)
        else:
            return text
    
    def simulate_paraphrasing(
        self,
        text: str,
        sentences_to_modify: int = 2
    ) -> str:
        """
        Simulate simple paraphrasing (word reordering, synonym hints)
        
        Args:
            text: Input text
            sentences_to_modify: Number of sentences to modify
            
        Returns:
            Paraphrased text
        """
        import random
        
        sentences = text.split('.')
        
        for _ in range(min(sentences_to_modify, len(sentences))):
            if sentences:
                idx = random.randint(0, len(sentences) - 1)
                words = sentences[idx].split()
                
                # Simple word reordering for short phrases
                if 3 <= len(words) <= 6:
                    random.shuffle(words)
                    sentences[idx] = ' '.join(words)
        
        return '.'.join(sentences)
    
    def run_attack_suite(
        self,
        text: str
    ) -> Dict[str, str]:
        """
        Run all text attacks
        
        Args:
            text: Input text
            
        Returns:
            Dictionary of attack_name: transformed_text
        """
        attacks = {
            'original': text,
            'homoglyph_light': self.apply_homoglyph_substitution(text, 0.02),
            'homoglyph_heavy': self.apply_homoglyph_substitution(text, 0.1),
            'whitespace_injection': self.inject_whitespace(text, 0.02),
            'filler_words': self.inject_filler_words(text, 3),
            'case_random': self.apply_case_alternation(text, 'random'),
            'paraphrasing': self.simulate_paraphrasing(text, 2),
            'combined': self.inject_filler_words(
                self.apply_homoglyph_substitution(text, 0.03),
                2
            )
        }
        
        return attacks
