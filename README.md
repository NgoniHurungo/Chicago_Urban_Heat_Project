# Urban Surface Heat and Vegetation Analysis in Chicago

## Project Information

- Author: Ngonidzashe Hurungo
- University: Michigan Technological University
- Program: Master of Science in Geographic Information Sciences
- Course: Python Programming for GIS
- Instructor: Dr. Parth Bhatt
- Date: December 2026
- Study Area: Chicago, Illinois, United States

## 1. Project Overview

Urban areas often experience elevated surface temperatures due to impervious surfaces, reduced vegetation cover and intensive urban development.

This project investigates the spatial relationship between vegetation greenness and land surface temperature (LST) in Chicago using Landsat 9 satellite imagery acquired on July 30, 2026.

A Python-based geospatial workflow was developed to automate satellite image processing, vegetation analysis, surface temperature estimation, statistical analysis, raster classification and map production.

The project demonstrates how Python and Geographic Information Systems (GIS) can support environmental monitoring, sustainable urban planning and spatial decision-making.

## 2. Project Objectives

- Calculate the Normalized Difference Vegetation Index (NDVI).
- Calculate Land Surface Temperature (LST).
- Examine the relationship between vegetation and surface temperature.
- Identify areas of relatively high and low surface temperatures.
- Quantify the spatial distribution of surface temperature classes.
- Identify areas of potential surface heat risk using vegetation and temperature indicators.
- Automate geospatial processing and visualization using Python.

## 3. Software and Technologies

| Software or Library | Application |
|---|---|
| Python | Workflow development and automation |
| ArcGIS Pro | Geospatial processing environment |
| ArcPy | Spatial analysis and raster processing |
| Spatial Analyst | Raster calculations and classification |
| NumPy | Numerical calculations and array processing |
| Pandas | Statistical summaries and CSV exports |
| Matplotlib | Maps, charts and data visualization |
| Jupyter Notebook | Code development and documentation |
| GitHub | Code sharing and project documentation |

## 4. Data Sources

### Landsat 9 Satellite Imagery

- Provider: United States Geological Survey (USGS)
- Satellite: Landsat 9
- Product: Collection 2 Level 2
- Acquisition Date: July 30, 2026
- WRS Path: 023
- WRS Row: 031
- Collection Category: Tier 1
- Distributed Pixel Size: 30 meters
- Coordinate System: WGS 1984 UTM Zone 16N
- EPSG Code: 32616

Scene ID:

LC09_L2SP_023031_20260730_20260731_02_T1

### Required Satellite Bands

| Dataset | Purpose |
|---|---|
| SR_B4 | Red surface reflectance |
| SR_B5 | Near-infrared surface reflectance |
| ST_B10 | Land surface temperature |
| QA_PIXEL | Pixel quality assessment |
| QA_RADSAT | Radiometric saturation assessment |
| MTL.txt | Satellite metadata |

Source: https://earthexplorer.usgs.gov/

### Chicago Administrative Boundary

The Chicago administrative boundary was obtained from the City of Chicago Data Portal and used to define the study area.

Source: https://data.cityofchicago.org/

## 5. Methodology

The Python workflow integrates the following processing and analytical stages:

1. Import Python libraries.
2. Configure project directories and input datasets.
3. Validate input files and spatial properties.
4. Convert and project the Chicago administrative boundary.
5. Configure the ArcPy processing environment.
6. Create a satellite image quality mask.
7. Extract satellite bands for the Chicago study area.
8. Apply Landsat surface reflectance scaling factors.
9. Calculate NDVI.
10. Calculate land surface temperature in degrees Celsius.
11. Exclude water and invalid observations from the analysis.
12. Calculate descriptive statistics.
13. Perform Pearson correlation and linear regression analysis.
14. Classify surface temperatures.
15. Develop a combined potential surface heat-risk classification.
16. Generate maps, charts, raster datasets and statistical tables.

### NDVI Calculation

NDVI = (NIR - Red) / (NIR + Red)

NDVI provides an indicator of vegetation greenness. Higher values generally represent greater vegetation greenness.

