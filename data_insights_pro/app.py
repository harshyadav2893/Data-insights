from flask import Flask, render_template, request, jsonify, session, send_file
import pandas as pd
import numpy as np
import os
from werkzeug.utils import secure_filename
import json
from datetime import datetime
from config import Config
from modules.auto_analyzer import AutoAnalyzer
from modules.chart_factory import ChartFactory
from modules.insights_engine import InsightsEngine
from modules.data_profiler import DataProfiler
from modules.powerbi_exporter import PowerBIExporter

app = Flask(__name__)
app.config.from_object(Config)

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def load_dataframe(filepath):
    """Load dataframe from file"""
    if filepath.endswith('.csv'):
        return pd.read_csv(filepath)
    else:
        return pd.read_excel(filepath)

@app.route('/')
def index():
    session.clear()
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{timestamp}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        try:
            df = load_dataframe(filepath)
            
            session['filename'] = filename
            session['filepath'] = filepath
            session['original_filename'] = file.filename
            session['upload_time'] = datetime.now().isoformat()
            
            if len(df) == 0:
                return jsonify({'error': 'File is empty'}), 400
            
            if len(df.columns) == 0:
                return jsonify({'error': 'No columns found'}), 400
            
            return jsonify({
                'success': True,
                'filename': file.filename,
                'rows': len(df),
                'columns': len(df.columns)
            })
        
        except Exception as e:
            return jsonify({'error': f'Error processing file: {str(e)}'}), 400
    
    return jsonify({'error': 'Invalid file type. Please upload CSV or Excel files.'}), 400

@app.route('/dashboard')
def dashboard():
    if 'filename' not in session:
        return render_template('index.html', error='Please upload a file first')
    
    filepath = session.get('filepath')
    original_filename = session.get('original_filename')
    
    df = load_dataframe(filepath)
    
    # Initialize all analyzers
    profiler = DataProfiler(df)
    analyzer = AutoAnalyzer(df)
    chart_factory = ChartFactory(df)
    insights_engine = InsightsEngine(df)
    powerbi_exporter = PowerBIExporter(df)
    
    # Get comprehensive analysis
    profile = profiler.get_full_profile()
    insights = insights_engine.generate_insights()
    charts = chart_factory.generate_all_charts()
    dataset_summary = insights_engine.generate_dataset_summary()
    powerbi_recommendations = powerbi_exporter.generate_recommendations()
    
    # Generate chart catalog for Power BI
    chart_catalog = chart_factory.get_chart_catalog()
    
    return render_template('dashboard.html',
                         filename=original_filename,
                         profile=profile,
                         insights=insights,
                         charts=charts,
                         dataset_summary=dataset_summary,
                         powerbi_recommendations=powerbi_recommendations,
                         chart_catalog=chart_catalog,
                         upload_time=session.get('upload_time'))

@app.route('/api/export-powerbi-guide', methods=['GET'])
def export_powerbi_guide():
    """Export Power BI integration guide as JSON"""
    filepath = session.get('filepath')
    if not filepath:
        return jsonify({'error': 'No data loaded'}), 400
    
    df = load_dataframe(filepath)
    powerbi_exporter = PowerBIExporter(df)
    
    guide = powerbi_exporter.generate_full_guide()
    
    return jsonify(guide)

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
