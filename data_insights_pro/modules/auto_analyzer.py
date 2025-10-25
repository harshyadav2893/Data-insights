import pandas as pd
import numpy as np
from scipy import stats

class AutoAnalyzer:
    """Automatically analyzes datasets and determines appropriate visualizations"""
    
    def __init__(self, dataframe):
        self.df = dataframe
        self.numeric_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()
        self.categorical_cols = self.df.select_dtypes(include=['object', 'category']).columns.tolist()
        self.datetime_cols = self.df.select_dtypes(include=['datetime64']).columns.tolist()
    
    def detect_data_types(self):
        """Detect and classify column types"""
        type_info = {
            'numeric': self.numeric_cols,
            'categorical': self.categorical_cols,
            'datetime': self.datetime_cols,
            'boolean': []
        }
        
        # Detect boolean columns
        for col in self.categorical_cols:
            if self.df[col].nunique() == 2:
                type_info['boolean'].append(col)
        
        return type_info
    
    def recommend_visualizations(self):
        """Recommend appropriate visualizations based on data types"""
        recommendations = []
        
        # Numeric distributions
        for col in self.numeric_cols[:5]:  # Limit to first 5
            recommendations.append({
                'type': 'histogram',
                'column': col,
                'title': f'Distribution of {col}',
                'priority': 'high'
            })
        
        # Categorical distributions
        for col in self.categorical_cols[:3]:
            if self.df[col].nunique() <= 20:  # Only if reasonable number of categories
                recommendations.append({
                    'type': 'bar',
                    'column': col,
                    'title': f'{col} Distribution',
                    'priority': 'high'
                })
        
        # Correlations
        if len(self.numeric_cols) >= 2:
            recommendations.append({
                'type': 'heatmap',
                'columns': self.numeric_cols,
                'title': 'Correlation Matrix',
                'priority': 'high'
            })
        
        # Scatter plots for relationships
        if len(self.numeric_cols) >= 2:
            for i in range(min(2, len(self.numeric_cols)-1)):
                recommendations.append({
                    'type': 'scatter',
                    'x_column': self.numeric_cols[i],
                    'y_column': self.numeric_cols[i+1],
                    'title': f'{self.numeric_cols[i]} vs {self.numeric_cols[i+1]}',
                    'priority': 'medium'
                })
        
        # Time series if datetime exists
        if len(self.datetime_cols) > 0 and len(self.numeric_cols) > 0:
            recommendations.append({
                'type': 'line',
                'x_column': self.datetime_cols[0],
                'y_column': self.numeric_cols[0],
                'title': f'{self.numeric_cols[0]} Over Time',
                'priority': 'high'
            })
        
        return recommendations
    
    def detect_outliers(self, column):
        """Detect outliers using IQR method"""
        if column not in self.numeric_cols:
            return []
        
        Q1 = self.df[column].quantile(0.25)
        Q3 = self.df[column].quantile(0.75)
        IQR = Q3 - Q1
        
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        outliers = self.df[(self.df[column] < lower_bound) | (self.df[column] > upper_bound)]
        
        return {
            'count': len(outliers),
            'percentage': (len(outliers) / len(self.df)) * 100,
            'lower_bound': lower_bound,
            'upper_bound': upper_bound
        }
