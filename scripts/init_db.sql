-- ============================================
-- Supply Chain Database Initialization
-- Run this in Docker PostgreSQL to create the table
-- ============================================

CREATE TABLE IF NOT EXISTS supply_chain_data (
    id SERIAL PRIMARY KEY,
    sku VARCHAR(50),
    product_type VARCHAR(100),
    supplier VARCHAR(200),
    supplier_country VARCHAR(100),
    carrier VARCHAR(200),
    transport_mode VARCHAR(50),
    route VARCHAR(200),
    unit_price DECIMAL(12,2),
    quantity INTEGER,
    stock_level INTEGER,
    reorder_point INTEGER,
    lead_time_days INTEGER,
    defect_rate DECIMAL(5,4),
    shipping_cost DECIMAL(10,2),
    shipping_time_days INTEGER,
    manufacturing_cost DECIMAL(12,2),
    customer_segment VARCHAR(100),
    order_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create index for faster queries
CREATE INDEX IF NOT EXISTS idx_supply_chain_sku ON supply_chain_data(sku);
CREATE INDEX IF NOT EXISTS idx_supply_chain_supplier ON supply_chain_data(supplier);
CREATE INDEX IF NOT EXISTS idx_supply_chain_product_type ON supply_chain_data(product_type);

-- Grant permissions
GRANT ALL PRIVILEGES ON TABLE supply_chain_data TO postgres;
GRANT USAGE, SELECT ON SEQUENCE supply_chain_data_id_seq TO postgres;

-- ============================================
-- AI Feedback Table for RLHF Lite
-- Stores user feedback on AI chat responses
-- ============================================

CREATE TABLE IF NOT EXISTS ai_feedback (
    id SERIAL PRIMARY KEY,
    
    -- The conversation
    user_question TEXT NOT NULL,
    ai_response TEXT NOT NULL,
    
    -- Feedback
    feedback_type VARCHAR(10) NOT NULL CHECK (feedback_type IN ('positive', 'negative')),
    
    -- Context
    user_role VARCHAR(50),
    session_id VARCHAR(100),
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create index for faster feedback analysis
CREATE INDEX IF NOT EXISTS idx_ai_feedback_type ON ai_feedback(feedback_type);
CREATE INDEX IF NOT EXISTS idx_ai_feedback_created ON ai_feedback(created_at);

-- Grant permissions
GRANT ALL PRIVILEGES ON TABLE ai_feedback TO postgres;
GRANT USAGE, SELECT ON SEQUENCE ai_feedback_id_seq TO postgres;
