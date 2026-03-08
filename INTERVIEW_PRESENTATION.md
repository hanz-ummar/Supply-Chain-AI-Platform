SUPPLY CHAIN INTELLIGENCE PLATFORM
Lead Data Scientist -- TASMU Interview Presentation Script

Last Updated: February 15, 2026
Status: Production Ready, 188+ Tests, 97 percent RAGAS Score, 100 percent DeepEval Pass Rate
Target Role: Lead Data Scientist -- TASMU Platform, Doha, Qatar


========================================
1. INTRODUCTION AND MY ROLE
========================================

I would like to walk through a project that demonstrates my approach to leading enterprise AI initiatives -- the Supply Chain Intelligence Platform.

I served as the AI Solution Architect and Technical Lead, leading a cross-functional team of data engineers, AI engineers, and DevOps specialists. My role went beyond technical architecture. I was responsible for coordinating stakeholders across finance, operations, and IT, establishing governance standards and model lifecycle practices, mentoring the team on production AI and MLOps best practices, and defining delivery plans while aligning resources to ensure timely execution.

This project showcases the same skill set required for TASMU -- advanced analytics, MLOps maturity, governance, and measurable business impact across a complex data ecosystem.


========================================
2. THE BUSINESS PROBLEM
========================================

In most enterprises, there is what I call the Information-Action Gap. Organizations have massive data in silos -- SAP, Oracle, spreadsheets -- but turning it into actionable intelligence is painfully slow.

In this case, analysts spent 4 to 5 days manually compiling reports to identify inventory risks. By the time the report landed on an executive desk, the data was stale.

Our goal was to move from descriptive analytics, which just tells you what happened, to agentic decision support, where the system recommends actions. We reduced that cycle from 5 days to under 3 minutes. That is a 98 percent reduction.

But speed alone is not enough. We also needed accuracy, auditability, and trust -- which is where the architecture gets interesting.


========================================
3. THE SOLUTION -- HYBRID AI ARCHITECTURE
========================================

Our core design principle is simple. We do not use LLMs for math -- we use them for reasoning.

LLMs can hallucinate numbers, and we cannot have supply chain decisions based on invented figures. So we built a Hybrid AI Architecture with two layers.

LAYER 1 -- MACHINE LEARNING (DETERMINISTIC)

We use Facebook Prophet for time-series demand forecasting with confidence intervals. We use SciPy Z-Score for anomaly detection in costs and defects at 95 percent confidence. And we use Pearson Coefficient for correlation analysis with statistical significance at p less than 0.05.

Everything produces mathematically verifiable ground truth. No probability, no guessing.

LAYER 2 -- THE REASONING LAYER (RAG)

The LLM receives those statistical results and interprets them into business insights. The critical rule is that the LLM can only reason about data that actually exists. It cannot invent numbers.

MULTI-AGENT ORCHESTRATION FRAMEWORK

To manage complexity, we designed 7 specialized agents.

The Forecast Agent handles demand prediction using Prophet time-series with 30-day trends. The Inventory Agent handles stock optimization with reorder points and safety stock calculations. The Supplier Agent handles vendor performance through quality scoring and lead time reliability. The Logistics Agent handles transportation with route costs and carrier efficiency. The Manufacturing Agent handles production quality with pass rates and defect analysis. The Risk Agent handles vulnerability detection, identifying single-source dependencies and stockout risk. The Procurement Agent handles purchase planning with urgency scoring and bulk opportunities.

These 7 agents run independently in parallel using a Fan-Out/Fan-In orchestration pattern. We use LlamaIndex for the RAG pipeline and LangGraph for multi-agent orchestration. Each agent analyzes its own domain for speed and fault tolerance -- if one agent fails, the other 6 still produce results, with automatic retry logic. After all 7 complete, a Summary Agent synthesizes their findings into a unified executive narrative, connecting insights across domains. For example, if the Forecast Agent detects a demand spike and the Inventory Agent flags low stock on the same product category, the Summary Agent connects these into a prioritized action alert.

