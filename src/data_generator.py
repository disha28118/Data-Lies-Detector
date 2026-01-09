# src/data_generator.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_data():
    np.random.seed(42)
    n_rows = 6000
    
    # 1. Time Series (1 Year)
    start_date = datetime.today() - timedelta(days=365)
    dates = [start_date + timedelta(days=np.random.randint(0, 365)) for _ in range(n_rows)]
    
    # 2. Segments (The Trap: More Low-Value users arriving over time)
    # Early in the year: Balanced. Late in the year: Mostly SMB.
    segments = []
    for d in dates:
        if d.month < 6:
            segments.append(np.random.choice(['SMB', 'Enterprise'], p=[0.6, 0.4]))
        else:
            segments.append(np.random.choice(['SMB', 'Enterprise'], p=[0.9, 0.1])) # Influx of SMBs

    data = []
    for i in range(n_rows):
        seg = segments[i]
        date = dates[i]
        
        # THE PARADOX LOGIC
        # Enterprise: High Value, but Satisfaction is DROPPING heavily
        if seg == 'Enterprise':
            satisfaction = 9.0 - (date.month * 0.5) # Drops from 9.0 to 3.0
            revenue = 5000
        # SMB: Low Value, but Satisfaction is STABLE/HIGH
        else:
            satisfaction = 8.5 + np.random.normal(0, 0.5) # Stays around 8.5
            revenue = 200
            
        # Add noise
        satisfaction = max(1, min(10, satisfaction + np.random.normal(0, 0.5)))
        
        data.append([date, seg, revenue, satisfaction])
        
    df = pd.DataFrame(data, columns=['Date', 'Segment', 'Revenue', 'CSAT_Score'])
    return df