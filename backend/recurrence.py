from datetime import datetime, timedelta
from typing import Optional
from dateutil.rrule import rrule, DAILY, WEEKLY, MONTHLY

class RecurrenceHandler:
    """Handle recurring task logic"""
    
    @staticmethod
    def parse_pattern(pattern: str) -> dict:
        """Parse recurrence pattern string
        Format: DAILY, WEEKLY:MON,WED, MONTHLY:1,15
        """
        if not pattern:
            return None
        
        parts = pattern.split(':')
        freq_str = parts[0].upper()
        
        result = {'freq': freq_str}
        
        if len(parts) > 1:
            result['params'] = parts[1].split(',')
        
        return result
    
    @staticmethod
    def calculate_next_occurrence(pattern: str, from_date: datetime = None) -> Optional[datetime]:
        """Calculate next occurrence based on pattern"""
        if not pattern:
            return None
        
        if from_date is None:
            from_date = datetime.utcnow()
        
        parsed = RecurrenceHandler.parse_pattern(pattern)
        if not parsed:
            return None
        
        freq_map = {
            'DAILY': DAILY,
            'WEEKLY': WEEKLY,
            'MONTHLY': MONTHLY
        }
        
        freq = freq_map.get(parsed['freq'])
        if not freq:
            return None
        
        # Generate next occurrence
        rule = rrule(freq, dtstart=from_date, count=2)
        occurrences = list(rule)
        
        # Return the next occurrence (not the current one)
        return occurrences[1] if len(occurrences) > 1 else None
    
    @staticmethod
    def should_create_next_instance(task) -> bool:
        """Check if we should create next recurring instance"""
        if not task.recurrence_pattern:
            return False
        
        if not task.next_occurrence:
            return False
        
        # Create next instance if next_occurrence is in the past or within 1 hour
        return task.next_occurrence <= datetime.utcnow() + timedelta(hours=1)
