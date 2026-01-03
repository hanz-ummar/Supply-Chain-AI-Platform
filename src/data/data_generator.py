"""
Supply Chain AI Platform - Sample Data Generator
=================================================
Generates realistic supply chain data for testing and demonstration.
"""

import random
import uuid
from pathlib import Path

import pandas as pd
import numpy as np

from src.config import (
    PRODUCT_TYPES,
    SUPPLIERS,
    SHIPPING_CARRIERS,
    TRANSPORTATION_MODES,
    ROUTES,
    CUSTOMER_DEMOGRAPHICS,
    AVAILABILITY_STATUSES,
    INSPECTION_RESULTS,
)
from src.utils.helpers import logger, get_project_root


def generate_sku(product_prefix: str) -> str:
    """Generate a unique SKU code."""
    random_part = uuid.uuid4().hex[:6]
    return f"{product_prefix}-{random_part}"


def generate_supply_chain_data(
    num_rows: int = 5000,
    seed: int = 42,
) -> pd.DataFrame:
    """
    Generate realistic supply chain data.
    
    Args:
        num_rows: Number of rows to generate
        seed: Random seed for reproducibility
        
    Returns:
        DataFrame with supply chain data
    """
    random.seed(seed)
    np.random.seed(seed)
    
    logger.info(f"Generating {num_rows} rows of supply chain data...")
    
    data = []
    product_type_list = list(PRODUCT_TYPES.keys())
    supplier_list = list(SUPPLIERS.keys())
    
    from datetime import datetime, timedelta
    start_date = datetime(2024, 1, 1)
    
    for i in range(num_rows):
        # Generate Dates
        # Distribute dates over a year
        days_offset = random.randint(0, 365)
        order_date = start_date + timedelta(days=days_offset)
        
        # Select product type
        product_type = random.choice(product_type_list)
        product_config = PRODUCT_TYPES[product_type]
        
        # Generate SKU
        sku = generate_sku(product_config["prefix"])
        
        # Price based on product type with some variation
        price_min, price_max = product_config["price_range"]
        price = round(random.uniform(price_min, price_max), 2)
        
        # Availability with weighted distribution
        availability = random.choices(
            AVAILABILITY_STATUSES,
            weights=[0.6, 0.15, 0.15, 0.1],  # In Stock is most common
        )[0]
        
        # Number of products sold (correlated with price - cheaper = more sales)
        base_sales = int(1000000 / (price + 1))  # Inverse relationship
        sales_variation = random.uniform(0.3, 1.7)
        number_sold = max(1, int(base_sales * sales_variation))
        
        # Adjust sales for out of stock items
        if availability == "Out of Stock":
            number_sold = int(number_sold * 0.1)
        elif availability == "Low Stock":
            number_sold = int(number_sold * 0.5)
        
        # Revenue with slight bulk discount
        bulk_factor = 1.0 - min(0.1, number_sold / 500000)  # Max 10% discount
        revenue = round(price * number_sold * bulk_factor, 2)
        
        # Customer demographics
        customer = random.choice(CUSTOMER_DEMOGRAPHICS)
        
        # Stock levels (correlated with sales and availability)
        if availability == "Out of Stock":
            stock = 0
        elif availability == "Low Stock":
            stock = random.randint(1, 50)
        elif availability == "On Order":
            stock = random.randint(0, 20)
        else:  # In Stock
            stock = random.randint(50, max(100, int(number_sold * 0.3)))
        
        # Lead times based on product type
        lead_min, lead_max = product_config["lead_time_range"]
        lead_time = random.randint(lead_min, lead_max)
        
        # Order quantities (related to sales volume)
        order_qty = max(10, int(number_sold / 12 * random.uniform(0.8, 1.3)))
        
        # Shipping configuration
        shipping_carrier = random.choice(SHIPPING_CARRIERS)
        transport_mode = random.choice(TRANSPORTATION_MODES)
        route = random.choice(ROUTES)
        
        # Shipping time based on transport mode
        mode_time_factors = {"Air": 0.3, "Sea": 1.5, "Road": 1.0, "Rail": 1.2}
        base_shipping = random.randint(3, 21)
        shipping_time = int(base_shipping * mode_time_factors.get(transport_mode, 1.0))
        
        # Shipping cost (based on mode, quantity, and route)
        mode_cost_factors = {"Air": 3.0, "Sea": 0.8, "Road": 1.0, "Rail": 0.9}
        base_cost = order_qty * random.uniform(0.5, 2.0)
        shipping_cost = round(
            base_cost * mode_cost_factors.get(transport_mode, 1.0) * 
            random.uniform(0.8, 1.2),
            2
        )
        
        # Supplier
        supplier = random.choice(supplier_list)
        location = SUPPLIERS[supplier]
        
        # Calculate shipping and arrival dates
        # Shipping happens 1-5 days after order (processing time)
        ship_offset = random.randint(1, 5)
        ship_date = order_date + timedelta(days=ship_offset)
        
        # Arrival happens after shipping time
        arrival_date = ship_date + timedelta(days=shipping_time)
        
        # Production volumes (related to order quantities and sales)
        production_vol = max(
            order_qty,
            int(order_qty * random.uniform(1.0, 1.5))
        )
        
        # Manufacturing lead time (portion of total lead time)
        mfg_lead_time = max(1, int(lead_time * random.uniform(0.3, 0.6)))
        
        # Manufacturing costs (related to production volume and product complexity)
        complexity_factor = {"Drilling Equipment": 2.5, "Chemicals": 0.8, 
                           "Raw Material": 0.5, "Safety Gear": 0.7,
                           "Pipes & Tubular": 1.2, "Valves & Fittings": 1.0,
                           "Electrical Components": 1.5, "Lubricants": 0.6}
        mfg_cost = round(
            production_vol * price * 0.4 * 
            complexity_factor.get(product_type, 1.0) *
            random.uniform(0.8, 1.2),
            2
        )
        
        # Inspection results (mostly pass)
        inspection = random.choices(
            INSPECTION_RESULTS,
            weights=[0.92, 0.03, 0.05],  # 92% Pass, 3% Fail, 5% Conditional
        )[0]
        
        # Defect rates based on product type and inspection result
        defect_min, defect_max = product_config["defect_rate_range"]
        if inspection == "Fail":
            defect_rate = round(random.uniform(defect_max, defect_max * 2), 2)
        elif inspection == "Conditional Pass":
            defect_rate = round(random.uniform(defect_max * 0.7, defect_max * 1.2), 2)
        else:
            defect_rate = round(random.uniform(defect_min, defect_max), 2)
        
        # Total costs
        total_costs = round(mfg_cost + shipping_cost + random.uniform(100, 1000), 2)
        
        # Create row
        row = {
            "order_date": order_date.strftime("%Y-%m-%d"),
            "shipping_date": ship_date.strftime("%Y-%m-%d"),
            "arrival_date": arrival_date.strftime("%Y-%m-%d"),
            "product_type": product_type,
            "sku": sku,
            "price": price,
            "availability": availability,
            "number_of_products_sold": number_sold,
            "revenue_generated": revenue,
            "customer_demographics": customer,
            "stock_levels": stock,
            "lead_times": lead_time,
            "order_quantities": order_qty,
            "shipping_times": shipping_time,
            "shipping_carriers": shipping_carrier,
            "shipping_costs": shipping_cost,
            "supplier_name": supplier,
            "location": location,
            "production_volumes": production_vol,
            "manufacturing_lead_time": mfg_lead_time,
            "manufacturing_costs": mfg_cost,
            "inspection_results": inspection,
            "defect_rates": defect_rate,
            "transportation_modes": transport_mode,
            "routes": route,
            "costs": total_costs,
        }
        
        data.append(row)
        
        # Progress logging
        if (i + 1) % 1000 == 0:
            logger.info(f"Generated {i + 1}/{num_rows} rows...")
    
    df = pd.DataFrame(data)
    
    logger.info(f"Generated {len(df)} rows of supply chain data")
    logger.info(f"Product types: {df['product_type'].nunique()}")
    logger.info(f"Suppliers: {df['supplier_name'].nunique()}")
    logger.info(f"Total revenue: ${df['revenue_generated'].sum():,.2f}")
    
    return df


