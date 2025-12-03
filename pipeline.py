"""
Main Pipeline Orchestrator
Coordinates all modules for end-to-end report generation
"""
import polars as pl
from typing import Dict, Any, List, Optional
from pathlib import Path
import json
import time
import asyncio
from datetime import datetime

from data_ingestion import DataIngestion, DataValidator
from kpi_engine import KPIEngine
from insight_engine import AnomalyDetector, InsightGenerator
from chart_generator import ChartGenerator
from slide_generator import SlideGenerator
from pdf_generator import PDFGenerator


class InsightPipeline:
    """Orchestrates the complete insight generation pipeline"""
    
    def __init__(self, output_dir: str = "output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize modules
        self.ingestion = DataIngestion()
        self.chart_gen = ChartGenerator(str(self.output_dir / "charts"))
        self.slide_gen = SlideGenerator(str(self.output_dir))
        self.pdf_gen = PDFGenerator(str(self.output_dir))
        self.insight_gen = InsightGenerator()
        
        # State
        self.df: Optional[pl.DataFrame] = None
        self.summary: Dict = {}
        self.insights: List[Dict] = []
        self.charts: List[Dict] = []
        self.timing: Dict[str, float] = {}
        
    def load_data(self, source: str | bytes, filename: str = "data.csv") -> Dict:
        """Load data from file path or bytes"""
        start = time.time()
        
        if isinstance(source, bytes):
            self.df = self.ingestion.load_from_bytes(source, filename)
        else:
            # Use auto-detect load method
            self.df = self.ingestion.load(source, filename)
            
        self.timing['load'] = time.time() - start
        
        # Get summary
        self.summary = self.ingestion.get_summary()
        self.summary['profile'] = self.ingestion.profile
        
        # Validate data
        issues = DataValidator.check_data_quality(self.df, self.ingestion.profile)
        self.summary['data_issues'] = issues
        
        return self.summary
    
    def compute_kpis(self) -> Dict:
        """Compute all KPIs with enhanced error handling"""
        start = time.time()
        
        if self.df is None:
            raise ValueError("No data loaded")
            
        try:
            kpi_engine = KPIEngine(self.df)
            
            # Compute KPIs
            self.df = kpi_engine.compute_all_kpis()
            
            # Get aggregations
            date_col = self.ingestion.get_date_column()
            if date_col:
                try:
                    self.df_by_date = kpi_engine.aggregate_by_date()
                except Exception as e:
                    print(f"Warning: Could not aggregate by date: {e}")
                    self.df_by_date = self.df
            else:
                self.df_by_date = self.df
                
            # Get dimension aggregations
            self.df_by_dimension = {}
            for dim in self.ingestion.get_dimension_columns()[:5]:  # Increased to 5 dimensions
                try:
                    self.df_by_dimension[dim] = kpi_engine.aggregate_by_dimension(dim)
                except Exception as e:
                    print(f"Warning: Could not aggregate by {dim}: {e}")
            
            # Get summary stats
            self.summary['kpis'] = kpi_engine.get_summary_stats()
            
            # Get daily stats
            daily_stats = kpi_engine.get_daily_stats()
            if daily_stats:
                self.summary['daily_stats'] = daily_stats
                
            # Get trend analysis
            try:
                trends = kpi_engine.get_trend_analysis()
                if trends:
                    self.summary['trends'] = trends
            except Exception as e:
                print(f"Warning: Could not compute trends: {e}")
            
            # Get period comparison
            self.summary['period_comparison'] = kpi_engine.get_period_comparison()
            
        except Exception as e:
            print(f"Error in KPI computation: {e}")
            self.summary['kpis'] = {}
            self.summary['period_comparison'] = {}
            
        self.timing['kpis'] = time.time() - start
        
        return self.summary.get('kpis', {})
    
    def detect_anomalies(self) -> Dict[str, List]:
        """Detect anomalies in the data"""
        start = time.time()
        
        anomalies = {}
        date_col = self.ingestion.get_date_column()
        
        if date_col and hasattr(self, 'df_by_date'):
            df_sorted = self.df_by_date.sort(date_col)
            
            # Check each numeric column for anomalies
            for col in ['ctr', 'impressions', 'clicks', 'spend', 'conversions', 'cpm', 'roas']:
                if col in df_sorted.columns:
                    try:
                        values = df_sorted[col].to_list()
                        col_anomalies = AnomalyDetector.rolling_zscore(values)
                        if col_anomalies:
                            anomalies[col] = col_anomalies
                    except Exception as e:
                        print(f"Warning: Could not detect anomalies in {col}: {e}")
        
        self.summary['anomalies'] = anomalies
        self.timing['anomalies'] = time.time() - start
        
        return anomalies
    
    def generate_insights(self, story_type: str = "growth") -> List[Dict]:
        """Generate insights from the data"""
        start = time.time()
        
        # Get top performers
        top_performers = {}
        for dim, df in self.df_by_dimension.items():
            top_performers[dim] = df.head(5)
        
        # Generate rule-based insights
        self.insights = self.insight_gen.generate_rule_based_insights(
            self.summary.get('kpis', {}),
            self.summary.get('period_comparison', {}),
            self.summary.get('anomalies', {}),
            top_performers
        )
        
        # Generate story narrative
        self.story = self.insight_gen.generate_story_narrative(self.insights, story_type)
        
        self.timing['insights'] = time.time() - start
        
        return self.insights
    
    def create_charts(self) -> List[Dict]:
        """Generate all charts"""
        start = time.time()
        
        # Prepare summary for chart generation
        chart_summary = {
            'date_column': self.ingestion.get_date_column(),
            'metrics': self.ingestion.get_metric_columns() + ['ctr', 'cpm', 'cpa', 'roas'],
            'dimensions': self.ingestion.get_dimension_columns(),
            'kpis': self.summary.get('kpis', {}),
            'period_comparison': self.summary.get('period_comparison', {})
        }
        
        # Use aggregated data for charts
        df_for_charts = self.df_by_date if hasattr(self, 'df_by_date') else self.df
        
        # Auto-select and generate charts
        self.charts = self.chart_gen.auto_select_charts(
            df_for_charts,
            chart_summary,
            self.insights
        )
        
        self.timing['charts'] = time.time() - start
        
        return self.charts
    
    def generate_report(self, filename: str = "insight_report", include_pdf: bool = True) -> Dict[str, str]:
        """Generate final PPTX and PDF reports"""
        start = time.time()
        
        # Generate PPTX deck
        pptx_path = self.slide_gen.generate_deck(
            self.story,
            self.charts,
            self.insights,
            self.summary.get('kpis', {}),
            filename
        )
        
        # Generate PDF report
        pdf_path = None
        if include_pdf:
            try:
                pdf_path = self.pdf_gen.generate_pdf(
                    self.story,
                    self.charts,
                    self.insights,
                    self.summary.get('kpis', {}),
                    filename
                )
            except Exception as e:
                print(f"Warning: PDF generation failed: {e}")
        
        # Generate evidence bundle
        data_sample = self.df.head(10).to_dicts() if self.df is not None else []
        evidence_path = self.slide_gen.generate_evidence_bundle(
            pptx_path,
            self.insights,
            data_sample,
            self.summary
        )
        
        self.timing['report'] = time.time() - start
        
        # Total time
        self.timing['total'] = sum(self.timing.values())
        
        result = {
            'pptx': pptx_path,
            'evidence': evidence_path,
            'timing': self.timing
        }
        
        if pdf_path:
            result['pdf'] = pdf_path
            
        return result
    
    def run_full_pipeline(self, 
                         source: str | bytes,
                         filename: str = "data.csv",
                         story_type: str = "growth",
                         output_name: str = "insight_report") -> Dict:
        """Run the complete pipeline end-to-end"""
        
        steps = []
        
        # Step 1: Load data
        steps.append({'step': 'Loading data...', 'status': 'running'})
        self.load_data(source, filename)
        steps[-1]['status'] = 'complete'
        steps[-1]['result'] = f"Loaded {self.summary['rows']} rows, {self.summary['columns']} columns"
        
        # Step 2: Compute KPIs
        steps.append({'step': 'Computing KPIs...', 'status': 'running'})
        self.compute_kpis()
        steps[-1]['status'] = 'complete'
        
        # Step 3: Detect anomalies
        steps.append({'step': 'Detecting anomalies...', 'status': 'running'})
        self.detect_anomalies()
        steps[-1]['status'] = 'complete'
        
        # Step 4: Generate insights
        steps.append({'step': 'Generating insights...', 'status': 'running'})
        self.generate_insights(story_type)
        steps[-1]['status'] = 'complete'
        steps[-1]['result'] = f"Generated {len(self.insights)} insights"
        
        # Step 5: Create charts
        steps.append({'step': 'Creating visualizations...', 'status': 'running'})
        self.create_charts()
        steps[-1]['status'] = 'complete'
        steps[-1]['result'] = f"Created {len(self.charts)} charts"
        
        # Step 6: Generate report
        steps.append({'step': 'Assembling presentation...', 'status': 'running'})
        output = self.generate_report(output_name)
        steps[-1]['status'] = 'complete'
        
        return {
            'steps': steps,
            'output': output,
            'summary': self.summary,
            'insights': self.insights,
            'story': self.story,
            'timing': self.timing
        }
    
    def regenerate_story(self, story_type: str) -> Dict:
        """Regenerate report with different story type"""
        
        # Regenerate insights with new story type
        self.generate_insights(story_type)
        
        # Regenerate report
        output = self.generate_report(f"insight_report_{story_type}")
        
        return {
            'output': output,
            'story': self.story,
            'insights': self.insights
        }


# CLI interface for testing
if __name__ == "__main__":
    import sys
    
    # Check for sample data
    if len(sys.argv) > 1:
        data_path = sys.argv[1]
    else:
        data_path = "data/sample_adtech_data.csv"
    
    print(f"\n🚀 Automated Insight Engine")
    print(f"=" * 50)
    
    pipeline = InsightPipeline()
    
    try:
        result = pipeline.run_full_pipeline(data_path)
        
        print(f"\n✅ Report generated successfully!")
        print(f"   📊 PPTX: {result['output']['pptx']}")
        print(f"   📁 Evidence: {result['output']['evidence']}")
        print(f"   ⏱️  Total time: {result['timing']['total']:.2f}s")
        
        print(f"\n📈 Key Insights ({len(result['insights'])} found):")
        for i, insight in enumerate(result['insights'][:3], 1):
            print(f"   {i}. {insight['headline']} (Confidence: {insight['confidence']}%)")
            
    except FileNotFoundError:
        print(f"❌ Data file not found: {data_path}")
        print("   Run: python generate_sample_data.py to create sample data")
    except Exception as e:
        print(f"❌ Error: {e}")
        raise
