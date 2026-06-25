import json
import random
import hashlib
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
import sqlite3

@dataclass
class ABTest:
    """A/B test configuration"""
    test_id: str
    name: str
    description: str
    variants: List[str]
    traffic_split: Dict[str, float]
    start_date: datetime
    end_date: Optional[datetime]
    status: str  # 'active', 'paused', 'completed'
    metrics: List[str]

@dataclass
class TestResult:
    """A/B test result"""
    test_id: str
    variant: str
    impressions: int
    conversions: int
    conversion_rate: float
    confidence_level: float
    is_winner: bool

class ABTestingManager:
    """Advanced A/B testing system for landing page optimization"""
    
    def __init__(self, db_path: str = "ab_testing.db"):
        self.db_path = Path(db_path)
        self.setup_database()
        self.active_tests = {}
        self._load_active_tests()
    
    def setup_database(self):
        """Setup SQLite database for A/B testing"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tests table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ab_tests (
                test_id TEXT PRIMARY KEY,
                name TEXT,
                description TEXT,
                variants TEXT,
                traffic_split TEXT,
                start_date TIMESTAMP,
                end_date TIMESTAMP,
                status TEXT,
                metrics TEXT
            )
        ''')
        
        # Test events table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS test_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                test_id TEXT,
                variant TEXT,
                event_type TEXT,
                user_id TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                metadata TEXT,
                FOREIGN KEY (test_id) REFERENCES ab_tests (test_id)
            )
        ''')
        
        # Test results table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS test_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                test_id TEXT,
                variant TEXT,
                impressions INTEGER DEFAULT 0,
                conversions INTEGER DEFAULT 0,
                conversion_rate REAL DEFAULT 0.0,
                confidence_level REAL DEFAULT 0.0,
                is_winner BOOLEAN DEFAULT FALSE,
                calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (test_id) REFERENCES ab_tests (test_id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def _load_active_tests(self):
        """Load active tests from database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT test_id, name, description, variants, traffic_split, 
                   start_date, end_date, status, metrics
            FROM ab_tests WHERE status = 'active'
        ''')
        
        for row in cursor.fetchall():
            test = ABTest(
                test_id=row[0],
                name=row[1],
                description=row[2],
                variants=json.loads(row[3]),
                traffic_split=json.loads(row[4]),
                start_date=datetime.fromisoformat(row[5]),
                end_date=datetime.fromisoformat(row[6]) if row[6] else None,
                status=row[7],
                metrics=json.loads(row[8])
            )
            self.active_tests[test.test_id] = test
        
        conn.close()
    
    def create_test(self, name: str, description: str, variants: List[str], 
                   traffic_split: Dict[str, float], duration_days: int = 14,
                   metrics: List[str] = None) -> str:
        """Create a new A/B test"""
        test_id = hashlib.md5(f"{name}{datetime.now()}".encode()).hexdigest()[:8]
        
        # Validate traffic split
        total_split = sum(traffic_split.values())
        if abs(total_split - 1.0) > 0.01:
            raise ValueError("Traffic split must sum to 1.0")
        
        # Validate variants
        for variant in variants:
            if variant not in traffic_split:
                raise ValueError(f"Variant '{variant}' not found in traffic split")
        
        test = ABTest(
            test_id=test_id,
            name=name,
            description=description,
            variants=variants,
            traffic_split=traffic_split,
            start_date=datetime.now(),
            end_date=datetime.now() + timedelta(days=duration_days),
            status='active',
            metrics=metrics or ['conversion']
        )
        
        # Save to database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO ab_tests (test_id, name, description, variants, traffic_split,
                                start_date, end_date, status, metrics)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (test_id, name, description, json.dumps(variants), 
              json.dumps(traffic_split), test.start_date.isoformat(),
              test.end_date.isoformat(), test.status, json.dumps(metrics or ['conversion'])))
        
        conn.commit()
        conn.close()
        
        # Add to active tests
        self.active_tests[test_id] = test
        
        return test_id
    
    def get_variant(self, test_id: str, user_id: str) -> Optional[str]:
        """Get variant for a user in a test"""
        if test_id not in self.active_tests:
            return None
        
        test = self.active_tests[test_id]
        
        # Check if test is still active
        if test.end_date and datetime.now() > test.end_date:
            self._end_test(test_id)
            return None
        
        # Use user_id to consistently assign variant
        user_hash = hashlib.md5(user_id.encode()).hexdigest()
        user_value = int(user_hash[:8], 16) / (16 ** 8)  # 0-1 value
        
        # Assign variant based on traffic split
        cumulative = 0
        for variant, split in test.traffic_split.items():
            cumulative += split
            if user_value <= cumulative:
                return variant
        
        return test.variants[0]  # Fallback
    
    def track_event(self, test_id: str, variant: str, event_type: str, 
                   user_id: str, metadata: Dict[str, Any] = None):
        """Track an event for A/B testing"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO test_events (test_id, variant, event_type, user_id, metadata)
            VALUES (?, ?, ?, ?, ?)
        ''', (test_id, variant, event_type, user_id, 
              json.dumps(metadata) if metadata else None))
        
        conn.commit()
        conn.close()
    
    def calculate_results(self, test_id: str) -> List[TestResult]:
        """Calculate A/B test results"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get test configuration
        cursor.execute('SELECT variants, metrics FROM ab_tests WHERE test_id = ?', (test_id,))
        result = cursor.fetchone()
        if not result:
            return []
        
        variants = json.loads(result[0])
        metrics = json.loads(result[1])
        
        results = []
        
        for variant in variants:
            # Get impressions (page views)
            cursor.execute('''
                SELECT COUNT(DISTINCT user_id) 
                FROM test_events 
                WHERE test_id = ? AND variant = ? AND event_type = 'impression'
            ''', (test_id, variant))
            impressions = cursor.fetchone()[0]
            
            # Get conversions
            cursor.execute('''
                SELECT COUNT(DISTINCT user_id) 
                FROM test_events 
                WHERE test_id = ? AND variant = ? AND event_type = 'conversion'
            ''', (test_id, variant))
            conversions = cursor.fetchone()[0]
            
            # Calculate conversion rate
            conversion_rate = (conversions / impressions * 100) if impressions > 0 else 0
            
            # Calculate confidence level (simplified)
            confidence_level = self._calculate_confidence_level(impressions, conversions)
            
            # Determine if this is the winner (simplified logic)
            is_winner = conversion_rate > 0  # Placeholder logic
            
            result = TestResult(
                test_id=test_id,
                variant=variant,
                impressions=impressions,
                conversions=conversions,
                conversion_rate=conversion_rate,
                confidence_level=confidence_level,
                is_winner=is_winner
            )
            results.append(result)
            
            # Update results table
            cursor.execute('''
                INSERT OR REPLACE INTO test_results 
                (test_id, variant, impressions, conversions, conversion_rate, 
                 confidence_level, is_winner, calculated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (test_id, variant, impressions, conversions, conversion_rate,
                  confidence_level, is_winner, datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
        
        return results
    
    def _calculate_confidence_level(self, impressions: int, conversions: int) -> float:
        """Calculate statistical confidence level (simplified)"""
        if impressions == 0:
            return 0.0
        
        # Simplified confidence calculation
        conversion_rate = conversions / impressions
        standard_error = ((conversion_rate * (1 - conversion_rate)) / impressions) ** 0.5
        
        # 95% confidence interval
        confidence_level = min(1.0, max(0.0, 1.96 * standard_error))
        
        return confidence_level
    
    def _end_test(self, test_id: str):
        """End a test"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE ab_tests SET status = 'completed' WHERE test_id = ?
        ''', (test_id,))
        
        conn.commit()
        conn.close()
        
        # Remove from active tests
        if test_id in self.active_tests:
            del self.active_tests[test_id]
    
    def get_test_status(self, test_id: str) -> Optional[Dict[str, Any]]:
        """Get current status of a test"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT name, description, variants, traffic_split, start_date, 
                   end_date, status, metrics
            FROM ab_tests WHERE test_id = ?
        ''', (test_id,))
        
        result = cursor.fetchone()
        if not result:
            return None
        
        test_data = {
            'test_id': test_id,
            'name': result[0],
            'description': result[1],
            'variants': json.loads(result[2]),
            'traffic_split': json.loads(result[3]),
            'start_date': result[4],
            'end_date': result[5],
            'status': result[6],
            'metrics': json.loads(result[7])
        }
        
        # Get current results
        results = self.calculate_results(test_id)
        test_data['results'] = [vars(r) for r in results]
        
        conn.close()
        return test_data
    
    def get_all_tests(self) -> List[Dict[str, Any]]:
        """Get all tests"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT test_id, name, description, status, start_date, end_date
            FROM ab_tests ORDER BY start_date DESC
        ''')
        
        tests = []
        for row in cursor.fetchall():
            tests.append({
                'test_id': row[0],
                'name': row[1],
                'description': row[2],
                'status': row[3],
                'start_date': row[4],
                'end_date': row[5]
            })
        
        conn.close()
        return tests
    
    def pause_test(self, test_id: str):
        """Pause a test"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE ab_tests SET status = 'paused' WHERE test_id = ?
        ''', (test_id,))
        
        conn.commit()
        conn.close()
        
        # Update active tests
        if test_id in self.active_tests:
            self.active_tests[test_id].status = 'paused'
    
    def resume_test(self, test_id: str):
        """Resume a paused test"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE ab_tests SET status = 'active' WHERE test_id = ?
        ''', (test_id,))
        
        conn.commit()
        conn.close()
        
        # Update active tests
        if test_id in self.active_tests:
            self.active_tests[test_id].status = 'active'
    
    def get_winner(self, test_id: str) -> Optional[str]:
        """Get the winning variant for a completed test"""
        results = self.calculate_results(test_id)
        
        if not results:
            return None
        
        # Find variant with highest conversion rate
        winner = max(results, key=lambda r: r.conversion_rate)
        
        # Check if winner is statistically significant
        if winner.confidence_level > 0.95 and winner.conversion_rate > 0:
            return winner.variant
        
        return None
    
    def export_test_report(self, test_id: str, output_path: str = None) -> str:
        """Export comprehensive test report"""
        test_status = self.get_test_status(test_id)
        if not test_status:
            return ""
        
        if not output_path:
            output_path = f"ab_test_report_{test_id}.json"
        
        with open(output_path, 'w') as f:
            json.dump(test_status, f, indent=2, default=str)
        
        return output_path 