import pandas as pd
import numpy as np
from scipy import stats

class InsightsEngine:
    """Generates natural language insights from data analysis"""
    
    def __init__(self, dataframe):
        self.df = dataframe
        self.numeric_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()
        self.categorical_cols = self.df.select_dtypes(include=['object', 'category']).columns.tolist()
    
    def generate_insights(self):
        """Generate comprehensive insights"""
        insights = {
            'overview': self.get_overview_insights(),
            'quality': self.get_data_quality_insights(),
            'distributions': self.get_distribution_insights(),
            'correlations': self.get_correlation_insights(),
            'outliers': self.get_outlier_insights(),
            'recommendations': self.get_recommendations()
        }
        
        return insights
    
    def get_overview_insights(self):
        """Get high-level overview insights"""
        total_cells = len(self.df) * len(self.df.columns)
        missing_cells = self.df.isnull().sum().sum()
        missing_percentage = (missing_cells / total_cells) * 100
        
        duplicate_rows = self.df.duplicated().sum()
        
        insights = []
        
        insights.append({
            'type': 'info',
            'icon': '📊',
            'title': 'Dataset Overview',
            'message': f'Your dataset contains {len(self.df):,} rows and {len(self.df.columns)} columns with {len(self.numeric_cols)} numeric and {len(self.categorical_cols)} categorical features.'
        })
        
        if missing_percentage > 10:
            insights.append({
                'type': 'warning',
                'icon': '⚠️',
                'title': 'Missing Data Detected',
                'message': f'{missing_percentage:.1f}% of your data is missing. Consider data imputation or removal strategies.'
            })
        elif missing_percentage > 0:
            insights.append({
                'type': 'info',
                'icon': 'ℹ️',
                'title': 'Minor Missing Data',
                'message': f'{missing_percentage:.1f}% of your data has missing values.'
            })
        
        if duplicate_rows > 0:
            insights.append({
                'type': 'warning',
                'icon': '🔄',
                'title': 'Duplicate Rows Found',
                'message': f'Found {duplicate_rows} duplicate rows ({(duplicate_rows/len(self.df)*100):.1f}% of dataset).'
            })
        
        return insights
    
    def get_data_quality_insights(self):
        """Assess data quality"""
        insights = []
        
        # Check for columns with high missing rates
        missing_rates = (self.df.isnull().sum() / len(self.df)) * 100
        high_missing = missing_rates[missing_rates > 50]
        
        if len(high_missing) > 0:
            col_list = ', '.join(high_missing.index.tolist()[:3])
            insights.append({
                'type': 'danger',
                'icon': '❌',
                'title': 'High Missing Data Columns',
                'message': f'Columns {col_list} have >50% missing data. Consider removing these columns.'
            })
        
        # Check for low variance columns
        for col in self.numeric_cols:
            if self.df[col].std() == 0:
                insights.append({
                    'type': 'info',
                    'icon': '➡️',
                    'title': 'Constant Column',
                    'message': f'Column "{col}" has no variance (all values are the same).'
                })
        
        return insights
    
    def get_distribution_insights(self):
        """Analyze distributions"""
        insights = []
        
        for col in self.numeric_cols[:5]:
            skewness = self.df[col].skew()
            
            if abs(skewness) > 1:
                direction = 'right' if skewness > 0 else 'left'
                insights.append({
                    'type': 'info',
                    'icon': '📈',
                    'title': f'{col} Distribution',
                    'message': f'Highly skewed {direction} (skewness: {skewness:.2f}). Consider transformation for modeling.'
                })
        
        return insights
    
    def get_correlation_insights(self):
        """Find interesting correlations"""
        insights = []
        
        if len(self.numeric_cols) >= 2:
            corr_matrix = self.df[self.numeric_cols].corr()
            
            # Find strong correlations
            for i in range(len(corr_matrix.columns)):
                for j in range(i+1, len(corr_matrix.columns)):
                    corr_val = corr_matrix.iloc[i, j]
                    if abs(corr_val) > 0.7:
                        col1 = corr_matrix.columns[i]
                        col2 = corr_matrix.columns[j]
                        
                        strength = 'Strong positive' if corr_val > 0 else 'Strong negative'
                        insights.append({
                            'type': 'success',
                            'icon': '🔗',
                            'title': 'Significant Correlation',
                            'message': f'{strength} correlation ({corr_val:.2f}) between "{col1}" and "{col2}".'
                        })
        
        return insights[:3]  # Limit to top 3
    
    def get_outlier_insights(self):
        """Detect outliers"""
        insights = []
        
        for col in self.numeric_cols[:5]:
            Q1 = self.df[col].quantile(0.25)
            Q3 = self.df[col].quantile(0.75)
            IQR = Q3 - Q1
            
            outliers = self.df[(self.df[col] < Q1 - 1.5 * IQR) | (self.df[col] > Q3 + 1.5 * IQR)]
            outlier_pct = (len(outliers) / len(self.df)) * 100
            
            if outlier_pct > 5:
                insights.append({
                    'type': 'warning',
                    'icon': '⚡',
                    'title': f'Outliers in {col}',
                    'message': f'{outlier_pct:.1f}% of values are outliers. Review for data quality issues.'
                })
        
        return insights
    
    def get_recommendations(self):
        """Provide actionable recommendations"""
        recommendations = []
        
        # Memory optimization
        memory_mb = self.df.memory_usage(deep=True).sum() / 1024**2
        if memory_mb > 100:
            recommendations.append({
                'type': 'info',
                'icon': '💾',
                'title': 'Memory Optimization',
                'message': f'Dataset uses {memory_mb:.1f}MB. Consider downcasting numeric types or using categorical dtype.'
            })
        
        # Feature engineering suggestions
        if len(self.categorical_cols) > 0:
            high_cardinality = [col for col in self.categorical_cols if self.df[col].nunique() > 50]
            if high_cardinality:
                recommendations.append({
                    'type': 'info',
                    'icon': '🛠️',
                    'title': 'Feature Engineering',
                    'message': f'High cardinality categorical columns detected. Consider feature hashing or target encoding.'
                })
        
        return recommendations
    
    def generate_dataset_summary(self):
        """Generate comprehensive dataset summary"""
        summary = {
            'overview': self._get_overview_summary(),
            'key_statistics': self._get_key_statistics(),
            'data_quality_score': self._calculate_quality_score(),
            'recommendations_summary': self._get_recommendations_summary()
        }
        
        return summary
    
    def _get_overview_summary(self):
        """High-level dataset overview"""
        return {
            'total_records': len(self.df),
            'total_features': len(self.df.columns),
            'numeric_features': len(self.numeric_cols),
            'categorical_features': len(self.categorical_cols),
            'memory_usage': f"{self.df.memory_usage(deep=True).sum() / 1024**2:.2f} MB",
            'missing_cells': self.df.isnull().sum().sum(),
            'duplicate_rows': self.df.duplicated().sum()
        }
    
    def _get_key_statistics(self):
        """Key statistical insights"""
        stats = {}
        
        if len(self.numeric_cols) > 0:
            for col in self.numeric_cols[:5]:
                stats[col] = {
                    'mean': float(self.df[col].mean()),
                    'median': float(self.df[col].median()),
                    'std': float(self.df[col].std()),
                    'min': float(self.df[col].min()),
                    'max': float(self.df[col].max())
                }
        
        return stats
    
    def _calculate_quality_score(self):
        """Calculate data quality score (0-100)"""
        score = 100
        
        # Penalize for missing data
        missing_pct = (self.df.isnull().sum().sum() / (len(self.df) * len(self.df.columns))) * 100
        score -= min(missing_pct, 30)
        
        # Penalize for duplicates
        dup_pct = (self.df.duplicated().sum() / len(self.df)) * 100
        score -= min(dup_pct, 20)
        
        # Penalize for low variance columns
        low_variance_cols = 0
        for col in self.numeric_cols:
            if self.df[col].std() == 0:
                low_variance_cols += 1
        
        if len(self.numeric_cols) > 0:
            score -= (low_variance_cols / len(self.numeric_cols)) * 15
        
        return max(0, round(score, 1))
    
    def _get_recommendations_summary(self):
        """Summarized recommendations"""
        recommendations = []
        
        quality_score = self._calculate_quality_score()
        
        if quality_score >= 90:
            recommendations.append("✅ Excellent data quality! Ready for advanced analysis.")
        elif quality_score >= 70:
            recommendations.append("⚠️ Good data quality with minor issues. Consider cleaning missing values.")
        else:
            recommendations.append("❌ Data quality needs improvement. Review missing data and duplicates.")
        
        if len(self.numeric_cols) >= 3:
            recommendations.append("📊 Rich numeric data available. Perfect for statistical modeling.")
        
        if len(self.categorical_cols) >= 2:
            recommendations.append("🏷️ Multiple categorical features detected. Great for segmentation analysis.")
        
        return recommendations
