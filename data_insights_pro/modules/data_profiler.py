import pandas as pd
import numpy as np
from scipy import stats

class DataProfiler:
    """Comprehensive data profiling and statistical analysis"""
    
    def __init__(self, dataframe):
        self.df = dataframe
    
    def get_full_profile(self):
        """Get complete profile of the dataset"""
        profile = {
            'basic_info': self.get_basic_info(),
            'column_profiles': self.get_column_profiles(),
            'missing_data': self.get_missing_data_analysis(),
            'data_types': self.get_data_type_summary()
        }
        
        return profile
    
    def get_basic_info(self):
        """Get basic dataset information"""
        memory_mb = self.df.memory_usage(deep=True).sum() / 1024**2
        
        return {
            'rows': len(self.df),
            'columns': len(self.df.columns),
            'memory_usage_mb': round(memory_mb, 2),
            'duplicate_rows': self.df.duplicated().sum(),
            'total_missing': self.df.isnull().sum().sum(),
            'missing_percentage': round((self.df.isnull().sum().sum() / (len(self.df) * len(self.df.columns))) * 100, 2)
        }
    
    def get_column_profiles(self):
        """Get detailed profile for each column"""
        profiles = []
        
        for col in self.df.columns:
            profile = {
                'name': col,
                'dtype': str(self.df[col].dtype),
                'missing': int(self.df[col].isnull().sum()),
                'missing_pct': round((self.df[col].isnull().sum() / len(self.df)) * 100, 2),
                'unique': int(self.df[col].nunique()),
                'unique_pct': round((self.df[col].nunique() / len(self.df)) * 100, 2)
            }
            
            # Numeric columns
            if pd.api.types.is_numeric_dtype(self.df[col]):
                profile['type'] = 'numeric'
                profile['stats'] = {
                    'min': float(self.df[col].min()),
                    'max': float(self.df[col].max()),
                    'mean': float(self.df[col].mean()),
                    'median': float(self.df[col].median()),
                    'std': float(self.df[col].std()),
                    'q25': float(self.df[col].quantile(0.25)),
                    'q75': float(self.df[col].quantile(0.75)),
                    'skewness': float(self.df[col].skew()),
                    'kurtosis': float(self.df[col].kurtosis())
                }
                
                # Outliers
                Q1 = self.df[col].quantile(0.25)
                Q3 = self.df[col].quantile(0.75)
                IQR = Q3 - Q1
                outliers = len(self.df[(self.df[col] < Q1 - 1.5 * IQR) | (self.df[col] > Q3 + 1.5 * IQR)])
                profile['outliers'] = outliers
                profile['outliers_pct'] = round((outliers / len(self.df)) * 100, 2)
            
            # Categorical columns
            elif pd.api.types.is_object_dtype(self.df[col]) or pd.api.types.is_categorical_dtype(self.df[col]):
                profile['type'] = 'categorical'
                value_counts = self.df[col].value_counts()
                profile['top_values'] = [
                    {'value': str(val), 'count': int(count), 'percentage': round((count/len(self.df))*100, 2)}
                    for val, count in value_counts.head(5).items()
                ]
            
            profiles.append(profile)
        
        return profiles
    
    def get_missing_data_analysis(self):
        """Analyze missing data patterns"""
        missing = self.df.isnull().sum()
        missing_pct = (missing / len(self.df)) * 100
        
        missing_data = []
        for col in missing[missing > 0].index:
            missing_data.append({
                'column': col,
                'count': int(missing[col]),
                'percentage': round(missing_pct[col], 2)
            })
        
        return sorted(missing_data, key=lambda x: x['percentage'], reverse=True)
    
    def get_data_type_summary(self):
        """Summarize data types"""
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = self.df.select_dtypes(include=['object', 'category']).columns.tolist()
        datetime_cols = self.df.select_dtypes(include=['datetime64']).columns.tolist()
        
        return {
            'numeric': {
                'count': len(numeric_cols),
                'columns': numeric_cols
            },
            'categorical': {
                'count': len(categorical_cols),
                'columns': categorical_cols
            },
            'datetime': {
                'count': len(datetime_cols),
                'columns': datetime_cols
            }
        }
    
    def analyze_column(self, column_name):
        """Deep dive analysis for a specific column"""
        col = self.df[column_name]
        
        analysis = {
            'name': column_name,
            'basic_stats': {
                'count': int(col.count()),
                'missing': int(col.isnull().sum()),
                'unique': int(col.nunique())
            }
        }
        
        if pd.api.types.is_numeric_dtype(col):
            analysis['numeric_stats'] = {
                'min': float(col.min()),
                'max': float(col.max()),
                'mean': float(col.mean()),
                'median': float(col.median()),
                'std': float(col.std()),
                'variance': float(col.var()),
                'skewness': float(col.skew()),
                'kurtosis': float(col.kurtosis()),
                'percentiles': {
                    '1%': float(col.quantile(0.01)),
                    '5%': float(col.quantile(0.05)),
                    '25%': float(col.quantile(0.25)),
                    '50%': float(col.quantile(0.50)),
                    '75%': float(col.quantile(0.75)),
                    '95%': float(col.quantile(0.95)),
                    '99%': float(col.quantile(0.99))
                }
            }
        
        return analysis
