import json
import time
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import sqlite3
import hashlib
import threading
from collections import defaultdict

class AnalyticsTracker:
    """Comprehensive analytics tracking for landing page generation"""
    
    def __init__(self, db_path: str = "analytics.db"):
        self.db_path = Path(db_path)
        self.setup_database()
        self.real_time_stats = defaultdict(int)
        self.real_time_stats['feedback_ratings'] = []  # Initialize as list
        self.lock = threading.Lock()
        
    def setup_database(self):
        """Setup SQLite database for analytics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS generations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                idea_hash TEXT,
                idea_text TEXT,
                template_used TEXT,
                generation_time REAL,
                success BOOLEAN,
                error_message TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS phase_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                generation_id INTEGER,
                phase_name TEXT,
                duration REAL,
                success BOOLEAN,
                error_message TEXT,
                FOREIGN KEY (generation_id) REFERENCES generations (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tool_usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                generation_id INTEGER,
                tool_name TEXT,
                duration REAL,
                success BOOLEAN,
                input_size INTEGER,
                output_size INTEGER,
                FOREIGN KEY (generation_id) REFERENCES generations (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS content_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                generation_id INTEGER,
                component_path TEXT,
                word_count INTEGER,
                readability_score REAL,
                seo_score REAL,
                conversion_score REAL,
                FOREIGN KEY (generation_id) REFERENCES generations (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS template_performance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                template_name TEXT,
                usage_count INTEGER DEFAULT 0,
                avg_generation_time REAL,
                success_rate REAL,
                avg_content_quality REAL,
                last_used TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                generation_id INTEGER,
                rating INTEGER,
                feedback_text TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (generation_id) REFERENCES generations (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS performance_alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                alert_type TEXT,
                message TEXT,
                severity TEXT,
                resolved BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def start_generation_tracking(self, idea: str) -> int:
        """Start tracking a new generation and return generation ID"""
        idea_hash = hashlib.sha256(idea.encode()).hexdigest()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO generations (idea_hash, idea_text, created_at)
            VALUES (?, ?, ?)
        ''', (idea_hash, idea, datetime.now()))
        
        generation_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # Update real-time stats
        with self.lock:
            self.real_time_stats['active_generations'] += 1
            self.real_time_stats['total_generations'] += 1
        
        return generation_id
    
    def end_generation_tracking(self, generation_id: int, template_used: str, 
                               success: bool, generation_time: float, 
                               error_message: str = None):
        """End tracking for a generation"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE generations 
            SET template_used = ?, generation_time = ?, success = ?, error_message = ?
            WHERE id = ?
        ''', (template_used, generation_time, success, error_message, generation_id))
        
        conn.commit()
        conn.close()
        
        # Update real-time stats
        with self.lock:
            self.real_time_stats['active_generations'] -= 1
            if success:
                self.real_time_stats['successful_generations'] += 1
            else:
                self.real_time_stats['failed_generations'] += 1
    
    def track_phase_metrics(self, generation_id: int, phase_name: str, 
                           duration: float, success: bool, error_message: str = None):
        """Track metrics for a specific phase"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO phase_metrics (generation_id, phase_name, duration, success, error_message)
            VALUES (?, ?, ?, ?, ?)
        ''', (generation_id, phase_name, duration, success, error_message))
        
        conn.commit()
        conn.close()
        
        # Check for performance alerts
        if duration > 120:  # More than 2 minutes
            self._create_performance_alert(
                'slow_phase',
                f"Phase '{phase_name}' took {duration:.1f}s to complete",
                'warning'
            )
    
    def track_tool_usage(self, generation_id: int, tool_name: str, duration: float,
                        success: bool, input_data: str, output_data: str):
        """Track tool usage metrics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        input_size = len(input_data) if input_data else 0
        output_size = len(output_data) if output_data else 0
        
        cursor.execute('''
            INSERT INTO tool_usage (generation_id, tool_name, duration, success, input_size, output_size)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (generation_id, tool_name, duration, success, input_size, output_size))
        
        conn.commit()
        conn.close()
        
        # Update real-time tool stats
        with self.lock:
            self.real_time_stats[f'tool_{tool_name}_usage'] += 1
            if not success:
                self.real_time_stats[f'tool_{tool_name}_failures'] += 1
    
    def track_content_metrics(self, generation_id: int, component_path: str,
                             word_count: int, readability_score: float,
                             seo_score: float, conversion_score: float):
        """Track content quality metrics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO content_metrics (generation_id, component_path, word_count, 
                                       readability_score, seo_score, conversion_score)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (generation_id, component_path, word_count, readability_score, 
              seo_score, conversion_score))
        
        conn.commit()
        conn.close()
    
    def add_user_feedback(self, generation_id: int, rating: int, feedback_text: str = None):
        """Add user feedback for a generation"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO user_feedback (generation_id, rating, feedback_text)
            VALUES (?, ?, ?)
        ''', (generation_id, rating, feedback_text))
        
        conn.commit()
        conn.close()
        
        # Update real-time feedback stats
        with self.lock:
            self.real_time_stats['total_feedback'] += 1
            if isinstance(self.real_time_stats['feedback_ratings'], list):
                self.real_time_stats['feedback_ratings'].append(rating)
            else:
                self.real_time_stats['feedback_ratings'] = [rating]
    
    def _create_performance_alert(self, alert_type: str, message: str, severity: str):
        """Create a performance alert"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO performance_alerts (alert_type, message, severity)
            VALUES (?, ?, ?)
        ''', (alert_type, message, severity))
        
        conn.commit()
        conn.close()
    
    def update_template_performance(self, template_name: str, generation_time: float,
                                  success: bool, content_quality: float):
        """Update template performance metrics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get existing template performance
        cursor.execute('''
            SELECT usage_count, avg_generation_time, success_rate, avg_content_quality
            FROM template_performance WHERE template_name = ?
        ''', (template_name,))
        
        result = cursor.fetchone()
        
        if result:
            usage_count, avg_time, success_rate, avg_quality = result
            
            # Update metrics
            new_usage_count = usage_count + 1
            new_avg_time = ((avg_time * usage_count) + generation_time) / new_usage_count
            
            # Update success rate
            if success:
                new_success_rate = ((success_rate * usage_count) + 1) / new_usage_count
            else:
                new_success_rate = (success_rate * usage_count) / new_usage_count
            
            new_avg_quality = ((avg_quality * usage_count) + content_quality) / new_usage_count
            
            cursor.execute('''
                UPDATE template_performance 
                SET usage_count = ?, avg_generation_time = ?, success_rate = ?, 
                    avg_content_quality = ?, last_used = ?
                WHERE template_name = ?
            ''', (new_usage_count, new_avg_time, new_success_rate, 
                  new_avg_quality, datetime.now(), template_name))
        else:
            # Insert new template performance
            cursor.execute('''
                INSERT INTO template_performance (template_name, usage_count, 
                                               avg_generation_time, success_rate, 
                                               avg_content_quality, last_used)
                VALUES (?, 1, ?, ?, ?, ?)
            ''', (template_name, generation_time, 1.0 if success else 0.0, 
                  content_quality, datetime.now()))
        
        conn.commit()
        conn.close()
    
    def get_real_time_stats(self) -> Dict[str, Any]:
        """Get real-time statistics"""
        with self.lock:
            stats = dict(self.real_time_stats)
        
        # Calculate success rate
        total = stats.get('successful_generations', 0) + stats.get('failed_generations', 0)
        if total > 0:
            stats['success_rate'] = (stats.get('successful_generations', 0) / total) * 100
        else:
            stats['success_rate'] = 0
        
        # Calculate average feedback rating
        ratings = stats.get('feedback_ratings', [])
        if isinstance(ratings, list) and ratings:
            stats['avg_feedback_rating'] = sum(ratings) / len(ratings)
        else:
            stats['avg_feedback_rating'] = 0
        
        return stats
    
    def get_generation_statistics(self, days: int = 30) -> Dict[str, Any]:
        """Get generation statistics for the last N days"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Total generations
        cursor.execute('''
            SELECT COUNT(*), AVG(generation_time), 
                   SUM(CASE WHEN success THEN 1 ELSE 0 END) * 100.0 / COUNT(*)
            FROM generations 
            WHERE created_at BETWEEN ? AND ?
        ''', (start_date, end_date))
        
        total_gens, avg_time, success_rate = cursor.fetchone()
        
        # Phase performance
        cursor.execute('''
            SELECT phase_name, AVG(duration), 
                   SUM(CASE WHEN success THEN 1 ELSE 0 END) * 100.0 / COUNT(*)
            FROM phase_metrics pm
            JOIN generations g ON pm.generation_id = g.id
            WHERE g.created_at BETWEEN ? AND ?
            GROUP BY phase_name
        ''', (start_date, end_date))
        
        phase_stats = {}
        for phase_name, avg_duration, phase_success_rate in cursor.fetchall():
            phase_stats[phase_name] = {
                'avg_duration': avg_duration,
                'success_rate': phase_success_rate
            }
        
        # Tool usage
        cursor.execute('''
            SELECT tool_name, COUNT(*), AVG(duration),
                   SUM(CASE WHEN success THEN 1 ELSE 0 END) * 100.0 / COUNT(*)
            FROM tool_usage tu
            JOIN generations g ON tu.generation_id = g.id
            WHERE g.created_at BETWEEN ? AND ?
            GROUP BY tool_name
        ''', (start_date, end_date))
        
        tool_stats = {}
        for tool_name, usage_count, avg_duration, tool_success_rate in cursor.fetchall():
            tool_stats[tool_name] = {
                'usage_count': usage_count,
                'avg_duration': avg_duration,
                'success_rate': tool_success_rate
            }
        
        # Template performance
        cursor.execute('''
            SELECT template_name, usage_count, avg_generation_time, 
                   success_rate, avg_content_quality
            FROM template_performance
            ORDER BY usage_count DESC
            LIMIT 10
        ''')
        
        template_stats = {}
        for template_name, usage_count, avg_time, success_rate, avg_quality in cursor.fetchall():
            template_stats[template_name] = {
                'usage_count': usage_count,
                'avg_generation_time': avg_time,
                'success_rate': success_rate,
                'avg_content_quality': avg_quality
            }
        
        # User feedback
        cursor.execute('''
            SELECT AVG(rating), COUNT(*)
            FROM user_feedback uf
            JOIN generations g ON uf.generation_id = g.id
            WHERE g.created_at BETWEEN ? AND ?
        ''', (start_date, end_date))
        
        avg_rating, feedback_count = cursor.fetchone()
        
        conn.close()
        
        return {
            'period_days': days,
            'total_generations': total_gens or 0,
            'avg_generation_time': avg_time or 0,
            'overall_success_rate': success_rate or 0,
            'phase_statistics': phase_stats,
            'tool_statistics': tool_stats,
            'template_statistics': template_stats,
            'user_feedback': {
                'avg_rating': avg_rating or 0,
                'feedback_count': feedback_count or 0
            }
        }
    
    def get_performance_recommendations(self) -> List[Dict[str, Any]]:
        """Get performance improvement recommendations"""
        recommendations = []
        
        stats = self.get_generation_statistics()
        
        # Check for slow phases
        for phase_name, phase_data in stats['phase_statistics'].items():
            if phase_data['avg_duration'] > 60:  # More than 60 seconds
                recommendations.append({
                    'type': 'performance',
                    'category': 'slow_phase',
                    'message': f"Phase '{phase_name}' is taking {phase_data['avg_duration']:.1f}s on average",
                    'suggestion': 'Consider optimizing this phase or adding caching'
                })
        
        # Check for failing tools
        for tool_name, tool_data in stats['tool_statistics'].items():
            if tool_data['success_rate'] < 90:  # Less than 90% success rate
                recommendations.append({
                    'type': 'reliability',
                    'category': 'failing_tool',
                    'message': f"Tool '{tool_name}' has {tool_data['success_rate']:.1f}% success rate",
                    'suggestion': 'Investigate and fix tool reliability issues'
                })
        
        # Check for unpopular templates
        template_stats = stats['template_statistics']
        if template_stats:
            most_used = max(template_stats.values(), key=lambda x: x['usage_count'])
            least_used = min(template_stats.values(), key=lambda x: x['usage_count'])
            
            if most_used['usage_count'] > least_used['usage_count'] * 5:
                recommendations.append({
                    'type': 'optimization',
                    'category': 'template_usage',
                    'message': f"Template usage is highly skewed",
                    'suggestion': 'Consider improving less popular templates or adding new ones'
                })
        
        # Check user feedback
        if stats['user_feedback']['avg_rating'] < 4.0:
            recommendations.append({
                'type': 'quality',
                'category': 'user_satisfaction',
                'message': f"Average user rating is {stats['user_feedback']['avg_rating']:.1f}/5",
                'suggestion': 'Improve content quality and user experience'
            })
        
        return recommendations
    
    def get_active_alerts(self) -> List[Dict[str, Any]]:
        """Get active performance alerts"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT alert_type, message, severity, created_at
            FROM performance_alerts
            WHERE resolved = FALSE
            ORDER BY created_at DESC
        ''')
        
        alerts = []
        for row in cursor.fetchall():
            alerts.append({
                'type': row[0],
                'message': row[1],
                'severity': row[2],
                'created_at': row[3]
            })
        
        conn.close()
        return alerts
    
    def resolve_alert(self, alert_id: int):
        """Mark an alert as resolved"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE performance_alerts
            SET resolved = TRUE
            WHERE id = ?
        ''', (alert_id,))
        
        conn.commit()
        conn.close()
    
    def export_analytics_report(self, output_path: str = "analytics_report.json"):
        """Export comprehensive analytics report"""
        report = {
            'generated_at': datetime.now().isoformat(),
            'real_time_stats': self.get_real_time_stats(),
            'statistics': self.get_generation_statistics(),
            'recommendations': self.get_performance_recommendations(),
            'active_alerts': self.get_active_alerts(),
            'recent_generations': self.get_recent_generations(10)
        }
        
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        return output_path
    
    def get_recent_generations(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent generation details"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, idea_text, template_used, generation_time, success, 
                   created_at, error_message
            FROM generations 
            ORDER BY created_at DESC 
            LIMIT ?
        ''', (limit,))
        
        generations = []
        for row in cursor.fetchall():
            generations.append({
                'id': row[0],
                'idea_text': row[1][:100] + "..." if len(row[1]) > 100 else row[1],
                'template_used': row[2],
                'generation_time': row[3],
                'success': row[4],
                'created_at': row[5],
                'error_message': row[6]
            })
        
        conn.close()
        return generations 