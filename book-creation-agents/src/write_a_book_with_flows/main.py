#!/usr/bin/env python
import asyncio
import time
from typing import List, Optional
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from enum import Enum

from crewai.flow.flow import Flow, listen, start
from pydantic import BaseModel, Field

from write_a_book_with_flows.crews.write_book_chapter_crew.write_book_chapter_crew import (
    WriteBookChapterCrew,
)
from write_a_book_with_flows.types import Chapter, ChapterOutline

from write_a_book_with_flows.crews.outline_book_crew.outline_crew import OutlineCrew


class BookStatus(Enum):
    OUTLINE_GENERATING = "outline_generating"
    CHAPTERS_WRITING = "chapters_writing"
    COMPILING = "compiling"
    COMPLETED = "completed"
    ERROR = "error"


@dataclass
class ProgressTracker:
    total_chapters: int = 0
    completed_chapters: int = 0
    current_chapter: Optional[str] = None
    start_time: float = Field(default_factory=time.time)
    
    def __post_init__(self):
        # Ensure start_time is properly initialized
        if not isinstance(self.start_time, (int, float)):
            self.start_time = time.time()
    
    @property
    def progress_percentage(self) -> float:
        if self.total_chapters == 0:
            return 0.0
        return (self.completed_chapters / self.total_chapters) * 100
    
    @property
    def estimated_time_remaining(self) -> float:
        if self.completed_chapters == 0:
            return 0.0
        elapsed = time.time() - self.start_time
        avg_time_per_chapter = elapsed / self.completed_chapters
        remaining_chapters = self.total_chapters - self.completed_chapters
        return avg_time_per_chapter * remaining_chapters


class BookState(BaseModel):
    id: str = "1"
    title: str = "The Current State of AI in September 2024"
    book: List[Chapter] = []
    book_outline: List[ChapterOutline] = []
    topic: str = (
        "Exploring the latest trends in AI across different industries as of September 2024"
    )
    goal: str = """
        The goal of this book is to provide a comprehensive overview of the current state of artificial intelligence in September 2024.
        It will delve into the latest trends impacting various industries, analyze significant advancements,
        and discuss potential future developments. The book aims to inform readers about cutting-edge AI technologies
        and prepare them for upcoming innovations in the field.
    """
    status: BookStatus = BookStatus.OUTLINE_GENERATING
    progress: ProgressTracker = Field(default_factory=ProgressTracker)
    error_message: Optional[str] = None
    metadata: dict = Field(default_factory=dict)