TECHNICAL STACK

For vector search, we use Qdrant. For the LLM, we use Ollama running Llama 3.1 locally. The database is PostgreSQL with an incremental sync pipeline to the vector store. Everything is containerized with Docker for cloud-agnostic deployment across AWS or Azure.

Critically, Ollama runs locally. No data ever leaves our infrastructure. This was non-negotiable for sensitive supply chain data.

CI/CD AND MLOPS PIPELINE

We implemented a full CI/CD pipeline using GitHub Actions to ensure production reliability.

For automated testing, we run 188 plus tests using pytest covering schema validation, unit tests, integration tests, and end-to-end workflow tests. For model evaluation, we run RAGAS and DeepEval on every deployment to check faithfulness scoring. For container builds, we use Docker with docker-compose for reproducible environments. For deployment validation, we run end-to-end smoke tests against live services.

Every code change triggers automated testing, RAGAS evaluation, and DeepEval safety checks before it reaches production. If faithfulness drops below 90 percent, the pipeline blocks deployment.


========================================
4. GOVERNANCE AND TRUST FRAMEWORK
========================================

In enterprise environments, the system must be auditable. We architected a 4-layer Ground Truth Verification system.

Layer 1 is Deterministic Math. We calculate metrics first using standard libraries like Pandas and SciPy.

Layer 2 is Master Data Injection. We inject those calculations as facts into the AI prompts. The AI sees something like "Revenue is 19.47 billion dollars" as a hard constraint.

Layer 3 is Iron Rules. We use system prompts that prevent the LLM from attempting arithmetic.

Layer 4 is Automated Auditing. We use RAGAS to verify faithfulness and DeepEval for safety testing.

MODEL MONITORING AND DRIFT DETECTION

We monitor faithfulness drift through RAGAS scoring on every deployment with a threshold of 90 percent minimum. We track response latency with a service level objective of full analysis under 3 minutes. We monitor embedding throughput through incremental sync tracking at 38,000 embeddings per second. We check safety drift through DeepEval with 17 automated safety tests covering hallucination, toxicity, and bias -- all must pass before deployment. The architecture also supports A/B model testing, allowing us to swap Llama 3.1 8B for larger models and compare faithfulness versus latency trade-offs through our RAGAS pipeline.

Drift management is built into the lifecycle, not treated as post-production firefighting. We track service level objectives and trigger alerts when metrics degrade.

SECURITY -- DARC FRAMEWORK

We use the DARC Framework. D is for Discover, where Langfuse handles logging for traceability. A is for Access, where we enforce Role-Based Access Control. C is for Control, where human-in-the-loop approvals are required. R is for Report, where we maintain complete audit trails.

TRUST METRICS

Our RAGAS Score is 97 percent, which is rated Excellent. Faithfulness is at 95 percent and Answer Relevancy is at 98 percent. DeepEval runs 17 automated safety tests covering hallucination detection, toxicity, bias, regression safety, and data grounding -- all 17 pass with a 100 percent pass rate. Math accuracy is at 100 percent, verified through Golden Dataset ground truth tests.


========================================
5. AI ASSISTANT AND MCP INTEGRATION
========================================

Beyond reports, we democratized access with an AI Assistant. But here is where we innovated -- we implemented the Model Context Protocol, or MCP.

This allows Claude Desktop to connect directly to our backend. Executives can query supply chain data directly from their AI assistant without even opening the dashboard. They just ask something like "Show me single-source suppliers" and Claude securely queries our local database.

This future-proofs the application. As new AI assistants emerge, our data is ready to plug into them via MCP without rewriting code. It turns our platform into an intelligent API for the entire organization.


========================================
6. BUSINESS OUTCOMES
========================================

Let me show you the impact, because this is what matters to stakeholders.

