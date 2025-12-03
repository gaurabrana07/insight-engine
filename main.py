"""
FastAPI Backend
API endpoints for the Automated Insight Engine
"""
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
import os
import uuid
import json
import shutil
from pathlib import Path
from datetime import datetime

from pipeline import InsightPipeline

# Initialize FastAPI app
app = FastAPI(
    title="Automated Insight Engine",
    description="Transform raw AdTech data into executive-ready presentations",
    version="1.0.0"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create directories
UPLOAD_DIR = Path("uploads")
OUTPUT_DIR = Path("output")
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

# Mount static files
app.mount("/output", StaticFiles(directory="output"), name="output")

# Store active jobs
jobs: Dict[str, Dict] = {}


class GenerateRequest(BaseModel):
    """Request model for report generation"""
    story_type: str = "growth"
    output_name: Optional[str] = None


class RegenerateRequest(BaseModel):
    """Request model for story regeneration"""
    job_id: str
    story_type: str


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "running",
        "service": "Automated Insight Engine",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    }


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload a data file for processing (CSV, Excel, JSON, YAML)"""
    
    # Validate file type
    allowed_extensions = ['.csv', '.xlsx', '.xls', '.json', '.yaml', '.yml']
    file_ext = Path(file.filename).suffix.lower()
    
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400, 
            detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}"
        )
    
    # Generate unique job ID
    job_id = str(uuid.uuid4())[:8]
    
    # Save uploaded file
    file_path = UPLOAD_DIR / f"{job_id}_{file.filename}"
    
    try:
        content = await file.read()
        with open(file_path, 'wb') as f:
            f.write(content)
        
        # Initialize job
        jobs[job_id] = {
            'id': job_id,
            'filename': file.filename,
            'file_path': str(file_path),
            'status': 'uploaded',
            'created_at': datetime.now().isoformat(),
            'file_size': len(content)
        }
        
        # Quick data preview
        pipeline = InsightPipeline(output_dir=str(OUTPUT_DIR / job_id))
        summary = pipeline.load_data(str(file_path))
        
        jobs[job_id]['summary'] = summary
        jobs[job_id]['status'] = 'ready'
        
        return {
            'session_id': job_id,  # Frontend uses session_id
            'job_id': job_id,
            'filename': file.filename,
            'status': 'ready',
            'summary': {
                'rows': summary['rows'],
                'columns': summary['columns'],
                'quality_score': summary['quality_score'],
                'date_column': summary['date_column'],
                'metrics': summary['metrics'],
                'dimensions': summary['dimensions']
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")


@app.post("/generate/{job_id}")
async def generate_report(job_id: str, request: GenerateRequest):
    """Generate insight report from uploaded data"""
    
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    
    if job['status'] not in ['ready', 'completed']:
        raise HTTPException(status_code=400, detail=f"Job status is '{job['status']}', cannot generate")
    
    try:
        # Update status
        job['status'] = 'processing'
        job['story_type'] = request.story_type
        
        # Create output directory for this job
        job_output = OUTPUT_DIR / job_id
        job_output.mkdir(exist_ok=True)
        
        # Run pipeline
        pipeline = InsightPipeline(output_dir=str(job_output))
        
        output_name = request.output_name or f"insight_report_{job_id}"
        result = pipeline.run_full_pipeline(
            job['file_path'],
            job['filename'],
            request.story_type,
            output_name
        )
        
        # Update job
        job['status'] = 'completed'
        job['result'] = {
            'pptx_path': result['output']['pptx'],
            'pdf_path': result['output'].get('pdf'),
            'evidence_path': result['output']['evidence'],
            'timing': result['timing'],
            'insights_count': len(result['insights']),
            'charts_count': len(result.get('charts', []))
        }
        job['insights'] = result['insights']
        job['story'] = result['story']
        job['timing'] = result['timing']
        
        # Extract KPIs from summary
        summary_kpis = result.get('summary', {}).get('kpis', {})
        job['kpis'] = summary_kpis
        job['anomalies'] = result.get('summary', {}).get('anomalies', {})
        
        # Store pipeline for regeneration
        job['pipeline'] = pipeline
        
        # Format insights for frontend
        formatted_insights = [
            {
                'narrative': i['headline'],
                'evidence': i['detail'],
                'confidence': i['confidence'],
                'impact': i['impact'],
                'action': i.get('action', ''),
                'type': i.get('type', 'insight'),
                'metric': i.get('metric', '')
            }
            for i in result['insights']
        ]
        
        # Format KPIs for frontend - enhanced extraction
        formatted_kpis = []
        period_comparison = result.get('summary', {}).get('period_comparison', {})
        
        # Main metrics with totals
        for metric in ['impressions', 'clicks', 'spend', 'conversions', 'revenue']:
            if metric in summary_kpis and isinstance(summary_kpis[metric], dict):
                data = summary_kpis[metric]
                change_data = period_comparison.get(metric, {})
                formatted_kpis.append({
                    'name': metric.title(),
                    'value': data.get('total', 0),
                    'trend': change_data.get('change_pct', 0),
                    'change': change_data.get('change_pct', 0),
                    'description': f"Total {metric}: {data.get('total', 0):,.0f}"
                })
                
        # Calculated KPIs
        for metric in ['ctr', 'cpm', 'cpc', 'cpa', 'roas', 'conversion_rate', 'profit', 'profit_margin']:
            if metric in summary_kpis and not isinstance(summary_kpis[metric], dict):
                change_data = period_comparison.get(metric, {})
                formatted_kpis.append({
                    'name': metric.upper(),
                    'value': summary_kpis[metric],
                    'trend': change_data.get('change_pct', 0) if isinstance(change_data, dict) else 0,
                    'change': change_data.get('change_pct', 0) if isinstance(change_data, dict) else 0,
                    'description': f"{metric.upper()}: {summary_kpis[metric]:.2f}"
                })
        
        # Format anomalies for frontend
        formatted_anomalies = []
        anomalies_data = result.get('summary', {}).get('anomalies', {})
        for metric, anomaly_list in anomalies_data.items():
            if isinstance(anomaly_list, list):
                for anomaly in anomaly_list[:2]:
                    formatted_anomalies.append({
                        'metric': metric,
                        'description': f"{anomaly.get('direction', 'change').title()} detected (Z-score: {anomaly.get('zscore', 0):.1f})",
                        'severity': anomaly.get('severity', 'medium'),
                        'value': anomaly.get('value', 0)
                    })
        
        return {
            'session_id': job_id,
            'job_id': job_id,
            'status': 'completed',
            'timing': result['timing'],
            'story': {
                'type': result['story']['story_type'],
                'title': result['story']['title'],
                'summary': result['story']['summary']
            },
            'insights': formatted_insights,
            'kpis': formatted_kpis,
            'anomalies': formatted_anomalies,
            'download_urls': {
                'pptx': f"/download/{job_id}/pptx",
                'pdf': f"/download/{job_id}/pdf",
                'evidence': f"/download/{job_id}/evidence"
            }
        }
        
    except Exception as e:
        job['status'] = 'failed'
        job['error'] = str(e)
        raise HTTPException(status_code=500, detail=f"Error generating report: {str(e)}")


@app.post("/regenerate")
async def regenerate_story(request: RegenerateRequest):
    """Regenerate report with different story type"""
    
    if request.job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[request.job_id]
    
    if 'pipeline' not in job:
        raise HTTPException(status_code=400, detail="Pipeline not available, please regenerate from scratch")
    
    try:
        pipeline = job['pipeline']
        result = pipeline.regenerate_story(request.story_type)
        
        # Update job
        job['story_type'] = request.story_type
        job['story'] = result['story']
        job['insights'] = result['insights']
        job['result']['pptx_path'] = result['output']['pptx']
        job['result']['evidence_path'] = result['output']['evidence']
        
        return {
            'job_id': request.job_id,
            'status': 'completed',
            'story': {
                'type': result['story']['story_type'],
                'title': result['story']['title'],
                'summary': result['story']['summary']
            },
            'insights': [
                {
                    'headline': i['headline'],
                    'detail': i['detail'],
                    'confidence': i['confidence'],
                    'impact': i['impact'],
                    'action': i.get('action', '')
                }
                for i in result['insights'][:5]
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error regenerating: {str(e)}")


@app.get("/download/{job_id}/{file_type}")
async def download_file(job_id: str, file_type: str):
    """Download generated files"""
    
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    
    if job['status'] != 'completed':
        raise HTTPException(status_code=400, detail="Report not ready")
    
    if file_type == 'pptx':
        file_path = job['result']['pptx_path']
        media_type = 'application/vnd.openxmlformats-officedocument.presentationml.presentation'
        filename = f"insight_report_{job_id}.pptx"
    elif file_type == 'pdf':
        file_path = job['result'].get('pdf_path')
        if not file_path:
            raise HTTPException(status_code=404, detail="PDF not generated")
        media_type = 'application/pdf'
        filename = f"insight_report_{job_id}.pdf"
    elif file_type == 'evidence':
        file_path = job['result']['evidence_path']
        media_type = 'application/json'
        filename = f"evidence_bundle_{job_id}.json"
    else:
        raise HTTPException(status_code=400, detail="Invalid file type")
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        file_path,
        media_type=media_type,
        filename=filename
    )


@app.get("/job/{job_id}")
async def get_job_status(job_id: str):
    """Get job status and details"""
    
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    
    return {
        'job_id': job_id,
        'status': job['status'],
        'filename': job.get('filename'),
        'created_at': job.get('created_at'),
        'summary': job.get('summary'),
        'result': job.get('result'),
        'error': job.get('error')
    }


@app.get("/jobs")
async def list_jobs():
    """List all jobs"""
    return {
        'jobs': [
            {
                'job_id': j['id'],
                'filename': j.get('filename'),
                'status': j['status'],
                'created_at': j.get('created_at')
            }
            for j in jobs.values()
        ]
    }


@app.delete("/job/{job_id}")
async def delete_job(job_id: str):
    """Delete a job and its files"""
    
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    
    # Delete files
    try:
        if 'file_path' in job and os.path.exists(job['file_path']):
            os.remove(job['file_path'])
        
        job_output = OUTPUT_DIR / job_id
        if job_output.exists():
            shutil.rmtree(job_output)
    except Exception as e:
        print(f"Warning: Could not delete files: {e}")
    
    # Remove from jobs
    del jobs[job_id]
    
    return {'status': 'deleted', 'job_id': job_id}


# Sample data endpoint for demo
@app.get("/sample-data")
async def get_sample_data():
    """Get information about sample data availability"""
    sample_path = Path("data/sample_adtech_data.csv")
    
    if sample_path.exists():
        return {
            'available': True,
            'path': str(sample_path),
            'message': 'Sample data is ready for demo'
        }
    else:
        return {
            'available': False,
            'message': 'Run python generate_sample_data.py to create sample data'
        }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
