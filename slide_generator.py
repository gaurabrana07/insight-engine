"""
Slide Assembly Engine
Generates PPTX presentations with python-pptx
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from typing import Dict, Any, List, Optional
from pathlib import Path
from datetime import datetime
import json
import os


class SlideGenerator:
    """Generates PowerPoint presentations from insights and charts"""
    
    # Brand colors
    COLORS = {
        'primary': RGBColor(37, 99, 235),      # Blue
        'secondary': RGBColor(100, 116, 139),   # Slate
        'success': RGBColor(22, 163, 74),       # Green
        'danger': RGBColor(220, 38, 38),        # Red
        'warning': RGBColor(202, 138, 4),       # Yellow
        'dark': RGBColor(30, 41, 59),           # Dark slate
        'light': RGBColor(248, 250, 252),       # Light
        'white': RGBColor(255, 255, 255),
    }
    
    def __init__(self, output_dir: str = "output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.prs = Presentation()
        
        # Set slide dimensions (16:9)
        self.prs.slide_width = Inches(13.333)
        self.prs.slide_height = Inches(7.5)
        
    def _add_title_slide(self, title: str, subtitle: str = "") -> None:
        """Add a title slide"""
        slide_layout = self.prs.slide_layouts[6]  # Blank
        slide = self.prs.slides.add_slide(slide_layout)
        
        # Background shape
        shape = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0,
            self.prs.slide_width, self.prs.slide_height
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = self.COLORS['primary']
        shape.line.fill.background()
        
        # Title
        title_box = slide.shapes.add_textbox(
            Inches(0.5), Inches(2.5),
            Inches(12.333), Inches(1.5)
        )
        title_frame = title_box.text_frame
        title_para = title_frame.paragraphs[0]
        title_para.text = title
        title_para.font.size = Pt(44)
        title_para.font.bold = True
        title_para.font.color.rgb = self.COLORS['white']
        title_para.alignment = PP_ALIGN.CENTER
        
        # Subtitle
        if subtitle:
            subtitle_box = slide.shapes.add_textbox(
                Inches(0.5), Inches(4.2),
                Inches(12.333), Inches(1)
            )
            sub_frame = subtitle_box.text_frame
            sub_para = sub_frame.paragraphs[0]
            sub_para.text = subtitle
            sub_para.font.size = Pt(20)
            sub_para.font.color.rgb = self.COLORS['light']
            sub_para.alignment = PP_ALIGN.CENTER
            
        # Date
        date_box = slide.shapes.add_textbox(
            Inches(0.5), Inches(6.5),
            Inches(12.333), Inches(0.5)
        )
        date_frame = date_box.text_frame
        date_para = date_frame.paragraphs[0]
        date_para.text = datetime.now().strftime("%B %d, %Y")
        date_para.font.size = Pt(14)
        date_para.font.color.rgb = self.COLORS['light']
        date_para.alignment = PP_ALIGN.CENTER
        
    def _add_section_header(self, title: str, description: str = "") -> None:
        """Add a section header slide"""
        slide_layout = self.prs.slide_layouts[6]
        slide = self.prs.slides.add_slide(slide_layout)
        
        # Accent bar
        bar = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, Inches(2.8),
            Inches(0.3), Inches(1.5)
        )
        bar.fill.solid()
        bar.fill.fore_color.rgb = self.COLORS['primary']
        bar.line.fill.background()
        
        # Title
        title_box = slide.shapes.add_textbox(
            Inches(0.8), Inches(2.8),
            Inches(11), Inches(1)
        )
        title_frame = title_box.text_frame
        title_para = title_frame.paragraphs[0]
        title_para.text = title
        title_para.font.size = Pt(36)
        title_para.font.bold = True
        title_para.font.color.rgb = self.COLORS['dark']
        
        if description:
            desc_box = slide.shapes.add_textbox(
                Inches(0.8), Inches(3.9),
                Inches(11), Inches(1)
            )
            desc_frame = desc_box.text_frame
            desc_para = desc_frame.paragraphs[0]
            desc_para.text = description
            desc_para.font.size = Pt(18)
            desc_para.font.color.rgb = self.COLORS['secondary']
            
    def _add_kpi_slide(self, title: str, chart_path: str, 
                       summary: Dict = None, notes: str = "") -> None:
        """Add a KPI overview slide with chart"""
        slide_layout = self.prs.slide_layouts[6]
        slide = self.prs.slides.add_slide(slide_layout)
        
        # Title
        title_box = slide.shapes.add_textbox(
            Inches(0.5), Inches(0.3),
            Inches(12), Inches(0.7)
        )
        title_frame = title_box.text_frame
        title_para = title_frame.paragraphs[0]
        title_para.text = title
        title_para.font.size = Pt(28)
        title_para.font.bold = True
        title_para.font.color.rgb = self.COLORS['dark']
        
        # Chart image
        if chart_path and os.path.exists(chart_path):
            slide.shapes.add_picture(
                chart_path,
                Inches(0.5), Inches(1.2),
                width=Inches(12.333)
            )
            
        # Notes
        if notes:
            notes_slide = slide.notes_slide
            notes_slide.notes_text_frame.text = notes
            
    def _add_insight_slide(self, title: str, insights: List[Dict],
                          chart_path: str = None) -> None:
        """Add an insight slide with bullets and optional chart"""
        slide_layout = self.prs.slide_layouts[6]
        slide = self.prs.slides.add_slide(slide_layout)
        
        # Title
        title_box = slide.shapes.add_textbox(
            Inches(0.5), Inches(0.3),
            Inches(12), Inches(0.7)
        )
        title_frame = title_box.text_frame
        title_para = title_frame.paragraphs[0]
        title_para.text = title
        title_para.font.size = Pt(28)
        title_para.font.bold = True
        title_para.font.color.rgb = self.COLORS['dark']
        
        # Layout: Chart on left, insights on right
        chart_width = Inches(6) if chart_path else Inches(0)
        text_left = Inches(6.8) if chart_path else Inches(0.5)
        text_width = Inches(5.8) if chart_path else Inches(12)
        
        # Add chart if available
        if chart_path and os.path.exists(chart_path):
            slide.shapes.add_picture(
                chart_path,
                Inches(0.5), Inches(1.2),
                width=Inches(6)
            )
        
        # Insights box
        insights_box = slide.shapes.add_textbox(
            text_left, Inches(1.2),
            text_width, Inches(5.5)
        )
        tf = insights_box.text_frame
        tf.word_wrap = True
        
        for i, insight in enumerate(insights[:4]):  # Max 4 insights per slide
            # Impact color
            impact = insight.get('impact', 'neutral')
            if impact == 'positive':
                bullet_color = self.COLORS['success']
            elif impact == 'negative':
                bullet_color = self.COLORS['danger']
            elif impact == 'warning':
                bullet_color = self.COLORS['warning']
            else:
                bullet_color = self.COLORS['primary']
            
            # Headline
            if i > 0:
                p = tf.add_paragraph()
            else:
                p = tf.paragraphs[0]
            p.text = f"● {insight.get('headline', '')}"
            p.font.size = Pt(16)
            p.font.bold = True
            p.font.color.rgb = self.COLORS['dark']
            p.space_after = Pt(4)
            
            # Detail
            p2 = tf.add_paragraph()
            p2.text = f"   {insight.get('detail', '')}"
            p2.font.size = Pt(13)
            p2.font.color.rgb = self.COLORS['secondary']
            p2.space_after = Pt(4)
            
            # Confidence badge
            confidence = insight.get('confidence', 0)
            p3 = tf.add_paragraph()
            p3.text = f"   Confidence: {confidence}%"
            p3.font.size = Pt(11)
            p3.font.italic = True
            p3.font.color.rgb = bullet_color
            p3.space_after = Pt(16)
            
        # Add notes with evidence
        notes_text = "EVIDENCE:\n"
        for insight in insights[:4]:
            notes_text += f"\n{insight.get('headline', '')}:\n"
            notes_text += f"Evidence: {json.dumps(insight.get('evidence', {}), indent=2)}\n"
            
        notes_slide = slide.notes_slide
        notes_slide.notes_text_frame.text = notes_text
        
    def _add_recommendations_slide(self, recommendations: List[Dict]) -> None:
        """Add an action recommendations slide"""
        slide_layout = self.prs.slide_layouts[6]
        slide = self.prs.slides.add_slide(slide_layout)
        
        # Title
        title_box = slide.shapes.add_textbox(
            Inches(0.5), Inches(0.3),
            Inches(12), Inches(0.7)
        )
        title_frame = title_box.text_frame
        title_para = title_frame.paragraphs[0]
        title_para.text = "📋 Recommended Actions"
        title_para.font.size = Pt(28)
        title_para.font.bold = True
        title_para.font.color.rgb = self.COLORS['dark']
        
        # Recommendations
        rec_box = slide.shapes.add_textbox(
            Inches(0.5), Inches(1.3),
            Inches(12), Inches(5.5)
        )
        tf = rec_box.text_frame
        tf.word_wrap = True
        
        for i, rec in enumerate(recommendations[:5]):
            # Priority number
            if i > 0:
                p = tf.add_paragraph()
            else:
                p = tf.paragraphs[0]
            
            # Get action from insight
            if isinstance(rec, dict):
                action = rec.get('action', str(rec))
                metric = rec.get('metric', '')
                headline = rec.get('headline', '')
            else:
                action = str(rec)
                metric = ''
                headline = ''
            
            p.text = f"{i+1}. {action}"
            p.font.size = Pt(18)
            p.font.bold = True
            p.font.color.rgb = self.COLORS['dark']
            p.space_after = Pt(6)
            
            # Context
            if headline:
                p2 = tf.add_paragraph()
                p2.text = f"    Based on: {headline}"
                p2.font.size = Pt(14)
                p2.font.color.rgb = self.COLORS['secondary']
                p2.space_after = Pt(20)
                
    def _add_summary_slide(self, summary: Dict, story_type: str = "growth") -> None:
        """Add an executive summary slide"""
        slide_layout = self.prs.slide_layouts[6]
        slide = self.prs.slides.add_slide(slide_layout)
        
        # Title
        title_box = slide.shapes.add_textbox(
            Inches(0.5), Inches(0.3),
            Inches(12), Inches(0.7)
        )
        title_frame = title_box.text_frame
        title_para = title_frame.paragraphs[0]
        title_para.text = "📊 Executive Summary"
        title_para.font.size = Pt(28)
        title_para.font.bold = True
        title_para.font.color.rgb = self.COLORS['dark']
        
        # Summary content
        content_box = slide.shapes.add_textbox(
            Inches(0.5), Inches(1.3),
            Inches(12), Inches(5.5)
        )
        tf = content_box.text_frame
        tf.word_wrap = True
        
        # Key stats
        p = tf.paragraphs[0]
        p.text = "Key Highlights:"
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = self.COLORS['primary']
        p.space_after = Pt(12)
        
        stats_text = summary.get('summary', '')
        if stats_text:
            p2 = tf.add_paragraph()
            p2.text = stats_text
            p2.font.size = Pt(16)
            p2.font.color.rgb = self.COLORS['dark']
            p2.space_after = Pt(20)
            
        # Story insights
        insights = summary.get('insights', [])
        if insights:
            p3 = tf.add_paragraph()
            p3.text = "Top Insights:"
            p3.font.size = Pt(18)
            p3.font.bold = True
            p3.font.color.rgb = self.COLORS['primary']
            p3.space_after = Pt(8)
            
            for insight in insights[:3]:
                p4 = tf.add_paragraph()
                p4.text = f"• {insight.get('headline', '')}"
                p4.font.size = Pt(14)
                p4.font.color.rgb = self.COLORS['dark']
                p4.space_after = Pt(4)
    
    def generate_deck(self, 
                     story: Dict,
                     charts: List[Dict],
                     insights: List[Dict],
                     summary_stats: Dict,
                     filename: str = "insight_report") -> str:
        """Generate complete presentation deck"""
        
        # Reset presentation
        self.prs = Presentation()
        self.prs.slide_width = Inches(13.333)
        self.prs.slide_height = Inches(7.5)
        
        story_type = story.get('story_type', 'growth')
        story_title = story.get('title', 'Performance Analysis')
        
        # 1. Title slide
        self._add_title_slide(
            "Automated Insight Report",
            story_title
        )
        
        # 2. Executive summary
        self._add_summary_slide(story, story_type)
        
        # 3. KPI Overview (if chart available)
        kpi_chart = next((c for c in charts if c['type'] == 'kpi_cards'), None)
        if kpi_chart:
            self._add_kpi_slide(
                "Key Performance Indicators",
                kpi_chart['path'],
                summary_stats
            )
        
        # 4. Trend analysis (if chart available)
        trend_chart = next((c for c in charts if c['type'] == 'trend'), None)
        if trend_chart:
            # Group trend insights
            trend_insights = [i for i in insights if i.get('type') == 'trend'][:3]
            self._add_insight_slide(
                "Trend Analysis",
                trend_insights if trend_insights else insights[:3],
                trend_chart['path']
            )
        
        # 5. Comparison slide (if chart available)
        comp_chart = next((c for c in charts if c['type'] == 'comparison'), None)
        if comp_chart:
            self._add_kpi_slide(
                "Period-over-Period Comparison",
                comp_chart['path']
            )
        
        # 6. Breakdown charts
        breakdown_charts = [c for c in charts if c['type'] == 'bar']
        for chart in breakdown_charts[:2]:
            perf_insights = [i for i in insights if i.get('type') == 'performance'][:2]
            self._add_insight_slide(
                chart['title'],
                perf_insights if perf_insights else [],
                chart['path']
            )
        
        # 7. Anomalies (if any)
        anomaly_insights = [i for i in insights if i.get('type') == 'anomaly']
        if anomaly_insights:
            self._add_insight_slide(
                "⚠️ Anomalies & Alerts",
                anomaly_insights[:3]
            )
        
        # 8. Recommendations
        recs = [i for i in insights if i.get('action')][:5]
        if recs:
            self._add_recommendations_slide(recs)
        
        # Save presentation
        output_path = self.output_dir / f"{filename}.pptx"
        self.prs.save(str(output_path))
        
        return str(output_path)
    
    def generate_evidence_bundle(self,
                                 pptx_path: str,
                                 insights: List[Dict],
                                 data_sample: List[Dict],
                                 summary: Dict) -> str:
        """Generate evidence bundle JSON"""
        
        bundle = {
            'generated_at': datetime.now().isoformat(),
            'report_path': pptx_path,
            'summary': summary,
            'insights': [],
            'data_sample': data_sample[:10]  # First 10 rows
        }
        
        for insight in insights:
            bundle['insights'].append({
                'headline': insight.get('headline', ''),
                'type': insight.get('type', ''),
                'confidence': insight.get('confidence', 0),
                'evidence': insight.get('evidence', {}),
                'action': insight.get('action', '')
            })
        
        # Save bundle
        bundle_path = self.output_dir / "evidence_bundle.json"
        with open(bundle_path, 'w') as f:
            json.dump(bundle, f, indent=2, default=str)
            
        return str(bundle_path)
