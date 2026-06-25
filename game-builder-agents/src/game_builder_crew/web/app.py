from flask import Flask, render_template, request, jsonify, send_file
import yaml
import os
from pathlib import Path
import tempfile
from game_builder_crew.crew import GameBuilderCrew
from game_builder_crew.testing.game_tester import GameTester

app = Flask(__name__)

# Load configurations
def load_configs():
    config_dir = Path("src/game_builder_crew/config")
    
    try:
        with open(config_dir / "gamedesign.yaml", 'r', encoding='utf-8') as f:
            game_designs = yaml.safe_load(f)
    except FileNotFoundError:
        game_designs = {}
    except Exception as e:
        print(f"Error loading gamedesign.yaml: {e}")
        game_designs = {}
    
    try:
        with open(config_dir / "settings.yaml", 'r', encoding='utf-8') as f:
            settings = yaml.safe_load(f)
    except FileNotFoundError:
        settings = {}
    except Exception as e:
        print(f"Error loading settings.yaml: {e}")
        settings = {}
    
    return game_designs, settings

@app.route('/')
def index():
    """Main page with game builder interface"""
    try:
        game_designs, settings = load_configs()
        return render_template('index.html', 
                             game_designs=game_designs,
                             settings=settings)
    except Exception as e:
        return f"Error loading page: {str(e)}", 500

@app.route('/api/generate', methods=['POST'])
def generate_game():
    """API endpoint to generate a game"""
    try:
        data = request.get_json()
        game_type = data.get('game_type', 'example3_snake')
        custom_description = data.get('custom_description', '')
        
        # Load game design
        game_designs, settings = load_configs()
        
        if custom_description:
            game_input = custom_description
        else:
            game_input = game_designs.get(game_type, game_designs.get('example3_snake', 'Create a simple game'))
        
        # Generate game
        inputs = {'game': game_input}
        crew = GameBuilderCrew().crew()
        result = crew.kickoff(inputs=inputs)
        
        # Test the generated game
        tester = GameTester()
        test_results = tester.comprehensive_test(str(result))
        test_report = tester.generate_test_report(test_results)
        
        return jsonify({
            'success': True,
            'code': str(result),
            'test_results': test_results,
            'test_report': test_report
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/download', methods=['POST'])
def download_game():
    """Download generated game as Python file"""
    try:
        data = request.get_json()
        code = data.get('code', '')
        filename = data.get('filename', 'generated_game.py')
        
        # Create temporary file
        temp_file = tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.py',
            delete=False,
            encoding='utf-8'
        )
        temp_file.write(code)
        temp_file.close()
        
        return send_file(
            temp_file.name,
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/templates')
def get_templates():
    """Get available game templates"""
    try:
        game_designs, settings = load_configs()
        templates = list(game_designs.keys()) if game_designs else []
        
        return jsonify({
            'success': True,
            'templates': templates
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/test', methods=['POST'])
def test_game():
    """Test existing game code"""
    try:
        data = request.get_json()
        code = data.get('code', '')
        
        tester = GameTester()
        test_results = tester.comprehensive_test(code)
        test_report = tester.generate_test_report(test_results)
        
        return jsonify({
            'success': True,
            'test_results': test_results,
            'test_report': test_report
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000) 