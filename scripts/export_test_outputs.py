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
    
    # Extract key facts for testing (using .get() for safety)
    overview = outputs["overview"]
    inventory = outputs["inventory"]
    risk = outputs["risk"]
    supplier = outputs["supplier"]
    manufacturing = outputs["manufacturing"]
    procurement = outputs["procurement"]
    
    total_revenue = overview.get("total_revenue", 0)
    total_units = overview.get("total_products_sold", overview.get("total_units_sold", 0))
    
    test_facts = {
        "total_revenue": total_revenue,
        "total_revenue_formatted": f"${total_revenue/1e9:.2f} Billion",
        "unique_products": overview.get("unique_products", 0),
        "unique_suppliers": overview.get("unique_suppliers", 10),
        "total_units_sold": total_units,
        "total_units_sold_formatted": f"{total_units/1e6:.2f} Million",
        "supply_chain_health_score": overview.get("supply_chain_health_score", 0),
        
        # Inventory
        "low_stock_count": inventory.get("low_stock_count", 0),
        "out_of_stock_count": risk.get("out_of_stock_count", 0),
        "overstock_value": inventory.get("overstock_value", 0),
        
        # Supplier
        "avg_defect_rate": supplier.get("avg_defect_rate", 0),
        "supplier_count": len(supplier.get("supplier_metrics", {})),
        
        # Risk
        "single_source_count": risk.get("single_source_count", 0),
        "high_risk_count": risk.get("high_stockout_risk_count", 0),
        
        # Manufacturing
        "manufacturing_pass_rate": manufacturing.get("overall_pass_rate", 0),
        
        # Procurement
        "urgent_procurement_count": procurement.get("urgent_procurement_count", 0),
        "total_procurement_value": procurement.get("total_procurement_value", 0),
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
    print("-" * 40)
    print(f"  Revenue: {test_facts['total_revenue_formatted']}")
    print(f"  Suppliers: {test_facts['unique_suppliers']}")
    print(f"  Units Sold: {test_facts['total_units_sold_formatted']}")
    print(f"  Out of Stock: {test_facts['out_of_stock_count']}")
    print(f"  Single Source Risk: {test_facts['single_source_count']}")
    print(f"  Avg Defect Rate: {test_facts['avg_defect_rate']:.2%}")
    print(f"  Manufacturing Pass Rate: {test_facts['manufacturing_pass_rate']:.1f}%")
    print("-" * 40)
    print()
    
    return outputs


if __name__ == "__main__":
    export_test_outputs()
