"""
Insight Extraction Module
LLM-backed summarizer + Statistical anomaly detection
"""
import polars as pl
import numpy as np
from typing import Dict, Any, List, Optional, Tuple
from scipy import stats
from datetime import datetime
import json
import os

# Import LLM libraries with fallback
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


class AnomalyDetector:
    """Detects anomalies in time series data using statistical methods"""
    
    @staticmethod
    def rolling_zscore(values: List[float], window: int = 7, threshold: float = 2.0) -> List[Dict]:
        """Detect anomalies using rolling z-score"""
        if len(values) < window + 1:
            return []
            
        anomalies = []
        values_arr = np.array(values)
        
        for i in range(window, len(values_arr)):
            window_data = values_arr[i-window:i]
            mean = np.mean(window_data)
            std = np.std(window_data)
            
            if std > 0:
                zscore = (values_arr[i] - mean) / std
                if abs(zscore) > threshold:
                    anomalies.append({
                        'index': i,
                        'value': float(values_arr[i]),
                        'zscore': float(zscore),
                        'expected': float(mean),
                        'direction': 'up' if zscore > 0 else 'down',
                        'severity': 'high' if abs(zscore) > 3 else 'medium'
                    })
                    
        return anomalies
    
    @staticmethod
    def detect_trend_change(values: List[float], dates: List[Any], min_periods: int = 5) -> Dict:
        """Detect significant trend changes"""
        if len(values) < min_periods * 2:
            return {}
            
        n = len(values)
        mid = n // 2
        
        first_half = values[:mid]
        second_half = values[mid:]
        
        # T-test for mean difference
        if len(first_half) >= 2 and len(second_half) >= 2:
            t_stat, p_value = stats.ttest_ind(first_half, second_half)
            
            first_mean = np.mean(first_half)
            second_mean = np.mean(second_half)
            change_pct = ((second_mean - first_mean) / first_mean * 100) if first_mean != 0 else 0
            
            return {
                'detected': p_value < 0.05 and abs(change_pct) > 10,
                't_stat': float(t_stat),
                'p_value': float(p_value),
                'first_period_mean': float(first_mean),
                'second_period_mean': float(second_mean),
                'change_pct': float(change_pct),
                'direction': 'increasing' if change_pct > 0 else 'decreasing'
            }
            
        return {}
    
    @staticmethod
    def week_over_week_change(df: pl.DataFrame, date_col: str, metric_col: str) -> Dict:
        """Calculate week-over-week change"""
        df_sorted = df.sort(date_col)
        dates = df_sorted[date_col].to_list()
        values = df_sorted[metric_col].to_list()
        
        if len(values) < 14:
            # Use available data split
            mid = len(values) // 2
            this_week = values[mid:]
            last_week = values[:mid]
        else:
            this_week = values[-7:]
            last_week = values[-14:-7]
            
        this_week_total = sum(this_week)
        last_week_total = sum(last_week)
        
        if last_week_total > 0:
            change_pct = ((this_week_total - last_week_total) / last_week_total) * 100
        else:
            change_pct = 0
            
        return {
            'this_period': float(this_week_total),
            'last_period': float(last_week_total),
            'change_pct': round(float(change_pct), 2),
            'direction': 'up' if change_pct > 0 else 'down'
        }