### Land Surface Temperature Calculation

LST (°C) = (ST_B10 × 0.00341802 + 149.0) - 273.15

The Landsat surface temperature product was converted from its stored digital values into degrees Celsius using the USGS scaling factor and offset.

## 6. Key Results

### Relationship Between Vegetation and Surface Temperature

| Statistical Indicator | Result |
|---|---:|
| Valid pixel pairs | 578,713 |
| Pearson correlation coefficient | -0.4924 |
| R-squared | 0.2425 |
| Explained variation | 24.25% |
| Estimated LST change per 0.1 increase in NDVI | -0.8798°C |

The results indicated a moderate negative relationship between vegetation greenness and land surface temperature.

Areas with higher NDVI values generally experienced lower surface temperatures. The regression analysis indicated that an increase of 0.1 in NDVI was associated with an estimated decrease of approximately 0.88°C in surface temperature.

This relationship represents a statistical association rather than proof of causation.

### Surface Temperature Classification

| Temperature Class | Percentage |
|---|---:|
| Very Cool | 7.82% |
| Cool | 20.79% |
| Moderate | 38.31% |
| Hot | 29.24% |
| Very Hot | 3.85% |

Approximately 33.09% of the analyzed land area was classified within the hot and very hot categories.

### Combined Potential Surface Heat-Risk Analysis

An additional analysis combined vegetation greenness and land surface temperature to identify areas with relatively unfavorable surface heat conditions.

The classification used the following percentile-based thresholds:

- High surface temperature threshold: 40.17°C
- Low vegetation threshold: 0.2031 NDVI

| Potential Risk Category | Pixel Count | Area (km²) | Percentage |
|---|---:|---:|---:|
| Low | 345,773 | 311.20 | 59.75% |
| Moderate | 176,455 | 158.81 | 30.49% |
| High | 56,485 | 50.84 | 9.76% |
| Total | 578,713 | 520.84 | 100% |

Approximately 40.25% of the analyzed land area was classified as having moderate or high potential surface heat risk.

The classification represents relative surface conditions and should not be interpreted as a direct assessment of human health risk.

## 7. Project Outputs

The Python workflow produces the following outputs:

- NDVI raster and vegetation distribution map.
- Land surface temperature raster and temperature distribution map.
- Surface temperature classification raster and map.
- Combined potential surface heat-risk raster.
- NDVI and LST scatter plot.
- Linear regression analysis.
- Surface temperature distribution chart.
- Descriptive statistics tables.
- Heat classification statistics.
- Combined potential surface heat-risk statistics.
- Combined geospatial visualizations.

Output formats include GeoTIFF, Shapefile, CSV and PNG.

## 8. Repository and Project Structure

The recommended local project structure is:

```
Chicago_Urban_Heat_Project/
│
├── Data/
│   ├── Landsat satellite bands
│   ├── Landsat metadata
│   └── Chicago boundary GeoJSON
│
├── scripts/
│   └── Chicago_Urban_Heat_Analysis.py
│
├── notebooks/
│   └── Chicago_Urban_Heat_Analysis.ipynb
│
├── outputs/
│   ├── Raster datasets
│   ├── Statistical tables
│   ├── Maps
│   └── Charts
│
├── reports/
│
└── README.md
```

The final Python script is available in the scripts folder.

Large satellite input datasets are not included in this repository. They can be obtained from the original data providers.

## 9. How to Run the Python Script

### Requirements

- ArcGIS Pro
- ArcGIS Pro Python environment
- Spatial Analyst license
- ArcPy
- NumPy
- Pandas
- Matplotlib
- Required Landsat 9 satellite imagery
- Chicago administrative boundary

### Instructions

1. Download or clone this GitHub repository.
2. Create a folder named Data in the project root directory.
3. Download the required Landsat 9 bands and metadata from USGS EarthExplorer.
4. Download the Chicago administrative boundary in GeoJSON format.
5. Place all required input datasets inside the Data folder.
6. Ensure the input filenames match those defined in the Python script.
7. Open the ArcGIS Pro Python Command Prompt.
8. Navigate to the project root directory.
9. Run the following command:

```bash
python scripts/Chicago_Urban_Heat_Analysis.py
```

The script automatically determines the project directory relative to its location and creates the outputs folder if it does not already exist.

Close any open applications or notebook sessions that may be locking existing output rasters before running the script.

If graphical windows appear during execution, close them after reviewing the figures to allow processing to continue.

The final Python script was successfully tested using the ArcGIS Pro Python Command Prompt.

## 10. Applications and Significance

The results demonstrate the potential value of geospatial analysis in supporting:

- Sustainable urban planning.
- Urban vegetation management.
- Green infrastructure development.
- Environmental monitoring.
- Climate adaptation planning.
- Identification of areas with elevated surface temperatures.
- Data-driven spatial decision-making.

The workflow could also be adapted for other cities using suitable satellite imagery and administrative boundaries.

## 11. Advantages of the Python-Based Approach

- Automates repetitive geospatial processing tasks.
- Reduces manual processing requirements.
- Improves workflow consistency and reproducibility.
- Integrates spatial and statistical analysis.
- Supports the processing of large satellite datasets.
- Produces maps, charts and statistical summaries.
- Provides a reusable framework for future environmental studies.

## 12. Limitations

- The analysis represents a single satellite acquisition date.
- Land surface temperature differs from near-surface air temperature.
- NDVI measures vegetation greenness rather than direct tree canopy coverage.
- The original thermal observations have an approximate spatial resolution of 100 meters, although the surface temperature product is distributed at 30 meters.
- Spatial autocorrelation may influence statistical relationships between neighboring pixels.
- The analysis does not include population density, socioeconomic vulnerability or human exposure.
- The potential surface heat-risk classification uses relative thresholds rather than established public health thresholds.
- No rural reference area was included to quantify urban-rural heat island intensity.

## 13. Future Improvements

Future research could incorporate:

- Multiple satellite acquisition dates.
- Seasonal and long-term temperature comparisons.
- Population density and demographic information.
- Land use and land cover datasets.
- Tree canopy coverage.
- Socioeconomic vulnerability indicators.
- Ground-based air temperature measurements.
- Urban and rural temperature comparisons.

These additions could support a more comprehensive assessment of urban heat exposure and environmental vulnerability.

## 14. Conclusion

This project demonstrates how Python and geospatial technologies can be integrated to investigate urban surface heat and vegetation distribution.

The results revealed a moderate negative relationship between vegetation greenness and surface temperature, highlighting the potential importance of vegetation in addressing excessive urban surface heating.

The project strengthened my practical skills in Python programming, remote sensing, raster processing, spatial analysis, statistical analysis, automation and geospatial visualization.

The developed workflow provides a foundation for future environmental monitoring and sustainable urban planning applications.

## 15. References

- United States Geological Survey (USGS). EarthExplorer. https://earthexplorer.usgs.gov/
- USGS Landsat Missions. https://www.usgs.gov/landsat-missions
- City of Chicago Data Portal. https://data.cityofchicago.org/
- Esri ArcGIS Pro Documentation. https://pro.arcgis.com/
- NumPy Documentation. https://numpy.org/doc/
- Pandas Documentation. https://pandas.pydata.org/docs/
- Matplotlib Documentation. https://matplotlib.org/stable/

## 16. Acknowledgements

I would like to thank my course instructor, Dr. Parth Bhatt, for his guidance and support throughout the semester.

I also acknowledge Michigan Technological University for providing access to the software and academic resources used in this project.

Special appreciation goes to the United States Geological Survey and the City of Chicago for providing publicly available geospatial datasets.

## 17. AI Disclosure

ChatGPT was used to assist with code development, debugging, interpretation and project documentation.

## 18. Author

Ngonidzashe Hurungo

Master of Science in Geographic Information Sciences

Michigan Technological University

Research and professional interests: GIS, remote sensing, spatial analysis, environmental monitoring and geospatial automation.

GitHub: https://github.com/NgoniHurungo
