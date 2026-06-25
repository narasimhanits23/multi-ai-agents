import os
import shutil
import json
from textwrap import dedent
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime

# Import the original crew system
from crew import LandingPageCrew

# Import enhanced features
from security.security_validator import SecurityValidator
from utils.logger import LandingPageLogger
from template_manager.template_manager import TemplateManager
from content_optimizer.content_optimizer import ContentOptimizer
from analytics.analytics_tracker import AnalyticsTracker
from ab_testing.ab_testing_manager import ABTestingManager

class EnhancedLandingPageGenerator:
    """Enhanced landing page generator with all advanced features"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.logger = LandingPageLogger()
        self.security_validator = SecurityValidator()
        self.template_manager = TemplateManager()
        self.content_optimizer = ContentOptimizer()
        self.analytics_tracker = AnalyticsTracker()
        self.ab_testing_manager = ABTestingManager()
        
        # Setup working directories
        self.setup_directories()
        
    def setup_directories(self):
        """Setup necessary directories"""
        directories = ['workdir', 'logs', 'reports', 'exports']
        for directory in directories:
            Path(directory).mkdir(exist_ok=True)
    
    def validate_environment(self) -> tuple[bool, str]:
        """Validate environment setup"""
        # Check for required environment variables
        required_env_vars = ['OPENAI_API_KEY', 'BROWSERLESS_API_KEY', 'SERPER_API_KEY']
        missing_vars = []
        
        for var in required_env_vars:
            if not os.getenv(var):
                missing_vars.append(var)
        
        if missing_vars:
            return False, f"Missing environment variables: {', '.join(missing_vars)}"
        
        # Check for templates
        if len(os.listdir("./templates")) == 0:
            return False, "No templates found in ./templates directory"
        
        return True, "Environment validation passed"
    
    def generate_landing_page(self, idea: str, options: Dict[str, Any] = None) -> Dict[str, Any]:
        """Generate landing page with enhanced features"""
        options = options or {}
        
        # Validate environment
        is_valid, message = self.validate_environment()
        if not is_valid:
            return {"success": False, "error": message}
        
        # Start analytics tracking
        generation_id = self.analytics_tracker.start_generation_tracking(idea)
        
        # Start logging
        self.logger.start_generation(idea)
        
        try:
            # Configure content optimizer
            if 'seo_keywords' in options:
                self.content_optimizer.set_seo_keywords(options['seo_keywords'])
            if 'target_audience' in options:
                self.content_optimizer.set_target_audience(options['target_audience'])
            if 'brand_voice' in options:
                self.content_optimizer.set_brand_voice(options['brand_voice'])
            
            # Log phase start
            self.logger.log_phase_start("idea_expansion", idea=idea)
            
            # Run idea expansion
            crew = LandingPageCrew(idea)
            expanded_idea = crew.runExpandIdeaCrew(idea)
            
            self.logger.log_phase_end("idea_expansion", result=expanded_idea)
            
            # Log phase start
            self.logger.log_phase_start("template_selection", expanded_idea=expanded_idea)
            
            # Run template selection
            components_paths = crew.runChooseTemplateCrew(expanded_idea)
            
            self.logger.log_phase_end("template_selection", result=components_paths)
            
            # Log phase start
            self.logger.log_phase_start("content_creation", components=len(components_paths))
            
            # Run content creation
            crew.runCreateContentCrew(components_paths, expanded_idea)
            
            self.logger.log_phase_end("content_creation")
            
            # Optimize content if requested
            if options.get('optimize_content', True):
                self.logger.log_phase_start("content_optimization")
                self._optimize_generated_content(components_paths, expanded_idea, options)
                self.logger.log_phase_end("content_optimization")
            
            # Create A/B test if requested
            ab_test_id = None
            if options.get('create_ab_test', False):
                self.logger.log_phase_start("ab_test_creation")
                ab_test_id = self._create_ab_test_for_landing_page(idea, components_paths)
                self.logger.log_phase_end("ab_test_creation", result=ab_test_id)
            
            # Generate final output
            output_path = self._create_final_output()
            
            # End analytics tracking
            generation_time = self.logger.get_performance_summary().get('total_duration', 0)
            self.analytics_tracker.end_generation_tracking(
                generation_id, 
                template_used=options.get('template_name', 'unknown'),
                success=True,
                generation_time=generation_time
            )
            
            # End logging
            self.logger.end_generation(True, output_path)
            
            return {
                "success": True,
                "output_path": output_path,
                "generation_id": generation_id,
                "ab_test_id": ab_test_id,
                "performance_summary": self.logger.get_performance_summary(),
                "analytics_summary": self.analytics_tracker.get_real_time_stats()
            }
            
        except Exception as e:
            # Log error
            self.logger.log_phase_end("generation", error=e)
            self.logger.end_generation(False)
            
            # End analytics tracking with error
            generation_time = self.logger.get_performance_summary().get('total_duration', 0)
            self.analytics_tracker.end_generation_tracking(
                generation_id,
                template_used=options.get('template_name', 'unknown'),
                success=False,
                generation_time=generation_time,
                error_message=str(e)
            )
            
            return {"success": False, "error": str(e)}
    
    def _optimize_generated_content(self, components_paths: List[str], expanded_idea: str, options: Dict[str, Any]):
        """Optimize generated content for SEO and conversion"""
        workdir = Path("./workdir")
        
        for component_path in components_paths:
            try:
                # Read component content
                file_path = workdir / component_path.split('./')[-1]
                if not file_path.exists():
                    continue
                
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Analyze content quality
                metrics = self.content_optimizer.analyze_content_quality(content)
                
                # Optimize content for SEO
                optimized_content = self.content_optimizer.optimize_content_for_seo(content)
                
                # Optimize for conversion
                optimized_content = self.content_optimizer.optimize_for_conversion(
                    optimized_content, 
                    call_to_action=options.get('call_to_action')
                )
                
                # Write optimized content back
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(optimized_content)
                
                # Track content metrics
                self.analytics_tracker.track_content_metrics(
                    generation_id=0,  # Will be updated in main flow
                    component_path=component_path,
                    word_count=metrics.word_count,
                    readability_score=metrics.readability_score,
                    seo_score=metrics.keyword_density.get('main', 0),
                    conversion_score=metrics.sentiment_score
                )
                
            except Exception as e:
                self.logger.logger.error(f"Error optimizing component {component_path}: {e}")
    
    def _create_ab_test_for_landing_page(self, idea: str, components_paths: List[str]) -> Optional[str]:
        """Create A/B test for the generated landing page"""
        try:
            # Generate content variations
            variations = self.content_optimizer.generate_content_variations(
                f"Landing page for: {idea}", 
                count=3
            )
            
            # Create A/B test
            test_id = self.ab_testing_manager.create_test(
                name=f"Landing Page Test - {idea[:50]}",
                description=f"A/B test for landing page generated from idea: {idea}",
                variants=["original", "emotional", "factual"],
                traffic_split={"original": 0.33, "emotional": 0.33, "factual": 0.34},
                duration_days=14,
                metrics=["conversion", "engagement"]
            )
            
            return test_id
            
        except Exception as e:
            self.logger.logger.error(f"Error creating A/B test: {e}")
            return None
    
    def _create_final_output(self) -> str:
        """Create final output package"""
        output_file = "workdir"
        shutil.make_archive(output_file, 'zip', 'workdir')
        
        # Create comprehensive report
        report = {
            "generation_summary": self.logger.get_performance_summary(),
            "analytics_summary": self.analytics_tracker.get_real_time_stats(),
            "recommendations": self.analytics_tracker.get_performance_recommendations(),
            "active_alerts": self.analytics_tracker.get_active_alerts()
        }
        
        # Save report
        report_path = f"reports/generation_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        return f"{output_file}.zip"
    
    def get_analytics_report(self, days: int = 30) -> Dict[str, Any]:
        """Get comprehensive analytics report"""
        return {
            "statistics": self.analytics_tracker.get_generation_statistics(days),
            "recommendations": self.analytics_tracker.get_performance_recommendations(),
            "active_alerts": self.analytics_tracker.get_active_alerts(),
            "real_time_stats": self.analytics_tracker.get_real_time_stats()
        }
    
    def get_template_suggestions(self, idea: str) -> List[Dict[str, Any]]:
        """Get template suggestions for an idea"""
        suggestions = self.template_manager.suggest_template(idea)
        return [vars(template) for template in suggestions]
    
    def export_analytics(self, output_path: str = None) -> str:
        """Export analytics data"""
        return self.analytics_tracker.export_analytics_report(output_path)
    
    def add_user_feedback(self, generation_id: int, rating: int, feedback_text: str = None):
        """Add user feedback for a generation"""
        self.analytics_tracker.add_user_feedback(generation_id, rating, feedback_text)

def main():
    """Enhanced main function with all features"""
    print("Welcome to Enhanced Landing Page Generator")
    print(dedent("""
    ! YOU MUST FORK THIS BEFORE USING IT !
    """))
    
    print(dedent("""
        Disclaimer: This will use gpt-4 unless you changed it 
        not to, and by doing so it will cost you money (~2-9 USD).
        The full run might take around ~10-45m. Enjoy your time back.\n\n
      """
    ))
    
    # Initialize enhanced generator
    generator = EnhancedLandingPageGenerator()
    
    # Get user input
    idea = input("# Describe what is your idea:\n\n")
    
    # Get additional options
    print("\n# Additional Options (press Enter to skip):")
    seo_keywords = input("SEO Keywords (comma-separated): ").strip()
    target_audience = input("Target Audience: ").strip()
    brand_voice = input("Brand Voice (professional/casual/friendly): ").strip()
    create_ab_test = input("Create A/B Test? (y/n): ").strip().lower() == 'y'
    
    # Build options
    options = {
        'optimize_content': True,
        'create_ab_test': create_ab_test
    }
    
    if seo_keywords:
        options['seo_keywords'] = [kw.strip() for kw in seo_keywords.split(',')]
    if target_audience:
        options['target_audience'] = target_audience
    if brand_voice:
        options['brand_voice'] = brand_voice
    
    # Generate landing page
    result = generator.generate_landing_page(idea, options)
    
    if result["success"]:
        print("\n\n")
        print("==========================================")
        print("DONE!")
        print(f"You can download the project at ./{result['output_path']}")
        if result.get('ab_test_id'):
            print(f"A/B Test created with ID: {result['ab_test_id']}")
        print("==========================================")
        
        # Show performance summary
        summary = result.get('performance_summary', {})
        if summary:
            print(f"\nPerformance Summary:")
            print(f"- Total Duration: {summary.get('total_duration', 0):.2f}s")
            print(f"- Success: {summary.get('success', False)}")
            print(f"- Errors: {summary.get('errors', 0)}")
            print(f"- Warnings: {summary.get('warnings', 0)}")
    else:
        print(f"\nError: {result['error']}")

if __name__ == "__main__":
    main() 