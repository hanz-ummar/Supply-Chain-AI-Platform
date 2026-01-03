"""
Supply Chain AI Platform - PostgreSQL Data Source
==================================================
Fetches data from PostgreSQL database instead of CSV files.
"""

import pandas as pd
from sqlalchemy import create_engine, text
from typing import Optional

from src.config import settings
from src.utils.helpers import logger


class PostgresDataSource:
    """
    PostgreSQL data source for the Supply Chain AI Platform.
    Fetches data directly from the database instead of CSV uploads.
    """
    
    def __init__(self):
        """Initialize the PostgreSQL connection."""
        self.connection_string = settings.postgres.connection_string
        self.table_name = settings.postgres.table
        self.engine = None
        self._connect()
    
    def _connect(self):
        """Establish database connection."""
        try:
            self.engine = create_engine(self.connection_string)
            # Test connection
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info(f"✓ Connected to PostgreSQL: {settings.postgres.db}")
        except Exception as e:
            logger.error(f"Failed to connect to PostgreSQL: {e}")
            raise
    
    def get_row_count(self) -> int:
        """Get total number of rows in the table."""
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(f"SELECT COUNT(*) FROM {self.table_name}"))
                count = result.scalar()
                return count or 0
        except Exception as e:
            logger.error(f"Error getting row count: {e}")
            return 0
    
    def get_all_data(self) -> pd.DataFrame:
        """
        Fetch all data from the PostgreSQL table.
        
        Returns:
            DataFrame with all supply chain data (excluding the 'id' column)
        """
        try:
            query = f"SELECT * FROM {self.table_name}"
            df = pd.read_sql(query, self.engine)
            
            # Remove the 'id' column if it exists (it's the auto-generated primary key)
            if 'id' in df.columns:
                df = df.drop(columns=['id'])
            
            logger.info(f"Fetched {len(df)} rows from PostgreSQL table '{self.table_name}'")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching data from PostgreSQL: {e}")
            raise
    
    def get_all_data_with_id(self) -> pd.DataFrame:
        """
        Fetch all data from the PostgreSQL table, keeping the ID column.
        Used for incremental embedding tracking.
        
        Returns:
            DataFrame with all supply chain data INCLUDING the 'id' column
        """
        try:
            query = f"SELECT * FROM {self.table_name} ORDER BY id"
            df = pd.read_sql(query, self.engine)
            
            logger.info(f"Fetched {len(df)} rows with IDs from PostgreSQL table '{self.table_name}'")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching data with IDs from PostgreSQL: {e}")
            raise
    
    def get_data_by_date_range(
        self, 
        start_date: Optional[str] = None, 
        end_date: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Fetch data within a date range.
        
        Args:
            start_date: Start date (YYYY-MM-DD format)
            end_date: End date (YYYY-MM-DD format)
            
        Returns:
            Filtered DataFrame
        """
        try:
            query = f"SELECT * FROM {self.table_name}"
            conditions = []
            
            if start_date:
                conditions.append(f"order_date >= '{start_date}'")
            if end_date:
                conditions.append(f"order_date <= '{end_date}'")
            
            if conditions:
                query += " WHERE " + " AND ".join(conditions)
            
            df = pd.read_sql(query, self.engine)
            
            # Remove the 'id' column if it exists
            if 'id' in df.columns:
                df = df.drop(columns=['id'])
            
            logger.info(f"Fetched {len(df)} rows from PostgreSQL (date filtered)")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching filtered data: {e}")
            raise
    
    def get_new_rows_since(self, last_id: int) -> pd.DataFrame:
        """
        Fetch only new rows added after a specific ID.
        Useful for incremental embedding updates.
        
        Args:
            last_id: The last processed row ID
            
        Returns:
            DataFrame with new rows only
        """
        try:
            query = f"SELECT * FROM {self.table_name} WHERE id > {last_id} ORDER BY id"
            df = pd.read_sql(query, self.engine)
            
            logger.info(f"Fetched {len(df)} new rows since ID {last_id}")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching new rows: {e}")
            raise
    
    def get_max_id(self) -> int:
        """Get the maximum ID in the table (for sync tracking)."""
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(f"SELECT MAX(id) FROM {self.table_name}"))
                max_id = result.scalar()
                return max_id or 0
        except Exception as e:
            logger.error(f"Error getting max ID: {e}")
            return 0
    
    def health_check(self) -> bool:
        """Check if PostgreSQL connection is healthy."""
        try:
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return True
        except Exception:
            return False
    
    def get_table_info(self) -> dict:
        """Get information about the table."""
        try:
            row_count = self.get_row_count()
            max_id = self.get_max_id()
            
            # Get column names
            with self.engine.connect() as conn:
                result = conn.execute(text(f"""
                    SELECT column_name, data_type 
                    FROM information_schema.columns 
                    WHERE table_name = '{self.table_name}'
                    ORDER BY ordinal_position
                """))
                columns = [(row[0], row[1]) for row in result]
            
            return {
                "table_name": self.table_name,
                "database": settings.postgres.db,
                "row_count": row_count,
                "max_id": max_id,
                "columns": columns,
                "status": "connected"
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }


# Singleton instance
_postgres_source: Optional[PostgresDataSource] = None


def get_postgres_source() -> PostgresDataSource:
    """Get or create the PostgreSQL data source singleton."""
    global _postgres_source
    if _postgres_source is None:
        _postgres_source = PostgresDataSource()
    return _postgres_source