OPERATIONAL VELOCITY

We reduced the analysis cycle from 5 days to 3 minutes. That is a 98 percent reduction. We shifted the analytics team from being data hunters to strategic decision-makers. The data pipeline processes 38,000 embeddings per second for vector indexing, and the complete AI analysis across all 7 agents completes in under 3 minutes.

FINANCIAL PRECISION -- WHY THE CFO CARES

On cash flow, we identified 4.70 billion dollars in dormant overstock. That is not just inventory -- it is trapped cash that we can liberate to improve working capital.

On cost avoidance, we mapped 49 to 102 million dollars in bulk consolidation savings.

On leakage control, we flagged 781 anomalous shipments, which represented 3 percent of logistics spend, for immediate audit.

RISK RESILIENCE

We isolated 24,996 single-source SKUs, which are critical failure points, triggering a supplier diversification strategy.

We pre-flagged 3,843 out-of-stock items before they impacted production.

We discovered that the top 5 suppliers controlled over 60 percent of our flow, triggering an immediate diversification strategy.

TRUST METRICS

Faithfulness is at 97 percent and math accuracy is at 100 percent. This gives stakeholders the confidence to actually act on the recommendations.


========================================
7. KEY LEARNINGS AND ADAPTABILITY
========================================

Two key learnings shaped this journey.

LEARNING 1 -- HALLUCINATION MANAGEMENT

Early on, the LLM invented numbers. That failure led us to the hybrid architecture -- separating math from reasoning -- which became our most robust design pattern.

LEARNING 2 -- STAKEHOLDER ALIGNMENT

Finance wanted ROI, Operations wanted speed. We solved this by creating stakeholder-specific dashboards that speak each audience's language.

LEARNING 3 -- MLOPS MATURITY

I have also built a Predictive Risk platform using XGBoost with full MLflow experiment tracking -- model versioning, hyperparameter logging, and performance comparison across runs. I also integrated Evidently AI for data drift detection and SHAP for model explainability. That MLOps discipline carries directly into this platform via Langfuse for LLM observability.

TRANSFERABILITY TO TASMU

While this was built for supply chain, the architecture is directly transferable to TASMU smart city use cases.

Our anomaly detection using Z-score plus LLM reasoning can monitor IoT sensor streams and detect infrastructure anomalies in real-time.

Our multi-agent orchestration with 7 parallel agents and Fan-Out/Fan-In synthesis can power a city-level intelligence system where agents monitor traffic, utilities, and public services.

Our predictive forecasting using Prophet can handle demand forecasting for urban services and energy consumption patterns.

Our data governance using DARC, RAGAS, and audit trails maps directly to citizen data compliance and smart city regulatory requirements.

Our incremental data processing from PostgreSQL to Qdrant sync can handle continuous IoT data ingestion, only embedding new sensor readings.

Our real-time alerting with anomaly thresholds can support infrastructure failure prediction and utility outage detection.

The same hybrid AI pattern -- deterministic math for ground truth, LLMs for reasoning -- applies perfectly to smart city analytics where you need trust and auditability at scale.


========================================
8. CLOSING
========================================

This project demonstrates that production AI requires more than accurate models. You need governance, trust frameworks, and measurable business impact.

AZURE MIGRATION READINESS

The platform is cloud-agnostic by design, currently containerized with Docker. For TASMU, I would architect the migration as follows.

PostgreSQL would move to Azure Synapse Analytics for enterprise data warehousing at scale. Our batch embedding pipeline would move to Azure Stream Analytics for real-time IoT data ingestion. Docker volumes would move to Azure Data Lake for distributed storage for big data workloads. Ollama running locally would move to Azure ML with MLflow for model lifecycle management and experiment tracking. Our GitHub Actions CI/CD would move to Azure DevOps Pipelines for enterprise CI/CD integration.

The modular architecture means this is a configuration migration, not a rewrite.

WHAT I BRING

