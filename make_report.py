"""
PDF Report Generator for Road Accident Prediction System
Generates comprehensive reports with predictions, visualizations, and statistics
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
from fpdf import FPDF
import pickle
# from utils import load_and_preprocess_data  # Function doesn't exist in utils.py

# Set style for visualizations
sns.set_style('whitegrid')
plt.rcParams['figure.figsize'] = (10, 6)


class AccidentReportPDF(FPDF):
    """Custom PDF class for accident prediction reports"""
    
    def header(self):
        """Add header to each page"""
        self.set_font('Arial', 'B', 16)
        self.cell(0, 10, 'Road Accident Prediction Report', 0, 1, 'C')
        self.set_font('Arial', 'I', 10)
        self.cell(0, 10, f'Generated on: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', 0, 1, 'C')
        self.ln(5)
    
    def footer(self):
        """Add footer to each page"""
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')
    
    def chapter_title(self, title):
        """Add a chapter title"""
        self.set_font('Arial', 'B', 14)
        self.cell(0, 10, title, 0, 1, 'L')
        self.ln(2)
    
    def chapter_body(self, body):
        """Add chapter body text"""
        self.set_font('Arial', '', 11)
        self.multi_cell(0, 8, body)
        self.ln()


def generate_visualizations(df, predictions=None, output_dir='reports/images'):
    """
    Generate visualizations for the report
    
    Args:
        df: DataFrame with accident data
        predictions: Array of predictions (if available)
        output_dir: Directory to save images
    
    Returns:
        dict: Paths to generated images
    """
    os.makedirs(output_dir, exist_ok=True)
    image_paths = {}
    
    # 1. Accident Severity Distribution
    plt.figure(figsize=(10, 6))
    if 'collision_severity' in df.columns:
        severity_counts = df['collision_severity'].value_counts().sort_index()
        severity_labels = {1: 'Fatal', 2: 'Serious', 3: 'Slight'}
        colors = ['red', 'orange', 'green']
        plt.bar(severity_counts.index, severity_counts.values, color=colors[:len(severity_counts)])
        plt.xlabel('Severity Level', fontsize=12)
        plt.ylabel('Number of Accidents', fontsize=12)
        plt.title('Accident Severity Distribution', fontsize=14, fontweight='bold')
        plt.xticks(severity_counts.index, [severity_labels.get(i, i) for i in severity_counts.index])
        plt.tight_layout()
        image_paths['severity'] = os.path.join(output_dir, 'severity_distribution.png')
        plt.savefig(image_paths['severity'], dpi=150, bbox_inches='tight')
        plt.close()
    
    # 2. Weather Conditions Analysis
    plt.figure(figsize=(12, 6))
    if 'weather_conditions' in df.columns:
        weather_counts = df['weather_conditions'].value_counts().head(10)
        plt.barh(range(len(weather_counts)), weather_counts.values, color='skyblue')
        plt.yticks(range(len(weather_counts)), weather_counts.index)
        plt.xlabel('Number of Accidents', fontsize=12)
        plt.ylabel('Weather Conditions', fontsize=12)
        plt.title('Top 10 Weather Conditions in Accidents', fontsize=14, fontweight='bold')
        plt.tight_layout()
        image_paths['weather'] = os.path.join(output_dir, 'weather_conditions.png')
        plt.savefig(image_paths['weather'], dpi=150, bbox_inches='tight')
        plt.close()
    
    # 3. Road Surface Conditions
    plt.figure(figsize=(10, 6))
    if 'road_surface_conditions' in df.columns:
        road_counts = df['road_surface_conditions'].value_counts().head(8)
        plt.pie(road_counts.values, labels=road_counts.index, autopct='%1.1f%%', startangle=90)
        plt.title('Road Surface Conditions Distribution', fontsize=14, fontweight='bold')
        plt.tight_layout()
        image_paths['road_surface'] = os.path.join(output_dir, 'road_surface.png')
        plt.savefig(image_paths['road_surface'], dpi=150, bbox_inches='tight')
        plt.close()
    
    # 4. Light Conditions
    plt.figure(figsize=(10, 6))
    if 'light_conditions' in df.columns:
        light_counts = df['light_conditions'].value_counts()
        plt.bar(range(len(light_counts)), light_counts.values, color='gold')
        plt.xticks(range(len(light_counts)), light_counts.index, rotation=45, ha='right')
        plt.xlabel('Light Conditions', fontsize=12)
        plt.ylabel('Number of Accidents', fontsize=12)
        plt.title('Accidents by Light Conditions', fontsize=14, fontweight='bold')
        plt.tight_layout()
        image_paths['light'] = os.path.join(output_dir, 'light_conditions.png')
        plt.savefig(image_paths['light'], dpi=150, bbox_inches='tight')
        plt.close()
    
    # 5. Prediction Distribution (if available)
    if predictions is not None:
        plt.figure(figsize=(10, 6))
        pred_counts = pd.Series(predictions).value_counts().sort_index()
        severity_labels = {1: 'Slight', 2: 'Serious', 3: 'Fatal'}
        plt.bar(pred_counts.index, pred_counts.values, color=['green', 'orange', 'red'])
        plt.xlabel('Predicted Severity', fontsize=12)
        plt.ylabel('Number of Predictions', fontsize=12)
        plt.title('Predicted Accident Severity Distribution', fontsize=14, fontweight='bold')
        plt.xticks(pred_counts.index, [severity_labels.get(i, i) for i in pred_counts.index])
        plt.tight_layout()
        image_paths['predictions'] = os.path.join(output_dir, 'predictions.png')
        plt.savefig(image_paths['predictions'], dpi=150, bbox_inches='tight')
        plt.close()
    
    return image_paths


def calculate_statistics(df, predictions=None):
    """
    Calculate key statistics for the report
    
    Args:
        df: DataFrame with accident data
        predictions: Array of predictions (if available)
    
    Returns:
        dict: Statistics dictionary
    """
    stats = {}
    
    # Basic statistics
    stats['total_accidents'] = len(df)
    
    if 'collision_severity' in df.columns:
        severity_dist = df['collision_severity'].value_counts().to_dict()
        stats['severity_distribution'] = severity_dist
        stats['fatal_accidents'] = severity_dist.get(1, 0)
        stats['serious_accidents'] = severity_dist.get(2, 0)
        stats['slight_accidents'] = severity_dist.get(3, 0)
    
    # Weather-related
    if 'weather_conditions' in df.columns:
        stats['most_common_weather'] = df['weather_conditions'].mode()[0] if len(df['weather_conditions'].mode()) > 0 else 'N/A'
    
    # Road surface
    if 'road_surface_conditions' in df.columns:
        stats['most_common_road_surface'] = df['road_surface_conditions'].mode()[0] if len(df['road_surface_conditions'].mode()) > 0 else 'N/A'
    
    # Light conditions
    if 'light_conditions' in df.columns:
        stats['most_common_light'] = df['light_conditions'].mode()[0] if len(df['light_conditions'].mode()) > 0 else 'N/A'
    
    # Prediction statistics
    if predictions is not None:
        pred_series = pd.Series(predictions)
        stats['predicted_slight'] = (pred_series == 1).sum()
        stats['predicted_serious'] = (pred_series == 2).sum()
        stats['predicted_fatal'] = (pred_series == 3).sum()
    
    return stats


def create_pdf_report(df, model_path='models/accident_model.pkl', output_path='reports/accident_report.pdf'):
    """
    Create a comprehensive PDF report
    
    Args:
        df: DataFrame with accident data
        model_path: Path to trained model
        output_path: Output path for PDF report
    """
    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Load predictions if model exists
    predictions = None
    model_accuracy = None
    
    if os.path.exists(model_path):
        try:
            with open(model_path, 'rb') as f:
                model_data = pickle.load(f)
            model = model_data['model']
            label_encoders = model_data['label_encoders']
            
            # Prepare data for prediction
            from utils import prepare_features
            X, _ = prepare_features(df, label_encoders, is_training=False)
            predictions = model.predict(X)
            
            if 'accuracy' in model_data:
                model_accuracy = model_data['accuracy']
        except Exception as e:
            print(f"Warning: Could not load model for predictions: {e}")
    
    # Generate visualizations
    print("Generating visualizations...")
    image_paths = generate_visualizations(df, predictions)
    
    # Calculate statistics
    print("Calculating statistics...")
    stats = calculate_statistics(df, predictions)
    
    # Create PDF
    print("Creating PDF report...")
    pdf = AccidentReportPDF()
    pdf.add_page()
    
    # Executive Summary
    pdf.chapter_title('Executive Summary')
    summary_text = f"""This report provides a comprehensive analysis of road accident data and predictions.
    
