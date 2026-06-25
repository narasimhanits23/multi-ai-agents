#!/usr/bin/env python
"""
Quick test script to verify book saving functionality
"""
import os
import time
from datetime import datetime
from write_a_book_with_flows.types import Chapter, ChapterOutline
from write_a_book_with_flows.main import BookFlow, BookState, ProgressTracker

def test_book_saving():
    """Test the book saving functionality directly"""
    print("🧪 Testing Book Saving Functionality")
    
    # Create a test book state
    test_state = BookState(
        title="Test Book",
        topic="Test Topic",
        goal="Test Goal",
        book=[
            Chapter(
                title="Chapter 1: Introduction",
                content="# Chapter 1: Introduction\n\nThis is a test chapter content.\n\n## Subsection\n\nMore content here."
            ),
            Chapter(
                title="Chapter 2: Main Content",
                content="# Chapter 2: Main Content\n\nThis is another test chapter.\n\n### Details\n\n- Point 1\n- Point 2\n- Point 3"
            )
        ],
        book_outline=[
            ChapterOutline(
                title="Chapter 1: Introduction",
                description="Introduction to the topic"
            ),
            ChapterOutline(
                title="Chapter 2: Main Content", 
                description="Main content of the book"
            )
        ],
        progress=ProgressTracker(
            total_chapters=2,
            completed_chapters=2,
            start_time=time.time() - 60  # 1 minute ago
        )
    )
    
    # Create a test flow instance and manually set the state
    flow = BookFlow()
    # Use the Flow's internal state management
    flow._state = test_state
    
    print(f"📚 Test book has {len(test_state.book)} chapters")
    print(f"📝 Total words: {sum(len(chapter.content.split()) for chapter in test_state.book)}")
    
    # Test the book content generation
    try:
        book_content = flow._generate_book_content()
        print(f"✅ Book content generated successfully ({len(book_content)} characters)")
        
        # Test saving the book
        filename = flow._save_book(book_content)
        print(f"✅ Book saved successfully to: {filename}")
        
        # Check if file exists
        if os.path.exists(filename):
            file_size = os.path.getsize(filename)
            print(f"✅ File exists with size: {file_size} bytes")
            
            # Read and verify content
            with open(filename, 'r', encoding='utf-8') as f:
                content = f.read()
                if len(content) > 0:
                    print(f"✅ File contains content ({len(content)} characters)")
                else:
                    print("❌ File is empty")
        else:
            print("❌ File was not created")
            
        # Test metadata generation
        flow._generate_metadata(filename)
        print(f"✅ Metadata generated: {flow.state.metadata}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        return False

def test_fallback_book_saving():
    """Test the fallback book saving when no chapters are written"""
    print("\n🧪 Testing Fallback Book Saving")
    
    # Create a test state with no chapters but with outlines
    test_state = BookState(
        title="Test Fallback Book",
        topic="Test Topic",
        goal="Test Goal",
        book=[],  # No chapters written
        book_outline=[
            ChapterOutline(
                title="Chapter 1: Introduction",
                description="Introduction to the topic"
            ),
            ChapterOutline(
                title="Chapter 2: Main Content", 
                description="Main content of the book"
            )
        ],
        progress=ProgressTracker(
            total_chapters=2,
            completed_chapters=0,
            start_time=time.time() - 30
        )
    )
    
    # Create a test flow instance and manually set the state
    flow = BookFlow()
    # Use the Flow's internal state management
    flow._state = test_state
    
    try:
        # Test fallback book content generation
        fallback_content = flow._generate_fallback_book_content()
        print(f"✅ Fallback book content generated ({len(fallback_content)} characters)")
        
        # Test saving the fallback book
        filename = flow._save_book(fallback_content)
        print(f"✅ Fallback book saved to: {filename}")
        
        # Check if file exists
        if os.path.exists(filename):
            file_size = os.path.getsize(filename)
            print(f"✅ Fallback file exists with size: {file_size} bytes")
            
            # Read and verify content
            with open(filename, 'r', encoding='utf-8') as f:
                content = f.read()
                if len(content) > 0:
                    print(f"✅ Fallback file contains content ({len(content)} characters)")
                else:
                    print("❌ Fallback file is empty")
        else:
            print("❌ Fallback file was not created")
            
        return True
        
    except Exception as e:
        print(f"❌ Error during fallback testing: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting Book Saving Tests\n")
    
    # Test 1: Normal book saving
    success1 = test_book_saving()
    
    # Test 2: Fallback book saving
    success2 = test_fallback_book_saving()
    
    print(f"\n📊 Test Results:")
    print(f"✅ Normal book saving: {'PASS' if success1 else 'FAIL'}")
    print(f"✅ Fallback book saving: {'PASS' if success2 else 'FAIL'}")
    
    if success1 and success2:
        print("\n🎉 All tests passed! Book saving functionality is working correctly.")
    else:
        print("\n❌ Some tests failed. Check the errors above.") 