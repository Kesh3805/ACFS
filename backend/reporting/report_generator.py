"""
PDF Forensic Report Generator
"""
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image as RLImage, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
import matplotlib.pyplot as plt
import numpy as np
from io import BytesIO


class ForensicReportGenerator:
    """Generate PDF forensic reports"""
    
    def __init__(self, output_dir: str = "reports"):
        """
        Initialize report generator
        
        Args:
            output_dir: Directory to save reports
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.styles = getSampleStyleSheet()
        self._setup_styles()
    
    def _setup_styles(self):
        """Setup custom styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=TA_CENTER
        ))
        
        # Section header style
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12,
            spaceBefore=12
        ))
        
        # Subsection style
        self.styles.add(ParagraphStyle(
            name='SubSection',
            parent=self.styles['Heading3'],
            fontSize=12,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=8
        ))
    
    def _create_header(self) -> list:
        """Create report header"""
        elements = []
        
        # Title
        title = Paragraph(
            "AI Content Forensics Report",
            self.styles['CustomTitle']
        )
        elements.append(title)
        elements.append(Spacer(1, 0.2*inch))
        
        # Timestamp
        timestamp = Paragraph(
            f"<b>Generated:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            self.styles['Normal']
        )
        elements.append(timestamp)
        elements.append(Spacer(1, 0.3*inch))
        
        return elements
    
    def _create_summary_section(self, analysis_results: Dict[str, Any]) -> list:
        """Create executive summary section"""
        elements = []
        
        elements.append(Paragraph("Executive Summary", self.styles['SectionHeader']))
        
        # Get classification
        classification = analysis_results.get('classification', 'Unknown')
        confidence = analysis_results.get('confidence', 0.0)
        score = analysis_results.get('fused_score', 0.5)
        
        # Summary table
        summary_data = [
            ['<b>Classification</b>', classification],
            ['<b>Confidence</b>', f"{confidence:.2%}"],
            ['<b>AI Likelihood Score</b>', f"{score:.4f}"],
            ['<b>Content Type</b>', analysis_results.get('content_type', 'Unknown')]
        ]
        
        summary_table = Table(summary_data, colWidths=[2.5*inch, 3.5*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f8f9fa')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
        ]))
        
        elements.append(summary_table)
        elements.append(Spacer(1, 0.3*inch))
        
        return elements
    
    def _create_model_results_section(self, model_results: Dict[str, Any]) -> list:
        """Create model results section"""
        elements = []
        
        elements.append(Paragraph("Model Detection Results", self.styles['SectionHeader']))
        
        for model_name, results in model_results.items():
            elements.append(Paragraph(f"{model_name} Model", self.styles['SubSection']))
            
            # Results table
            ai_score = results.get('ai_generated', results.get('ai_likelihood_score', 0.0))
            human_score = results.get('human_generated', results.get('human_written', 0.0))
            
            model_data = [
                ['Metric', 'Value'],
                ['AI-Generated Score', f"{ai_score:.4f}"],
                ['Human-Generated Score', f"{human_score:.4f}"],
                ['Classification', 'AI-Generated' if ai_score > 0.5 else 'Human-Generated']
            ]
            
            model_table = Table(model_data, colWidths=[2.5*inch, 3.5*inch])
            model_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
            ]))
            
            elements.append(model_table)
            elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def _create_forensic_section(self, forensic_results: Dict[str, Any]) -> list:
        """Create forensic analysis section"""
        elements = []
        
        elements.append(Paragraph("Forensic Analysis", self.styles['SectionHeader']))
        
        # Add forensic checks
        if 'ela_analysis' in forensic_results:
            elements.append(Paragraph("Error Level Analysis (ELA)", self.styles['SubSection']))
            ela = forensic_results['ela_analysis']
            stats = ela.get('statistics', {})
            
            ela_data = [
                ['Metric', 'Value'],
                ['Mean Error Level', f"{stats.get('mean', 0):.2f}"],
                ['Std Deviation', f"{stats.get('std', 0):.2f}"],
                ['Anomaly Ratio', f"{ela.get('anomaly_ratio', 0):.4f}"],
                ['AI Likelihood', f"{ela.get('ai_likelihood_score', 0):.4f}"]
            ]
            
            ela_table = Table(ela_data, colWidths=[2.5*inch, 3.5*inch])
            ela_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
            ]))
            
            elements.append(ela_table)
            elements.append(Spacer(1, 0.2*inch))
        
        if 'perplexity_analysis' in forensic_results:
            elements.append(Paragraph("Perplexity Analysis", self.styles['SubSection']))
            perp = forensic_results['perplexity_analysis']
            
            perp_data = [
                ['Metric', 'Value'],
                ['Perplexity', f"{perp.get('perplexity', 0):.2f}"],
                ['AI Likelihood', f"{perp.get('ai_likelihood_score', 0):.4f}"]
            ]
            
            perp_table = Table(perp_data, colWidths=[2.5*inch, 3.5*inch])
            perp_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#9b59b6')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
            ]))
            
            elements.append(perp_table)
            elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def _create_reproducibility_section(self, metadata: Dict[str, str]) -> list:
        """Create reproducibility section with hashes"""
        elements = []
        
        elements.append(Paragraph("Reproducibility Information", self.styles['SectionHeader']))
        
        repro_data = [
            ['Item', 'Hash / Value'],
            ['Input Hash', metadata.get('input_hash', 'N/A')[:32] + '...'],
            ['Model Hash', metadata.get('model_hash', 'N/A')[:32] + '...'],
            ['Dataset Hash', metadata.get('dataset_hash', 'N/A')[:32] + '...'],
            ['Timestamp', metadata.get('timestamp', 'N/A')],
            ['ACFS Version', metadata.get('version', '1.0.0')]
        ]
        
        repro_table = Table(repro_data, colWidths=[2*inch, 4*inch])
        repro_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
        ]))
        
        elements.append(repro_table)
        
        return elements
    
    def generate_report(
        self,
        analysis_results: Dict[str, Any],
        model_results: Dict[str, Any],
        forensic_results: Dict[str, Any],
        metadata: Dict[str, str],
        output_filename: Optional[str] = None
    ) -> str:
        """
        Generate complete forensic report
        
        Args:
            analysis_results: Overall analysis results
            model_results: Model detection results
            forensic_results: Forensic analysis results
            metadata: Reproducibility metadata
            output_filename: Custom output filename
        
        Returns:
            Path to generated report
        """
        # Generate filename
        if output_filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"forensic_report_{timestamp}.pdf"
        
        output_path = self.output_dir / output_filename
        
        # Create PDF
        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )
        
        # Build content
        story = []
        
        # Header
        story.extend(self._create_header())
        
        # Summary
        story.extend(self._create_summary_section(analysis_results))
        
        # Model results
        story.extend(self._create_model_results_section(model_results))
        
        # Forensic analysis
        story.extend(self._create_forensic_section(forensic_results))
        
        # Page break
        story.append(PageBreak())
        
        # Reproducibility
        story.extend(self._create_reproducibility_section(metadata))
        
        # Build PDF
        doc.build(story)
        
        return str(output_path)
