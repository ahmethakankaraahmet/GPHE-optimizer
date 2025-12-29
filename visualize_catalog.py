"""Visualize synthetic catalog - run from project root"""

from data.catalog_generator import generate_synthetic_catalog
import csv

def export_catalog_to_csv(catalog, filename='catalog_summary.csv'):
    """Export catalog to CSV for viewing in Excel"""
    
    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        
        # Header
        writer.writerow([
            'ID', 'Size', 'L_w (m)', 'L_v (m)', 
            'Beta (deg)', 'b (mm)', 'Phi',
            'Dp (mm)', 'Area (m²)', 'N_plates', 't'
        ])
        
        # Data
        for config in catalog:
            writer.writerow([
                config.ID,
                config.Size,
                config.L_w,
                config.L_v,
                config.Beta,
                config.b * 1000,  # Convert to mm
                config.Phi,
                config.Dp * 1000,
                config.N_plates,
                config.t
            ])
    
    print(f"Catalog exported to {filename}")
    print("Open with Excel or any spreadsheet program")

# Usage
if __name__ == "__main__":
    catalog = generate_synthetic_catalog()
    export_catalog_to_csv(catalog)