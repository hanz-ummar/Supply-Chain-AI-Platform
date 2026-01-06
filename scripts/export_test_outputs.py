"""
Export Analysis Outputs for RAGAS/DeepEval Testing
===================================================
Runs the full analysis pipeline and exports results to JSON
for use by RAGAS and DeepEval evaluation tests.
"""

import json
import sys
from pathlib import Path
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import get_settings
from src.data.postgres_source import PostgresDataSource
from src.data.data_processor import DataProcessor
from src.utils.helpers import logger


def export_test_outputs():
    """
    Export current system state to JSON for testing.
    
    This captures:
    1. Key metrics from DataProcessor
    2. Overview statistics
    3. Data for each agent tab
    """
    print("=" * 60)
    print("     EXPORTING ANALYSIS OUTPUTS FOR TESTING")
    print("=" * 60)
    print()
    
    # Load data from PostgreSQL
    logger.info("Loading data from PostgreSQL...")
    postgres = PostgresDataSource()
    df = postgres.get_all_data()
    
    if df is None or df.empty:
        print("❌ Failed to load data from PostgreSQL")
        return None
    
    logger.info(f"Loaded {len(df)} rows from PostgreSQL")
    
    # Process data
    processor = DataProcessor(df)
    
    # Collect all metrics
    outputs = {
        "generated_at": datetime.now().isoformat(),
        "row_count": len(df),
        "overview": processor.get_overview_stats(),
        "forecast": processor.get_forecast_data(),
        "inventory": processor.get_inventory_data(),
        "supplier": processor.get_supplier_data(),
        "logistics": processor.get_logistics_data(),
        "manufacturing": processor.get_manufacturing_data(),
        "risk": processor.get_risk_data(),
        "procurement": processor.get_procurement_data(),
    }
    
    # Extract key facts for testing (using overview which has all accurate data)
    overview = outputs["overview"]
    
    total_revenue = overview.get("total_revenue", 0)
    total_units = overview.get("total_products_sold", overview.get("total_units_sold", 0))
    avg_defect = overview.get("avg_defect_rate", 0)
    
    # Ensure defect rate is in decimal form for percentage display
    if avg_defect > 1:  # Already in percentage form (e.g., 0.74)
        avg_defect = avg_defect / 100  # Convert to decimal (0.0074)
    
    test_facts = {
        # Revenue & Sales
        "total_revenue": total_revenue,
        "total_revenue_formatted": f"${total_revenue/1e9:.2f} Billion",
        "unique_products": overview.get("unique_products", 0),
        "unique_suppliers": overview.get("unique_suppliers", 10),
        "total_units_sold": total_units,
        "total_units_sold_formatted": f"{total_units/1e6:.2f} Million",
        "supply_chain_health_score": overview.get("supply_chain_health_score", 0),
        
        # Inventory (from overview - accurate values)
        "low_stock_count": overview.get("low_stock_items", overview.get("stockout_risk_items", 0)),
        "out_of_stock_count": overview.get("out_of_stock_items", 0),
        "overstock_value": overview.get("total_overstock_value", 0),
        "overstock_items_count": overview.get("overstock_items_count", 0),
        "in_stock_count": overview.get("in_stock_items", 0),
        "critical_low_stock_count": overview.get("critical_low_stock_items", 0),
        
        # Supplier Quality (from overview)
        "avg_defect_rate": avg_defect,
        "avg_defect_rate_formatted": f"{overview.get('avg_defect_rate', 0):.2f}%",
        "supplier_count": overview.get("unique_suppliers", 10),
        "quality_anomalies_count": overview.get("quality_anomalies_count", 0),
        "high_defect_rate_items": overview.get("high_defect_rate_items", 0),
        
        # Risk (from overview)
        "single_source_count": overview.get("single_source_count", 0),
        "high_risk_count": overview.get("stockout_risk_items", 0),
        "shipping_cost_anomalies": overview.get("shipping_cost_anomalies", 0),
        
        # Manufacturing (from overview)
        "manufacturing_pass_rate": overview.get("inspection_pass_rate", 0),
        "inspection_pass_count": overview.get("inspection_pass_count", 0),
        "inspection_fail_count": overview.get("inspection_fail_count", 0),
        "total_manufacturing_cost": overview.get("total_manufacturing_cost", 0),
        
        # Procurement (from overview)
        "urgent_procurement_count": overview.get("urgent_items_count", overview.get("stockout_risk_items", 0)),
        "total_procurement_value": overview.get("total_procurement_value", 0),
        "savings_opps_count": overview.get("savings_opps_count", 0),
        
        # Shipping & Logistics
        "total_shipping_cost": overview.get("total_shipping_cost", 0),
        "avg_shipping_cost": overview.get("avg_shipping_cost_per_shipment", 0),
        "avg_shipping_time": overview.get("avg_shipping_time", 0),
        "avg_lead_time": overview.get("avg_lead_time", 0),
        
        # Top Performers (for rich context)
        "top_supplier_by_volume": overview.get("volume_leader_vend", ""),
        "top_supplier_revenue": overview.get("volume_leader_revenue", 0),
        "most_expensive_carrier": overview.get("most_expensive_carrier", ""),
        "cheapest_carrier": overview.get("cheapest_carrier", ""),
    }
    
    outputs["test_facts"] = test_facts
    
    # Save to JSON
    output_file = project_root / "tests" / "test_outputs.json"
    
    # Convert any non-serializable objects
    def make_serializable(obj):
        if isinstance(obj, dict):
            return {k: make_serializable(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [make_serializable(item) for item in obj]
        elif hasattr(obj, 'tolist'):  # numpy arrays
            return obj.tolist()
        elif hasattr(obj, 'item'):  # numpy scalars
            return obj.item()
        else:
            return obj
    
    outputs = make_serializable(outputs)
    
    with open(output_file, 'w') as f:
        json.dump(outputs, f, indent=2, default=str)
    
    print()
    print(f"✅ Exported to: {output_file}")
    print()
    print("Key Facts for Testing:")
    print("-" * 50)
    print(f"  Revenue:              {test_facts['total_revenue_formatted']}")
    print(f"  Suppliers:            {test_facts['unique_suppliers']}")
    print(f"  Units Sold:           {test_facts['total_units_sold_formatted']}")
    print(f"  Out of Stock:         {test_facts['out_of_stock_count']:,}")
    print(f"  Low Stock:            {test_facts['low_stock_count']:,}")
    print(f"  Single Source Risk:   {test_facts['single_source_count']:,}")
    print(f"  Urgent Procurement:   {test_facts['urgent_procurement_count']:,}")
    print(f"  Defect Rate:          {test_facts['avg_defect_rate_formatted']}")
    print(f"  Pass Rate:            {test_facts['manufacturing_pass_rate']:.1f}%")
    print(f"  Shipping Anomalies:   {test_facts['shipping_cost_anomalies']:,}")
    print(f"  Quality Anomalies:    {test_facts['quality_anomalies_count']:,}")
    print("-" * 50)
    print()
    
    return outputs


if __name__ == "__main__":
    export_test_outputs()
