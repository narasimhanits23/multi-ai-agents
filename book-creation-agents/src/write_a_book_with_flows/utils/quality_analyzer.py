"""
Quality Analysis Utilities for Book Content
"""
import re
from typing import List, Dict, Any, Tuple
from collections import Counter
import textstat
from textblob import TextBlob
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')


class BookQualityAnalyzer:
    """Analyzes book content for quality metrics"""
    
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
    
    def analyze_chapter(self, content: str, title: str) -> Dict[str, Any]:
        """Analyze a single chapter for quality metrics"""
        # Basic text statistics
        word_count = len(content.split())
        sentence_count = len(sent_tokenize(content))
        paragraph_count = len([p for p in content.split('\n\n') if p.strip()])
        
        # Readability scores
        flesch_reading_ease = textstat.flesch_reading_ease(content)
        flesch_kincaid_grade = textstat.flesch_kincaid_grade(content)
        gunning_fog = textstat.gunning_fog(content)
        smog_index = textstat.smog_index(content)
        
        # Vocabulary analysis
        words = word_tokenize(content.lower())
        unique_words = set(words)
        vocabulary_diversity = len(unique_words) / len(words) if words else 0
        
        # Average sentence length
        avg_sentence_length = word_count / sentence_count if sentence_count > 0 else 0
        
        # Sentiment analysis
        blob = TextBlob(content)
        sentiment_polarity = blob.sentiment.polarity
        sentiment_subjectivity = blob.sentiment.subjectivity
        
        # Keyword density analysis
        keyword_density = self._analyze_keyword_density(content)
        
        # Structure analysis
        structure_score = self._analyze_structure(content)
        
        return {
            'title': title,
            'word_count': word_count,
            'sentence_count': sentence_count,
            'paragraph_count': paragraph_count,
            'avg_sentence_length': avg_sentence_length,
            'readability_scores': {
                'flesch_reading_ease': flesch_reading_ease,
                'flesch_kincaid_grade': flesch_kincaid_grade,
                'gunning_fog': gunning_fog,
                'smog_index': smog_index
            },
            'vocabulary_diversity': vocabulary_diversity,
            'sentiment': {
                'polarity': sentiment_polarity,
                'subjectivity': sentiment_subjectivity
            },
            'keyword_density': keyword_density,
            'structure_score': structure_score,
            'overall_quality_score': self._calculate_overall_score(
                flesch_reading_ease, vocabulary_diversity, structure_score
            )
        }
    
    def analyze_book(self, chapters: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze entire book for quality metrics"""
        chapter_analyses = []
        total_words = 0
        total_sentences = 0
        
        for chapter in chapters:
            analysis = self.analyze_chapter(chapter['content'], chapter['title'])
            chapter_analyses.append(analysis)
            total_words += analysis['word_count']
            total_sentences += analysis['sentence_count']
        
        # Book-level metrics
        avg_chapter_length = total_words / len(chapters) if chapters else 0
        consistency_score = self._analyze_consistency(chapter_analyses)
        coherence_score = self._analyze_coherence(chapters)
        
        return {
            'book_metrics': {
                'total_chapters': len(chapters),
                'total_words': total_words,
                'total_sentences': total_sentences,
                'avg_chapter_length': avg_chapter_length,
                'avg_sentence_length': total_words / total_sentences if total_sentences > 0 else 0
            },
            'quality_scores': {
                'consistency_score': consistency_score,
                'coherence_score': coherence_score,
                'overall_book_quality': (consistency_score + coherence_score) / 2
            },
            'chapter_analyses': chapter_analyses,
            'recommendations': self._generate_recommendations(chapter_analyses)
        }
    
    def _analyze_keyword_density(self, content: str) -> Dict[str, float]:
        """Analyze keyword density in content"""
        words = word_tokenize(content.lower())
        word_freq = Counter(words)
        
        # Filter out stop words and short words
        filtered_words = {word: freq for word, freq in word_freq.items() 
                         if word not in self.stop_words and len(word) > 3}
        
        total_words = len(words)
        keyword_density = {word: (freq / total_words) * 100 
                          for word, freq in filtered_words.items() if freq > 1}
        
        return dict(sorted(keyword_density.items(), key=lambda x: x[1], reverse=True)[:10])
    
    def _analyze_structure(self, content: str) -> float:
        """Analyze content structure and organization"""
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        if not paragraphs:
            return 0.0
        
        # Check for headings and subheadings
        heading_pattern = r'^#{1,6}\s+'
        headings = [p for p in paragraphs if re.match(heading_pattern, p)]
        
        # Check paragraph length consistency
        paragraph_lengths = [len(p.split()) for p in paragraphs]
        avg_paragraph_length = sum(paragraph_lengths) / len(paragraph_lengths)
        length_variance = sum((length - avg_paragraph_length) ** 2 for length in paragraph_lengths) / len(paragraph_lengths)
        
        # Structure score based on headings and paragraph consistency
        heading_score = min(len(headings) / len(paragraphs), 1.0) if paragraphs else 0
        consistency_score = max(0, 1 - (length_variance / (avg_paragraph_length ** 2))) if avg_paragraph_length > 0 else 0
        
        return (heading_score + consistency_score) / 2
    
    def _analyze_consistency(self, chapter_analyses: List[Dict[str, Any]]) -> float:
        """Analyze consistency across chapters"""
        if len(chapter_analyses) < 2:
            return 1.0
        
        # Compare readability scores across chapters
        readability_scores = [analysis['readability_scores']['flesch_reading_ease'] 
                            for analysis in chapter_analyses]
        
        # Calculate variance in readability
        avg_readability = sum(readability_scores) / len(readability_scores)
        readability_variance = sum((score - avg_readability) ** 2 for score in readability_scores) / len(readability_scores)
        
        # Normalize variance (lower is better)
        max_variance = 100 ** 2  # Maximum possible variance for 0-100 scale
        consistency_score = max(0, 1 - (readability_variance / max_variance))
        
        return consistency_score
    
    def _analyze_coherence(self, chapters: List[Dict[str, Any]]) -> float:
        """Analyze coherence between chapters"""
        if len(chapters) < 2:
            return 1.0
        
        # Extract key terms from each chapter
        chapter_keywords = []
        for chapter in chapters:
            content = chapter['content'].lower()
            words = word_tokenize(content)
            # Get most common words (excluding stop words)
            word_freq = Counter([word for word in words if word not in self.stop_words and len(word) > 3])
            keywords = [word for word, freq in word_freq.most_common(10)]
            chapter_keywords.append(set(keywords))
        
        # Calculate overlap between consecutive chapters
        overlaps = []
        for i in range(len(chapter_keywords) - 1):
            overlap = len(chapter_keywords[i] & chapter_keywords[i + 1])
            total_unique = len(chapter_keywords[i] | chapter_keywords[i + 1])
            overlap_ratio = overlap / total_unique if total_unique > 0 else 0
            overlaps.append(overlap_ratio)
        
        return sum(overlaps) / len(overlaps) if overlaps else 0
    
    def _calculate_overall_score(self, readability: float, vocabulary_diversity: float, structure_score: float) -> float:
        """Calculate overall quality score"""
        # Normalize scores to 0-1 range
        normalized_readability = max(0, min(1, readability / 100))
        normalized_structure = structure_score
        
        # Weighted average
        weights = {
            'readability': 0.4,
            'vocabulary_diversity': 0.3,
            'structure': 0.3
        }
        
        overall_score = (
            normalized_readability * weights['readability'] +
            vocabulary_diversity * weights['vocabulary_diversity'] +
            normalized_structure * weights['structure']
        )
        
        return overall_score
    
    def _generate_recommendations(self, chapter_analyses: List[Dict[str, Any]]) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []
        
        # Analyze readability
        readability_scores = [analysis['readability_scores']['flesch_reading_ease'] 
                            for analysis in chapter_analyses]
        avg_readability = sum(readability_scores) / len(readability_scores)
        
        if avg_readability < 30:
            recommendations.append("Consider simplifying language and sentence structure for better readability")
        elif avg_readability > 80:
            recommendations.append("Content may be too simple for the target audience")
        
        # Analyze vocabulary diversity
        vocab_scores = [analysis['vocabulary_diversity'] for analysis in chapter_analyses]
        avg_vocab_diversity = sum(vocab_scores) / len(vocab_scores)
        
        if avg_vocab_diversity < 0.3:
            recommendations.append("Consider using more diverse vocabulary to engage readers")
        
        # Analyze structure
        structure_scores = [analysis['structure_score'] for analysis in chapter_analyses]
        avg_structure = sum(structure_scores) / len(structure_scores)
        
        if avg_structure < 0.5:
            recommendations.append("Improve content structure with better headings and paragraph organization")
        
        return recommendations 