"""
Data Ingestion & Profiling Module
Handles CSV/SQL/Excel/JSON/YAML data ingestion with schema inference and data quality checks
"""
import polars as pl
import duckdb
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
from datetime import datetime
import json
import os


class DataIngestion:
    """Handles data ingestion from various sources: CSV, Excel, JSON, YAML, SQL databases"""
    
    SUPPORTED_FORMATS = ['.csv', '.xlsx', '.xls', '.json', '.yaml', '.yml', '.parquet']
    
    def __init__(self):
        self.df: Optional[pl.DataFrame] = None
        self.profile: Dict[str, Any] = {}
        self.schema: Dict[str, str] = {}
        self.source_type: str = "unknown"
        
    def load(self, source: Union[str, bytes], filename: str = "data.csv") -> pl.DataFrame:
        """Auto-detect format and load data from various sources"""
        if isinstance(source, bytes):
            return self.load_from_bytes(source, filename)
        
        # Detect file extension
        ext = Path(source).suffix.lower()
        
        if ext == '.csv':
            return self.load_csv(source)
        elif ext in ['.xlsx', '.xls']:
            return self.load_excel(source)
        elif ext == '.json':
            return self.load_json(source)
        elif ext in ['.yaml', '.yml']:
            return self.load_yaml(source)
        elif ext == '.parquet':
            return self.load_parquet(source)
        else:
            # Try CSV as default
            return self.load_csv(source)
    
    def load_csv(self, file_path: str) -> pl.DataFrame:
        """Load CSV file with automatic type inference"""
        self.df = pl.read_csv(file_path, try_parse_dates=True)
        self.source_type = "csv"
        self._infer_schema()
        self._profile_data()
        return self.df
    
    def load_from_bytes(self, content: bytes, filename: str) -> pl.DataFrame:
        """Load data from uploaded bytes (auto-detect format)"""
        import io
        ext = Path(filename).suffix.lower()
        
        if ext == '.csv':
            self.df = pl.read_csv(io.BytesIO(content), try_parse_dates=True)
            self.source_type = "csv"
        elif ext in ['.xlsx', '.xls']:
            # Excel requires pandas
            import pandas as pd
            pdf = pd.read_excel(io.BytesIO(content))
            self.df = pl.from_pandas(pdf)
            self.source_type = "excel"
        elif ext == '.json':
            self.df = pl.read_json(io.BytesIO(content))
            self.source_type = "json"
        elif ext in ['.yaml', '.yml']:
            import yaml
            data = yaml.safe_load(io.BytesIO(content).read().decode('utf-8'))
            if isinstance(data, list):
                self.df = pl.DataFrame(data)
            elif isinstance(data, dict) and 'data' in data:
                self.df = pl.DataFrame(data['data'])
            else:
                self.df = pl.DataFrame([data])
            self.source_type = "yaml"
        elif ext == '.parquet':
            self.df = pl.read_parquet(io.BytesIO(content))
            self.source_type = "parquet"
        else:
            # Default to CSV
            self.df = pl.read_csv(io.BytesIO(content), try_parse_dates=True)
            self.source_type = "csv"
        
        self._infer_schema()
        self._profile_data()
        return self.df
    
    def load_excel(self, file_path: str, sheet_name: Optional[str] = None) -> pl.DataFrame:
        """Load Excel file (.xlsx, .xls)"""
        import pandas as pd
        if sheet_name:
            pdf = pd.read_excel(file_path, sheet_name=sheet_name)
        else:
            pdf = pd.read_excel(file_path)
        self.df = pl.from_pandas(pdf)
        self.source_type = "excel"
        self._infer_schema()
        self._profile_data()
        return self.df
    
    def load_json(self, file_path: str) -> pl.DataFrame:
        """Load JSON file (array of objects or nested structure)"""
        with open(file_path, 'r') as f:
            data = json.load(f)
        
        # Handle different JSON structures
        if isinstance(data, list):
            self.df = pl.DataFrame(data)
        elif isinstance(data, dict):
            # Look for data array in common keys
            for key in ['data', 'records', 'rows', 'results', 'items']:
                if key in data and isinstance(data[key], list):
                    self.df = pl.DataFrame(data[key])
                    break
            else:
                # Single object, wrap in list
                self.df = pl.DataFrame([data])
        
        self.source_type = "json"
        self._infer_schema()
        self._profile_data()
        return self.df
    
    def load_yaml(self, file_path: str) -> pl.DataFrame:
        """Load YAML file"""
        try:
            import yaml
        except ImportError:
            raise ImportError("PyYAML is required for YAML support. Install with: pip install pyyaml")
        
        with open(file_path, 'r') as f:
            data = yaml.safe_load(f)
        
        # Handle different YAML structures
        if isinstance(data, list):
            self.df = pl.DataFrame(data)
        elif isinstance(data, dict):
            for key in ['data', 'records', 'rows', 'results', 'items']:
                if key in data and isinstance(data[key], list):
                    self.df = pl.DataFrame(data[key])
                    break
            else:
                self.df = pl.DataFrame([data])
        
        self.source_type = "yaml"
        self._infer_schema()
        self._profile_data()
        return self.df
    
    def load_parquet(self, file_path: str) -> pl.DataFrame:
        """Load Parquet file (efficient columnar format)"""
        self.df = pl.read_parquet(file_path)
        self.source_type = "parquet"
        self._infer_schema()
        self._profile_data()
        return self.df
    
    def load_from_sql(self, query: str, connection_string: str) -> pl.DataFrame:
        """Load data from SQL database using a query
        
        Supports: PostgreSQL, MySQL, SQLite, SQL Server
        
        Connection string examples:
        - SQLite: 'sqlite:///path/to/database.db'
        - PostgreSQL: 'postgresql://user:password@host:port/database'
        - MySQL: 'mysql://user:password@host:port/database'
        - SQL Server: 'mssql://user:password@host:port/database'
        """
        try:
            # Use DuckDB for database connections (supports many DBs)
            conn = duckdb.connect(':memory:')
            
            # Check if it's a SQLite connection
            if connection_string.startswith('sqlite:///'):
                db_path = connection_string.replace('sqlite:///', '')
                conn.execute(f"ATTACH '{db_path}' AS source_db")
                # Modify query to use attached database
                self.df = conn.execute(query).pl()
            else:
                # For other databases, try using the connection string directly
                # DuckDB can read from various sources
                import pandas as pd
                from sqlalchemy import create_engine
                engine = create_engine(connection_string)
                pdf = pd.read_sql(query, engine)
                self.df = pl.from_pandas(pdf)
        except Exception as e:
            raise ValueError(f"Failed to connect to database: {str(e)}")
        
        self.source_type = "sql"
        self._infer_schema()
        self._profile_data()
        return self.df
    
    def load_from_duckdb(self, query: str, db_path: str = ':memory:') -> pl.DataFrame:
        """Load data using DuckDB query (can query CSV, Parquet, JSON directly)
        
        Example queries:
        - "SELECT * FROM 'data.csv'"
        - "SELECT * FROM 'data.parquet'"
        - "SELECT * FROM read_json_auto('data.json')"
        """
        conn = duckdb.connect(db_path)
        self.df = conn.execute(query).pl()
        self.source_type = "duckdb"
        self._infer_schema()
        self._profile_data()
        return self.df
    
    def _infer_schema(self):
        """Infer column types and categorize them"""
        if self.df is None:
            return
            
        self.schema = {}
        for col in self.df.columns:
            dtype = str(self.df[col].dtype)
            
            # Categorize column type
            if 'date' in dtype.lower() or 'datetime' in dtype.lower():
                self.schema[col] = 'date'
            elif 'int' in dtype.lower() or 'float' in dtype.lower():
                # Check if it's likely a metric or dimension
                if any(kw in col.lower() for kw in ['impressions', 'clicks', 'spend', 'cost', 'revenue', 'conversions', 'ctr', 'cpm', 'cpa', 'roas']):
                    self.schema[col] = 'metric'
                else:
                    self.schema[col] = 'numeric'
            elif 'str' in dtype.lower() or 'utf8' in dtype.lower():
                # Check if it's a dimension
                if any(kw in col.lower() for kw in ['campaign', 'channel', 'source', 'medium', 'device', 'region', 'country', 'segment']):
                    self.schema[col] = 'dimension'
                else:
                    self.schema[col] = 'text'
            else:
                self.schema[col] = 'other'
                
    def _profile_data(self):
        """Generate data quality profile"""
        if self.df is None:
            return
            
        self.profile = {
            'row_count': len(self.df),
            'column_count': len(self.df.columns),
            'columns': {},
            'data_quality_score': 0
        }
        
        quality_issues = 0
        for col in self.df.columns:
            col_data = self.df[col]
            null_count = col_data.null_count()
            null_pct = (null_count / len(self.df)) * 100 if len(self.df) > 0 else 0
            
            col_profile = {
                'dtype': str(col_data.dtype),
                'null_count': null_count,
                'null_pct': round(null_pct, 2),
                'unique_count': col_data.n_unique(),
                'category': self.schema.get(col, 'unknown')
            }
            
            # Add numeric stats for numeric columns
            if col_data.dtype in [pl.Float64, pl.Float32, pl.Int64, pl.Int32, pl.Int16, pl.Int8]:
                try:
                    col_profile['min'] = float(col_data.min()) if col_data.min() is not None else None
                    col_profile['max'] = float(col_data.max()) if col_data.max() is not None else None
                    col_profile['mean'] = float(col_data.mean()) if col_data.mean() is not None else None
                    col_profile['std'] = float(col_data.std()) if col_data.std() is not None else None
                except:
                    pass
                    
            if null_pct > 10:
                quality_issues += 1
                
            self.profile['columns'][col] = col_profile
            
        # Calculate data quality score (0-100)
        max_issues = len(self.df.columns)
        self.profile['data_quality_score'] = max(0, 100 - (quality_issues / max_issues * 100)) if max_issues > 0 else 100
        
    def get_date_column(self) -> Optional[str]:
        """Find the date column in the dataset"""
        for col, cat in self.schema.items():
            if cat == 'date':
                return col
        # Fallback: look for common date column names
        for col in self.df.columns:
            if any(kw in col.lower() for kw in ['date', 'time', 'day', 'period']):
                return col
        return None
    
    def get_metric_columns(self) -> List[str]:
        """Get all metric columns"""
        return [col for col, cat in self.schema.items() if cat == 'metric' or cat == 'numeric']
    
    def get_dimension_columns(self) -> List[str]:
        """Get all dimension columns"""
        return [col for col, cat in self.schema.items() if cat == 'dimension' or cat == 'text']
    
    def to_duckdb(self) -> duckdb.DuckDBPyConnection:
        """Create DuckDB connection with data for SQL queries"""
        conn = duckdb.connect(':memory:')
        conn.register('data', self.df.to_pandas())
        return conn
    
    def get_sample(self, n: int = 5) -> List[Dict]:
        """Get sample rows as evidence"""
        return self.df.head(n).to_dicts()
    
    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of the loaded data"""
        return {
            'rows': self.profile.get('row_count', 0),
            'columns': self.profile.get('column_count', 0),
            'date_column': self.get_date_column(),
            'metrics': self.get_metric_columns(),
            'dimensions': self.get_dimension_columns(),
            'quality_score': self.profile.get('data_quality_score', 0),
            'schema': self.schema
        }


class DataValidator:
    """Validates data quality and flags issues"""
    
    @staticmethod
    def check_data_quality(df: pl.DataFrame, profile: Dict) -> List[Dict]:
        """Check for data quality issues"""
        issues = []
        
        for col, col_profile in profile.get('columns', {}).items():
            if col_profile.get('null_pct', 0) > 20:
                issues.append({
                    'type': 'high_nulls',
                    'column': col,
                    'severity': 'warning',
                    'message': f"Column '{col}' has {col_profile['null_pct']:.1f}% null values"
                })
                
            if col_profile.get('unique_count', 0) == 1:
                issues.append({
                    'type': 'single_value',
                    'column': col,
                    'severity': 'info',
                    'message': f"Column '{col}' has only one unique value"
                })
                
        return issues
