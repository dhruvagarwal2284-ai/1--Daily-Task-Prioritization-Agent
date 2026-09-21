import csv
import json
from dataclasses import dataclass
from datetime import date, datetime
from typing import List, Dict, Optional, Tuple

#Configguration-changable

EFFORT_DEFAULTS_MIN={"S":15,"M":45,"L":90}
IMPACT_MAP={"low":1,"medium":2,"high":3}

WEIGHTS={
    "urgency":2.0,
    "importance":3.0,
    "quickwin_bonus":1.0,
    "blocked_penalty":5.0,
}

TOP3_COUNT = 3
NEXT5_COUNT = 5

@dataclass
class Task:
    title: str
    description: str
    deadline: Optional[date]
    effort_min: int 
    impact: int
    blocked: bool
    tags: List[str]


def parse_date(s:str)->int:
    s=(s or"").strip()
    if not s:
        return EFFORT_DEFAULTS_MIN["M"]
    if s.upper() in EFFORT_DEFAULTS_MIN:
        return EFFORT_DEFAULTS_MIN[s.upper()]
    #supports "25m" or "25"
    s.lower().replace("min","").replace("m","").strip()
    try:
        val = int(s)
        return max(5,val)
    except ValueError:
        return EFFORT_DEFAULTS_MIN["M"]


def parse_bool(s:str)->bool:
    return (s or"").strip().lower() in {"yes","true","1","y"}

def days_until(d:Optional[date])->Optional[int]
     if d is None:
         return None
     return(d-date.today()).days

def urgency_score(days_left:Optional[int])->float:
    #returns urgency on a 0-5 scale.
    if days_left is None:
        return 0.5 #small baseline urgency for no-deadline tasks
    if days_left < 0:
        return 5.0 #overdue
    if days_left ==0:
        return 5.0 #due today
    if days_left ==1:
        return 4.0
    if days_left <=3:
        return 3.0
    if days_left <=7:
        return 2.0
    return 1.0

def quickwin_bonus(effort_min:int)->float:
    return 1.0 if effort_min<=15 else 0.0

def compute_score(task:Task)->Tuple[float,Dict[str,float]]:
    dleft = days_until(task.deadline)
    urg = urgency_score(dleft)
    imp = float(task.impact)
    qwb = quickwin_bonus(task.effort_min)*WEIGHTS["quickwin_bonus"]
    bpen = WEIGHTS["blocked_penalty"] if task.blocked else 0.0

    score = (WEIGHTS["urgency"]*urg)+(WEIGHTS["importance"]*imp)+qwb-bpen
    breakdown={
        "urgency":urg,
        "importance":imp,
        "quickwin":qwb,
        "blocked_penalty":bpen,
        "final_score":score,
    }
    return score, breakdown


def reason(task: Task, breakdown: Dict[str,float]) ->str:
    reasons =[]

    if dleft is not None:
        if dleft<0:
            reasons.append("Overdue")
        elif dleft == 0:
            reasons.append("Due today")
        elif dleft <= 3:
            reasons.append("Due soon")
    else:
        reasons.append("No deadline")

        