Total Accidents Analyzed: {stats['total_accidents']:,}

Severity Breakdown:
- Slight Accidents: {stats.get('slight_accidents', 0):,}
- Serious Accidents: {stats.get('serious_accidents', 0):,}
- Fatal Accidents: {stats.get('fatal_accidents', 0):,}
"""
    
    if model_accuracy:
        summary_text += f"\nModel Accuracy: {model_accuracy:.2%}"
    
    pdf.chapter_body(summary_text)
    
    # Key Findings
    pdf.chapter_title('Key Findings')
    findings_text = f"""Most Common Weather Condition: {stats.get('most_common_weather', 'N/A')}
Most Common Road Surface: {stats.get('most_common_road_surface', 'N/A')}
Most Common Light Condition: {stats.get('most_common_light', 'N/A')}
"""
    pdf.chapter_body(findings_text)
    
    # Add visualizations
    pdf.add_page()
    pdf.chapter_title('Data Visualizations')
    
    for title, img_path in image_paths.items():
        if os.path.exists(img_path):
            pdf.ln(5)
            pdf.image(img_path, x=10, w=190)
            pdf.ln(5)
    
    # Predictions Section
    if predictions is not None:
        pdf.add_page()
        pdf.chapter_title('Prediction Results')
        pred_text = f"""The machine learning model has made predictions for {len(predictions):,} accident scenarios.

Predicted Severity Distribution:
- Slight: {stats.get('predicted_slight', 0):,}
- Serious: {stats.get('predicted_serious', 0):,}
- Fatal: {stats.get('predicted_fatal', 0):,}
"""
        pdf.chapter_body(pred_text)
    
    # Recommendations
    pdf.add_page()
    pdf.chapter_title('Recommendations')
    recommendations = """Based on the analysis, here are key recommendations:

1. Focus safety measures on the most common weather and road conditions identified
2. Enhance lighting in areas with high accident rates during poor light conditions
3. Implement targeted interventions for high-risk scenarios predicted by the model
4. Regular monitoring and updating of the prediction model with new data
5. Conduct detailed investigation of fatal accident patterns for prevention strategies
"""
    pdf.chapter_body(recommendations)
    
    # Save PDF
    pdf.output(output_path)
    print(f"Report successfully generated: {output_path}")


def main():
    """Main function to generate report"""
    print("=== Road Accident Prediction Report Generator ===\n")
    
    # Load data
    data_path = 'data/accidents.csv'
    if not os.path.exists(data_path):
        print(f"Error: Data file not found at {data_path}")
        return
    
    print("Loading data...")
    df = pd.read_csv(data_path)
    print(f"Loaded {len(df):,} accident records\n")
    
    # Generate report
    create_pdf_report(df)
    print("\nReport generation complete!")


if __name__ == "__main__":
    main()
