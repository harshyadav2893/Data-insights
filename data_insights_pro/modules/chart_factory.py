import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
import plotly.utils

class ChartFactory:
    """Generates beautiful, interactive charts automatically"""
    
    def __init__(self, dataframe):
        self.df = dataframe
        self.numeric_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()
        self.categorical_cols = self.df.select_dtypes(include=['object', 'category']).columns.tolist()
        
        # Color palette
        self.colors = {
            'primary': '#667eea',
            'secondary': '#764ba2',
            'success': '#48bb78',
            'warning': '#ed8936',
            'danger': '#f56565',
            'info': '#4299e1'
        }
        
        self.color_scale = ['#667eea', '#764ba2', '#f093fb', '#4facfe', '#43e97b', '#fa709a']
    
    def apply_theme(self, fig, title=None):
        """Apply consistent theme to all charts"""
        fig.update_layout(
            template='plotly_white',
            font=dict(family="Inter, -apple-system, BlinkMacSystemFont, sans-serif", size=12, color='#2d3748'),
            title=dict(
                text=title,
                font=dict(size=18, color='#1a202c'),
                x=0.5,
                xanchor='center'
            ),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            hovermode='closest',
            margin=dict(l=40, r=40, t=60, b=40),
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            )
        )
        
        fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='#e2e8f0')
        fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='#e2e8f0')
        
        return fig
    
    def generate_all_charts(self):
        """Generate all relevant charts for the dataset"""
        charts = {}
        
        # 1. Numeric distributions (histograms)
        charts['distributions'] = self.create_distribution_charts()
        
        # 2. Categorical breakdowns (bar charts)
        charts['categorical'] = self.create_categorical_charts()
        
        # 3. Correlation heatmap
        if len(self.numeric_cols) >= 2:
            charts['correlation'] = self.create_correlation_heatmap()
        
        # 4. Box plots for outlier detection
        charts['boxplots'] = self.create_boxplot_grid()
        
        # 5. Scatter matrix
        if len(self.numeric_cols) >= 2:
            charts['scatter_matrix'] = self.create_scatter_matrix()
        
        # 6. Statistical summary
        charts['statistics'] = self.create_statistics_chart()
        
        return charts
    
    def create_distribution_charts(self):
        """Create histogram distributions for numeric columns"""
        charts = []
        
        for col in self.numeric_cols[:6]:  # Limit to 6 charts
            fig = px.histogram(
                self.df, 
                x=col,
                nbins=30,
                title=f'Distribution of {col}',
                color_discrete_sequence=[self.colors['primary']]
            )
            
            # Add mean line
            mean_val = self.df[col].mean()
            fig.add_vline(
                x=mean_val, 
                line_dash="dash", 
                line_color=self.colors['danger'],
                annotation_text=f"Mean: {mean_val:.2f}",
                annotation_position="top"
            )
            
            fig = self.apply_theme(fig, f'Distribution of {col}')
            
            charts.append({
                'id': f'dist_{col}',
                'title': f'Distribution of {col}',
                'data': json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder),
                'type': 'histogram'
            })
        
        return charts
    
    def create_categorical_charts(self):
        """Create bar charts for categorical columns"""
        charts = []
        
        for col in self.categorical_cols[:4]:
            value_counts = self.df[col].value_counts().head(15)  # Top 15 categories
            
            fig = px.bar(
                x=value_counts.index,
                y=value_counts.values,
                title=f'{col} Distribution',
                labels={'x': col, 'y': 'Count'},
                color=value_counts.values,
                color_continuous_scale=self.color_scale
            )
            
            fig = self.apply_theme(fig, f'{col} Distribution')
            
            charts.append({
                'id': f'cat_{col}',
                'title': f'{col} Distribution',
                'data': json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder),
                'type': 'bar'
            })
        
        return charts
    
    def create_correlation_heatmap(self):
        """Create correlation heatmap"""
        corr_matrix = self.df[self.numeric_cols].corr()
        
        fig = go.Figure(data=go.Heatmap(
            z=corr_matrix.values,
            x=corr_matrix.columns,
            y=corr_matrix.columns,
            colorscale='RdBu',
            zmid=0,
            text=corr_matrix.values.round(2),
            texttemplate='%{text}',
            textfont={"size": 10},
            colorbar=dict(title="Correlation")
        ))
        
        fig = self.apply_theme(fig, 'Correlation Matrix')
        
        return {
            'id': 'correlation_heatmap',
            'title': 'Correlation Matrix',
            'data': json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder),
            'type': 'heatmap'
        }
    
    def create_boxplot_grid(self):
        """Create box plots for outlier detection"""
        charts = []
        
        for col in self.numeric_cols[:4]:
            fig = px.box(
                self.df,
                y=col,
                title=f'{col} - Outlier Detection',
                color_discrete_sequence=[self.colors['info']]
            )
            
            fig = self.apply_theme(fig, f'{col} - Outlier Detection')
            
            charts.append({
                'id': f'box_{col}',
                'title': f'{col} - Outlier Detection',
                'data': json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder),
                'type': 'box'
            })
        
        return charts
    
    def create_scatter_matrix(self):
        """Create scatter plot matrix for numeric columns"""
        # Limit to 4 columns for readability
        cols_to_use = self.numeric_cols[:4]
        
        fig = px.scatter_matrix(
            self.df,
            dimensions=cols_to_use,
            title='Relationships Between Variables',
            color_discrete_sequence=[self.colors['primary']]
        )
        
        fig.update_traces(diagonal_visible=False, showupperhalf=False)
        fig = self.apply_theme(fig, 'Relationships Between Variables')
        
        return {
            'id': 'scatter_matrix',
            'title': 'Relationships Between Variables',
            'data': json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder),
            'type': 'scatter_matrix'
        }
    
    def create_statistics_chart(self):
        """Create visual summary of statistics"""
        stats_df = self.df[self.numeric_cols].describe().T
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            name='Mean',
            x=stats_df.index,
            y=stats_df['mean'],
            marker_color=self.colors['primary']
        ))
        
        fig.add_trace(go.Bar(
            name='Std Dev',
            x=stats_df.index,
            y=stats_df['std'],
            marker_color=self.colors['warning']
        ))
        
        fig.update_layout(barmode='group')
        fig = self.apply_theme(fig, 'Statistical Summary')
        
        return {
            'id': 'statistics',
            'title': 'Statistical Summary',
            'data': json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder),
            'type': 'bar'
        }
    
    def get_chart_catalog(self):
        """Generate a catalog of all possible charts with column mappings"""
        catalog = []
        
        # Distribution charts
        for col in self.numeric_cols:
            catalog.append({
                'chart_type': 'Histogram',
                'chart_id': f'dist_{col}',
                'columns_used': [col],
                'powerbi_equivalent': 'Histogram or Column Chart',
                'description': f'Distribution of {col}',
                'dax_measure': f'COUNT({col})'
            })
        
        # Categorical charts
        for col in self.categorical_cols:
            catalog.append({
                'chart_type': 'Bar Chart',
                'chart_id': f'cat_{col}',
                'columns_used': [col],
                'powerbi_equivalent': 'Clustered Bar Chart',
                'description': f'Frequency of {col} categories',
                'dax_measure': f'COUNTROWS() by {col}'
            })
        
        # Correlation
        if len(self.numeric_cols) >= 2:
            catalog.append({
                'chart_type': 'Correlation Heatmap',
                'chart_id': 'correlation_heatmap',
                'columns_used': self.numeric_cols,
                'powerbi_equivalent': 'Matrix with conditional formatting',
                'description': 'Correlation between all numeric columns',
                'dax_measure': 'CORREL() function'
            })
        
        # Scatter plots
        if len(self.numeric_cols) >= 2:
            for i in range(min(3, len(self.numeric_cols)-1)):
                catalog.append({
                    'chart_type': 'Scatter Plot',
                    'chart_id': f'scatter_{i}',
                    'columns_used': [self.numeric_cols[i], self.numeric_cols[i+1]],
                    'powerbi_equivalent': 'Scatter Chart',
                    'description': f'{self.numeric_cols[i]} vs {self.numeric_cols[i+1]}',
                    'dax_measure': f'Values: {self.numeric_cols[i]}, {self.numeric_cols[i+1]}'
                })
        
        return catalog