def save_sample_data(
    df: pd.DataFrame,
    filename: str = "supply_chain_data.csv",
    directory: str | None = None,
) -> Path:
    """
    Save generated data to CSV file.
    
    Args:
        df: DataFrame to save
        filename: Output filename
        directory: Output directory (defaults to data/sample)
        
    Returns:
        Path to saved file
    """
    if directory is None:
        directory = get_project_root() / "data" / "sample"
    
    output_dir = Path(directory)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    output_path = output_dir / filename
    df.to_csv(output_path, index=False)
    
    logger.info(f"Saved data to: {output_path}")
    return output_path


def generate_and_save(
    num_rows: int = 5000,
    filename: str = "supply_chain_data.csv",
) -> tuple[pd.DataFrame, Path]:
    """
    Generate and save sample data in one call.
    
    Args:
        num_rows: Number of rows to generate
        filename: Output filename
        
    Returns:
        Tuple of (DataFrame, Path to saved file)
    """
    df = generate_supply_chain_data(num_rows)
    path = save_sample_data(df, filename)
    return df, path


if __name__ == "__main__":
    # Generate sample data when run directly
    df, path = generate_and_save(5000)
    print(f"\nGenerated {len(df)} rows")
    print(f"Saved to: {path}")
    print(f"\nData shape: {df.shape}")
    print(f"\nColumn types:\n{df.dtypes}")
    print(f"\nSample rows:\n{df.head()}")
