import sys
import yaml
import os
from pathlib import Path
from typing import Dict, Any, Optional
from game_builder_crew.crew import GameBuilderCrew


def validate_game_config(game_config: Dict[str, Any]) -> bool:
    """Validate game configuration structure"""
    required_fields = ['game']
    return all(field in game_config for field in required_fields)


def load_game_design(design_file: str = 'src/game_builder_crew/config/gamedesign.yaml') -> Dict[str, Any]:
    """Load and validate game design configuration"""
    try:
        if not os.path.exists(design_file):
            raise FileNotFoundError(f"Game design file not found: {design_file}")
        
        with open(design_file, 'r', encoding='utf-8') as file:
            examples = yaml.safe_load(file)
        
        if not examples:
            raise ValueError("Game design file is empty or invalid")
        
        return examples
    except yaml.YAMLError as e:
        raise ValueError(f"Invalid YAML in game design file: {e}")
    except Exception as e:
        raise RuntimeError(f"Error loading game design: {e}")


def run():
    """Main execution function with enhanced error handling"""
    try:
        print("## Welcome to the Game Builder Crew")
        print('-------------------------------')

        # Load game design with validation
        examples = load_game_design()
        
        # Validate available examples
        if 'example3_snake' not in examples:
            raise ValueError("Required game example 'example3_snake' not found in configuration")

        inputs = {
            'game': examples['example3_snake']
        }
        
        # Validate inputs
        if not validate_game_config(inputs):
            raise ValueError("Invalid game configuration structure")

        print("Starting game development process...")
        game = GameBuilderCrew().crew().kickoff(inputs=inputs)

        print("\n\n########################")
        print("## Here is the result")
        print("########################\n")
        
        return game
        
    except Exception as e:
        print(f"Error during execution: {e}")
        return None


def train():
    """Training function with enhanced error handling"""
    try:
        if len(sys.argv) < 3:
            print("Usage: python main.py train <iterations> <filename>")
            return
        
        iterations = int(sys.argv[1])
        filename = sys.argv[2]
        
        if iterations <= 0:
            raise ValueError("Iterations must be a positive integer")
        
        examples = load_game_design()
        
        if 'example1_pacman' not in examples:
            raise ValueError("Required training example 'example1_pacman' not found")
        
        inputs = {
            'game': examples['example1_pacman']
        }
        
        print(f"Training crew for {iterations} iterations...")
        
        for i in range(iterations):
            print(f"Iteration {i + 1}/{iterations}")
            result = GameBuilderCrew().crew().kickoff(inputs=inputs)
            
            # Save result to file
            output_path = Path(f"training_output_{filename}_{i + 1}.py")
            with open(output_path, 'w') as f:
                f.write(str(result))
            print(f"Saved to {output_path}")
            
    except Exception as e:
        print(f"Error during training: {e}")


if __name__ == "__main__":
    run()
