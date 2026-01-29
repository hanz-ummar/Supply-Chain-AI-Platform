Streamlit Dashboard - Tab-by-Tab Analysis Breakdown

This document provides a detailed breakdown of each analysis tab in the Supply Chain Intelligence Platform, outlining exactly what is displayed, its strategic purpose, and the underlying analysis methods.

--------------------------------------------------------------------------------

1. Summary Tab (Executive Dashboard)
Purpose: Provide the C-Suite with an immediate, high-level "Health Check" of the entire supply chain, highlighting critical risks and required actions without needing to dig into data.

What is Displayed:
- Health Score Gauge (0-100): A composite score reflecting overall supply chain resilience.
- Quick Stats: Total Revenue, Products Count, Total Suppliers, Average Defect Rate.
- Critical Alerts: Top 3 most urgent issues (e.g., "Only 45% of products in stock," "Supplier X has 2.29% defect rate").
- Analysis Overview: Status icons showing which agents have completed their deep-dive analysis.
- Top Insights & Priority Actions: The top 10 most impactful findings and recommended next steps across all domains.
- Executive Narrative: An AI-generated written report synthesizing the "story" of the data.
- Export Report: Button to generate a professional PDF report.

AI Analysis Role (Summary Agent):
- Synthesizer: It acts as a "Chief of Staff," reading the detailed reports from the 7 other agents.
- Narrative Generator: It uses the LLM to write a cohesive story, connecting dots between domains (e.g., "The high defect rate in manufacturing is caused by the new supplier identified in the procurement tab").
- Prioritizer: It forces the LLM to rank findings by "Business Impact," ensuring the CEO sees the $1M risk before the $1k risk.

--------------------------------------------------------------------------------

2. Forecast Tab (Demand Prediction)
Purpose: Predict future demand to prevent stockouts and overstocking.
Owner: Sales & Operations Planning (S&OP) Manager.

What is Displayed:
- KPIs: Total Revenue, Units Sold, Count of Product Types & Customer Segments.
- Charts: Revenue by Product Type (Bar Chart), Revenue by Customer Segment (Pie Chart).
- Top Sellers: Table of top-performing SKUs.
- AI Analysis: Textual explanation of demand trends (increasing/decreasing/seasonal).

AI Analysis Role (Forecast Agent):
- Trend Interpreter: While Prophet does the math, the Agent explains it. It looks at the curve and says, "Demand is trending up 15% month-over-month, suggesting we should increase early raw material orders."
- Contextualizer: It checks if the forecasted growth matches historical seasonality (e.g., "This Q4 spike is consistent with last year's holiday season").

--------------------------------------------------------------------------------

3. Inventory Tab (Stock Optimization)
Purpose: Balance capital efficiency (not holding too much stock) with operational continuity (not running out).
Owner: Inventory Manager / CFO.

What is Displayed:
- KPIs: Total Inventory Value (Cash tied up), Avg Lead Time, Counts of Low Stock & Overstock items.
- Charts: Stock Status Distribution (In Stock vs Low Stock vs Out of Stock).
- Tables: Low Stock Alerts (items below reorder point), Reorder Recommendations (specific items to buy now).
- AI Analysis: Strategic advice on reorder points and safety stock calculations.

AI Analysis Role (Inventory Agent):
- Capital Auditor: It looks for "Lazy Capital." It identifies items where Stock > (Demand * 3 months) and flags them as "Overstock worth $X Liquidate immediately."
- Stockout Preventer: It calculates Reorder Point = (Lead Time * Daily Usage) + Safety Stock. If Current Stock < Reorder Point, it screams "Buy Now."

--------------------------------------------------------------------------------

4. Supplier Tab (Vendor Performance)
Purpose: Evaluate and rank suppliers to improve quality and reduce risk.
Owner: Procurement Director.

What is Displayed:
- KPIs: Total Suppliers, Avg Lead Time, Count of Quality Issues.
- Charts: Top Suppliers by Volume (Bar Chart).
- Scorecard: Table ranking suppliers by Lead Time, Defect Rate, and Quality Score.
- Risk Alerts: Specific suppliers with high defect rates (>2%).
- Statistical Insights: Correlation text (e.g., "Longer lead times correlate with higher defect rates").

