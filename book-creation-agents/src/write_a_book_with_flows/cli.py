"""
Command Line Interface for Write a Book with Flows
"""
import argparse
import asyncio
import json
import sys
from pathlib import Path
from typing import Optional, Dict, Any, List
from datetime import datetime

import rich
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, Confirm
from rich.syntax import Syntax

from write_a_book_with_flows.main import BookFlow
from write_a_book_with_flows.types import BookExportOptions, BookMetadata, BookGenre
from write_a_book_with_flows.utils.quality_analyzer import BookQualityAnalyzer
from write_a_book_with_flows.utils.export_formats import BookExporter


console = Console()


class BookCLI:
    """Command Line Interface for book generation and management"""
    
    def __init__(self):
        self.console = console
    
    async def run(self):
        """Main CLI entry point"""
        parser = argparse.ArgumentParser(
            description="Write a Book with Flows - AI-powered book generation",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  crewai flow kickoff                    # Start book generation
  crewai flow kickoff --topic "AI Ethics" --goal "Educational guide"
  crewai flow analyze books/my_book.md   # Analyze book quality
  crewai flow export books/my_book.md --format pdf
            """
        )
        
        subparsers = parser.add_subparsers(dest='command', help='Available commands')
        
        # Generate command
        generate_parser = subparsers.add_parser('generate', help='Generate a new book')
        generate_parser.add_argument('--topic', help='Book topic')
        generate_parser.add_argument('--goal', help='Book goal')
        generate_parser.add_argument('--title', help='Book title')
        generate_parser.add_argument('--genre', choices=[g.value for g in BookGenre], 
                                   default=BookGenre.TECHNICAL.value, help='Book genre')
        generate_parser.add_argument('--interactive', action='store_true', 
                                   help='Interactive mode for input')
        generate_parser.add_argument('--config', type=str, help='Configuration file path')
        
        # Analyze command
        analyze_parser = subparsers.add_parser('analyze', help='Analyze book quality')
        analyze_parser.add_argument('file', help='Book file to analyze')
        analyze_parser.add_argument('--output', help='Output file for analysis results')
        analyze_parser.add_argument('--format', choices=['json', 'markdown', 'console'], 
                                  default='console', help='Output format')
        
        # Export command
        export_parser = subparsers.add_parser('export', help='Export book in different formats')
        export_parser.add_argument('file', help='Book file to export')
        export_parser.add_argument('--format', choices=['pdf', 'epub', 'html', 'json'], 
                                 default='pdf', help='Export format')
        export_parser.add_argument('--output', help='Output file path')
        export_parser.add_argument('--include-toc', action='store_true', 
                                 help='Include table of contents')
        export_parser.add_argument('--include-metadata', action='store_true', 
                                 help='Include metadata')
        
        # List command
        list_parser = subparsers.add_parser('list', help='List generated books')
        list_parser.add_argument('--format', choices=['table', 'json'], 
                               default='table', help='Output format')
        
        # Config command
        config_parser = subparsers.add_parser('config', help='Manage configuration')
        config_parser.add_argument('--show', action='store_true', help='Show current config')
        config_parser.add_argument('--edit', action='store_true', help='Edit configuration')
        config_parser.add_argument('--reset', action='store_true', help='Reset to defaults')
        
        args = parser.parse_args()
        
        if not args.command:
            parser.print_help()
            return
        
        try:
            if args.command == 'generate':
                await self.generate_book(args)
            elif args.command == 'analyze':
                self.analyze_book(args)
            elif args.command == 'export':
                self.export_book(args)
            elif args.command == 'list':
                self.list_books(args)
            elif args.command == 'config':
                self.manage_config(args)
        except KeyboardInterrupt:
            self.console.print("\n[yellow]Operation cancelled by user[/yellow]")
        except Exception as e:
            self.console.print(f"\n[red]Error: {e}[/red]")
            sys.exit(1)
    
    async def generate_book(self, args):
        """Generate a new book"""
        self.console.print(Panel.fit("📚 Book Generation", style="bold blue"))
        
        # Get book parameters
        if args.interactive:
            topic = Prompt.ask("Enter book topic")
            goal = Prompt.ask("Enter book goal")
            title = Prompt.ask("Enter book title", default="AI Generated Book")
            genre = Prompt.ask("Select genre", choices=[g.value for g in BookGenre], 
                              default=BookGenre.TECHNICAL.value)
        else:
            topic = args.topic or "Artificial Intelligence and Machine Learning"
            goal = args.goal or "Provide a comprehensive overview of AI and ML technologies"
            title = args.title or "The Complete Guide to AI and ML"
            genre = args.genre
        
        # Load configuration if provided
        config = {}
        if args.config:
            config = self._load_config(args.config)
        
        # Start generation with progress tracking
        self.console.print(f"\n[green]Starting book generation...[/green]")
        self.console.print(f"Topic: {topic}")
        self.console.print(f"Goal: {goal}")
        self.console.print(f"Title: {title}")
        self.console.print(f"Genre: {genre}")
        
        # Run the actual flow
        try:
            from write_a_book_with_flows.main import BookFlow
            
            # Create and configure the flow
            flow = BookFlow()
            flow.state.topic = topic
            flow.state.goal = goal
            flow.state.title = title
            
            # Execute the flow using async version
            self.console.print("\n[blue]🚀 Starting BookFlow execution...[/blue]")
            result = await flow.kickoff_async()
            
            self.console.print("\n[green]✅ Book generated successfully![/green]")
            
            # Check if book was saved
            import os
            if os.path.exists("books"):
                book_files = [f for f in os.listdir("books") if f.endswith('.md')]
                if book_files:
                    latest_book = sorted(book_files)[-1]
                    self.console.print(f"[green]📖 Book saved as: books/{latest_book}[/green]")
                else:
                    self.console.print("[yellow]⚠️ No book files found in books directory[/yellow]")
            else:
                self.console.print("[yellow]⚠️ Books directory not created[/yellow]")
                
        except Exception as e:
            self.console.print(f"\n[red]❌ Error generating book: {e}[/red]")
            raise
    
    def analyze_book(self, args):
        """Analyze book quality"""
        self.console.print(Panel.fit("🔍 Book Quality Analysis", style="bold green"))
        
        file_path = Path(args.file)
        if not file_path.exists():
            self.console.print(f"[red]File not found: {file_path}[/red]")
            return
        
        # Load and parse the book
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Parse chapters (simple markdown parsing)
        chapters = self._parse_chapters_from_markdown(content)
        
        # Analyze quality
        analyzer = BookQualityAnalyzer()
        analysis = analyzer.analyze_book(chapters)
        
        # Display results
        if args.format == 'console':
            self._display_analysis_console(analysis)
        elif args.format == 'json':
            self._display_analysis_json(analysis, args.output)
        elif args.format == 'markdown':
            self._display_analysis_markdown(analysis, args.output)
    
    def export_book(self, args):
        """Export book in different formats"""
        self.console.print(Panel.fit("📤 Book Export", style="bold yellow"))
        
        file_path = Path(args.file)
        if not file_path.exists():
            self.console.print(f"[red]File not found: {file_path}[/red]")
            return
        
        # Load and parse the book
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        chapters = self._parse_chapters_from_markdown(content)
        
        # Create export options
        export_options = BookExportOptions(
            format=args.format,
            include_table_of_contents=args.include_toc,
            include_metadata=args.include_metadata
        )
        
        # Create metadata
        metadata = BookMetadata(
            title=file_path.stem,
            topic="AI Generated Content",
            goal="Educational and informative content",
            total_chapters=len(chapters),
            total_words=sum(len(ch['content'].split()) for ch in chapters)
        )
        
        # Export
        exporter = BookExporter(export_options)
        output_file = exporter.export_book(chapters, metadata)
        
        self.console.print(f"[green]✅ Book exported to: {output_file}[/green]")
    
    def list_books(self, args):
        """List generated books"""
        self.console.print(Panel.fit("📚 Generated Books", style="bold cyan"))
        
        books_dir = Path("books")
        if not books_dir.exists():
            self.console.print("[yellow]No books directory found[/yellow]")
            return
        
        books = list(books_dir.glob("*.md"))
        
        if not books:
            self.console.print("[yellow]No books found[/yellow]")
            return
        
        if args.format == 'table':
            self._display_books_table(books)
        else:
            self._display_books_json(books)
    
    def manage_config(self, args):
        """Manage configuration"""
        self.console.print(Panel.fit("⚙️ Configuration Management", style="bold magenta"))
        
        config_file = Path("config.json")
        
        if args.show:
            if config_file.exists():
                with open(config_file, 'r') as f:
                    config = json.load(f)
                self.console.print(Syntax(json.dumps(config, indent=2), "json"))
            else:
                self.console.print("[yellow]No configuration file found[/yellow]")
        
        elif args.edit:
            self._edit_config(config_file)
        
        elif args.reset:
            if Confirm.ask("Are you sure you want to reset configuration?"):
                self._reset_config(config_file)
                self.console.print("[green]Configuration reset to defaults[/green]")
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from file"""
        with open(config_path, 'r') as f:
            return json.load(f)
    
    def _parse_chapters_from_markdown(self, content: str) -> List[Dict[str, Any]]:
        """Parse chapters from markdown content"""
        chapters = []
        lines = content.split('\n')
        current_chapter = None
        current_content = []
        
        for line in lines:
            if line.startswith('# ') and not line.startswith('## '):
                # New chapter
                if current_chapter:
                    chapters.append({
                        'title': current_chapter,
                        'content': '\n'.join(current_content).strip()
                    })
                current_chapter = line[2:].strip()
                current_content = []
            elif current_chapter:
                current_content.append(line)
        
        # Add last chapter
        if current_chapter:
            chapters.append({
                'title': current_chapter,
                'content': '\n'.join(current_content).strip()
            })
        
        return chapters
    
    def _display_analysis_console(self, analysis: Dict[str, Any]):
        """Display analysis results in console"""
        # Book metrics
        metrics = analysis['book_metrics']
        self.console.print(f"\n[bold]Book Metrics:[/bold]")
        self.console.print(f"Total Chapters: {metrics['total_chapters']}")
        self.console.print(f"Total Words: {metrics['total_words']:,}")
        self.console.print(f"Average Chapter Length: {metrics['avg_chapter_length']:.0f} words")
        
        # Quality scores
        scores = analysis['quality_scores']
        self.console.print(f"\n[bold]Quality Scores:[/bold]")
        self.console.print(f"Consistency: {scores['consistency_score']:.2f}")
        self.console.print(f"Coherence: {scores['coherence_score']:.2f}")
        self.console.print(f"Overall Quality: {scores['overall_book_quality']:.2f}")
        
        # Recommendations
        if analysis['recommendations']:
            self.console.print(f"\n[bold]Recommendations:[/bold]")
            for rec in analysis['recommendations']:
                self.console.print(f"• {rec}")
    
    def _display_analysis_json(self, analysis: Dict[str, Any], output_file: Optional[str]):
        """Display analysis results as JSON"""
        if output_file:
            with open(output_file, 'w') as f:
                json.dump(analysis, f, indent=2)
            self.console.print(f"[green]Analysis saved to: {output_file}[/green]")
        else:
            self.console.print(Syntax(json.dumps(analysis, indent=2), "json"))
    
    def _display_analysis_markdown(self, analysis: Dict[str, Any], output_file: Optional[str]):
        """Display analysis results as markdown"""
        md_content = f"""# Book Quality Analysis

## Book Metrics
- Total Chapters: {analysis['book_metrics']['total_chapters']}
- Total Words: {analysis['book_metrics']['total_words']:,}
- Average Chapter Length: {analysis['book_metrics']['avg_chapter_length']:.0f} words

## Quality Scores
- Consistency: {analysis['quality_scores']['consistency_score']:.2f}
- Coherence: {analysis['quality_scores']['coherence_score']:.2f}
- Overall Quality: {analysis['quality_scores']['overall_book_quality']:.2f}

## Recommendations
"""
        for rec in analysis['recommendations']:
            md_content += f"- {rec}\n"
        
        if output_file:
            with open(output_file, 'w') as f:
                f.write(md_content)
            self.console.print(f"[green]Analysis saved to: {output_file}[/green]")
        else:
            self.console.print(md_content)
    
    def _display_books_table(self, books: List[Path]):
        """Display books in a table format"""
        table = Table(title="Generated Books")
        table.add_column("Title", style="cyan")
        table.add_column("Size", style="green")
        table.add_column("Modified", style="yellow")
        
        for book in sorted(books, key=lambda x: x.stat().st_mtime, reverse=True):
            stats = book.stat()
            size = stats.st_size
            modified = datetime.fromtimestamp(stats.st_mtime)
            
            table.add_row(
                book.stem,
                f"{size:,} bytes",
                modified.strftime("%Y-%m-%d %H:%M")
            )
        
        self.console.print(table)
    
    def _display_books_json(self, books: List[Path]):
        """Display books in JSON format"""
        books_data = []
        for book in books:
            stats = book.stat()
            books_data.append({
                "title": book.stem,
                "filename": book.name,
                "size": stats.st_size,
                "modified": datetime.fromtimestamp(stats.st_mtime).isoformat()
            })
        
        self.console.print(Syntax(json.dumps(books_data, indent=2), "json"))
    
    def _edit_config(self, config_file: Path):
        """Edit configuration interactively"""
        if config_file.exists():
            with open(config_file, 'r') as f:
                config = json.load(f)
        else:
            config = {}
        
        self.console.print("Edit configuration (press Enter to keep current value):")
        
        # Example configuration options
        config['max_concurrent_chapters'] = int(Prompt.ask(
            "Max concurrent chapters", 
            default=str(config.get('max_concurrent_chapters', 3))
        ))
        
        config['chapter_timeout'] = int(Prompt.ask(
            "Chapter timeout (seconds)", 
            default=str(config.get('chapter_timeout', 300))
        ))
        
        config['default_genre'] = Prompt.ask(
            "Default genre", 
            choices=[g.value for g in BookGenre],
            default=config.get('default_genre', BookGenre.TECHNICAL.value)
        )
        
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
        
        self.console.print("[green]Configuration updated[/green]")
    
    def _reset_config(self, config_file: Path):
        """Reset configuration to defaults"""
        default_config = {
            "max_concurrent_chapters": 3,
            "chapter_timeout": 300,
            "default_genre": BookGenre.TECHNICAL.value,
            "export_format": "markdown",
            "include_metadata": True,
            "include_toc": True
        }
        
        with open(config_file, 'w') as f:
            json.dump(default_config, f, indent=2)


def main():
    """Main CLI entry point"""
    cli = BookCLI()
    asyncio.run(cli.run())


if __name__ == "__main__":
    main() 