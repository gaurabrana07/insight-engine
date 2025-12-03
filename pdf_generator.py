"""
PDF Report Generator
Generates executive-ready PDF reports using ReportLab
"""
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime
import os


class PDFGenerator:
    """Generates PDF reports from insights and charts"""
    
    def __init__(self, output_dir: str = "output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Define custom styles
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
        
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            textColor=colors.HexColor('#1e293b'),
            alignment=TA_CENTER
        ))
        
        # Subtitle style
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Normal'],
            fontSize=14,
            spaceAfter=20,
            textColor=colors.HexColor('#64748b'),
            alignment=TA_CENTER
        ))
        
        # Section header style
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceBefore=20,
            spaceAfter=12,
            textColor=colors.HexColor('#2563eb'),
            borderColor=colors.HexColor('#2563eb'),
            borderWidth=0,
            leftIndent=0
        ))
        
        # Insight headline style
        self.styles.add(ParagraphStyle(
            name='InsightHeadline',
            parent=self.styles['Normal'],
            fontSize=12,
            spaceBefore=10,
            spaceAfter=4,
            textColor=colors.HexColor('#1e293b'),
            fontName='Helvetica-Bold'
        ))
        
        # Insight detail style
        self.styles.add(ParagraphStyle(
            name='InsightDetail',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=8,
            textColor=colors.HexColor('#475569'),
            leftIndent=20
        ))
        
        # Confidence badge style
        self.styles.add(ParagraphStyle(
            name='ConfidenceBadge',
            parent=self.styles['Normal'],
            fontSize=9,
            spaceAfter=12,
            textColor=colors.HexColor('#16a34a'),
            leftIndent=20,
            fontName='Helvetica-Oblique'
        ))
        
        # Action style
        self.styles.add(ParagraphStyle(
            name='ActionText',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=15,
            textColor=colors.HexColor('#2563eb'),
            leftIndent=20
        ))
        
    def _get_impact_color(self, impact: str) -> colors.Color:
        """Get color based on impact type"""
        impact_colors = {
            'positive': colors.HexColor('#16a34a'),
            'negative': colors.HexColor('#dc2626'),
            'warning': colors.HexColor('#ca8a04'),
            'neutral': colors.HexColor('#64748b')
        }
        return impact_colors.get(impact, impact_colors['neutral'])
        
    def _create_title_page(self, story: Dict) -> List:
        """Create title page elements"""
        elements = []
        
        # Add spacing
        elements.append(Spacer(1, 2 * inch))
        
        # Main title
        elements.append(Paragraph(
            "Automated Insight Report",
            self.styles['CustomTitle']
        ))
        
        # Story title
        elements.append(Paragraph(
            story.get('title', 'Performance Analysis'),
            self.styles['CustomSubtitle']
        ))
        
        elements.append(Spacer(1, 0.5 * inch))
        
        # Date
        elements.append(Paragraph(
            datetime.now().strftime("%B %d, %Y"),
            self.styles['CustomSubtitle']
        ))
        
        elements.append(Spacer(1, 1 * inch))
        
        # Summary
        if story.get('summary'):
            elements.append(Paragraph(
                story['summary'],
                self.styles['Normal']
            ))
        
        elements.append(PageBreak())
        return elements
    
    def _create_kpi_section(self, kpi_stats: Dict, chart_path: str = None) -> List:
        """Create KPI overview section"""
        elements = []
        
        elements.append(Paragraph(
            "📊 Key Performance Indicators",
            self.styles['SectionHeader']
        ))
        
        # KPI table
        if kpi_stats:
            kpi_data = [['Metric', 'Current', 'Previous', 'Change']]
            
            for metric, values in kpi_stats.items():
                if isinstance(values, dict) and 'current' in values:
                    current = f"{values['current']:,.2f}"
                    previous = f"{values.get('previous', 0):,.2f}"
                    change = values.get('change_pct', 0)
                    change_str = f"{'+' if change > 0 else ''}{change:.1f}%"
                    kpi_data.append([metric.upper(), current, previous, change_str])
            
            if len(kpi_data) > 1:
                table = Table(kpi_data, colWidths=[2*inch, 1.5*inch, 1.5*inch, 1.2*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2563eb')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 11),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f8fafc')),
                    ('TEXTCOLOR', (0, 1), (-1, -1), colors.HexColor('#1e293b')),
                    ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 1), (-1, -1), 10),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
                    ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
                    ('TOPPADDING', (0, 1), (-1, -1), 8),
                    ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
                ]))
                elements.append(table)
                elements.append(Spacer(1, 0.3 * inch))
        
        # Add chart if available
        if chart_path and os.path.exists(chart_path):
            img = Image(chart_path, width=6*inch, height=3*inch)
            elements.append(img)
            elements.append(Spacer(1, 0.3 * inch))
        
        return elements
    
    def _create_insights_section(self, insights: List[Dict], section_title: str = "Key Insights") -> List:
        """Create insights section"""
        elements = []
        
        elements.append(Paragraph(
            f"🔑 {section_title}",
            self.styles['SectionHeader']
        ))
        
        for insight in insights[:6]:  # Limit to 6 insights per section
            # Impact indicator
            impact = insight.get('impact', 'neutral')
            impact_icon = {
                'positive': '✅',
                'negative': '⚠️',
                'warning': '⚡',
                'neutral': '📌'
            }.get(impact, '📌')
            
            # Headline
            elements.append(Paragraph(
                f"{impact_icon} {insight.get('headline', '')}",
                self.styles['InsightHeadline']
            ))
            
            # Detail
            elements.append(Paragraph(
                insight.get('detail', ''),
                self.styles['InsightDetail']
            ))
            
            # Confidence
            confidence = insight.get('confidence', 0)
            confidence_color = '#16a34a' if confidence >= 80 else '#ca8a04' if confidence >= 60 else '#dc2626'
            elements.append(Paragraph(
                f"Confidence: {confidence}%",
                ParagraphStyle(
                    'ConfidenceInline',
                    parent=self.styles['ConfidenceBadge'],
                    textColor=colors.HexColor(confidence_color)
                )
            ))
            
            # Action
            if insight.get('action'):
                elements.append(Paragraph(
                    f"💡 {insight['action']}",
                    self.styles['ActionText']
                ))
        
        return elements
    
    def _create_recommendations_section(self, insights: List[Dict]) -> List:
        """Create recommendations section"""
        elements = []
        
        elements.append(Paragraph(
            "📋 Recommended Actions",
            self.styles['SectionHeader']
        ))
        
        recommendations = [i for i in insights if i.get('action')][:5]
        
        for i, rec in enumerate(recommendations, 1):
            elements.append(Paragraph(
                f"<b>{i}.</b> {rec.get('action', '')}",
                self.styles['InsightHeadline']
            ))
            elements.append(Paragraph(
                f"Based on: {rec.get('headline', '')}",
                self.styles['InsightDetail']
            ))
            elements.append(Spacer(1, 0.15 * inch))
        
        return elements
    
    def _add_charts_section(self, charts: List[Dict]) -> List:
        """Add charts to the report"""
        elements = []
        
        for chart in charts[:4]:  # Limit to 4 charts
            if chart.get('path') and os.path.exists(chart['path']):
                elements.append(Paragraph(
                    chart.get('title', 'Chart'),
                    self.styles['SectionHeader']
                ))
                
                try:
                    img = Image(chart['path'], width=6*inch, height=3.5*inch)
                    elements.append(img)
                    elements.append(Spacer(1, 0.3 * inch))
                except Exception as e:
                    print(f"Warning: Could not add chart {chart['path']}: {e}")
        
        return elements
    
    def generate_pdf(self,
                     story: Dict,
                     charts: List[Dict],
                     insights: List[Dict],
                     kpi_stats: Dict,
                     filename: str = "insight_report") -> str:
        """Generate complete PDF report"""
        
        output_path = self.output_dir / f"{filename}.pdf"
        
        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=A4,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )
        
        elements = []
        
        # Title page
        elements.extend(self._create_title_page(story))
        
        # Executive Summary / KPI Section
        kpi_chart = next((c for c in charts if c.get('type') == 'kpi_cards'), None)
        elements.extend(self._create_kpi_section(
            kpi_stats, 
            kpi_chart['path'] if kpi_chart else None
        ))
        
        elements.append(PageBreak())
        
        # Insights Section
        elements.extend(self._create_insights_section(insights))
        
        elements.append(PageBreak())
        
        # Charts Section
        elements.extend(self._add_charts_section(charts))
        
        # Recommendations Section
        elements.extend(self._create_recommendations_section(insights))
        
        # Footer info
        elements.append(Spacer(1, 0.5 * inch))
        elements.append(Paragraph(
            f"Generated by Automated Insight Engine | {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            ParagraphStyle(
                'Footer',
                parent=self.styles['Normal'],
                fontSize=8,
                textColor=colors.HexColor('#94a3b8'),
                alignment=TA_CENTER
            )
        ))
        
        # Build PDF
        doc.build(elements)
        
        return str(output_path)


# Test function
if __name__ == "__main__":
    generator = PDFGenerator()
    
    # Sample data
    story = {
        'title': 'Growth & Opportunity Analysis',
        'story_type': 'growth',
        'summary': 'Analysis identified 5 growth opportunities with strong performance metrics.'
    }
    
    insights = [
        {
            'headline': 'CTR increased by 25% week-over-week',
            'detail': 'Current period: 2.5%, Previous: 2.0%',
            'impact': 'positive',
            'confidence': 92,
            'action': 'Scale successful campaigns driving engagement'
        },
        {
            'headline': 'ROAS exceeds target at 4.2x',
            'detail': 'Revenue per ad dollar is strong',
            'impact': 'positive',
            'confidence': 88,
            'action': 'Consider increasing budget allocation'
        }
    ]
    
    kpi_stats = {
        'ctr': {'current': 2.5, 'previous': 2.0, 'change_pct': 25},
        'roas': {'current': 4.2, 'previous': 3.8, 'change_pct': 10.5}
    }
    
    pdf_path = generator.generate_pdf(story, [], insights, kpi_stats, "test_report")
    print(f"Generated PDF: {pdf_path}")
