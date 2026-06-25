import click
import yaml
import json
from pathlib import Path
from typing import Optional
import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

try:
    from game_builder_crew.crew import GameBuilderCrew
    from game_builder_crew.testing.game_tester import GameTester
except ImportError as e:
    click.echo(f"❌ Import error: {e}")
    click.echo("Make sure you're running from the project root directory")
    sys.exit(1)


@click.group()
def cli():
    """Game Builder Crew - AI-powered game development tool"""
    pass


@cli.command()
@click.option('--template', '-t', default='example3_snake', 
              help='Game template to use')
@click.option('--custom', '-c', help='Custom game description')
@click.option('--output', '-o', help='Output file path')
@click.option('--test', is_flag=True, help='Run tests on generated code')
@click.option('--verbose', '-v', is_flag=True, help='Verbose output')
def generate(template, custom, output, test, verbose):
    """Generate a game using AI agents"""
    try:
        # Load game design
        config_path = Path("src/game_builder_crew/config/gamedesign.yaml")
        if not config_path.exists():
            click.echo(f"❌ Configuration file not found: {config_path}")
            return
        
        with open(config_path, 'r', encoding='utf-8') as f:
            game_designs = yaml.safe_load(f)
        
        if not game_designs:
            click.echo("❌ No game templates found in configuration file")
            return
        
        # Determine game input
        if custom:
            game_input = custom
            if verbose:
                click.echo(f"Using custom description: {custom[:100]}...")
        else:
            if template not in game_designs:
                click.echo(f"❌ Template '{template}' not found. Available: {list(game_designs.keys())}")
                return
            game_input = game_designs[template]
            if verbose:
                click.echo(f"Using template: {template}")
        
        # Generate game
        click.echo("🎮 Starting game generation...")
        inputs = {'game': game_input}
        crew = GameBuilderCrew().crew()
        result = crew.kickoff(inputs=inputs)
        
        # Save to file if specified
        if output:
            output_path = Path(output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(str(result))
            click.echo(f"✅ Game saved to: {output}")
        
        # Run tests if requested
        if test:
            click.echo("🧪 Running tests...")
            tester = GameTester()
            test_results = tester.comprehensive_test(str(result))
            test_report = tester.generate_test_report(test_results)
            click.echo(test_report)
        
        # Display result
        if not output:
            click.echo("\n" + "="*50)
            click.echo("GENERATED GAME CODE")
            click.echo("="*50)
            click.echo(str(result))
            
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)


@cli.command()
@click.argument('file_path')
@click.option('--output', '-o', help='Output report file')
def test(file_path, output):
    """Test an existing game file"""
    try:
        # Read game file
        file_path = Path(file_path)
        if not file_path.exists():
            click.echo(f"❌ File not found: {file_path}", err=True)
            return
        
        with open(file_path, 'r', encoding='utf-8') as f:
            code = f.read()
        
        click.echo(f"🧪 Testing game file: {file_path}")
        
        # Run tests
        tester = GameTester()
        test_results = tester.comprehensive_test(code)
        test_report = tester.generate_test_report(test_results)
        
        # Display results
        click.echo(test_report)
        
        # Save report if specified
        if output:
            output_path = Path(output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(test_report)
            click.echo(f"📄 Test report saved to: {output}")
            
    except FileNotFoundError:
        click.echo(f"❌ File not found: {file_path}", err=True)
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)


@cli.command()
def list_templates():
    """List available game templates"""
    try:
        config_path = Path("src/game_builder_crew/config/gamedesign.yaml")
        if not config_path.exists():
            click.echo(f"❌ Configuration file not found: {config_path}")
            return
        
        with open(config_path, 'r', encoding='utf-8') as f:
            game_designs = yaml.safe_load(f)
        
        if not game_designs:
            click.echo("❌ No templates found in configuration file")
            return
        
        click.echo("📋 Available Game Templates:")
        click.echo("=" * 30)
        
        for template in game_designs.keys():
            click.echo(f"• {template}")
            
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)


@cli.command()
@click.option('--iterations', '-i', default=5, help='Number of training iterations')
@click.option('--template', '-t', default='example1_pacman', help='Template to use for training')
@click.option('--output-dir', '-o', default='training_results', help='Output directory')
def train(iterations, template, output_dir):
    """Train the AI crew with multiple iterations"""
    try:
        # Load game design
        config_path = Path("src/game_builder_crew/config/gamedesign.yaml")
        if not config_path.exists():
            click.echo(f"❌ Configuration file not found: {config_path}")
            return
        
        with open(config_path, 'r', encoding='utf-8') as f:
            game_designs = yaml.safe_load(f)
        
        if not game_designs:
            click.echo("❌ No templates found in configuration file")
            return
        
        if template not in game_designs:
            click.echo(f"❌ Template '{template}' not found. Available: {list(game_designs.keys())}")
            return
        
        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        click.echo(f"🎯 Training crew for {iterations} iterations using template: {template}")
        
        inputs = {'game': game_designs[template]}
        crew = GameBuilderCrew().crew()
        
        for i in range(iterations):
            click.echo(f"🔄 Iteration {i + 1}/{iterations}")
            
            try:
                result = crew.kickoff(inputs=inputs)
                
                # Save result
                result_file = output_path / f"iteration_{i + 1}.py"
                with open(result_file, 'w', encoding='utf-8') as f:
                    f.write(str(result))
                
                # Test the result
                tester = GameTester()
                test_results = tester.comprehensive_test(str(result))
                
                # Save test results
                test_file = output_path / f"test_results_{i + 1}.json"
                with open(test_file, 'w', encoding='utf-8') as f:
                    json.dump(test_results, f, indent=2, ensure_ascii=False)
                
                score = test_results['overall_score']
                click.echo(f"   ✅ Score: {score:.1%}")
                
            except Exception as e:
                click.echo(f"   ❌ Error in iteration {i + 1}: {e}")
        
        click.echo(f"✅ Training complete! Results saved to: {output_dir}")
        
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)


@cli.command()
@click.option('--port', '-p', default=5000, help='Port to run server on')
@click.option('--host', default='localhost', help='Host to bind to')
def serve(port, host):
    """Start the web interface"""
    try:
        # Check if Flask is installed
        try:
            import flask
        except ImportError:
            click.echo("❌ Flask not installed. Install with: pip install flask", err=True)
            return
        
        # Check if templates directory exists
        templates_dir = Path("src/game_builder_crew/web/templates")
        if not templates_dir.exists():
            click.echo(f"❌ Templates directory not found: {templates_dir}", err=True)
            return
        
        from game_builder_crew.web.app import app
        click.echo(f"🌐 Starting web interface at http://{host}:{port}")
        app.run(host=host, port=port, debug=False)
    except Exception as e:
        click.echo(f"❌ Error starting server: {e}", err=True)


if __name__ == '__main__':
    cli() 