"""
Chart Generation Module
Auto-selected charts: trend lines, bar charts, heatmaps
"""
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
import polars as pl
import numpy as np
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path
import hashlib
import json
import os

# Set style
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("husl")


class ChartGenerator:
    """Generates charts for insights and reports"""
    
    def __init__(self, output_dir: str = "output/charts"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.chart_cache: Dict[str, str] = {}
        
    def _get_cache_key(self, data: Any, chart_type: str) -> str:
        """Generate cache key for chart"""
        data_str = json.dumps(str(data), sort_keys=True)
        return hashlib.md5(f"{chart_type}:{data_str}".encode()).hexdigest()
        
    def _save_chart(self, fig: plt.Figure, name: str, dpi: int = 150) -> str:
        """Save chart and return path"""
        filepath = self.output_dir / f"{name}.png"
        fig.savefig(filepath, dpi=dpi, bbox_inches='tight', 
                    facecolor='white', edgecolor='none')
        plt.close(fig)
        return str(filepath)
    
    def create_trend_chart(self, 
                          df: pl.DataFrame, 
                          date_col: str, 
                          metric_cols: List[str],
                          title: str = "Trend Over Time",
                          chart_id: str = "trend") -> str:
        """Create a line chart showing trends over time"""
        
        fig, ax = plt.subplots(figsize=(10, 5))
        
        dates = df[date_col].to_list()
        
        colors = ['#2563eb', '#dc2626', '#16a34a', '#ca8a04', '#9333ea']
        
        for i, metric in enumerate(metric_cols[:5]):  # Max 5 metrics
            if metric in df.columns:
                values = df[metric].to_list()
                color = colors[i % len(colors)]
                ax.plot(dates, values, label=metric.upper(), 
                       linewidth=2, marker='o', markersize=4, color=color)
        
        ax.set_title(title, fontsize=14, fontweight='bold', pad=15)
        ax.set_xlabel('Date', fontsize=11)
        ax.set_ylabel('Value', fontsize=11)
        
        # Format x-axis dates
        if len(dates) > 10:
            ax.xaxis.set_major_locator(plt.MaxNLocator(10))
        plt.xticks(rotation=45, ha='right')
        
        ax.legend(loc='upper left', frameon=True)
        ax.grid(True, alpha=0.3)
        
        # Add subtle background
        ax.set_facecolor('#fafafa')
        
        plt.tight_layout()
        return self._save_chart(fig, chart_id)
    
    def create_bar_chart(self,
                        df: pl.DataFrame,
                        category_col: str,
                        value_col: str,
                        title: str = "Comparison",
                        chart_id: str = "bar",
                        horizontal: bool = False) -> str:
        """Create a bar chart for comparisons"""
        
        fig, ax = plt.subplots(figsize=(10, 5))
        
        categories = df[category_col].to_list()
        values = df[value_col].to_list()
        
        # Color gradient
        colors = plt.cm.Blues(np.linspace(0.4, 0.8, len(categories)))
        
        if horizontal:
            bars = ax.barh(categories, values, color=colors)
            ax.set_xlabel(value_col.upper(), fontsize=11)
        else:
            bars = ax.bar(categories, values, color=colors)
            ax.set_ylabel(value_col.upper(), fontsize=11)
            plt.xticks(rotation=45, ha='right')
        
        ax.set_title(title, fontsize=14, fontweight='bold', pad=15)
        
        # Add value labels
        for bar, val in zip(bars, values):
            if horizontal:
                ax.text(val, bar.get_y() + bar.get_height()/2, 
                       f'{val:,.0f}', va='center', ha='left', fontsize=9)
            else:
                ax.text(bar.get_x() + bar.get_width()/2, val,
                       f'{val:,.0f}', va='bottom', ha='center', fontsize=9)
        
        ax.set_facecolor('#fafafa')
        plt.tight_layout()
        return self._save_chart(fig, chart_id)
    
    def create_comparison_chart(self,
                               current_values: Dict[str, float],
                               previous_values: Dict[str, float],
                               title: str = "Period Comparison",
                               chart_id: str = "comparison") -> str:
        """Create a grouped bar chart comparing two periods"""
        
        fig, ax = plt.subplots(figsize=(10, 5))
        
        metrics = list(current_values.keys())
        current = [current_values[m] for m in metrics]
        previous = [previous_values.get(m, 0) for m in metrics]
        
        x = np.arange(len(metrics))
        width = 0.35
        
        bars1 = ax.bar(x - width/2, previous, width, label='Previous Period', 
                      color='#94a3b8', alpha=0.8)
        bars2 = ax.bar(x + width/2, current, width, label='Current Period',
                      color='#2563eb', alpha=0.8)
        
        ax.set_title(title, fontsize=14, fontweight='bold', pad=15)
        ax.set_xticks(x)
        ax.set_xticklabels([m.upper() for m in metrics], rotation=45, ha='right')
        ax.legend(loc='upper right')
        
        # Add change indicators
        for i, (c, p) in enumerate(zip(current, previous)):
            if p > 0:
                change = ((c - p) / p) * 100
                color = '#16a34a' if change > 0 else '#dc2626'
                symbol = '↑' if change > 0 else '↓'
                ax.annotate(f'{symbol}{abs(change):.1f}%', 
                           xy=(x[i] + width/2, c), 
                           xytext=(0, 5), textcoords='offset points',
                           ha='center', fontsize=9, color=color, fontweight='bold')
        
        ax.set_facecolor('#fafafa')
        plt.tight_layout()
        return self._save_chart(fig, chart_id)
    
    def create_kpi_cards(self,
                        kpis: Dict[str, Any],
                        title: str = "Key Metrics",
                        chart_id: str = "kpi_cards") -> str:
        """Create a visual KPI summary card"""
        
        # Filter to main KPIs
        main_kpis = ['impressions', 'clicks', 'spend', 'conversions', 'ctr', 'cpm', 'roas']
        display_kpis = {k: v for k, v in kpis.items() if k in main_kpis}
        
        if not display_kpis:
            display_kpis = dict(list(kpis.items())[:6])
        
        n_kpis = len(display_kpis)
        cols = min(4, n_kpis)
        rows = (n_kpis + cols - 1) // cols
        
        fig, axes = plt.subplots(rows, cols, figsize=(3*cols, 2.5*rows))
        if rows == 1 and cols == 1:
            axes = np.array([[axes]])
        elif rows == 1:
            axes = axes.reshape(1, -1)
        elif cols == 1:
            axes = axes.reshape(-1, 1)
        
        fig.suptitle(title, fontsize=14, fontweight='bold', y=1.02)
        
        for idx, (kpi, value) in enumerate(display_kpis.items()):
            row, col = idx // cols, idx % cols
            ax = axes[row, col]
            
            # Get display value
            if isinstance(value, dict):
                display_val = value.get('total', value.get('current', 0))
                change = value.get('change_pct', None)
            else:
                display_val = value
                change = None
            
            # Format value
            if kpi in ['ctr', 'conversion_rate']:
                val_text = f"{display_val:.2f}%"
            elif kpi in ['roas']:
                val_text = f"{display_val:.2f}x"
            elif kpi in ['cpm', 'cpc', 'cpa', 'spend']:
                val_text = f"${display_val:,.2f}"
            elif display_val >= 1000000:
                val_text = f"{display_val/1000000:.1f}M"
            elif display_val >= 1000:
                val_text = f"{display_val/1000:.1f}K"
            else:
                val_text = f"{display_val:,.0f}"
            
            ax.text(0.5, 0.6, val_text, ha='center', va='center',
                   fontsize=24, fontweight='bold', color='#1e293b',
                   transform=ax.transAxes)
            ax.text(0.5, 0.25, kpi.upper(), ha='center', va='center',
                   fontsize=11, color='#64748b', transform=ax.transAxes)
            
            # Add change indicator if available
            if change is not None:
                color = '#16a34a' if change > 0 else '#dc2626'
                symbol = '↑' if change > 0 else '↓'
                ax.text(0.5, 0.85, f'{symbol}{abs(change):.1f}%', 
                       ha='center', va='center', fontsize=10, 
                       color=color, fontweight='bold', transform=ax.transAxes)
            
            ax.set_xlim(0, 1)
            ax.set_ylim(0, 1)
            ax.axis('off')
            ax.set_facecolor('#f8fafc')
            
            # Add border
            for spine in ax.spines.values():
                spine.set_visible(True)
                spine.set_color('#e2e8f0')
        
        # Hide empty subplots
        for idx in range(n_kpis, rows * cols):
            row, col = idx // cols, idx % cols
            axes[row, col].axis('off')
        
        plt.tight_layout()
        return self._save_chart(fig, chart_id)
    
    def create_heatmap(self,
                      df: pl.DataFrame,
                      x_col: str,
                      y_col: str,
                      value_col: str,
                      title: str = "Performance Heatmap",
                      chart_id: str = "heatmap") -> str:
        """Create a heatmap for multi-dimensional analysis"""
        
        # Pivot data for heatmap
        pivot_df = df.pivot(values=value_col, index=y_col, columns=x_col)
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Get values as numpy array
        cols = [c for c in pivot_df.columns if c != y_col]
        data = pivot_df.select(cols).to_numpy()
        y_labels = pivot_df[y_col].to_list()
        
        sns.heatmap(data, 
                   xticklabels=cols,
                   yticklabels=y_labels,
                   annot=True, fmt='.1f',
                   cmap='Blues',
                   ax=ax,
                   cbar_kws={'label': value_col.upper()})
        
        ax.set_title(title, fontsize=14, fontweight='bold', pad=15)
        plt.xticks(rotation=45, ha='right')
        plt.yticks(rotation=0)
        
        plt.tight_layout()
        return self._save_chart(fig, chart_id)
    
    def create_pie_chart(self,
                        df: pl.DataFrame,
                        category_col: str,
                        value_col: str,
                        title: str = "Distribution",
                        chart_id: str = "pie") -> str:
        """Create a pie/donut chart for distribution"""
        
        fig, ax = plt.subplots(figsize=(8, 8))
        
        categories = df[category_col].to_list()
        values = df[value_col].to_list()
        
        colors = plt.cm.Blues(np.linspace(0.3, 0.8, len(categories)))
        
        wedges, texts, autotexts = ax.pie(
            values, 
            labels=categories,
            autopct='%1.1f%%',
            colors=colors,
            pctdistance=0.75,
            wedgeprops=dict(width=0.5, edgecolor='white')  # Donut style
        )
        
        ax.set_title(title, fontsize=14, fontweight='bold', pad=15)
        
        # Style the text
        for autotext in autotexts:
            autotext.set_fontsize(10)
            autotext.set_fontweight('bold')
        
        plt.tight_layout()
        return self._save_chart(fig, chart_id)
    
    def auto_select_charts(self, 
                          df: pl.DataFrame,
                          summary: Dict,
                          insights: List[Dict]) -> List[Dict]:
        """Automatically select and generate appropriate charts"""
        
        charts = []
        date_col = summary.get('date_column')
        metrics = summary.get('metrics', [])
        dimensions = summary.get('dimensions', [])
        
        # 1. Always create KPI cards if we have KPIs
        if summary.get('kpis'):
            try:
                path = self.create_kpi_cards(summary['kpis'], chart_id='kpi_overview')
                charts.append({
                    'type': 'kpi_cards',
                    'path': path,
                    'title': 'Key Performance Indicators',
                    'description': 'Overview of main metrics'
                })
            except Exception as e:
                print(f"Error creating KPI cards: {e}")
        
        # 2. Create trend chart if date column exists
        if date_col and date_col in df.columns:
            try:
                # Find available metrics in the dataframe
                available_metrics = [m for m in metrics if m in df.columns]
                trend_metrics = [m for m in ['ctr', 'impressions', 'clicks', 'spend', 'conversions', 'revenue'] if m in df.columns]
                trend_metrics = (trend_metrics + available_metrics)[:3]
                
                if trend_metrics:
                    path = self.create_trend_chart(
                        df.sort(date_col), date_col, trend_metrics,
                        title='Performance Trends', chart_id='trend_main'
                    )
                    charts.append({
                        'type': 'trend',
                        'path': path,
                        'title': 'Performance Trends Over Time',
                        'description': f'Showing: {", ".join(trend_metrics)}'
                    })
            except Exception as e:
                print(f"Error creating trend chart: {e}")
        
        # 3. Create comparison chart if period data available
        if 'period_comparison' in summary and summary['period_comparison']:
            try:
                comp = summary['period_comparison']
                current = {}
                previous = {}
                for k, v in comp.items():
                    if isinstance(v, dict) and 'current' in v and 'previous' in v:
                        current[k] = v['current']
                        previous[k] = v['previous']
                
                if current and previous and len(current) >= 2:
                    path = self.create_comparison_chart(
                        current, previous,
                        title='Week-over-Week Comparison',
                        chart_id='wow_comparison'
                    )
                    charts.append({
                        'type': 'comparison',
                        'path': path,
                        'title': 'Period-over-Period Comparison',
                        'description': 'Current vs Previous Period'
                    })
            except Exception as e:
                print(f"Error creating comparison chart: {e}")
        
        # 4. Create breakdown chart by dimension (only if dimension columns exist in df)
        if dimensions:
            for dim in dimensions[:2]:  # Max 2 dimension charts
                if dim not in df.columns:
                    continue  # Skip if dimension not in current df
                try:
                    # Find available numeric columns for aggregation
                    numeric_cols = []
                    for col in df.columns:
                        if col != dim:
                            try:
                                if df[col].dtype in [pl.Float64, pl.Float32, pl.Int64, pl.Int32, pl.Int16, pl.Int8]:
                                    numeric_cols.append(col)
                            except:
                                pass
                    
                    if not numeric_cols:
                        continue
                        
                    # Use first numeric column for aggregation
                    value_col = numeric_cols[0]
                    dim_df = df.group_by(dim).agg(pl.sum(value_col).alias(value_col))
                    
                    if len(dim_df) > 0 and len(dim_df) <= 10:
                        path = self.create_bar_chart(
                            dim_df.sort(value_col, descending=True).head(8),
                            dim, value_col,
                            title=f'Performance by {dim.title()}',
                            chart_id=f'breakdown_{dim}'
                        )
                        charts.append({
                            'type': 'bar',
                            'path': path,
                            'title': f'Performance by {dim.title()}',
                            'description': f'{value_col} breakdown'
                        })
                except Exception as e:
                    print(f"Error creating breakdown chart for {dim}: {e}")
        
        return charts