As a Lead Data Scientist, I bring the technical depth to architect hybrid AI systems with production-grade MLOps. I bring the leadership experience to coordinate cross-functional teams and mentor data scientists. I bring the business acumen to ensure AI delivers measurable ROI, not just technical metrics. And I bring the governance mindset to build systems that stakeholders actually trust.


========================================
DASHBOARD TAB-BY-TAB ANALYSIS
========================================

If they ask you to walk through the dashboard, here is how each tab works and what the AI does behind the scenes.

TAB 1 -- SUMMARY (EXECUTIVE DASHBOARD)

This is the C-Suite health check of the entire supply chain. It shows a composite health score gauge from 0 to 100 reflecting resilience, quick stats covering revenue, products, suppliers, and defect rate, the top 3 critical alerts, top 10 priority actions with next steps, an AI-generated executive narrative telling the story of the data, and a professional PDF export capability.

The Summary Agent acts as a synthesizer. It reads reports from all 7 other agents, writes a cohesive narrative connecting domains, and prioritizes findings by business impact.

TAB 2 -- FORECAST (DEMAND PREDICTION)

This is owned by the Sales and Operations Planning Manager. It shows KPIs like revenue, units sold, product types, and segments. Charts show revenue by product type and by segment. Tables list top-selling SKUs. The AI provides trend interpretation and contextualization, explaining whether trends are increasing, decreasing, or seasonal.

TAB 3 -- INVENTORY (STOCK OPTIMIZATION)

This is owned by the Inventory Manager and CFO. It shows inventory value, lead time, and counts of low stock and overstock items. Charts show stock status distribution. Tables show low stock alerts and reorder recommendations.

The AI acts as a capital auditor, finding lazy capital where stock exceeds 3 months of demand. It also acts as a stockout preventer, calculating reorder points using the formula: lead time multiplied by daily usage plus safety stock.

TAB 4 -- SUPPLIER (VENDOR PERFORMANCE)

This is owned by the Procurement Director. It shows supplier count, lead time, and quality issues. A scorecard ranks suppliers by lead time, defect rate, and quality score. Risk alerts flag suppliers with defect rates above 2 percent. Statistical insights show correlation analysis.

The AI acts as a dependency detective, running Pearson correlations like price versus defect rate. It also acts as a performance ranker, creating reliability scores per vendor.

TAB 5 -- LOGISTICS (SHIPPING AND ROUTES)

This is owned by the Logistics Manager. It shows shipping costs, ship time, and carrier count. Charts show costs by mode and by carrier. Anomaly detection uses a red, yellow, green status system.

The AI acts as an anomaly hunter, using Z-scores to flag cost outliers. It also acts as a route optimizer, recommending carrier switches.

TAB 6 -- MANUFACTURING (QUALITY CONTROL)

This is owned by the Plant Manager and Quality Assurance team. It shows production volume, costs, pass rate, and anomalies. Charts show inspection results and pass rate by product. Tables list high defect items.

The AI acts as a quality watchdog, performing root cause analysis when pass rate drops below 95 percent. It also acts as a cost efficiency expert, calculating cost per defect-free unit.

TAB 7 -- RISK (VULNERABILITY ASSESSMENT)

This is owned by the Chief Risk Officer. It shows single source items, out of stock items, and high risk items. Risk lists separate items into high priority and medium priority. Charts show supplier concentration.

The AI acts as a single point of failure hunter, detecting critical dependencies. It also acts as a hypothetical simulator, answering questions like "What if Supplier X fails?"

TAB 8 -- PROCUREMENT (PURCHASING PLANNING)

This is owned by the Purchasing Manager. It shows procurement value, order quantity, and urgent items. Tables show urgent needs and recommended orders.

The AI acts as a deal spotter, identifying bulk tier opportunities. It also acts as an urgency triage system, ranking items by days until stockout.


========================================
TEAM COMPOSITION
========================================

