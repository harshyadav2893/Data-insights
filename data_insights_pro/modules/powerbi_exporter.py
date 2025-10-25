import pandas as pd
import numpy as np

class PowerBIExporter:
    """Generate Power BI integration recommendations and DAX formulas"""
    
    def __init__(self, dataframe):
        self.df = dataframe
        self.numeric_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()
        self.categorical_cols = self.df.select_dtypes(include=['object', 'category']).columns.tolist()
        self.datetime_cols = self.df.select_dtypes(include=['datetime64']).columns.tolist()
    
    def generate_recommendations(self):
        """Generate Power BI visualization recommendations"""
        recommendations = {
            'suggested_visuals': self._suggest_visuals(),
            'dax_measures': self._generate_dax_measures(),
            'relationships': self._suggest_relationships(),
            'best_practices': self._get_best_practices()
        }
        
        return recommendations
    
    def _suggest_visuals(self):
        """Suggest Power BI visuals based on data types"""
        visuals = []
        
        # Numeric columns - Cards and KPIs
        for col in self.numeric_cols[:5]:
            visuals.append({
                'type': 'Card',
                'column': col,
                'description': f'Display {col} as a KPI card',
                'aggregation': 'Sum/Average'
            })
        
        # Categorical vs Numeric - Bar/Column Charts
        if len(self.categorical_cols) > 0 and len(self.numeric_cols) > 0:
            for cat_col in self.categorical_cols[:3]:
                for num_col in self.numeric_cols[:2]:
                    visuals.append({
                        'type': 'Clustered Column Chart',
                        'axis': cat_col,
                        'values': num_col,
                        'description': f'Show {num_col} by {cat_col}'
                    })
        
        # Time series
        if len(self.datetime_cols) > 0 and len(self.numeric_cols) > 0:
            visuals.append({
                'type': 'Line Chart',
                'axis': self.datetime_cols[0],
                'values': self.numeric_cols[0],
                'description': 'Time series trend analysis'
            })
        
        # Correlation matrix
        if len(self.numeric_cols) >= 2:
            visuals.append({
                'type': 'Matrix',
                'rows': 'Measures',
                'columns': 'Measures',
                'description': 'Correlation matrix for numeric columns'
            })
        
        return visuals
    
    def _generate_dax_measures(self):
        """Generate useful DAX measure formulas"""
        measures = []
        
        for col in self.numeric_cols[:5]:
            # Total measure
            measures.append({
                'name': f'Total {col}',
                'dax': f'Total {col} = SUM(\'{self.df.columns[0]}\'[{col}])',
                'description': f'Sum of all {col} values'
            })
            
            # Average measure
            measures.append({
                'name': f'Average {col}',
                'dax': f'Average {col} = AVERAGE(\'{self.df.columns[0]}\'[{col}])',
                'description': f'Average of {col}'
            })
            
            # Count measure
            measures.append({
                'name': f'Count {col}',
                'dax': f'Count {col} = COUNT(\'{self.df.columns[0]}\'[{col}])',
                'description': f'Count of non-blank {col} values'
            })
        
        # Row count
        measures.append({
            'name': 'Total Rows',
            'dax': f'Total Rows = COUNTROWS(\'{self.df.columns[0]}\')',
            'description': 'Total number of rows in the dataset'
        })
        
        return measures
    
    def _suggest_relationships(self):
        """Suggest potential relationships for data model"""
        relationships = []
        
        # Look for potential key columns
        for col in self.df.columns:
            if any(keyword in col.lower() for keyword in ['id', 'key', 'code']):
                relationships.append({
                    'column': col,
                    'type': 'Potential Primary Key',
                    'cardinality': '1:*',
                    'suggestion': f'Use {col} to create relationships with other tables'
                })
        
        return relationships
    
    def _get_best_practices(self):
        """Power BI best practices for this dataset"""
        practices = []
        
        practices.append({
            'category': 'Data Model',
            'tip': 'Create a separate Date table for time intelligence functions',
            'priority': 'High'
        })
        
        if len(self.categorical_cols) > 0:
            practices.append({
                'category': 'Performance',
                'tip': f'Consider creating dimension tables for: {", ".join(self.categorical_cols[:3])}',
                'priority': 'Medium'
            })
        
        if len(self.df) > 100000:
            practices.append({
                'category': 'Performance',
                'tip': 'Dataset has >100K rows. Consider using DirectQuery or aggregations',
                'priority': 'High'
            })
        
        practices.append({
            'category': 'Visualization',
            'tip': 'Use bookmarks to create interactive report navigation',
            'priority': 'Low'
        })
        
        return practices
    
    def generate_full_guide(self):
        """Generate complete Power BI integration guide"""
        return {
            'columns': {
                'numeric': self.numeric_cols,
                'categorical': self.categorical_cols,
                'datetime': self.datetime_cols
            },
            'recommendations': self.generate_recommendations(),
            'sample_report_structure': {
                'page_1': 'Executive Summary (KPIs and Cards)',
                'page_2': 'Detailed Analysis (Charts and Tables)',
                'page_3': 'Trends (Time Series)',
                'page_4': 'Correlations (Matrix and Scatter)'
            }
        }