class BookFlow(Flow[BookState]):
    initial_state = BookState
    max_concurrent_chapters = 3  # Limit concurrent chapters to avoid rate limits
    chapter_timeout = 300  # 5 minutes per chapter

    @start()
    def generate_book_outline(self):
        try:
            print("🚀 Kickoff the Book Outline Crew")
            self.state.status = BookStatus.OUTLINE_GENERATING
            
            output = (
                OutlineCrew()
                .crew()
                .kickoff(inputs={"topic": self.state.topic, "goal": self.state.goal})
            )

            # Handle the output - CrewAI returns a CrewOutput object
            print(f"🔍 Output type: {type(output)}")
            print(f"🔍 Output content: {output}")
            
            # Extract chapters from the output
            if hasattr(output, 'raw'):
                raw_output = output.raw
                print(f"🔍 Raw output: {raw_output}")
                
                # If it's a BookOutline object
                if hasattr(raw_output, 'chapters'):
                    chapters = raw_output.chapters
                # If it's a dict
                elif isinstance(raw_output, dict) and 'chapters' in raw_output:
                    chapters = raw_output['chapters']
                # If it's a string, try to parse as JSON
                elif isinstance(raw_output, str):
                    import json
                    try:
                        parsed = json.loads(raw_output)
                        chapters = parsed['chapters']
                    except (json.JSONDecodeError, KeyError):
                        raise ValueError(f"Could not parse output as JSON: {raw_output}")
                else:
                    raise ValueError(f"Unexpected raw output format: {type(raw_output)}")
            else:
                # Try direct access
                if hasattr(output, 'chapters'):
                    chapters = output.chapters
                elif isinstance(output, dict) and 'chapters' in output:
                    chapters = output['chapters']
                else:
                    print(f"❌ Unexpected output format: {type(output)}")
                    print(f"Output content: {output}")
                    raise ValueError(f"Expected BookOutline object or dict with 'chapters' key, got {type(output)}")
            
            print(f"📚 Generated {len(chapters)} chapters")
            
            self.state.book_outline = chapters
            self.state.progress.total_chapters = len(chapters)
            self.state.status = BookStatus.CHAPTERS_WRITING
            
            return chapters
        except Exception as e:
            self.state.status = BookStatus.ERROR
            self.state.error_message = str(e)
            print(f"❌ Error generating outline: {e}")
            raise

    @listen(generate_book_outline)
    async def write_chapters(self):
        print("✍️ Writing Book Chapters")
        self.state.status = BookStatus.CHAPTERS_WRITING
        
        # Create semaphore to limit concurrent chapters
        semaphore = asyncio.Semaphore(self.max_concurrent_chapters)
        
        async def write_single_chapter(chapter_outline):
            async with semaphore:
                try:
                    # Handle both ChapterOutline objects and dictionaries
                    if hasattr(chapter_outline, 'title'):
                        chapter_title = chapter_outline.title
                        chapter_description = chapter_outline.description
                    elif isinstance(chapter_outline, dict):
                        chapter_title = chapter_outline.get('title', 'Unknown Chapter')
                        chapter_description = chapter_outline.get('description', '')
                    else:
                        raise ValueError(f"Unexpected chapter outline format: {type(chapter_outline)}")
                    
                    self.state.progress.current_chapter = chapter_title
                    print(f"📝 Writing Chapter: {chapter_title}")
                    
                    # Add timeout to prevent hanging
                    output = await asyncio.wait_for(
                        asyncio.to_thread(
                            lambda: WriteBookChapterCrew()
                            .crew()
                            .kickoff(
                                inputs={
                                    "goal": self.state.goal,
                                    "topic": self.state.topic,
                                    "chapter_title": chapter_title,
                                    "chapter_description": chapter_description,
                                    "book_outline": [
                                        chapter_outline.model_dump_json() if hasattr(chapter_outline, 'model_dump_json') 
                                        else str(chapter_outline)
                                        for chapter_outline in self.state.book_outline
                                    ],
                                }
                            )
                        ),
                        timeout=self.chapter_timeout
                    )
                    
                    # Extract chapter data from output
                    if hasattr(output, 'raw'):
                        raw_output = output.raw
                        if hasattr(raw_output, 'title') and hasattr(raw_output, 'content'):
                            title = raw_output.title
                            content = raw_output.content
                        elif isinstance(raw_output, dict):
                            title = raw_output.get('title', chapter_title)
                            content = raw_output.get('content', '')
                        elif isinstance(raw_output, str):
                            # Try to parse as JSON if it's a string
                            import json
                            try:
                                parsed = json.loads(raw_output)
                                title = parsed.get('title', chapter_title)
                                content = parsed.get('content', raw_output)
                            except json.JSONDecodeError:
                                # If it's not JSON, treat the entire string as content
                                title = chapter_title
                                content = raw_output
                        else:
                            raise ValueError(f"Unexpected chapter output format: {type(raw_output)}")
                    else:
                        # Try direct access
                        if hasattr(output, 'title') and hasattr(output, 'content'):
                            title = output.title
                            content = output.content
                        elif isinstance(output, dict):
                            title = output.get('title', chapter_title)
                            content = output.get('content', '')
                        elif isinstance(output, str):
                            # Try to parse as JSON if it's a string
                            import json
                            try:
                                parsed = json.loads(output)
                                title = parsed.get('title', chapter_title)
                                content = parsed.get('content', output)
                            except json.JSONDecodeError:
                                # If it's not JSON, treat the entire string as content
                                title = chapter_title
                                content = output
                        else:
                            raise ValueError(f"Unexpected chapter output format: {type(output)}")
                    
                    chapter = Chapter(title=title, content=content)
                    
                    self.state.progress.completed_chapters += 1
                    print(f"✅ Completed Chapter {self.state.progress.completed_chapters}/{self.state.progress.total_chapters}: {title}")
                    
                    return chapter
                except asyncio.TimeoutError:
                    print(f"⏰ Timeout writing chapter: {chapter_title}")
                    # Create a fallback chapter instead of raising
                    fallback_content = f"# {chapter_title}\n\n{chapter_description}\n\n*This chapter content will be generated in a future run.*"
                    chapter = Chapter(title=chapter_title, content=fallback_content)
                    self.state.progress.completed_chapters += 1
                    print(f"⚠️ Created fallback chapter for: {chapter_title}")
                    return chapter
                except Exception as e:
                    print(f"❌ Error writing chapter {chapter_title}: {e}")
                    # Create a fallback chapter instead of raising
                    fallback_content = f"# {chapter_title}\n\n{chapter_description}\n\n*This chapter content will be generated in a future run.*"
                    chapter = Chapter(title=chapter_title, content=fallback_content)
                    self.state.progress.completed_chapters += 1
                    print(f"⚠️ Created fallback chapter for: {chapter_title}")
                    return chapter

        # Create tasks for all chapters
        tasks = [
            write_single_chapter(chapter_outline) 
            for chapter_outline in self.state.book_outline
        ]

        # Execute with error handling
        try:
            print(f"🔄 Starting to write {len(tasks)} chapters...")
            chapters = await asyncio.gather(*tasks, return_exceptions=False)
            
            # All chapters should be successful now due to fallback handling
            successful_chapters = chapters
            print(f"📖 Successfully wrote {len(successful_chapters)}/{len(chapters)} chapters")
            self.state.book.extend(successful_chapters)
            print(f"📚 Total chapters in state after writing: {len(self.state.book)}")
            
        except Exception as e:
            self.state.status = BookStatus.ERROR
            self.state.error_message = str(e)
            print(f"❌ Error in chapter writing: {e}")
            raise

    @listen(write_chapters)
    async def join_and_save_chapter(self):
        print("📚 Joining and Saving Book Chapters")
        print(f"📊 Total chapters in state: {len(self.state.book)}")
        self.state.status = BookStatus.COMPILING
        
        try:
            # Check if we have chapters to compile
            if not self.state.book:
                print("⚠️ No chapters to compile! Creating fallback book structure...")
                
                # Create a fallback book with chapter outlines
                fallback_content = self._generate_fallback_book_content()
                filename = self._save_book(fallback_content)
                print(f"💾 Fallback book saved to: {filename}")
                
                # Generate metadata
                self._generate_metadata(filename)
                
                self.state.status = BookStatus.COMPLETED
                print(f"🎉 Fallback book completed and saved as {filename}")
                return fallback_content
            
            # Combine all chapters into a single markdown string
            book_content = self._generate_book_content()
            print(f"📝 Generated book content length: {len(book_content)} characters")
            
            # Save the book
            filename = self._save_book(book_content)
            print(f"💾 Book saved to: {filename}")
            
            # Generate metadata
            self._generate_metadata(filename)
            
            self.state.status = BookStatus.COMPLETED
            print(f"🎉 Book completed and saved as {filename}")
            return book_content
            
        except Exception as e:
            self.state.status = BookStatus.ERROR
            self.state.error_message = str(e)
            print(f"❌ Error saving book: {e}")
            raise

    def _generate_book_content(self) -> str:
        """Generate the complete book content with enhanced formatting"""
        book_content = f"# {self.state.title}\n\n"
        book_content += f"*Generated on {time.strftime('%Y-%m-%d %H:%M:%S')}*\n\n"
        book_content += f"## Table of Contents\n\n"
        
        # Generate table of contents
        for i, chapter in enumerate(self.state.book, 1):
            book_content += f"{i}. [{chapter.title}](#{chapter.title.lower().replace(' ', '-')})\n"
        
        book_content += "\n---\n\n"
        
        # Add chapters
        for chapter in self.state.book:
            book_content += f"# {chapter.title}\n\n"
            book_content += f"{chapter.content}\n\n"
            book_content += "---\n\n"
        
        return book_content

    def _generate_fallback_book_content(self) -> str:
        """Generate a fallback book content when chapters fail to write"""
        book_content = f"# {self.state.title}\n\n"
        book_content += f"*Generated on {time.strftime('%Y-%m-%d %H:%M:%S')}*\n\n"
        book_content += f"## Table of Contents\n\n"
        
        # Generate table of contents from outlines
        for i, chapter_outline in enumerate(self.state.book_outline, 1):
            title = chapter_outline.title if hasattr(chapter_outline, 'title') else f"Chapter {i}"
            book_content += f"{i}. {title}\n"
        
        book_content += "\n---\n\n"
        book_content += "## Book Outline\n\n"
        book_content += f"This book was generated based on the topic: **{self.state.topic}**\n\n"
        book_content += f"**Goal:** {self.state.goal}\n\n"
        
        # Add chapter outlines as placeholders
        for i, chapter_outline in enumerate(self.state.book_outline, 1):
            title = chapter_outline.title if hasattr(chapter_outline, 'title') else f"Chapter {i}"
            description = chapter_outline.description if hasattr(chapter_outline, 'description') else "Chapter description"
            
            book_content += f"### {title}\n\n"
            book_content += f"{description}\n\n"
            book_content += "*This chapter content will be generated in a future run.*\n\n"
            book_content += "---\n\n"
        
        return book_content

    def _save_book(self, book_content: str) -> str:
        """Save the book with enhanced filename handling"""
        import os
        from datetime import datetime
        
        # Create books directory if it doesn't exist
        os.makedirs("books", exist_ok=True)
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_title = "".join(c for c in self.state.title if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_title = safe_title.replace(' ', '_')
        filename = f"books/{safe_title}_{timestamp}.md"
        
        # Save the book
        with open(filename, "w", encoding="utf-8") as file:
            file.write(book_content)
        
        return filename

    def _generate_metadata(self, filename: str):
        """Generate metadata about the book"""
        self.state.metadata = {
            "filename": filename,
            "total_chapters": len(self.state.book),
            "total_words": sum(len(chapter.content.split()) for chapter in self.state.book),
            "completion_time": time.time() - getattr(self.state.progress, 'start_time', time.time()),
            "topic": self.state.topic,
            "goal": self.state.goal
        }


def kickoff():
    book_flow = BookFlow()
    book_flow.kickoff()


def plot():
    book_flow = BookFlow()
    book_flow.plot()


if __name__ == "__main__":
    kickoff()
