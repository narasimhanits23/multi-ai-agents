import logging
import time
import json
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
import traceback

class LandingPageLogger:
    """Comprehensive logging system for landing page generation"""
    
    def __init__(self, log_dir: str = "logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        # Setup logging
        self.setup_logging()
        
        # Performance tracking
        self.start_time = None
        self.performance_metrics = {}
        
    def setup_logging(self):
        """Setup logging configuration"""
        # Create formatters
        detailed_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # File handlers
        info_handler = logging.FileHandler(self.log_dir / "info.log")
        info_handler.setLevel(logging.INFO)
        info_handler.setFormatter(detailed_formatter)
        
        error_handler = logging.FileHandler(self.log_dir / "errors.log")
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(detailed_formatter)
        
        performance_handler = logging.FileHandler(self.log_dir / "performance.log")
        performance_handler.setLevel(logging.INFO)
        performance_handler.setFormatter(detailed_formatter)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(detailed_formatter)
        
        # Setup root logger
        self.logger = logging.getLogger("landing_page_generator")
        self.logger.setLevel(logging.INFO)
        self.logger.addHandler(info_handler)
        self.logger.addHandler(error_handler)
        self.logger.addHandler(console_handler)
        
        # Performance logger
        self.performance_logger = logging.getLogger("performance")
        self.performance_logger.setLevel(logging.INFO)
        self.performance_logger.addHandler(performance_handler)
    
    def start_generation(self, idea: str):
        """Start tracking generation process"""
        self.start_time = time.time()
        self.logger.info(f"Starting landing page generation for idea: {idea[:100]}...")
        
        self.performance_metrics = {
            "start_time": datetime.now().isoformat(),
            "idea": idea,
            "phases": {},
            "errors": [],
            "warnings": []
        }
    
    def log_phase_start(self, phase_name: str, **kwargs):
        """Log the start of a generation phase"""
        phase_start = time.time()
        self.performance_metrics["phases"][phase_name] = {
            "start_time": phase_start,
            "kwargs": kwargs
        }
        self.logger.info(f"Starting phase: {phase_name}")
    
    def log_phase_end(self, phase_name: str, result: Any = None, error: Exception = None):
        """Log the end of a generation phase"""
        if phase_name in self.performance_metrics["phases"]:
            phase_data = self.performance_metrics["phases"][phase_name]
            phase_data["end_time"] = time.time()
            phase_data["duration"] = phase_data["end_time"] - phase_data["start_time"]
            phase_data["result"] = str(result) if result else None
            phase_data["error"] = str(error) if error else None
            
            if error:
                self.logger.error(f"Phase {phase_name} failed: {str(error)}")
                self.performance_metrics["errors"].append({
                    "phase": phase_name,
                    "error": str(error),
                    "traceback": traceback.format_exc()
                })
            else:
                self.logger.info(f"Phase {phase_name} completed in {phase_data['duration']:.2f}s")
    
    def log_agent_action(self, agent_name: str, action: str, details: Dict[str, Any]):
        """Log agent actions"""
        self.logger.info(f"Agent {agent_name}: {action} - {json.dumps(details, default=str)}")
    
    def log_tool_usage(self, tool_name: str, input_data: str, output: str, duration: float):
        """Log tool usage"""
        self.performance_logger.info(f"Tool {tool_name} used in {duration:.2f}s")
        self.logger.debug(f"Tool {tool_name} - Input: {input_data[:200]}... Output: {output[:200]}...")
    
    def log_security_event(self, event_type: str, details: Dict[str, Any]):
        """Log security-related events"""
        self.logger.warning(f"Security event - {event_type}: {json.dumps(details)}")
        self.performance_metrics["warnings"].append({
            "type": "security",
            "event": event_type,
            "details": details
        })
    
    def log_file_operation(self, operation: str, file_path: str, success: bool, error: str = None):
        """Log file operations"""
        if success:
            self.logger.info(f"File operation {operation} successful: {file_path}")
        else:
            self.logger.error(f"File operation {operation} failed: {file_path} - {error}")
    
    def end_generation(self, success: bool, output_path: str = None):
        """End generation tracking"""
        total_time = time.time() - self.start_time if self.start_time else 0
        
        self.performance_metrics["end_time"] = datetime.now().isoformat()
        self.performance_metrics["total_duration"] = total_time
        self.performance_metrics["success"] = success
        self.performance_metrics["output_path"] = output_path
        
        # Save performance metrics
        metrics_file = self.log_dir / f"generation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(metrics_file, 'w') as f:
            json.dump(self.performance_metrics, f, indent=2, default=str)
        
        if success:
            self.logger.info(f"Generation completed successfully in {total_time:.2f}s")
        else:
            self.logger.error(f"Generation failed after {total_time:.2f}s")
        
        return self.performance_metrics
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get performance summary"""
        if not self.performance_metrics:
            return {}
        
        summary = {
            "total_duration": self.performance_metrics.get("total_duration", 0),
            "phases": len(self.performance_metrics.get("phases", {})),
            "errors": len(self.performance_metrics.get("errors", [])),
            "warnings": len(self.performance_metrics.get("warnings", [])),
            "success": self.performance_metrics.get("success", False)
        }
        
        # Calculate phase durations
        phase_durations = {}
        for phase_name, phase_data in self.performance_metrics.get("phases", {}).items():
            if "duration" in phase_data:
                phase_durations[phase_name] = phase_data["duration"]
        
        summary["phase_durations"] = phase_durations
        
        return summary 