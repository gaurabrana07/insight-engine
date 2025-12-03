"""
KPI Computation Engine
Calculates AdTech/Marketing KPIs: CTR, CPM, CPA, ROAS, etc.
"""
import polars as pl
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timedelta
import numpy as np


class KPIEngine:
    """Computes AdTech KPIs from raw data"""
    
    # Standard AdTech KPI definitions
    KPI_DEFINITIONS = {
        'ctr': {
            'name': 'Click-Through Rate',
            'formula': 'clicks / impressions * 100',
            'unit': '%',
            'higher_is_better': True
        },
        'cpm': {
            'name': 'Cost Per Mille (1000 Impressions)',
            'formula': 'spend / impressions * 1000',
            'unit': '$',
            'higher_is_better': False
        },
        'cpc': {
            'name': 'Cost Per Click',
            'formula': 'spend / clicks',
            'unit': '$',
            'higher_is_better': False
        },
        'cpa': {
            'name': 'Cost Per Acquisition',
            'formula': 'spend / conversions',
            'unit': '$',
            'higher_is_better': False
        },
        'roas': {
            'name': 'Return on Ad Spend',
            'formula': 'revenue / spend',
            'unit': 'x',
            'higher_is_better': True
        },
        'conversion_rate': {
            'name': 'Conversion Rate',
            'formula': 'conversions / clicks * 100',
            'unit': '%',
            'higher_is_better': True
        }
    }
    
    def __init__(self, df: pl.DataFrame):
        self.df = df
        self.column_mapping = self._auto_map_columns()
        
    def _auto_map_columns(self) -> Dict[str, str]:
        """Auto-detect column mappings based on common names"""
        mapping = {}
        columns_lower = {col.lower(): col for col in self.df.columns}
        
        # Common column name patterns
        patterns = {
            'impressions': ['impressions', 'imps', 'impression', 'views'],
            'clicks': ['clicks', 'click', 'clk'],
            'spend': ['spend', 'cost', 'ad_spend', 'adspend', 'amount'],
            'conversions': ['conversions', 'conversion', 'conv', 'purchases', 'leads'],
            'revenue': ['revenue', 'rev', 'value', 'sales'],
            'date': ['date', 'day', 'period', 'datetime', 'report_date'],
            'channel': ['channel', 'source', 'medium', 'platform', 'network'],
            'campaign': ['campaign', 'campaign_name', 'campaign_id']
        }
        
        for key, alternatives in patterns.items():
            for alt in alternatives:
                if alt in columns_lower:
                    mapping[key] = columns_lower[alt]
                    break
                    
        return mapping
    
    def compute_all_kpis(self) -> pl.DataFrame:
        """Compute all possible KPIs based on available columns"""
        df = self.df.clone()
        
        # Get mapped columns
        imps_col = self.column_mapping.get('impressions')
        clicks_col = self.column_mapping.get('clicks')
        spend_col = self.column_mapping.get('spend')
        conv_col = self.column_mapping.get('conversions')
        rev_col = self.column_mapping.get('revenue')
        
        # Compute KPIs
        if imps_col and clicks_col:
            df = df.with_columns(
                (pl.col(clicks_col) / pl.col(imps_col) * 100).alias('ctr')
            )
            
        if imps_col and spend_col:
            df = df.with_columns(
                (pl.col(spend_col) / pl.col(imps_col) * 1000).alias('cpm')
            )
            
        if clicks_col and spend_col:
            df = df.with_columns(
                pl.when(pl.col(clicks_col) > 0)
                .then(pl.col(spend_col) / pl.col(clicks_col))
                .otherwise(0)
                .alias('cpc')
            )
            
        if conv_col and spend_col:
            df = df.with_columns(
                pl.when(pl.col(conv_col) > 0)
                .then(pl.col(spend_col) / pl.col(conv_col))
                .otherwise(0)
                .alias('cpa')
            )
            
        if conv_col and clicks_col:
            df = df.with_columns(
                pl.when(pl.col(clicks_col) > 0)
                .then(pl.col(conv_col) / pl.col(clicks_col) * 100)
                .otherwise(0)
                .alias('conversion_rate')
            )
            
        if rev_col and spend_col:
            df = df.with_columns(
                pl.when(pl.col(spend_col) > 0)
                .then(pl.col(rev_col) / pl.col(spend_col))
                .otherwise(0)
                .alias('roas')
            )
            
        return df
    
    def aggregate_by_date(self) -> pl.DataFrame:
        """Aggregate metrics by date for trend analysis"""
        date_col = self.column_mapping.get('date')
        if not date_col:
            raise ValueError("No date column found")
            
        # Get numeric columns to sum
        agg_cols = []
        mapped_keys = []
        
        for key in ['impressions', 'clicks', 'spend', 'conversions', 'revenue']:
            if key in self.column_mapping and self.column_mapping[key] in self.df.columns:
                agg_cols.append(pl.sum(self.column_mapping[key]).alias(key))
                mapped_keys.append(key)
        
        # If no standard columns, aggregate any numeric columns
        if not agg_cols:
            for col in self.df.columns:
                if col != date_col:
                    try:
                        if self.df[col].dtype in [pl.Float64, pl.Float32, pl.Int64, pl.Int32, pl.Int16, pl.Int8]:
                            agg_cols.append(pl.sum(col).alias(col))
                            mapped_keys.append(col)
                    except:
                        pass
        
        if not agg_cols:
            return self.df
                
        df_agg = self.df.group_by(date_col).agg(agg_cols).sort(date_col)
        
        # Compute KPIs on aggregated data if we have standard columns
        if any(k in df_agg.columns for k in ['impressions', 'clicks', 'spend', 'conversions', 'revenue']):
            engine = KPIEngine(df_agg)
            engine.column_mapping = {k: k for k in mapped_keys}
            engine.column_mapping['date'] = date_col
            return engine.compute_all_kpis()
        
        return df_agg
    
    def aggregate_by_dimension(self, dimension: str) -> pl.DataFrame:
        """Aggregate metrics by a dimension (channel, campaign, etc.)"""
        if dimension not in self.df.columns:
            raise ValueError(f"Column {dimension} not found")
            
        agg_cols = []
        
        # First try standard AdTech columns
        for key in ['impressions', 'clicks', 'spend', 'conversions', 'revenue']:
            if key in self.column_mapping and self.column_mapping[key] in self.df.columns:
                agg_cols.append(pl.sum(self.column_mapping[key]).alias(key))
                
        # If no standard columns, aggregate any numeric columns
        if not agg_cols:
            for col in self.df.columns:
                if col != dimension:
                    try:
                        if self.df[col].dtype in [pl.Float64, pl.Float32, pl.Int64, pl.Int32, pl.Int16, pl.Int8]:
                            agg_cols.append(pl.sum(col).alias(col))
                    except:
                        pass
        
        if not agg_cols:
            # Return just the unique dimensions with count
            return self.df.group_by(dimension).agg(pl.count().alias('count'))
                
        df_agg = self.df.group_by(dimension).agg(agg_cols)
        
        # Compute KPIs on aggregated data if we have the right columns
        if any(k in df_agg.columns for k in ['impressions', 'clicks', 'spend', 'conversions', 'revenue']):
            engine = KPIEngine(df_agg)
            engine.column_mapping = {k: k for k in ['impressions', 'clicks', 'spend', 'conversions', 'revenue'] if k in df_agg.columns}
            return engine.compute_all_kpis()
        
        return df_agg
    
    def get_period_comparison(self, periods: int = 7) -> Dict[str, Any]:
        """Compare current period vs previous period"""
        date_col = self.column_mapping.get('date')
        if not date_col:
            return {}
            
        df = self.df.sort(date_col)
        dates = df[date_col].unique().sort()
        
        if len(dates) < periods * 2:
            periods = len(dates) // 2
            
        if periods < 1:
            return {}
            
        # Split into current and previous periods
        current_dates = dates.tail(periods)
        previous_dates = dates.head(len(dates) - periods).tail(periods)
        
        current_df = df.filter(pl.col(date_col).is_in(current_dates))
        previous_df = df.filter(pl.col(date_col).is_in(previous_dates))
        
        comparison = {}
        
        # Calculate totals and changes for each metric
        for key in ['impressions', 'clicks', 'spend', 'conversions', 'revenue']:
            if key in self.column_mapping:
                col = self.column_mapping[key]
                current_total = current_df[col].sum()
                previous_total = previous_df[col].sum()
                
                if previous_total and previous_total > 0:
                    change_pct = ((current_total - previous_total) / previous_total) * 100
                else:
                    change_pct = 0
                    
                comparison[key] = {
                    'current': float(current_total) if current_total else 0,
                    'previous': float(previous_total) if previous_total else 0,
                    'change_pct': round(float(change_pct), 2)
                }
                
        # Calculate KPI changes
        if 'impressions' in comparison and 'clicks' in comparison:
            curr_ctr = (comparison['clicks']['current'] / comparison['impressions']['current'] * 100) if comparison['impressions']['current'] > 0 else 0
            prev_ctr = (comparison['clicks']['previous'] / comparison['impressions']['previous'] * 100) if comparison['impressions']['previous'] > 0 else 0
            comparison['ctr'] = {
                'current': round(curr_ctr, 2),
                'previous': round(prev_ctr, 2),
                'change_pct': round(curr_ctr - prev_ctr, 2)  # Absolute change for rates
            }
            
        return comparison
    
    def get_top_performers(self, dimension: str, metric: str = 'spend', top_n: int = 5) -> pl.DataFrame:
        """Get top N performers by a metric"""
        df_agg = self.aggregate_by_dimension(dimension)
        
        if metric in df_agg.columns:
            return df_agg.sort(metric, descending=True).head(top_n)
        else:
            # Use first available metric
            for col in ['spend', 'impressions', 'clicks', 'conversions', 'revenue']:
                if col in df_agg.columns:
                    return df_agg.sort(col, descending=True).head(top_n)
                    
        return df_agg.head(top_n)
    
    def get_summary_stats(self) -> Dict[str, Any]:
        """Get overall summary statistics with enhanced metrics"""
        summary = {}
        
        for key in ['impressions', 'clicks', 'spend', 'conversions', 'revenue']:
            if key in self.column_mapping:
                col = self.column_mapping[key]
                try:
                    total = self.df[col].sum()
                    mean = self.df[col].mean()
                    min_val = self.df[col].min()
                    max_val = self.df[col].max()
                    std_val = self.df[col].std()
                    median_val = self.df[col].median()
                    
                    summary[key] = {
                        'total': float(total) if total is not None else 0,
                        'mean': float(mean) if mean is not None else 0,
                        'min': float(min_val) if min_val is not None else 0,
                        'max': float(max_val) if max_val is not None else 0,
                        'std': float(std_val) if std_val is not None else 0,
                        'median': float(median_val) if median_val is not None else 0
                    }
                except Exception as e:
                    print(f"Warning: Could not compute stats for {key}: {e}")
                    summary[key] = {'total': 0, 'mean': 0, 'min': 0, 'max': 0, 'std': 0, 'median': 0}
                
        # Calculate overall KPIs with safe division
        try:
            if 'impressions' in summary and 'clicks' in summary:
                imps = summary['impressions']['total']
                clicks = summary['clicks']['total']
                summary['ctr'] = round(clicks / imps * 100, 2) if imps > 0 else 0
                
            if 'impressions' in summary and 'spend' in summary:
                imps = summary['impressions']['total']
                spend = summary['spend']['total']
                summary['cpm'] = round(spend / imps * 1000, 2) if imps > 0 else 0
                
            if 'clicks' in summary and 'spend' in summary:
                clicks = summary['clicks']['total']
                spend = summary['spend']['total']
                summary['cpc'] = round(spend / clicks, 2) if clicks > 0 else 0
                
            if 'conversions' in summary and 'spend' in summary:
                conv = summary['conversions']['total']
                spend = summary['spend']['total']
                summary['cpa'] = round(spend / conv, 2) if conv > 0 else 0
                
            if 'conversions' in summary and 'clicks' in summary:
                conv = summary['conversions']['total']
                clicks = summary['clicks']['total']
                summary['conversion_rate'] = round(conv / clicks * 100, 2) if clicks > 0 else 0
                
            if 'revenue' in summary and 'spend' in summary:
                rev = summary['revenue']['total']
                spend = summary['spend']['total']
                summary['roas'] = round(rev / spend, 2) if spend > 0 else 0
                
            # Calculate profit metrics if both revenue and spend exist
            if 'revenue' in summary and 'spend' in summary:
                rev = summary['revenue']['total']
                spend = summary['spend']['total']
                summary['profit'] = round(rev - spend, 2)
                summary['profit_margin'] = round((rev - spend) / rev * 100, 2) if rev > 0 else 0
                
        except Exception as e:
            print(f"Warning: Error computing KPIs: {e}")
            
        return summary
    
    def get_daily_stats(self) -> Dict[str, Any]:
        """Get daily average statistics"""
        date_col = self.column_mapping.get('date')
        if not date_col:
            return {}
            
        try:
            n_days = self.df[date_col].n_unique()
            if n_days == 0:
                return {}
                
            stats = {}
            for key in ['impressions', 'clicks', 'spend', 'conversions', 'revenue']:
                if key in self.column_mapping:
                    col = self.column_mapping[key]
                    total = self.df[col].sum()
                    stats[f'daily_avg_{key}'] = float(total / n_days) if total else 0
                    
            return stats
        except Exception as e:
            print(f"Warning: Could not compute daily stats: {e}")
            return {}
    
    def get_trend_analysis(self) -> Dict[str, Any]:
        """Analyze trends in the data"""
        date_col = self.column_mapping.get('date')
        if not date_col:
            return {}
            
        try:
            df_sorted = self.df.sort(date_col)
            dates = df_sorted[date_col].unique().sort()
            n_periods = len(dates)
            
            if n_periods < 3:
                return {}
                
            trends = {}
            for key in ['impressions', 'clicks', 'spend', 'conversions', 'revenue', 'ctr', 'cpm', 'roas']:
                col = self.column_mapping.get(key, key)
                if col in df_sorted.columns:
                    try:
                        agg = df_sorted.group_by(date_col).agg(pl.sum(col).alias('value')).sort(date_col)
                        values = agg['value'].to_list()
                        
                        if len(values) >= 3:
                            # Calculate trend direction
                            first_third = np.mean(values[:len(values)//3])
                            last_third = np.mean(values[-len(values)//3:])
                            
                            if first_third > 0:
                                change = ((last_third - first_third) / first_third) * 100
                                trends[key] = {
                                    'direction': 'increasing' if change > 5 else ('decreasing' if change < -5 else 'stable'),
                                    'change_pct': round(float(change), 2),
                                    'first_period_avg': round(float(first_third), 2),
                                    'last_period_avg': round(float(last_third), 2)
                                }
                    except Exception:
                        pass
                        
            return trends
        except Exception as e:
            print(f"Warning: Could not compute trend analysis: {e}")
            return {}
