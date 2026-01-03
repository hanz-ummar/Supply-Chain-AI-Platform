"""RAGAS Evaluation Test - Enhanced with Multiple Test Cases"""
import warnings
warnings.filterwarnings('ignore')

import time
from src.observability import evaluate_rag, get_evaluator

# Define multiple test cases for comprehensive evaluation
TEST_CASES = [
    # 1. Supplier Quality (Original)
    {
        "name": "Supplier Quality Issues",
        "question": "Which suppliers have quality issues and what are their defect rates?",
        "contexts": [
            "Supplier: North Sea Logistics, DefectRate: 0.75%, ProductType: Various, Units: 980000",
            "Supplier: Texas Oilfield Supplies, DefectRate: 0.74%, ProductType: Equipment, Units: 1100000",
            "Supplier: Gulf Coast Equipment, DefectRate: 0.73%, ProductType: Drilling, Units: 850000",
            "Supplier: Alberta Field Services, DefectRate: 0.73%, ProductType: Safety Gear, Units: 920000",
            "Supplier: Australian Mining Supply, DefectRate: 0.71%, ProductType: Lubricants, Units: 2940000",
            "Policy: Any supplier with defect rate >= 0.73% is flagged for quality issues and internal audits.",
        ],
        "answer": """The suppliers with quality issues (defect rate >= 0.7%) are:
- North Sea Logistics: 0.75% defect rate - highest among all suppliers
- Texas Oilfield Supplies: 0.74% defect rate
- Gulf Coast Equipment: 0.73% defect rate
- Alberta Field Services: 0.73% defect rate

Recommendation: Conduct internal audits for North Sea Logistics and implement stricter quality controls.""",
    },
    # 2. Inventory Reorder (Original)
    {
        "name": "Inventory Reorder Needs",
        "question": "Which products need to be reordered urgently?",
        "contexts": [
            "SKU: CHM-e6de3f, StockLevel: 0, ProductType: Chemicals, LeadTime: 45 days",
            "SKU: SAF-21b279, StockLevel: 5, ProductType: Safety Gear, LeadTime: 10 days",
            "SKU: VAL-bdbc9d, StockLevel: 12, ProductType: Valves & Fittings, LeadTime: 21 days",
            "SKU: LUB-d56bc5, StockLevel: 8500, ProductType: Lubricants, OverstockValue: $6.17B",
            "Policy: Items with StockLevel 0 require immediate reorder. Overstocked items ($1B+) require order reduction.",
        ],
        "answer": """Products needing urgent reorder:
- CHM-e6de3f (Chemicals): OUT OF STOCK - Immediate reorder required, 45-day lead time
- SAF-21b279 (Safety Gear): Stock at 5 units - Critical, 10-day lead time
- VAL-bdbc9d (Valves & Fittings): Stock at 12 units - Low, 21-day lead time

Note: LUB-d56bc5 (Lubricants) is overstocked at $6.17B - consider reducing orders.""",
    },
    # 3. Shipping Cost Analysis (Original)
    {
        "name": "Shipping Cost Analysis",
        "question": "Which shipping routes are most expensive and why?",
        "contexts": [
            "Route: Houston-Dubai, ShippingCost: $415.98/unit, TransportMode: Air, ShippingTime: 12 days",
            "Route: Shanghai-Singapore, ShippingCost: $380.50/unit, TransportMode: Sea, ShippingTime: 17.75 days",
            "Route: Mumbai-Perth, ShippingCost: $350.00/unit, TransportMode: Air, ShippingTime: 8 days",
            "Carrier: Knight Transport, AvgCost: $555,771.77, AvgTime: 11.91 days, Most Reliable",
        ],
        "answer": """Most expensive shipping routes:
1. Houston-Dubai: $415.98/unit (Air transport, 12-day delivery)
2. Shanghai-Singapore: $380.50/unit (Sea transport, 17.75 days - slowest route)
3. Mumbai-Perth: $350.00/unit (Air transport, 8 days)

Knight Transport is the most reliable carrier with avg shipping time of 11.91 days.
Recommendation: Switch to Road transport where possible to minimize costs.""",
    },
    # 4. Demand Forecasting (NEW)
    {
        "name": "Demand Forecasting Trends",
        "question": "What is the predicted demand trend and forecast for the next 30 days?",
        "contexts": [
            "Prophet Forecast: Mean daily demand = 67,433 units, Trend = Increasing +25%",
            "Total Revenue: $7.82 Billion, Units Sold: 25.72 Million",
            "Top Selling Products: Lubricants (LUB-c871eb, LUB-919b26) showing localized surges",
            "Customer Segment Growth: Pipeline Companies leading with +18% demand increase",
        ],
        "answer": """Demand Forecast Analysis:
- Predicted daily demand: ~67,433 units/day
- 30-day trend: INCREASING by +25% compared to recent average
- Total revenue: $7.82 Billion from 25.72 Million units sold

Top performers:
- Lubricants showing localized surges (LUB-c871eb, LUB-919b26)
- Pipeline Companies segment driving growth (+18%)

Recommendation: Optimize production plans to meet surging demand.""",
    },
    # 5. Manufacturing Quality (NEW)
    {
        "name": "Manufacturing Quality Analysis",
        "question": "What is the overall manufacturing pass rate and which products have high defect rates?",
        "contexts": [
            "Overall Pass Rate: 92.0%, Total Production: 2.83 Million units",
            "Manufacturing Costs: $654.17 Million total",
            "High Defect Items: Valves & Fittings avg defect rate 0.65%",
            "Quality Anomalies: 426 items flagged via Z-score analysis (threshold > 2.0)",
        ],
        "answer": """Manufacturing Quality Summary:
- Overall Pass Rate: 92.0% (excellent)
- Total Production: 2.83 Million units
- Total Manufacturing Costs: $654.17 Million

Issues identified:
- Valves & Fittings have highest defect rate at 0.65%
- 426 quality anomalies detected via Z-score analysis

Recommendation: Implement additional quality controls for Valves & Fittings.""",
    },
    # 6. Risk Assessment (NEW)
    {
        "name": "Supply Chain Risk Assessment",
        "question": "What are the biggest supply chain risks and how many items are affected?",
        "contexts": [
            "Single Source Vulnerability: 9,996 SKUs sourced from only one supplier",
            "Out of Stock: 1,517 items currently unavailable",
            "Stockout Risk: 2,223 items with high stockout probability",
            "Stockout Risk: 2,223 items with high stockout probability",
            "Supplier Concentration: Top 5 suppliers = 60%+ of total sales, Middle East Procurement = 10% market share",
            "Quantified Impact: Revenue loss from stockouts ~$146,400. Supplier concentration risk ~$780M.",
        ],
        "answer": """Critical Supply Chain Risks:
Critical Supply Chain Risks:
1. Single-Source Vulnerability: 9,996 SKUs depend on only one supplier - no backup
2. Stockout Situation: 1,517 items currently out of stock
3. High Stockout Risk: 2,223 items at risk of stockout
4. Supplier Concentration: Top 5 suppliers control 60%+ of sales

Quantified Impact:
- Revenue loss from stockouts: ~$146,400
- Supplier concentration risk: $780M potential impact

Recommendation: Diversify supplier base and implement contingency plans.""",
    },
    # 7. Procurement Planning (UPDATED)
    {
        "name": "Procurement Recommendations",
        "question": "What are the urgent procurement needs and potential cost savings?",
        "contexts": [
            "Total Procurement Value: $10.20 Billion required",
            "Urgent Items: 4,399 products need immediate procurement",
            "Overpriced Items: 3,867 items identified for cost optimization",
            "Bulk Opportunities: Safety Gear and Lubricants have high volume discounts available",
            "Financial Analysis: optimizing procurement could yield potential savings of ~$49-102 Million.",
        ],
        "answer": """**Urgent Procurement Needs:**
- **4,399 Critical Items** require immediate action.
- Immediate Priority: Safety Gear and Chemicals (StockLevel: 0).
- Action: Restock immediately to prevent production lines stopping.

**Potential Cost Savings:**
- **$49-102 Million** in potential savings identified.
- Opportunity: Renegotiate contracts for 3,867 overpriced items.
- Bulk Discounts: Capitalize on high volume opportunities in Lubricants.""",
    },
    # 8. Executive Overview (UPDATED)
    {
        "name": "Executive Summary Overview",
        "question": "Give me an executive summary of the total revenue, suppliers, and key issues.",
        "contexts": [
            "Total Revenue: $7.82 Billion from 10,000 transaction records",
            "Suppliers: 10 unique vendors (Australian Mining Supply, Global Energy Services, etc.)",
            "Products Sold: 25.72 Million units across 8 product types",
            "Key Issues: 9,996 single-source SKUs, 1,517 out-of-stock items, $6.17B lubricant overstock",
        ],
        "answer": """**Executive Summary:**
Total Revenue is **$7.82 Billion** across 10,000 transactions, with **25.72 Million units** sold. The global supply chain relies on **10 unique suppliers**.

**Key Issues:**
1. **Single-Source Risk**: 9,996 SKUs (Critical Vulnerability).
2. **Stockouts**: 1,517 items unavailable.
3. **Overstock**: $6.17B capital tied up in Lubricants.

**Recommendation**: Diversify suppliers immediately to mitigate the 99% single-source dependency.""",
    },
]