AI Analysis Role (Supplier Agent):
- Dependency Detective: It runs Pearson Correlation. If it sees Correlation(Price, Defect_Rate) = -0.8, the Agent concludes: "Buying cheaper parts is statistically causing our quality failures."
- Performance Ranker: It assigns a "Reliability Score" to every vendor based on their history of on-time delivery and defect-free shipments.

--------------------------------------------------------------------------------

5. Logistics Tab (Shipping & Routes)
Purpose: Reduce shipping costs and identify inefficient transport routes.
Owner: Logistics Manager.

What is Displayed:
- KPIs: Total Shipping Costs, Avg Ship Time, Carrier Count.
- Charts: Costs by Mode (Air, Rail, Road, Sea), Avg Cost by Carrier.
- Slowest Routes: Alerts for routes taking statistically longer than normal.
- Anomaly Detection: "Red/Yellow/Green" status for Shipping Costs and Ship Times (identifying outliers).

AI Analysis Role (Logistics Agent):
- Anomaly Hunter: It uses Z-Scores. If a shipment costs $5,000 when the average is $2,000, the Agent flags it: "Anomalous cost detected (Z=3.1). Investigate carrier 'FastShip' for surcharges."
- Route Optimizer: It compares Avg(Time) per route and suggests switching carriers for specific lanes (e.g., "Switching to Rail for the Chicago route would save 20%").

--------------------------------------------------------------------------------

6. Manufacturing Tab (Quality Control)
Purpose: Monitor production potential and identify quality drifts.
Owner: Plant Manager / Quality Assurance.

What is Displayed:
- KPIs: Total Production Volume, Mfg Costs, Overall Pass Rate, Count of Quality Anomalies.
- Charts: Inspection Results (Pass vs Fail), Pass Rate by Product Type.
- High Defect Items: Table of specific SKUs with high failure rates.
- Anomaly Detection: Statistical flags for unusual defect spikes.

AI Analysis Role (Manufacturing Agent):
- Quality Watchdog: It monitors the "Pass Rate." If the pass rate drops below 95%, the Agent simulates a "Root Cause Analysis" by checking if the defects correlate with a specific raw material batch or supplier.
- Cost Efficiency Expert: It calculates "Cost Per Defect-Free Unit" to find the true cost of quality failures.

--------------------------------------------------------------------------------

7. Risk Tab (Vulnerability Assessment)
Purpose: Proactively identify "Kill Chain" risks that could stop production.
Owner: Chief Risk Officer / Supply Chain Director.

What is Displayed:
- KPIs: Count of Single Source Items (Critical Risk), Out of Stock count, High Stockout Risk count.
- Risk Lists: High Priority (Risks needing immediate mitigation), Medium Priority (Risks to monitor).
- Charts: Supplier Concentration (e.g., "Top 5 suppliers control 60% of volume").

AI Analysis Role (Risk Agent):
- Single Point of Failure (SPOF) Hunter: It scans the Bill of Materials. If a critical component has only one supplier, the Agent flags it as a "Critical Strategic Risk."
- Hypothetical Simulator: It asks: "What if 'Global Energy Services' goes bankrupt?" The Agent calculates how many products would stop production (Downstream Impact Analysis).

--------------------------------------------------------------------------------

8. Procurement Tab (Purchasing Planning)
Purpose: Optimize buying decisions and leverage bulk discounts.
Owner: Purchasing Manager.

What is Displayed:
- KPIs: Total Procurement Value, Avg Order Qty, Count of Urgent Items.
- Urgent Needs: Table of items needed immediately to prevent stockouts.
- Recommended Orders: AI-generated plan for what to buy, from whom, and in what quantity.

AI Analysis Role (Procurement Agent):
- Deal Spotter: It scans for simple math wins. "We order 900 units/month. If we order 1000/month, we hit the bulk tier. Recommendation: Consolidate orders."
- Urgency Triage: It ranks purchase orders by "Days Until Stockout," ensuring the team buys the critical fires first, not just the easiest items.
