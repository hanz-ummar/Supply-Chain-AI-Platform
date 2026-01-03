
import time
import psutil
import pandas as pd
import numpy as np
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.data.data_processor import DataProcessor
from src.analytics.stats_utils import StatisticalAnalyzer
from src.data.data_generator import generate_supply_chain_data

def test_load_scaling_performance():
    """
    Stress test for Big Data (50,000 rows).
    Measures performance and stability.
    """
    NUM_ROWS = 50000
    print(f"\n[STRESS TEST] Starting Load Scaling Test with {NUM_ROWS:,} rows...")
    
    # 1. Measure Data Generation Time
    start_gen = time.time()
    df = generate_supply_chain_data(num_rows=NUM_ROWS)
    end_gen = time.time()
    gen_time = end_gen - start_gen
    print(f"✅ Data Generation: {gen_time:.2f} seconds")
    
    # 2. Measure Memory Usage
    process = psutil.Process()
    mem_mb = process.memory_info().rss / (1024 * 1024)
    print(f"📊 Memory Usage (Pre-Analysis): {mem_mb:.2f} MB")
    
    # 3. Measure Data Analysis Time
    print("⏳ Running full multi-agent analysis suite...")
    processor = DataProcessor(df)
    start_analysis = time.time()
    all_data = processor.get_all_agent_data()
    end_analysis = time.time()
    analysis_time = end_analysis - start_analysis
    print(f"✅ DataProcessor (All Agents): {analysis_time:.2f} seconds")
    
    # 4. Measure Statistical Analysis Time (Z-Score)
    print("⏳ Running statistical anomaly detection (Z-scores)...")
    analyzer = StatisticalAnalyzer(df)
    start_stats = time.time()
    anomalies = analyzer.detect_anomalies_zscore('defect_rates')
    end_stats = time.time()
    stats_time = end_stats - start_stats
    print(f"✅ Statistical Analysis: {stats_time:.2f} seconds")
    
    # 5. Final Memory Check
    final_mem_mb = process.memory_info().rss / (1024 * 1024)
    print(f"📊 Memory Usage (Post-Analysis): {final_mem_mb:.2f} MB")
    
    # Assertions for performance targets
    # (These thresholds depend on the environment, but 50k rows should be fast on modern systems)
    assert analysis_time < 30, f"Analysis too slow: {analysis_time:.2f}s"
    assert stats_time < 10, f"Stats analysis too slow: {stats_time:.2f}s"
    
    print("\n" + "="*50)
    print(" PERFORMANCE BENCHMARK SUMMARY")
    print("="*50)
    print(f" Row Count:         {NUM_ROWS:,}")
    print(f" Total Load Time:   {gen_time + analysis_time + stats_time:.2f}s")
    print(f" Throughput:        {int(NUM_ROWS / (analysis_time + stats_time)):,} rows/sec")
    print(f" System Status:     STABLE")
    print("="*50)

if __name__ == "__main__":
    try:
        test_load_scaling_performance()
    except Exception as e:
        print(f"\n❌ STRESS TEST FAILED: {str(e)}")
        sys.exit(1)
