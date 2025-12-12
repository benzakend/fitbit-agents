import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import json


class MockFitbitData:
    def __init__(self):
        self.user_profile = {
            "name": "Daniel",
            "age": 32,
            "goals": {
                "daily_steps": 10000,
                "sleep_hours": 8,
                "resting_hr": 65
            }
        }
        
        self._generate_health_data()
    
    def _generate_health_data(self):
        base_date = datetime.now() - timedelta(days=14)
        
        self.sleep_data = []
        self.steps_data = []
        self.hr_data = []
        
        for i in range(15):
            date = base_date + timedelta(days=i)
            date_str = date.strftime("%Y-%m-%d")
            
            sleep_hours = 6.5 + (i * 0.1) if i < 7 else 7.2 + (i - 7) * 0.08
            self.sleep_data.append({
                "date": date_str,
                "hours": round(sleep_hours, 1),
                "score": int(70 + (i * 2)),
                "deep_sleep_minutes": int(90 + i * 5),
                "rem_sleep_minutes": int(100 + i * 3)
            })
            
            steps = 7500 + (i * 200) if i < 7 else 8900 + (i - 7) * 150
            self.steps_data.append({
                "date": date_str,
                "steps": int(steps),
                "distance_km": round(steps * 0.0008, 2),
                "calories": int(steps * 0.04)
            })
            
            resting_hr = 72 - (i * 0.5) if i < 7 else 68 - (i - 7) * 0.3
            self.hr_data.append({
                "date": date_str,
                "resting_hr": int(resting_hr),
                "avg_hr": int(resting_hr + 15),
                "max_hr": int(resting_hr + 80)
            })
    
    def get_sleep_data(self, start_date: str, end_date: str) -> Dict:
        filtered = [d for d in self.sleep_data 
                   if start_date <= d["date"] <= end_date]
        
        if not filtered:
            return None
        
        avg_hours = sum(d["hours"] for d in filtered) / len(filtered)
        trend = "improving" if filtered[-1]["hours"] > filtered[0]["hours"] else "declining"
        
        return {
            "metric": "sleep",
            "range": f"{start_date} to {end_date}",
            "data": filtered,
            "summary": f"Average sleep: {avg_hours:.1f} hrs. Trend: {trend}."
        }
    
    def get_steps_data(self, start_date: str, end_date: str) -> Dict:
        filtered = [d for d in self.steps_data 
                   if start_date <= d["date"] <= end_date]
        
        if not filtered:
            return None
        
        avg_steps = int(sum(d["steps"] for d in filtered) / len(filtered))
        goal = self.user_profile["goals"]["daily_steps"]
        progress = int((avg_steps / goal) * 100)
        
        return {
            "metric": "steps",
            "range": f"{start_date} to {end_date}",
            "data": filtered,
            "summary": f"Average steps: {avg_steps}. Goal progress: {progress}%."
        }
    
    def get_hr_data(self, start_date: str, end_date: str) -> Dict:
        filtered = [d for d in self.hr_data 
                   if start_date <= d["date"] <= end_date]
        
        if not filtered:
            return None
        
        avg_resting = int(sum(d["resting_hr"] for d in filtered) / len(filtered))
        trend = "improving" if filtered[-1]["resting_hr"] < filtered[0]["resting_hr"] else "stable"
        
        return {
            "metric": "heart_rate",
            "range": f"{start_date} to {end_date}",
            "data": filtered,
            "summary": f"Average resting HR: {avg_resting} bpm. Trend: {trend}."
        }
    
    def get_recent_date_range(self, days: int = 7) -> tuple:
        end_date = datetime.now().strftime("%Y-%m-%d")
        start_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
        return start_date, end_date
    
    def get_user_profile(self) -> Dict:
        return self.user_profile