Question: How many people worked on this, and what was your role?

The team size was 3 to 5 people, lean and cross-functional.

My role was Solution Architect and Technical Lead. My responsibilities included problem framing, where I defined success KPIs and value hypotheses. Architecture, where I designed the hybrid AI and multi-agent system. Governance, where I defined security, compliance, and deployment standards. MLOps, where I established CI/CD pipelines, model monitoring, and drift detection. Mentoring, where I guided data scientists on production AI best practices. And quality, where I reviewed implementations for production readiness.

The team structure included a Data Engineer responsible for ERP integration, pipelines, and data quality. A Data Scientist responsible for forecasting, anomaly detection, and models. An AI and GenAI Engineer responsible for RAG pipelines, agent orchestration, and LLM integration. And a Platform and DevOps Engineer responsible for containerization and cloud deployment.


========================================
TECHNICAL Q AND A
========================================

QUESTION: Why multi-agent instead of monolithic?

Supply chain decisions are inherently multi-dimensional and domain-specific.

The monolithic approach has problems. It is hard to scale, difficult to debug, and risky from a governance perspective.

The multi-agent approach offers parallel processing for speed, clear accountability per domain, easier validation and testing, and the ability to evolve or replace individual agents without impacting the whole system.


QUESTION: How did you build stakeholder trust?

Trust was built deliberately, not assumed.

We used deterministic numbers from traditional algorithms, not LLM-generated figures. Every recommendation traces to a specific metric for traceability. We used human-in-the-loop where AI recommends and humans decide. And we ran pilot validation comparing AI versus manual analyst reports.


QUESTION: What were the biggest production challenges?

Data consistency was solved through schema validation at ingestion using Pydantic models. LLM latency was addressed through containerized services for predictable performance. Governance was handled through centralized logging and audit trails with Langfuse. And model drift was addressed through automated RAGAS scoring with service level objective thresholds.

Production readiness required more effort than modeling, but that is where enterprise value is created.


QUESTION: How do you handle model drift?

For classical ML, we use statistical distribution shift detection, forecast error trend monitoring, anomaly detection frequency tracking, and Evidently AI for data and target drift in my Predictive Risk project.

For GenAI and LLMs, we use RAGAS faithfulness scoring on every deployment with a minimum threshold of 90 percent. We run DeepEval with 17 automated safety checks for hallucination, toxicity, and bias -- all must pass before deployment. We monitor response stability via Langfuse tracing. The architecture supports A/B testing across model configurations, allowing comparison of 8 billion parameter models against larger models for faithfulness versus latency trade-offs.

Drift management is built into the CI/CD lifecycle -- automated, continuous, and gated.


QUESTION: How would you scale for multiple business units?

The architecture was designed for horizontal scalability.

Each business unit gets its own data sources and its own agent configurations, but shares core services like embeddings, orchestration, and governance.

You onboard new units by configuration, not by rebuilding logic. Centralized governance, decentralized execution.


QUESTION: How would you adapt this for TASMU IoT use cases?

The architecture is domain-agnostic. Here is the mapping.

Our PostgreSQL data store maps to Azure Synapse for IoT sensor data. Our batch embedding pipeline maps to Azure Stream Analytics for real-time event streams. Our Z-score anomaly detection maps to infrastructure anomaly monitoring for power, water, and traffic. Our multi-agent orchestration maps to city-level agents for transport, utilities, and public safety. Our DARC governance maps to citizen data privacy and regulatory compliance. Our incremental sync that processes only new rows maps to continuous IoT ingestion that processes only new sensor readings.

The core principle is universal. Deterministic analytics for ground truth, AI for reasoning. It works for supply chains, smart cities, or any domain where decisions must be trusted and auditable.


QUESTION: What is your MLOps experience?

