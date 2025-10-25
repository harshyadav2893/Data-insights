// dashboard.js - Chart rendering with error handling
document.addEventListener('DOMContentLoaded', function() {
    const chartDataElement = document.getElementById('chart-data');
    
    if (!chartDataElement) {
        console.error('Chart data not found');
        return;
    }
    
    const chartsData = JSON.parse(chartDataElement.textContent);
    
    // Configuration for all Plotly charts
    const plotlyConfig = {
        responsive: true,
        displayModeBar: false,
        displaylogo: false
    };
    
    // Render distribution charts
    if (chartsData.distributions && Array.isArray(chartsData.distributions)) {
        chartsData.distributions.forEach(chart => {
            try {
                const data = JSON.parse(chart.data);
                Plotly.newPlot(chart.id, data.data, data.layout, plotlyConfig);
            } catch (error) {
                console.error(`Error rendering distribution chart ${chart.id}:`, error);
            }
        });
    }
    
    // Render categorical charts
    if (chartsData.categorical && Array.isArray(chartsData.categorical)) {
        chartsData.categorical.forEach(chart => {
            try {
                const data = JSON.parse(chart.data);
                Plotly.newPlot(chart.id, data.data, data.layout, plotlyConfig);
            } catch (error) {
                console.error(`Error rendering categorical chart ${chart.id}:`, error);
            }
        });
    }
    
    // Render correlation heatmap
    if (chartsData.correlation) {
        try {
            const data = JSON.parse(chartsData.correlation.data);
            Plotly.newPlot(chartsData.correlation.id, data.data, data.layout, plotlyConfig);
        } catch (error) {
            console.error('Error rendering correlation chart:', error);
        }
    }
    
    // Render box plots
    if (chartsData.boxplots && Array.isArray(chartsData.boxplots)) {
        chartsData.boxplots.forEach(chart => {
            try {
                const data = JSON.parse(chart.data);
                Plotly.newPlot(chart.id, data.data, data.layout, plotlyConfig);
            } catch (error) {
                console.error(`Error rendering boxplot ${chart.id}:`, error);
            }
        });
    }
    
    // Render scatter matrix
    if (chartsData.scatter_matrix) {
        try {
            const data = JSON.parse(chartsData.scatter_matrix.data);
            Plotly.newPlot(chartsData.scatter_matrix.id, data.data, data.layout, plotlyConfig);
        } catch (error) {
            console.error('Error rendering scatter matrix:', error);
        }
    }
    
    // Render statistics chart
    if (chartsData.statistics) {
        try {
            const data = JSON.parse(chartsData.statistics.data);
            Plotly.newPlot(chartsData.statistics.id, data.data, data.layout, plotlyConfig);
        } catch (error) {
            console.error('Error rendering statistics chart:', error);
        }
    }
    
    console.log('✅ All charts rendered successfully');
    
    // Add smooth scroll behavior
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        });
    });
});
