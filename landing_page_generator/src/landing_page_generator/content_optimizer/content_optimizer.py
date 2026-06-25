import re
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import json

@dataclass
class SEOData:
    """SEO optimization data"""
    title: str
    description: str
    keywords: List[str]
    meta_tags: Dict[str, str]
    structured_data: Dict[str, Any]

@dataclass
class ContentMetrics:
    """Content quality metrics"""
    readability_score: float
    word_count: int
    sentence_count: int
    paragraph_count: int
    keyword_density: Dict[str, float]
    sentiment_score: float

class ContentOptimizer:
    """Advanced content optimization system"""
    
    def __init__(self):
        self.seo_keywords = []
        self.target_audience = ""
        self.brand_voice = "professional"
        
    def set_seo_keywords(self, keywords: List[str]):
        """Set SEO keywords for optimization"""
        self.seo_keywords = keywords
    
    def set_target_audience(self, audience: str):
        """Set target audience for content optimization"""
        self.target_audience = audience
    
    def set_brand_voice(self, voice: str):
        """Set brand voice (professional, casual, friendly, etc.)"""
        self.brand_voice = voice
    
    def optimize_headlines(self, headlines: List[str]) -> List[str]:
        """Optimize headlines for better engagement"""
        optimized = []
        
        for headline in headlines:
            # Apply headline optimization rules
            optimized_headline = self._apply_headline_rules(headline)
            optimized.append(optimized_headline)
        
        return optimized
    
    def _apply_headline_rules(self, headline: str) -> str:
        """Apply headline optimization rules"""
        # Remove extra spaces
        headline = re.sub(r'\s+', ' ', headline.strip())
        
        # Ensure proper capitalization
        headline = headline.title()
        
        # Add power words if missing
        power_words = ['Amazing', 'Best', 'Complete', 'Essential', 'Free', 'Guaranteed', 'Instant', 'Limited', 'New', 'Proven', 'Revolutionary', 'Secret', 'Special', 'Ultimate', 'Exclusive']
        
        has_power_word = any(word.lower() in headline.lower() for word in power_words)
        if not has_power_word and len(headline.split()) < 8:
            # Add a power word if headline is short
            headline = f"Amazing {headline}"
        
        return headline
    
    def optimize_content_for_seo(self, content: str) -> str:
        """Optimize content for SEO"""
        # Add SEO keywords naturally
        for keyword in self.seo_keywords:
            if keyword.lower() not in content.lower():
                # Find a good place to add the keyword
                sentences = content.split('.')
                if sentences:
                    # Add keyword to first sentence if it's not too long
                    first_sentence = sentences[0].strip()
                    if len(first_sentence.split()) < 20:
                        sentences[0] = f"{first_sentence} {keyword}"
                        content = '. '.join(sentences)
        
        # Ensure proper heading structure
        content = self._optimize_heading_structure(content)
        
        return content
    
    def _optimize_heading_structure(self, content: str) -> str:
        """Optimize heading structure for SEO"""
        # This is a simplified version - in practice, you'd use a proper HTML parser
        lines = content.split('\n')
        optimized_lines = []
        
        for line in lines:
            if line.strip().startswith('#'):
                # Ensure proper heading hierarchy
                heading_level = len(line) - len(line.lstrip('#'))
                if heading_level > 6:
                    line = '#' * 6 + line[6:]
                optimized_lines.append(line)
            else:
                optimized_lines.append(line)
        
        return '\n'.join(optimized_lines)
    
    def generate_meta_tags(self, title: str, description: str) -> Dict[str, str]:
        """Generate optimized meta tags"""
        meta_tags = {
            'title': self._optimize_title(title),
            'description': self._optimize_description(description),
            'keywords': ', '.join(self.seo_keywords),
            'robots': 'index, follow',
            'viewport': 'width=device-width, initial-scale=1.0',
            'charset': 'UTF-8'
        }
        
        # Add Open Graph tags
        meta_tags.update({
            'og:title': meta_tags['title'],
            'og:description': meta_tags['description'],
            'og:type': 'website',
            'og:locale': 'en_US'
        })
        
        # Add Twitter Card tags
        meta_tags.update({
            'twitter:card': 'summary_large_image',
            'twitter:title': meta_tags['title'],
            'twitter:description': meta_tags['description']
        })
        
        return meta_tags
    
    def _optimize_title(self, title: str) -> str:
        """Optimize page title for SEO"""
        # Keep title between 50-60 characters
        if len(title) > 60:
            title = title[:57] + "..."
        return title
    
    def _optimize_description(self, description: str) -> str:
        """Optimize meta description for SEO"""
        # Keep description between 150-160 characters
        if len(description) > 160:
            description = description[:157] + "..."
        return description
    
    def generate_structured_data(self, content_type: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate structured data for SEO"""
        structured_data = {
            "@context": "https://schema.org",
            "@type": content_type
        }
        
        if content_type == "Organization":
            structured_data.update({
                "name": data.get("name", ""),
                "url": data.get("url", ""),
                "logo": data.get("logo", ""),
                "description": data.get("description", "")
            })
        elif content_type == "Product":
            structured_data.update({
                "name": data.get("name", ""),
                "description": data.get("description", ""),
                "offers": {
                    "@type": "Offer",
                    "price": data.get("price", ""),
                    "priceCurrency": data.get("currency", "USD")
                }
            })
        elif content_type == "WebPage":
            structured_data.update({
                "name": data.get("name", ""),
                "description": data.get("description", ""),
                "url": data.get("url", "")
            })
        
        return structured_data
    
    def analyze_content_quality(self, content: str) -> ContentMetrics:
        """Analyze content quality metrics"""
        words = content.split()
        sentences = re.split(r'[.!?]+', content)
        paragraphs = content.split('\n\n')
        
        # Calculate readability (simplified Flesch Reading Ease)
        word_count = len(words)
        sentence_count = len([s for s in sentences if s.strip()])
        paragraph_count = len([p for p in paragraphs if p.strip()])
        
        # Calculate average sentence length
        avg_sentence_length = word_count / sentence_count if sentence_count > 0 else 0
        
        # Simplified readability score (0-100, higher is easier to read)
        readability_score = max(0, 100 - (avg_sentence_length * 2))
        
        # Calculate keyword density
        keyword_density = {}
        content_lower = content.lower()
        for keyword in self.seo_keywords:
            count = content_lower.count(keyword.lower())
            density = (count / word_count) * 100 if word_count > 0 else 0
            keyword_density[keyword] = density
        
        # Simple sentiment analysis (placeholder)
        positive_words = ['amazing', 'best', 'great', 'excellent', 'wonderful', 'fantastic']
        negative_words = ['terrible', 'awful', 'bad', 'worst', 'horrible', 'disappointing']
        
        positive_count = sum(content_lower.count(word) for word in positive_words)
        negative_count = sum(content_lower.count(word) for word in negative_words)
        
        sentiment_score = (positive_count - negative_count) / word_count if word_count > 0 else 0
        
        return ContentMetrics(
            readability_score=readability_score,
            word_count=word_count,
            sentence_count=sentence_count,
            paragraph_count=paragraph_count,
            keyword_density=keyword_density,
            sentiment_score=sentiment_score
        )
    
    def optimize_for_conversion(self, content: str, call_to_action: str = None) -> str:
        """Optimize content for better conversion rates"""
        # Add urgency and scarcity
        urgency_phrases = [
            "Limited time offer",
            "Act now",
            "Don't miss out",
            "Exclusive deal",
            "Only available today"
        ]
        
        # Add social proof elements
        social_proof_phrases = [
            "Join thousands of satisfied customers",
            "Trusted by industry leaders",
            "Rated 5 stars by our users",
            "Recommended by experts"
        ]
        
        # Add benefits-focused language
        benefits_phrases = [
            "Save time and money",
            "Get instant results",
            "Transform your business",
            "Achieve your goals faster"
        ]
        
        # Insert CTA if provided
        if call_to_action:
            # Find a good place to insert CTA (after main content)
            paragraphs = content.split('\n\n')
            if len(paragraphs) > 2:
                # Insert CTA before the last paragraph
                paragraphs.insert(-1, f"\n\n{call_to_action}\n\n")
                content = '\n\n'.join(paragraphs)
        
        return content
    
    def generate_content_variations(self, original_content: str, count: int = 3) -> List[str]:
        """Generate content variations for A/B testing"""
        variations = []
        
        # Variation 1: More emotional
        emotional_content = self._add_emotional_elements(original_content)
        variations.append(emotional_content)
        
        # Variation 2: More factual
        factual_content = self._add_factual_elements(original_content)
        variations.append(factual_content)
        
        # Variation 3: More benefit-focused
        benefit_content = self._add_benefit_elements(original_content)
        variations.append(benefit_content)
        
        return variations[:count]
    
    def _add_emotional_elements(self, content: str) -> str:
        """Add emotional elements to content"""
        emotional_phrases = [
            "You'll be amazed by",
            "Imagine the possibilities",
            "Experience the difference",
            "Feel the transformation"
        ]
        
        # Add emotional phrases to the beginning
        return f"{emotional_phrases[0]} what you can achieve. {content}"
    
    def _add_factual_elements(self, content: str) -> str:
        """Add factual elements to content"""
        factual_phrases = [
            "Research shows that",
            "Studies indicate",
            "Data demonstrates",
            "Statistics prove"
        ]
        
        # Add factual phrases
        return f"{factual_phrases[0]} this approach delivers results. {content}"
    
    def _add_benefit_elements(self, content: str) -> str:
        """Add benefit-focused elements to content"""
        benefit_phrases = [
            "Save time and money with",
            "Boost your productivity with",
            "Increase your efficiency with",
            "Maximize your results with"
        ]
        
        # Add benefit phrases
        return f"{benefit_phrases[0]} our solution. {content}" 