For MLflow, I used it in my Predictive Risk Platform for experiment tracking, model versioning, and hyperparameter logging. For Langfuse, I used it in this Supply Chain Platform for LLM observability, trace logging, and cost tracking. For RAGAS, I used it for faithfulness evaluation and answer relevancy scoring. For DeepEval, I used it for hallucination, toxicity, and bias detection. For Evidently AI, I used it in the Predictive Risk Platform for data drift detection and model performance monitoring. For SHAP, I used it for feature importance and model explainability. For GitHub Actions, I used it across both projects for automated CI/CD pipelines and deployment gates. For Docker, I used it across both projects for reproducible environments and container orchestration.

I have managed the full ML lifecycle, from experiment tracking through production monitoring, across both classical ML and GenAI systems.


QUESTION: What would you improve if rebuilt today?

I would add adaptive orchestration for dynamic agent invocation based on context. I would add feedback-driven learning for systematic prompt refinement from user feedback. I would add cost-aware inference for dynamic model selection based on complexity. And I would integrate Azure services, using Synapse for data, Stream Analytics for real-time IoT, and HDInsight for Spark workloads.

The core principles remain. Hybrid AI, deterministic ground truth, governance by design.


QUESTION: Why Facebook Prophet for forecasting?

Prophet is production-proven. It is the same library Facebook uses at scale. It has auto-seasonality detection that catches daily, weekly, and yearly patterns. And it provides confidence intervals with upper and lower bounds for inventory planning.

We considered ARIMA, but Prophet gave better results with less tuning.


QUESTION: How does Z-score anomaly detection work?

The formula is Z equals the value minus the mean, divided by the standard deviation.

We use a threshold of plus or minus 2 standard deviations, which gives us 95 percent confidence.

For example, if the average shipping cost is 100 dollars with a standard deviation of 20 dollars, and a shipment comes in at 180 dollars, the Z-score is 180 minus 100 divided by 20, which equals 4.0. That gets flagged as an anomaly.

We applied this to shipping costs, where we found 781 anomalies. To defect rates, where we found 1,098 anomalies. And to lead times, where we caught unusual delays.

It is mathematically defensible, not arbitrary thresholds.


QUESTION: How does Pearson correlation help?

We found a positive 0.85 correlation between defect rate and lead time, meaning longer lead times lead to more defects. A negative 0.72 correlation between order volume and unit cost, meaning bulk orders get better pricing. And a positive 0.65 correlation between stock level and revenue, meaning higher stock supports more sales.

This converts raw data into actionable insights. Not just what is happening, but what is driving it.


QUESTION: How does ML integrate with LLM?

It is a one-way integration.

First, the ML layer calculates metrics. Then those results become master data in the prompt. The LLM sees something like: Total Revenue is 19.47 billion dollars, shipping anomalies are 781, and the correlation between defect rate and lead time is 0.85. The LLM interprets this data but cannot recalculate it.

This is how we eliminate hallucination.


QUESTION: Why not ChatGPT or a managed LLM?

Data sovereignty, compliance, and auditability. No sensitive data leaves the environment.


QUESTION: How do you prevent over-recommendation?

We limit recommendations and enforce human approval. The system prioritizes and explains. It does not auto-execute.


QUESTION: How do you explain this to non-technical executives?

It is an AI co-pilot for supply chain leaders. It highlights risks, quantifies impact, and recommends actions in minutes instead of days.


QUESTION: How does this reflect your leadership style?

I focus on building trustworthy systems, enabling teams, and ensuring AI delivers measurable business outcomes, not just technical success.


QUESTION: How would you handle TASMU scale?

The platform already processes over 25,000 records with incremental sync. For TASMU scale, I would leverage Azure Synapse for distributed processing, Stream Analytics for real-time IoT feeds, and HDInsight for Spark-based batch workloads. The modular design means scaling is an infrastructure decision, not an architecture rewrite.


========================================

Prepared for Lead Data Scientist Interview
TASMU Platform
Supply Chain Intelligence Platform