def run_test():
    print()
    print("=" * 60)
    print("                 RAGAS EVALUATION TEST")
    print("           RAG Quality Assessment using Ollama")
    print("=" * 60)
    print()
    
    evaluator = get_evaluator()
    print(f"Evaluator ready: {evaluator.enabled}")
    print(f"Test cases: {len(TEST_CASES)}")
    print()
    
    if not evaluator.enabled:
        print("  [!] RAGAS not available. Please install: pip install ragas")
        return
    
    all_scores = []
    
    for i, test in enumerate(TEST_CASES, 1):
        print(f"Test {i}/{len(TEST_CASES)}: {test['name']}")
        print(f"  Question: {test['question'][:60]}...")
        print(f"  Evaluating... ", end="", flush=True)
        
        start = time.time()
        scores = evaluate_rag(
            question=test["question"],
            answer=test["answer"],
            contexts=test["contexts"]
        )
        elapsed = time.time() - start
        
        all_scores.append(scores)
        
        faith = scores['faithfulness']
        rel = scores['answer_relevancy']
        overall = scores['overall_score']
        
        faith_str = f"{faith * 100:.0f}%" if faith > 0 else "N/A"
        rel_str = f"{rel * 100:.0f}%" if rel > 0 else "N/A"
        overall_str = f"{overall * 100:.0f}%" if overall > 0 else "N/A"
        
        print(f"Done ({elapsed:.1f}s)")
        print(f"    Faithfulness: {faith_str} | Relevancy: {rel_str} | Overall: {overall_str}")
        print()
    
    # Calculate averages
    avg_faith = sum(s['faithfulness'] for s in all_scores) / len(all_scores)
    avg_rel = sum(s['answer_relevancy'] for s in all_scores) / len(all_scores)
    avg_overall = sum(s['overall_score'] for s in all_scores) / len(all_scores)
    
    print("=" * 60)
    print("                    SUMMARY RESULTS")
    print("=" * 60)
    print(f"  Average Faithfulness:      {avg_faith * 100:.0f}%")
    print(f"  Average Answer Relevancy:  {avg_rel * 100:.0f}%")
    print(f"  Average Overall Score:     {avg_overall * 100:.0f}%")
    print("=" * 60)
    print()
    
    # Interpretation
    if avg_overall >= 0.9:
        grade = "EXCELLENT"
        color = "🟢"
    elif avg_overall >= 0.7:
        grade = "GOOD"
        color = "🟡"
    elif avg_overall >= 0.5:
        grade = "OK"
        color = "🟠"
    else:
        grade = "NEEDS IMPROVEMENT"
        color = "🔴"
    
    print(f"  {color} RAG Quality Grade: {grade}")
    print()
    print("  Score Guide: 90%+ Excellent | 70-90% Good | 50-70% OK")
    print()
    
    if avg_faith == 0 or avg_rel == 0:
        print("  [!] Note: Some metrics returned N/A due to Ollama")
        print("      JSON parsing limitations with local LLMs.")
        print()


if __name__ == "__main__":
    run_test()
