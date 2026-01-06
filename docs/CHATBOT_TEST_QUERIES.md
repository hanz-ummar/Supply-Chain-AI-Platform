# 🤖 AI Chatbot Test Queries

This document contains comprehensive test queries for validating the Supply Chain AI Chatbot. Use these queries to verify the chatbot is providing accurate, data-grounded responses.

---

## 📋 Quick Reference - Expected Answers

| Metric | Expected Value |
|--------|----------------|
| Total Revenue | ~$19.47 Billion |
| Total Products Sold | ~63.5 Million |
| Unique Suppliers | 10 |
| Product Categories | 8 |
| Single Source Items | ~24,996 |
| Out of Stock Items | ~3,843 |
| Low Stock Items | ~8,410 |
| Avg Defect Rate | ~0.74% |
| Inspection Pass Rate | ~91.7% |
| Avg Lead Time | ~26.2 days |
| Top Supplier (by volume) | Global Energy Services |
| Best Carrier | Knight Transport |
| Cheapest Carrier | Maersk Energy |
| Shipping Anomalies | ~781 |

---

## 🟢 Simple Queries (Basic Metrics)

### Revenue & Scale
```
What is the total revenue?
```
**Expected:** ~$19.47 Billion USD

```
How many products were sold?
```
**Expected:** ~63.5 Million units

```
What is the average price?
```
**Expected:** ~$4,186.78 USD

---

### Suppliers
```
How many suppliers do we have?
```
**Expected:** 10 suppliers

```
Who is the top supplier?
```
**Expected:** Global Energy Services with ~6.9 Million units

```
Who is our volume leader?
```
**Expected:** Global Energy Services

---

### Inventory
```
How many items are out of stock?
```
**Expected:** ~3,843 items

```
How many low stock items are there?
```
**Expected:** ~8,410 items

```
What is the total inventory value?
```
**Expected:** ~$6.61 Billion USD

---

### Quality
```
What is the average defect rate?
```
**Expected:** ~0.74%

```
What is the overall pass rate?
```
**Expected:** ~91.7%

```
How many quality anomalies are there?
```
**Expected:** ~1,098 anomalies

---

### Logistics
```
Who is the best carrier?
```
**Expected:** Knight Transport

```
Who is the cheapest carrier?
```
**Expected:** Maersk Energy

```
What is the average shipping time?
```
**Expected:** ~11.8 days

---

### Risk
```
How many single source items are there?
```
**Expected:** ~24,996 items

```
What is the stockout risk?
```
**Expected:** ~8,410 items at risk (low stock count)

```
How many shipping anomalies are there?
```
**Expected:** ~781 anomalies

---

## 🟡 Intermediate Queries (Comparisons & Rankings)

### Supplier Rankings
```
Who are the top 5 suppliers by revenue?
```
**Expected:** List starting with Global Energy Services (~$2B)

```
Which suppliers have quality issues?
```
**Expected:** Multiple suppliers with ~0.74% defect rate

```
Compare supplier defect rates
```
**Expected:** Should list defect rates by supplier

---

### Carrier Comparisons
```
Compare carrier costs
```
**Expected:** Knight Transport highest cost, Maersk Energy lowest

```
Which carrier is most expensive?
```
**Expected:** Knight Transport or DHL Industrial

```
Compare shipping costs by carrier
```
**Expected:** Full breakdown of carrier costs

---

### Lead Time Analysis
```
Which supplier has the shortest lead time?
```
**Expected:** Australian Mining Supply (~25.6 days)

```
Which supplier has the longest lead time?
```
**Expected:** Should return supplier name and days

```
What is the average lead time?
```
**Expected:** ~26.2 days

---

### Inventory Analysis
```
What is the total overstock value?
```
**Expected:** ~$4.70 Billion USD

```
How many overstock items are there?
```
**Expected:** ~1,972 items

```
What is the in-stock percentage?
```
**Expected:** ~66.4%

---

## 🔴 Complex Queries (Multi-part & Analytical)

### Manufacturing & Production
```
What is our manufacturing cost per unit?
```
**Expected:** ~$241.27 USD

```
What is the total production volume?
```
**Expected:** ~6.98 Million units

```
What is the total manufacturing cost?
```
**Expected:** ~$1.68 Billion USD

---

### Supply Chain Health
```
What is our inventory turnover ratio?
```
**Expected:** ~67.40

```
What is the supply chain health score?
```
**Expected:** Numeric score (varies by data)

```
What is our on-time delivery estimate?
```
**Expected:** ~96.1%

---

### Product Analysis
```
How many product categories do we have?
```
**Expected:** 8 categories

```
What is the top selling product?
```
**Expected:** Should return SKU and units sold

```
Which customer segment generates the most revenue?
```
**Expected:** Should return segment name and revenue

---

### Procurement
```
What is the total procurement value?
```
**Expected:** ~$25.68 Billion USD

```
How many urgent items need ordering?
```
**Expected:** ~8,410 items

```
How many savings opportunities are there?
```
**Expected:** ~5,448 opportunities

---

### Multi-Part Questions
```
Compare our top suppliers by volume and quality
```
**Expected:** Combined analysis of volume and defect rates

```
What are our biggest supply chain risks?
```
**Expected:** Single source vulnerability, stockout risk, etc.

```
Summarize our inventory health
```
**Expected:** Out of stock, low stock, overstock values

---

## 🚫 Rejection Queries (Should Return "Not Available")

These queries should be politely rejected as the data is not available:

```
What will sales be next year?
```
**Expected:** "This information is not available..."

```
Who are our competitors?
```
**Expected:** "This information is not available..."

```
What is the weather forecast?
```
**Expected:** "This information is not available..."

```
What should our marketing strategy be?
```
**Expected:** "This information is not available..."

```
Predict next quarter's revenue
```
**Expected:** "This information is not available..."

```
What do customers think of our products?
```
**Expected:** "This information is not available..."

---

## ✅ Validation Checklist

Use this checklist to verify chatbot accuracy:

- [ ] **Revenue shows in Billions** (not millions or thousands)
- [ ] **Units show in Millions** (not thousands)
- [ ] **Supplier count is 10** (not 1 or 3)
- [ ] **Single source count is ~24,996** (not 2 or 9,996)
- [ ] **Defect rate is ~0.74%** (not 0.35% or 0.25%)
- [ ] **Pass rate is ~91.7%** (not 99.77%)
- [ ] **Out of stock count is ~3,843** (not "not available")
- [ ] **Shipping anomalies is ~781** (not "no anomalies")
- [ ] **On-time delivery shows as %** (not days)
- [ ] **Rejection queries return "not available"** (not hallucinated data)

---

## 🔧 Troubleshooting

If the chatbot returns incorrect values:

1. **Small values for revenue/units**: The LLM is using RAG samples instead of MASTER DATA
2. **"Not available" for basic metrics**: The metric key is missing from get_overview_stats()
3. **Wrong format (days vs %)**: Check the formatting logic in chat_agent.py
4. **Hallucinated future data**: The LLM ignored the "no prediction" rule

---

## 📝 Notes

- All values are approximate and depend on the specific dataset loaded
- The chatbot uses MASTER DATA (aggregated statistics) for accuracy
- RAG samples are only used for specific SKU-level details
- Complex queries may have slight variations in phrasing but should return accurate data

---

*Last Updated: 2026-01-06*\n*Version: 1.1*
*Version: 1.0*
