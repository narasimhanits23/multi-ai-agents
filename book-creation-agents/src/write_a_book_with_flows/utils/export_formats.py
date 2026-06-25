"""
Export Formats for Generated Books
"""
import os
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path

from write_a_book_with_flows.types import Chapter, BookExportOptions, BookMetadata


class BookExporter:
    """Handles exporting books in various formats"""
    
    def __init__(self, export_options: BookExportOptions):
        self.options = export_options
        self.output_dir = Path("books")
        self.output_dir.mkdir(exist_ok=True)
    
    def export_book(self, chapters: List[Chapter], metadata: BookMetadata) -> str:
        """Export book in the specified format"""
        if self.options.format.lower() == "markdown":
            return self._export_markdown(chapters, metadata)
        elif self.options.format.lower() == "pdf":
            return self._export_pdf(chapters, metadata)
        elif self.options.format.lower() == "epub":
            return self._export_epub(chapters, metadata)
        elif self.options.format.lower() == "html":
            return self._export_html(chapters, metadata)
        elif self.options.format.lower() == "json":
            return self._export_json(chapters, metadata)
        else:
            raise ValueError(f"Unsupported export format: {self.options.format}")
    
    def _export_markdown(self, chapters: List[Chapter], metadata: BookMetadata) -> str:
        """Export book as markdown"""
        content = []
        
        # Title and metadata
        content.append(f"# {metadata.title}\n")
        
        if self.options.include_metadata:
            content.append(self._generate_metadata_section(metadata))
        
        # Table of contents
        if self.options.include_table_of_contents:
            content.append("## Table of Contents\n")
            for i, chapter in enumerate(chapters, 1):
                anchor = chapter.title.lower().replace(' ', '-').replace(':', '').replace(',', '')
                content.append(f"{i}. [{chapter.title}](#{anchor})\n")
            content.append("---\n")
        
        # Chapters
        for i, chapter in enumerate(chapters, 1):
            content.append(f"# {chapter.title}\n")
            
            if self.options.word_count_per_chapter:
                content.append(f"*Word count: {chapter.word_count}*\n")
            
            if self.options.reading_time_per_chapter:
                content.append(f"*Reading time: {chapter.reading_time_minutes:.1f} minutes*\n")
            
            content.append(f"{chapter.content}\n")
            
            if self.options.chapter_separators and i < len(chapters):
                content.append("---\n")
        
        # Quality metrics
        if self.options.include_quality_metrics:
            content.append(self._generate_quality_metrics_section(chapters))
        
        return "".join(content)
    
    def _export_pdf(self, chapters: List[Chapter], metadata: BookMetadata) -> str:
        """Export book as PDF"""
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_title = "".join(c for c in metadata.title if c.isalnum() or c in (' ', '-', '_')).rstrip()
            safe_title = safe_title.replace(' ', '_')
            filename = self.output_dir / f"{safe_title}_{timestamp}.pdf"
            
            # Create PDF document
            doc = SimpleDocTemplate(str(filename), pagesize=letter)
            styles = getSampleStyleSheet()
            
            # Custom styles
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                spaceAfter=30,
                alignment=1  # Center alignment
            )
            
            chapter_style = ParagraphStyle(
                'CustomChapter',
                parent=styles['Heading1'],
                fontSize=18,
                spaceAfter=20,
                spaceBefore=20
            )
            
            # Build content
            story = []
            
            # Title
            story.append(Paragraph(metadata.title, title_style))
            story.append(Spacer(1, 20))
            
            # Metadata
            if self.options.include_metadata:
                metadata_text = self._generate_metadata_text(metadata)
                story.append(Paragraph(metadata_text, styles['Normal']))
                story.append(Spacer(1, 20))
            
            # Table of contents
            if self.options.include_table_of_contents:
                story.append(Paragraph("Table of Contents", styles['Heading2']))
                for i, chapter in enumerate(chapters, 1):
                    story.append(Paragraph(f"{i}. {chapter.title}", styles['Normal']))
                story.append(PageBreak())
            
            # Chapters
            for chapter in chapters:
                story.append(Paragraph(chapter.title, chapter_style))
                
                if self.options.word_count_per_chapter:
                    story.append(Paragraph(f"Word count: {chapter.word_count}", styles['Italic']))
                
                if self.options.reading_time_per_chapter:
                    story.append(Paragraph(f"Reading time: {chapter.reading_time_minutes:.1f} minutes", styles['Italic']))
                
                # Split content into paragraphs
                paragraphs = chapter.content.split('\n\n')
                for para in paragraphs:
                    if para.strip():
                        story.append(Paragraph(para.strip(), styles['Normal']))
                        story.append(Spacer(1, 12))
                
                story.append(PageBreak())
            
            # Build PDF
            doc.build(story)
            return str(filename)
            
        except ImportError:
            raise ImportError("reportlab is required for PDF export. Install with: pip install reportlab")
    
    def _export_epub(self, chapters: List[Chapter], metadata: BookMetadata) -> str:
        """Export book as EPUB"""
        try:
            from ebooklib import epub
            
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_title = "".join(c for c in metadata.title if c.isalnum() or c in (' ', '-', '_')).rstrip()
            safe_title = safe_title.replace(' ', '_')
            filename = self.output_dir / f"{safe_title}_{timestamp}.epub"
            
            # Create EPUB book
            book = epub.EpubBook()
            book.set_identifier(f"book_{timestamp}")
            book.set_title(metadata.title)
            book.set_language('en')
            
            # Add metadata
            book.add_author('AI Generated')
            book.add_metadata('DC', 'description', metadata.goal)
            
            # Create chapters
            epub_chapters = []
            for i, chapter in enumerate(chapters):
                chapter_content = f"<h1>{chapter.title}</h1>"
                
                if self.options.word_count_per_chapter:
                    chapter_content += f"<p><em>Word count: {chapter.word_count}</em></p>"
                
                if self.options.reading_time_per_chapter:
                    chapter_content += f"<p><em>Reading time: {chapter.reading_time_minutes:.1f} minutes</em></p>"
                
                # Convert markdown to HTML (simple conversion)
                html_content = self._markdown_to_html(chapter.content)
                chapter_content += html_content
                
                epub_chapter = epub.EpubHtml(
                    title=chapter.title,
                    file_name=f'chapter_{i+1}.xhtml',
                    content=chapter_content
                )
                book.add_item(epub_chapter)
                epub_chapters.append(epub_chapter)
            
            # Create table of contents
            book.toc = epub_chapters
            book.spine = ['nav'] + epub_chapters
            
            # Write EPUB file
            epub.write_epub(str(filename), book)
            return str(filename)
            
        except ImportError:
            raise ImportError("ebooklib is required for EPUB export. Install with: pip install ebooklib")
    
    def _export_html(self, chapters: List[Chapter], metadata: BookMetadata) -> str:
        """Export book as HTML"""
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_title = "".join(c for c in metadata.title if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_title = safe_title.replace(' ', '_')
        filename = self.output_dir / f"{safe_title}_{timestamp}.html"
        
        # HTML template
        html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        body {{ font-family: 'Georgia', serif; line-height: 1.6; max-width: 800px; margin: 0 auto; padding: 20px; }}
        h1 {{ color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px; }}
        h2 {{ color: #34495e; margin-top: 30px; }}
        .metadata {{ background: #f8f9fa; padding: 15px; border-radius: 5px; margin: 20px 0; }}
        .toc {{ background: #ecf0f1; padding: 15px; border-radius: 5px; margin: 20px 0; }}
        .chapter {{ margin: 30px 0; }}
        .chapter-meta {{ color: #7f8c8d; font-style: italic; margin: 10px 0; }}
        .separator {{ border-top: 1px solid #bdc3c7; margin: 30px 0; }}
    </style>
</head>
<body>
    <h1>{title}</h1>
    
    {metadata_section}
    
    {toc_section}
    
    {chapters_content}
</body>
</html>
"""
        
        # Build content sections
        metadata_section = ""
        if self.options.include_metadata:
            metadata_section = f"""
            <div class="metadata">
                <h2>Book Information</h2>
                <p><strong>Topic:</strong> {metadata.topic}</p>
                <p><strong>Goal:</strong> {metadata.goal}</p>
                <p><strong>Total Chapters:</strong> {metadata.total_chapters}</p>
                <p><strong>Total Words:</strong> {metadata.total_words}</p>
                <p><strong>Generated:</strong> {metadata.created_at.strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
            """
        
        toc_section = ""
        if self.options.include_table_of_contents:
            toc_items = []
            for i, chapter in enumerate(chapters, 1):
                anchor = chapter.title.lower().replace(' ', '-').replace(':', '').replace(',', '')
                toc_items.append(f'<li><a href="#{anchor}">{chapter.title}</a></li>')
            
            toc_section = f"""
            <div class="toc">
                <h2>Table of Contents</h2>
                <ol>
                    {''.join(toc_items)}
                </ol>
            </div>
            """
        
        chapters_content = ""
        for i, chapter in enumerate(chapters, 1):
            anchor = chapter.title.lower().replace(' ', '-').replace(':', '').replace(',', '')
            
            chapter_meta = ""
            if self.options.word_count_per_chapter or self.options.reading_time_per_chapter:
                meta_items = []
                if self.options.word_count_per_chapter:
                    meta_items.append(f"Word count: {chapter.word_count}")
                if self.options.reading_time_per_chapter:
                    meta_items.append(f"Reading time: {chapter.reading_time_minutes:.1f} minutes")
                chapter_meta = f'<div class="chapter-meta">{", ".join(meta_items)}</div>'
            
            html_content = self._markdown_to_html(chapter.content)
            
            chapters_content += f"""
            <div class="chapter" id="{anchor}">
                <h2>{chapter.title}</h2>
                {chapter_meta}
                {html_content}
            </div>
            """
            
            if self.options.chapter_separators and i < len(chapters):
                chapters_content += '<div class="separator"></div>'
        
        # Generate HTML
        html_content = html_template.format(
            title=metadata.title,
            metadata_section=metadata_section,
            toc_section=toc_section,
            chapters_content=chapters_content
        )
        
        # Save file
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return str(filename)
    
    def _export_json(self, chapters: List[Chapter], metadata: BookMetadata) -> str:
        """Export book as JSON"""
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_title = "".join(c for c in metadata.title if c.isalnum() or c in (' ', '-', '_')).rstrip()
        safe_title = safe_title.replace(' ', '_')
        filename = self.output_dir / f"{safe_title}_{timestamp}.json"
        
        # Prepare data
        book_data = {
            "metadata": metadata.dict(),
            "chapters": [chapter.dict() for chapter in chapters],
            "export_options": self.options.dict(),
            "export_timestamp": datetime.now().isoformat()
        }
        
        # Save JSON
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(book_data, f, indent=2, ensure_ascii=False)
        
        return str(filename)
    
    def _generate_metadata_section(self, metadata: BookMetadata) -> str:
        """Generate metadata section for markdown"""
        return f"""
## Book Information

- **Title:** {metadata.title}
- **Topic:** {metadata.topic}
- **Goal:** {metadata.goal}
- **Total Chapters:** {metadata.total_chapters}
- **Total Words:** {metadata.total_words}
- **Total Reading Time:** {metadata.total_reading_time_minutes:.1f} minutes
- **Generated:** {metadata.created_at.strftime('%Y-%m-%d %H:%M:%S')}
- **Version:** {metadata.version}

---
"""
    
    def _generate_metadata_text(self, metadata: BookMetadata) -> str:
        """Generate metadata text for PDF"""
        return f"""
Topic: {metadata.topic}
Goal: {metadata.goal}
Total Chapters: {metadata.total_chapters}
Total Words: {metadata.total_words}
Generated: {metadata.created_at.strftime('%Y-%m-%d %H:%M:%S')}
Version: {metadata.version}
"""
    
    def _generate_quality_metrics_section(self, chapters: List[Chapter]) -> str:
        """Generate quality metrics section"""
        total_words = sum(chapter.word_count for chapter in chapters)
        avg_words_per_chapter = total_words / len(chapters) if chapters else 0
        
        return f"""
## Quality Metrics

- **Total Words:** {total_words:,}
- **Average Words per Chapter:** {avg_words_per_chapter:.0f}
- **Total Reading Time:** {sum(chapter.reading_time_minutes for chapter in chapters):.1f} minutes

---
"""
    
    def _markdown_to_html(self, markdown_text: str) -> str:
        """Simple markdown to HTML conversion"""
        # Basic markdown to HTML conversion
        html = markdown_text
        
        # Headers
        html = html.replace('\n# ', '\n<h1>').replace('\n## ', '\n<h2>').replace('\n### ', '\n<h3>')
        html = html.replace('\n#\n', '\n</h1>\n').replace('\n##\n', '\n</h2>\n').replace('\n###\n', '\n</h3>\n')
        
        # Bold
        html = html.replace('**', '<strong>').replace('**', '</strong>')
        html = html.replace('__', '<strong>').replace('__', '</strong>')
        
        # Italic
        html = html.replace('*', '<em>').replace('*', '</em>')
        html = html.replace('_', '<em>').replace('_', '</em>')
        
        # Paragraphs
        paragraphs = html.split('\n\n')
        html = '\n\n'.join(f'<p>{p.strip()}</p>' if p.strip() and not p.strip().startswith('<') else p for p in paragraphs)
        
        return html 