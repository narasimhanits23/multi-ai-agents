import subprocess
import sys
import ast
import os
from typing import Dict, List, Tuple, Any
from pathlib import Path


class GameTester:
    """Framework for testing generated games"""
    
    def __init__(self):
        self.test_results = {}
    
    def test_syntax(self, code: str) -> Tuple[bool, str]:
        """Test if the generated code has valid Python syntax"""
        try:
            ast.parse(code)
            return True, "Syntax is valid"
        except SyntaxError as e:
            return False, f"Syntax error: {e}"
    
    def test_imports(self, code: str) -> Tuple[bool, List[str]]:
        """Check for required imports in game code"""
        required_imports = ['pygame', 'random', 'sys', 'time']
        missing_imports = []
        
        for imp in required_imports:
            if imp not in code:
                missing_imports.append(imp)
        
        return len(missing_imports) == 0, missing_imports
    
    def test_game_structure(self, code: str) -> Tuple[bool, List[str]]:
        """Check for essential game components"""
        required_components = [
            'class',  # Game class
            'def __init__',  # Constructor
            'def run',  # Main game loop
            'pygame.init',  # Pygame initialization
            'pygame.quit'  # Cleanup
        ]
        
        missing_components = []
        for component in required_components:
            if component not in code:
                missing_components.append(component)
        
        return len(missing_components) == 0, missing_components
    
    def test_code_quality(self, code: str) -> Dict[str, Any]:
        """Analyze code quality metrics"""
        lines = code.split('\n')
        total_lines = len(lines)
        comment_lines = len([line for line in lines if line.strip().startswith('#')])
        empty_lines = len([line for line in lines if line.strip() == ''])
        
        # Calculate metrics
        code_lines = total_lines - comment_lines - empty_lines
        comment_ratio = comment_lines / total_lines if total_lines > 0 else 0
        
        return {
            'total_lines': total_lines,
            'code_lines': code_lines,
            'comment_lines': comment_lines,
            'comment_ratio': comment_ratio,
            'has_docstrings': '"""' in code or "'''" in code,
            'has_error_handling': 'try:' in code and 'except:' in code
        }
    
    def run_game_test(self, code: str, timeout: int = 30) -> Tuple[bool, str]:
        """Attempt to run the generated game"""
        try:
            # Create temporary file
            temp_file = Path("temp_game.py")
            with open(temp_file, 'w') as f:
                f.write(code)
            
            # Try to run the game (with timeout)
            result = subprocess.run(
                [sys.executable, str(temp_file)],
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            # Clean up
            temp_file.unlink(missing_ok=True)
            
            if result.returncode == 0:
                return True, "Game runs successfully"
            else:
                return False, f"Game execution failed: {result.stderr}"
                
        except subprocess.TimeoutExpired:
            return False, "Game execution timed out"
        except Exception as e:
            return False, f"Error running game: {e}"
    
    def comprehensive_test(self, code: str) -> Dict[str, Any]:
        """Run comprehensive tests on generated game code"""
        results = {}
        
        # Syntax test
        syntax_valid, syntax_msg = self.test_syntax(code)
        results['syntax'] = {'valid': syntax_valid, 'message': syntax_msg}
        
        # Import test
        imports_valid, missing_imports = self.test_imports(code)
        results['imports'] = {'valid': imports_valid, 'missing': missing_imports}
        
        # Structure test
        structure_valid, missing_components = self.test_game_structure(code)
        results['structure'] = {'valid': structure_valid, 'missing': missing_components}
        
        # Quality analysis
        results['quality'] = self.test_code_quality(code)
        
        # Runtime test (only if syntax is valid)
        if syntax_valid:
            runtime_valid, runtime_msg = self.run_game_test(code)
            results['runtime'] = {'valid': runtime_valid, 'message': runtime_msg}
        else:
            results['runtime'] = {'valid': False, 'message': 'Skipped due to syntax errors'}
        
        # Overall score
        valid_tests = sum([
            results['syntax']['valid'],
            results['imports']['valid'],
            results['structure']['valid'],
            results['runtime']['valid']
        ])
        results['overall_score'] = valid_tests / 4.0
        
        return results
    
    def generate_test_report(self, test_results: Dict[str, Any]) -> str:
        """Generate a human-readable test report"""
        report = []
        report.append("=" * 50)
        report.append("GAME TEST REPORT")
        report.append("=" * 50)
        
        # Syntax
        status = "✓" if test_results['syntax']['valid'] else "✗"
        report.append(f"{status} Syntax: {test_results['syntax']['message']}")
        
        # Imports
        status = "✓" if test_results['imports']['valid'] else "✗"
        missing = ", ".join(test_results['imports']['missing']) if test_results['imports']['missing'] else "None"
        report.append(f"{status} Imports: Missing - {missing}")
        
        # Structure
        status = "✓" if test_results['structure']['valid'] else "✗"
        missing = ", ".join(test_results['structure']['missing']) if test_results['structure']['missing'] else "None"
        report.append(f"{status} Structure: Missing components - {missing}")
        
        # Runtime
        status = "✓" if test_results['runtime']['valid'] else "✗"
        report.append(f"{status} Runtime: {test_results['runtime']['message']}")
        
        # Quality metrics
        quality = test_results['quality']
        report.append("\nQuality Metrics:")
        report.append(f"  - Total lines: {quality['total_lines']}")
        report.append(f"  - Code lines: {quality['code_lines']}")
        report.append(f"  - Comment ratio: {quality['comment_ratio']:.2%}")
        report.append(f"  - Has docstrings: {'✓' if quality['has_docstrings'] else '✗'}")
        report.append(f"  - Has error handling: {'✓' if quality['has_error_handling'] else '✗'}")
        
        # Overall score
        score = test_results['overall_score']
        report.append(f"\nOverall Score: {score:.1%}")
        
        return "\n".join(report) 