class InsightGenerator:
    """Generates insights from data using rules and LLM"""
    
    def __init__(self, llm_provider: str = "gemini"):
        self.llm_provider = llm_provider
        self.insights: List[Dict] = []
        self.llm_enabled = False
        
        # Initialize LLM
        if llm_provider == "gemini" and GEMINI_AVAILABLE:
            api_key = os.getenv("GEMINI_API_KEY", "")
            if api_key:
                try:
                    genai.configure(api_key=api_key)
                    # Use gemini-1.5-flash for faster responses (or gemini-pro)
                    self.model = genai.GenerativeModel('gemini-1.5-flash')
                    self.llm_enabled = True
                    print("✅ Gemini LLM initialized successfully")
                except Exception as e:
                    print(f"⚠️ Failed to initialize Gemini: {e}")
                    self.model = None
            else:
                print("ℹ️ No GEMINI_API_KEY found - using rule-based insights only")
                self.model = None
        elif llm_provider == "openai" and OPENAI_AVAILABLE:
            api_key = os.getenv("OPENAI_API_KEY", "")
            if api_key:
                try:
                    self.client = openai.OpenAI(api_key=api_key)
                    self.model = "gpt-4o-mini"
                    self.llm_enabled = True
                    print("✅ OpenAI LLM initialized successfully")
                except Exception as e:
                    print(f"⚠️ Failed to initialize OpenAI: {e}")
                    self.model = None
            else:
                print("ℹ️ No OPENAI_API_KEY found - using rule-based insights only")
                self.model = None
        else:
            self.model = None
            
    def generate_rule_based_insights(self, 
                                     summary_stats: Dict,
                                     period_comparison: Dict,
                                     anomalies: Dict[str, List],
                                     top_performers: Dict[str, pl.DataFrame]) -> List[Dict]:
        """Generate insights using rule-based logic with enhanced analysis"""
        insights = []
        
        # 1. Overall Performance Insights from Summary Stats
        if summary_stats:
            # CTR Performance
            if 'ctr' in summary_stats:
                ctr = summary_stats['ctr']
                if ctr > 3.0:
                    insights.append({
                        'type': 'performance',
                        'metric': 'ctr',
                        'headline': f'Excellent CTR of {ctr:.2f}% - above industry average',
                        'detail': 'Click-through rate exceeds typical benchmarks of 2-3%',
                        'impact': 'positive',
                        'confidence': 90,
                        'evidence': {'ctr': ctr, 'benchmark': '2-3%'},
                        'action': 'Scale successful ad creatives to maximize engagement'
                    })
                elif ctr < 1.0:
                    insights.append({
                        'type': 'performance',
                        'metric': 'ctr',
                        'headline': f'CTR of {ctr:.2f}% needs improvement',
                        'detail': 'Click-through rate below industry average of 2-3%',
                        'impact': 'negative',
                        'confidence': 85,
                        'evidence': {'ctr': ctr, 'benchmark': '2-3%'},
                        'action': 'Test new ad creatives, headlines, and targeting options'
                    })
                    
            # ROAS Performance
            if 'roas' in summary_stats:
                roas = summary_stats['roas']
                if roas > 4.0:
                    insights.append({
                        'type': 'performance',
                        'metric': 'roas',
                        'headline': f'Strong ROAS of {roas:.2f}x - excellent return on ad spend',
                        'detail': 'Every $1 spent generates ${:.2f} in revenue'.format(roas),
                        'impact': 'positive',
                        'confidence': 92,
                        'evidence': {'roas': roas},
                        'action': 'Consider increasing budget to scale profitable campaigns'
                    })
                elif roas < 1.0:
                    insights.append({
                        'type': 'performance',
                        'metric': 'roas',
                        'headline': f'ROAS of {roas:.2f}x - spending more than earning',
                        'detail': 'Current ad spend is not generating positive returns',
                        'impact': 'negative',
                        'confidence': 95,
                        'evidence': {'roas': roas},
                        'action': 'Pause underperforming campaigns and audit targeting'
                    })
                    
            # CPA Analysis
            if 'cpa' in summary_stats and 'revenue' in summary_stats:
                cpa = summary_stats['cpa']
                avg_order = summary_stats['revenue']['total'] / summary_stats.get('conversions', {}).get('total', 1) if summary_stats.get('conversions', {}).get('total', 0) > 0 else 0
                if cpa > 0 and avg_order > 0:
                    cpa_ratio = cpa / avg_order * 100
                    if cpa_ratio > 50:
                        insights.append({
                            'type': 'efficiency',
                            'metric': 'cpa',
                            'headline': f'High CPA of ${cpa:.2f} consuming {cpa_ratio:.0f}% of order value',
                            'detail': f'Average order value is ${avg_order:.2f}',
                            'impact': 'negative',
                            'confidence': 88,
                            'evidence': {'cpa': cpa, 'avg_order_value': avg_order},
                            'action': 'Optimize conversion funnel and reduce acquisition costs'
                        })
                        
            # Profit Analysis
            if 'profit' in summary_stats:
                profit = summary_stats['profit']
                margin = summary_stats.get('profit_margin', 0)
                if profit > 0:
                    insights.append({
                        'type': 'financial',
                        'metric': 'profit',
                        'headline': f'Total profit of ${profit:,.2f} ({margin:.1f}% margin)',
                        'detail': 'Campaigns are generating positive ROI',
                        'impact': 'positive',
                        'confidence': 95,
                        'evidence': {'profit': profit, 'margin': margin},
                        'action': 'Reinvest profits into top-performing channels'
                    })
                else:
                    insights.append({
                        'type': 'financial',
                        'metric': 'profit',
                        'headline': f'Negative profit of ${abs(profit):,.2f} - campaigns losing money',
                        'detail': 'Total revenue is less than total ad spend',
                        'impact': 'negative',
                        'confidence': 95,
                        'evidence': {'profit': profit, 'margin': margin},
                        'action': 'Immediate campaign audit required - pause unprofitable ads'
                    })
                    
            # Volume Insights
            if 'impressions' in summary_stats:
                imps = summary_stats['impressions']['total']
                if imps > 1000000:
                    insights.append({
                        'type': 'reach',
                        'metric': 'impressions',
                        'headline': f'Strong reach with {imps/1000000:.1f}M impressions',
                        'detail': 'Significant audience exposure achieved',
                        'impact': 'positive',
                        'confidence': 85,
                        'evidence': {'impressions': imps},
                        'action': 'Focus on conversion optimization to maximize reach value'
                    })
                    
            # Conversion Volume
            if 'conversions' in summary_stats:
                conv_data = summary_stats['conversions']
                conv_total = conv_data['total']
                if conv_total > 0:
                    insights.append({
                        'type': 'conversion',
                        'metric': 'conversions',
                        'headline': f'Generated {conv_total:,.0f} total conversions',
                        'detail': f'Average: {conv_data.get("mean", 0):.1f} per day/segment',
                        'impact': 'positive',
                        'confidence': 90,
                        'evidence': conv_data,
                        'action': 'Analyze conversion sources to identify scaling opportunities'
                    })
        
        # 2. Period Comparison Insights
        for metric, data in period_comparison.items():
            if isinstance(data, dict) and 'change_pct' in data:
                change = data['change_pct']
                if abs(change) > 5:  # Lower threshold for more insights
                    direction = "increased" if change > 0 else "decreased"
                    
                    # Determine if change is good or bad
                    good_if_up = metric in ['clicks', 'conversions', 'revenue', 'ctr', 'roas', 'impressions']
                    is_positive = (change > 0 and good_if_up) or (change < 0 and not good_if_up)
                    
                    magnitude = 'significantly' if abs(change) > 20 else ('moderately' if abs(change) > 10 else 'slightly')
                    
                    insight = {
                        'type': 'trend',
                        'metric': metric,
                        'headline': f"{metric.upper()} {magnitude} {direction} by {abs(change):.1f}%",
                        'detail': f"Current: {data['current']:,.2f} vs Previous: {data['previous']:,.2f}",
                        'impact': 'positive' if is_positive else 'negative',
                        'confidence': min(95, 55 + abs(change)),
                        'evidence': data,
                        'action': self._generate_action(metric, change, is_positive)
                    }
                    insights.append(insight)
                    
        # 3. Anomaly Insights
        for metric, anomaly_list in anomalies.items():
            for anomaly in anomaly_list[:3]:  # Top 3 anomalies per metric
                direction = "spike" if anomaly['direction'] == 'up' else "drop"
                severity_label = "significant" if anomaly['severity'] == 'high' else "notable"
                insight = {
                    'type': 'anomaly',
                    'metric': metric,
                    'headline': f"{severity_label.title()} {direction} detected in {metric}",
                    'detail': f"Value: {anomaly['value']:,.2f} (Z-score: {anomaly['zscore']:.1f}, Expected: ~{anomaly['expected']:,.2f})",
                    'impact': 'warning',
                    'confidence': min(95, 50 + abs(anomaly['zscore']) * 10),
                    'evidence': anomaly,
                    'action': f"Investigate the cause of the {direction} - check for external factors or campaign changes"
                }
                insights.append(insight)
                
        # 4. Top Performer Insights - Enhanced
        for dim, df in top_performers.items():
            if len(df) > 0:
                rows = df.head(3).to_dicts()  # Get top 3 instead of just 1
                
                # Best performer
                if rows:
                    top_row = rows[0]
                    for metric in ['roas', 'ctr', 'conversion_rate', 'revenue', 'conversions', 'clicks']:
                        if metric in top_row and top_row[metric]:
                            insights.append({
                                'type': 'champion',
                                'metric': metric,
                                'headline': f"Top {dim}: '{top_row[dim]}' leads with best {metric}",
                                'detail': f"{metric.upper()}: {top_row[metric]:,.2f}",
                                'impact': 'positive',
                                'confidence': 88,
                                'evidence': top_row,
                                'action': f"Double down on '{top_row[dim]}' - allocate more budget"
                            })
                            break
                            
                    # Spend efficiency insight
                    if 'spend' in top_row and 'roas' in top_row:
                        spend = top_row.get('spend', 0)
                        roas = top_row.get('roas', 0)
                        if spend > 0 and roas > 0:
                            insights.append({
                                'type': 'efficiency',
                                'metric': 'spend_efficiency',
                                'headline': f"'{top_row[dim]}' generates ${roas:.2f} per $1 spent",
                                'detail': f"Total spend: ${spend:,.2f}, ROAS: {roas:.2f}x",
                                'impact': 'positive' if roas > 1 else 'negative',
                                'confidence': 85,
                                'evidence': {'spend': spend, 'roas': roas, dim: top_row[dim]},
                                'action': 'Reallocate budget from low ROAS to high ROAS segments'
                            })
                            
                # Compare top vs bottom if we have enough data
                if len(rows) >= 2:
                    for metric in ['roas', 'ctr', 'conversion_rate']:
                        if metric in rows[0] and metric in rows[-1]:
                            top_val = rows[0].get(metric, 0)
                            bottom_val = rows[-1].get(metric, 0)
                            if bottom_val > 0:
                                ratio = top_val / bottom_val
                                if ratio > 2:
                                    insights.append({
                                        'type': 'variance',
                                        'metric': metric,
                                        'headline': f"Top {dim} has {ratio:.1f}x better {metric} than others",
                                        'detail': f"Best: {top_val:.2f} vs Lowest: {bottom_val:.2f}",
                                        'impact': 'warning',
                                        'confidence': 82,
                                        'evidence': {'top': top_val, 'bottom': bottom_val, 'ratio': ratio},
                                        'action': f'Review underperforming {dim}s for optimization opportunities'
                                    })
                                    break
        
        # 5. Remove duplicates and sort by confidence
        seen = set()
        unique_insights = []
        for insight in insights:
            key = (insight['type'], insight['metric'], insight.get('impact'))
            if key not in seen:
                seen.add(key)
                unique_insights.append(insight)
                
        unique_insights.sort(key=lambda x: x['confidence'], reverse=True)
        
        self.insights = unique_insights
        return unique_insights
    
    def _generate_action(self, metric: str, change: float, is_positive: bool) -> str:
        """Generate action recommendation based on metric change"""
        actions = {
            'ctr': {
                True: "Continue optimizing creative elements that are driving engagement",
                False: "Review ad creatives and targeting - consider A/B testing new variations"
            },
            'spend': {
                True: "Monitor ROAS to ensure increased spend is generating returns",
                False: "Evaluate if reduced spend is impacting reach and conversions"
            },
            'conversions': {
                True: "Scale successful campaigns and identify what's driving conversions",
                False: "Audit conversion funnel and landing pages for friction points"
            },
            'revenue': {
                True: "Analyze which channels/campaigns are driving growth to double down",
                False: "Review pricing, targeting, and campaign performance urgently"
            },
            'impressions': {
                True: "Ensure increased reach is reaching the right audience",
                False: "Check budget allocation and bid strategies"
            },
            'cpm': {
                True: "Review targeting efficiency - consider narrower audiences",
                False: "Good cost efficiency - consider scaling volume"
            },
            'cpa': {
                True: "Optimize targeting and creatives to reduce acquisition cost",
                False: "Great efficiency - consider scaling while maintaining performance"
            },
            'roas': {
                True: "Scale high-performing campaigns",
                False: "Pause underperforming campaigns and reallocate budget"
            }
        }
        
        if metric in actions:
            return actions[metric][is_positive]
        return "Monitor this metric closely and investigate root causes"
    
    async def enhance_with_llm(self, insights: List[Dict], context: str = "") -> List[Dict]:
        """Enhance insights with LLM-generated narratives"""
        if not self.model or not self.llm_enabled:
            return insights
            
        enhanced = []
        
        for insight in insights[:5]:  # Limit to top 5 for cost control
            prompt = self._build_insight_prompt(insight, context)
            
            try:
                if self.llm_provider == "gemini":
                    response = self.model.generate_content(prompt)
                    llm_response = response.text
                else:
                    # Updated OpenAI API format
                    response = self.client.chat.completions.create(
                        model=self.model,
                        messages=[
                            {"role": "system", "content": "You are an expert marketing analytics writer."},
                            {"role": "user", "content": prompt}
                        ],
                        temperature=0.3
                    )
                    llm_response = response.choices[0].message.content
                    
                # Parse LLM response
                try:
                    llm_data = json.loads(llm_response)
                    insight['headline'] = llm_data.get('headline', insight['headline'])
                    insight['detail'] = llm_data.get('detail', insight['detail'])
                    insight['action'] = llm_data.get('action', insight['action'])
                    insight['llm_enhanced'] = True
                except json.JSONDecodeError:
                    insight['llm_narrative'] = llm_response
                    insight['llm_enhanced'] = True
                    
            except Exception as e:
                insight['llm_error'] = str(e)
                
            enhanced.append(insight)
            
        # Add remaining insights without LLM enhancement
        enhanced.extend(insights[5:])
        
        return enhanced
    
    def _build_insight_prompt(self, insight: Dict, context: str = "") -> str:
        """Build prompt for LLM insight enhancement"""
        return f"""You are an expert marketing analytics writer. Based on the data insight below, create an executive-grade summary.

INSIGHT DATA:
- Type: {insight['type']}
- Metric: {insight['metric']}
- Current Headline: {insight['headline']}
- Detail: {insight['detail']}
- Evidence: {json.dumps(insight['evidence'])}

BUSINESS CONTEXT: {context if context else 'AdTech/Marketing performance analysis'}

OUTPUT FORMAT (JSON only):
{{
    "headline": "<concise insight in <=15 words>",
    "detail": "<supporting detail in <=30 words>",
    "action": "<recommended action in <=15 words>",
    "confidence": <0-100>
}}

Respond with only the JSON, no additional text."""

    def generate_story_narrative(self, insights: List[Dict], story_type: str = "growth") -> Dict:
        """Generate a narrative storyline from insights"""
        
        story_configs = {
            'growth': {
                'title': 'Growth & Opportunity Analysis',
                'focus': ['positive', 'performance'],
                'tone': 'optimistic'
            },
            'risk': {
                'title': 'Risk & Issue Analysis', 
                'focus': ['negative', 'warning', 'anomaly'],
                'tone': 'cautious'
            },
            'optimization': {
                'title': 'Optimization Recommendations',
                'focus': ['all'],
                'tone': 'action-oriented'
            }
        }
        
        config = story_configs.get(story_type, story_configs['growth'])
        
        # Filter insights based on story type
        if 'all' in config['focus']:
            filtered = insights
        else:
            filtered = [i for i in insights if i.get('impact') in config['focus'] or i.get('type') in config['focus']]
            
        if not filtered:
            filtered = insights[:3]
            
        return {
            'title': config['title'],
            'story_type': story_type,
            'tone': config['tone'],
            'insights': filtered[:5],  # Top 5 per story
            'summary': self._generate_story_summary(filtered[:5], story_type)
        }
    
    def _generate_story_summary(self, insights: List[Dict], story_type: str) -> str:
        """Generate a summary paragraph for the story"""
        if not insights:
            return "No significant insights found for this analysis."
            
        if story_type == 'growth':
            positive = [i for i in insights if i.get('impact') == 'positive']
            if positive:
                return f"Analysis identified {len(positive)} growth opportunities. Key highlight: {positive[0]['headline']}"
            return "Focus on optimization opportunities to drive growth."
            
        elif story_type == 'risk':
            negative = [i for i in insights if i.get('impact') in ['negative', 'warning']]
            if negative:
                return f"Analysis flagged {len(negative)} areas requiring attention. Priority: {negative[0]['headline']}"
            return "No critical risks identified in the current period."
            
        else:  # optimization
            actions = [i.get('action', '') for i in insights if i.get('action')]
            if actions:
                return f"Top recommendation: {actions[0]}"
            return "Review insights for optimization opportunities."
