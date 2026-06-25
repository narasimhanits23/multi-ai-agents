from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field, validator


class ChapterStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class BookGenre(Enum):
    TECHNICAL = "technical"
    EDUCATIONAL = "educational"
    FICTION = "fiction"
    NON_FICTION = "non_fiction"
    BUSINESS = "business"
    SCIENTIFIC = "scientific"
    CREATIVE = "creative"


class ChapterOutline(BaseModel):
    title: str = Field(..., description="Chapter title")
    description: str = Field(..., description="Chapter description")
    estimated_words: int = Field(default=3000, description="Estimated word count")
    difficulty_level: str = Field(default="medium", description="Chapter difficulty")
    key_topics: List[str] = Field(default_factory=list, description="Key topics to cover")
    status: ChapterStatus = Field(default=ChapterStatus.PENDING)
    created_at: datetime = Field(default_factory=datetime.now)
    
    @validator('title')
    def validate_title(cls, v):
        if len(v.strip()) == 0:
            raise ValueError('Chapter title cannot be empty')
        return v.strip()
    
    @validator('description')
    def validate_description(cls, v):
        if len(v.strip()) < 10:
            raise ValueError('Chapter description must be at least 10 characters')
        return v.strip()


class BookOutline(BaseModel):
    chapters: List[ChapterOutline] = Field(..., description="List of chapter outlines")
    total_estimated_words: int = Field(default=0, description="Total estimated word count")
    average_chapter_length: float = Field(default=0.0, description="Average chapter length")
    created_at: datetime = Field(default_factory=datetime.now)
    
    @validator('chapters')
    def validate_chapters(cls, v):
        if len(v) == 0:
            raise ValueError('Book must have at least one chapter')
        return v
    
    def __init__(self, **data):
        super().__init__(**data)
        self._calculate_metrics()
    
    def _calculate_metrics(self):
        """Calculate book metrics"""
        if self.chapters:
            self.total_estimated_words = sum(ch.estimated_words for ch in self.chapters)
            self.average_chapter_length = self.total_estimated_words / len(self.chapters)


class Chapter(BaseModel):
    title: str = Field(..., description="Chapter title")
    content: str = Field(..., description="Chapter content in markdown")
    word_count: int = Field(default=0, description="Actual word count")
    reading_time_minutes: float = Field(default=0.0, description="Estimated reading time")
    status: ChapterStatus = Field(default=ChapterStatus.COMPLETED)
    created_at: datetime = Field(default_factory=datetime.now)
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    @validator('content')
    def validate_content(cls, v):
        if len(v.strip()) == 0:
            raise ValueError('Chapter content cannot be empty')
        return v
    
    def __init__(self, **data):
        super().__init__(**data)
        self._calculate_metrics()
    
    def _calculate_metrics(self):
        """Calculate chapter metrics"""
        words = len(self.content.split())
        self.word_count = words
        # Average reading speed: 200-250 words per minute
        self.reading_time_minutes = words / 225.0


class BookMetadata(BaseModel):
    """Enhanced book metadata"""
    title: str = Field(..., description="Book title")
    topic: str = Field(..., description="Book topic")
    goal: str = Field(..., description="Book goal")
    genre: BookGenre = Field(default=BookGenre.TECHNICAL, description="Book genre")
    target_audience: str = Field(default="General", description="Target audience")
    language: str = Field(default="English", description="Book language")
    total_chapters: int = Field(default=0, description="Total number of chapters")
    total_words: int = Field(default=0, description="Total word count")
    total_reading_time_minutes: float = Field(default=0.0, description="Total reading time")
    completion_time_seconds: float = Field(default=0.0, description="Time taken to generate")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    version: str = Field(default="1.0.0", description="Book version")
    tags: List[str] = Field(default_factory=list, description="Book tags")
    summary: Optional[str] = Field(default=None, description="Book summary")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class BookQualityMetrics(BaseModel):
    """Quality metrics for the generated book"""
    readability_score: float = Field(default=0.0, description="Flesch reading ease score")
    average_sentence_length: float = Field(default=0.0, description="Average sentence length")
    vocabulary_diversity: float = Field(default=0.0, description="Vocabulary diversity score")
    chapter_consistency: float = Field(default=0.0, description="Chapter consistency score")
    content_relevance: float = Field(default=0.0, description="Content relevance score")
    grammar_accuracy: float = Field(default=0.0, description="Grammar accuracy score")
    
    @property
    def overall_quality_score(self) -> float:
        """Calculate overall quality score"""
        scores = [
            self.readability_score,
            self.vocabulary_diversity,
            self.chapter_consistency,
            self.content_relevance,
            self.grammar_accuracy
        ]
        return sum(scores) / len(scores)


class BookExportOptions(BaseModel):
    """Export options for the book"""
    format: str = Field(default="markdown", description="Export format")
    include_table_of_contents: bool = Field(default=True, description="Include TOC")
    include_metadata: bool = Field(default=True, description="Include metadata")
    include_quality_metrics: bool = Field(default=False, description="Include quality metrics")
    chapter_separators: bool = Field(default=True, description="Include chapter separators")
    word_count_per_chapter: bool = Field(default=False, description="Include word counts")
    reading_time_per_chapter: bool = Field(default=False, description="Include reading times")
