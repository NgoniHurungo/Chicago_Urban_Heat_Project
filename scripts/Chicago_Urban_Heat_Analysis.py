#!/usr/bin/env python
# coding: utf-8

# # Urban Surface Heat and Vegetation Analysis in Chicago
# 
# ### Project Author: Ngonidzashe Hurungo
# ### Michigan Technological University
# ### December 2026
# 
# ## 1. Introduction
# 
# Urban areas often experience elevated surface temperatures
# due to impervious surfaces, reduced vegetation cover and
# intensive urban development.
# 
# This project investigates the spatial relationship between
# vegetation greenness and land surface temperature in Chicago,
# Illinois, using Landsat 9 satellite imagery acquired on
# July 30, 2026.
# 
# ## 2. Project Objectives
# 
# - Calculate the Normalized Difference Vegetation Index (NDVI).
# - Calculate Land Surface Temperature (LST).
# - Examine the relationship between NDVI and LST.
# - Identify areas of relatively high and low surface temperature.
# - Quantify the spatial distribution of surface heat classes.
# - Develop maps, statistical summaries and visualizations
#   using Python and ArcPy.
# 
# ## 3. Software and Tools
# 
# - Python
# - Jupyter Notebook
# - ArcPy
# - ArcGIS Pro
# - NumPy
# - Pandas
# - Matplotlib
# 
# ## 4. Data Sources
# 
# - USGS Landsat 9 Collection 2 Level 2 imagery.
# - City of Chicago administrative boundary.
# - Landsat quality assessment bands.
# 
# ## 5. Data Processing and Analysis

# In[1]:


import arcpy
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os

print("All libraries imported successfully!")


# In[2]:


# Set project folder and data paths

project_folder = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

data_folder = os.path.join(project_folder, "Data")
output_folder = os.path.join(project_folder, "outputs")

os.makedirs(output_folder, exist_ok=True)
# Display available data files

for file in os.listdir(data_folder):
    print(file)


# In[3]:


# Define input datasets

scene = "LC09_L2SP_023031_20260730_20260731_02_T1"

red_band = os.path.join(data_folder, scene + "_SR_B4.TIF")
nir_band = os.path.join(data_folder, scene + "_SR_B5.TIF")
thermal_band = os.path.join(data_folder, scene + "_ST_B10.TIF")
qa_pixel = os.path.join(data_folder, scene + "_QA_PIXEL.TIF")
qa_radsat = os.path.join(data_folder, scene + "_QA_RADSAT.tiff")

boundary = os.path.join(data_folder, "Boundaries_-_City_20261202.geojson")

# Verify input files

for path in [red_band, nir_band, thermal_band, qa_pixel, qa_radsat, boundary]:
    print(os.path.basename(path), ":", os.path.exists(path))


# In[5]:


# Check raster properties

for band in [red_band, nir_band, thermal_band]:
    raster = arcpy.Raster(band)

    print("File:", os.path.basename(band))
    print("Coordinate system:", raster.spatialReference.name)
    print("Pixel size:", raster.meanCellWidth)
    print("Columns:", raster.width)
    print("Rows:", raster.height)
    print("-" * 50)


# In[6]:


# Convert Chicago boundary to shapefile

arcpy.env.overwriteOutput = True

chicago_boundary = os.path.join(
    output_folder, "Chicago_Boundary.shp"
)

arcpy.conversion.JSONToFeatures(
    boundary, chicago_boundary, "POLYGON"
)

print("Chicago boundary created successfully!")
print(chicago_boundary)


# In[7]:


# Project Chicago boundary to match Landsat imagery

target_crs = arcpy.SpatialReference(32616)

chicago_projected = os.path.join(
    output_folder, "Chicago_Boundary_UTM.shp"
)

arcpy.management.Project(
    chicago_boundary,
    chicago_projected,
    target_crs
)

print("Chicago boundary projected successfully!")
print(arcpy.Describe(chicago_projected).spatialReference.name)


# In[8]:


# Set raster processing environment

arcpy.env.outputCoordinateSystem = target_crs
arcpy.env.snapRaster = red_band
arcpy.env.cellSize = 30

# Check Spatial Analyst availability

print("Spatial Analyst:", arcpy.CheckExtension("Spatial"))
print("Processing environment configured successfully!")


# In[9]:


# Create a quality mask

from arcpy.sa import *

arcpy.CheckOutExtension("Spatial")

qa = Raster(qa_pixel)
saturation = Raster(qa_radsat)

# Identify clear and valid pixels

clear_mask = (
    (BitwiseAnd(qa, 63) == 0) &
    (saturation == 0)
)

# Save the quality mask

mask_path = os.path.join(
    output_folder, "Clear_Pixel_Mask.tif"
)

clear_mask.save(mask_path)

print("Quality mask created successfully!")


# In[11]:


# Extract valid satellite pixels within Chicago

bands = {
    "Red": red_band,
    "NIR": nir_band,
    "Thermal": thermal_band
}

for name, path in bands.items():

    clipped = ExtractByMask(Raster(path), chicago_projected)

    cleaned = SetNull(Raster(mask_path) == 0, clipped)

    output_path = os.path.join(
        output_folder, f"Chicago_{name}.tif"
    )

    cleaned.save(output_path)

    print(f"Chicago {name} band created successfully!")


# In[12]:


# Calculate NDVI for Chicago

red = Raster(os.path.join(output_folder, "Chicago_Red.tif"))
nir = Raster(os.path.join(output_folder, "Chicago_NIR.tif"))

# Apply Landsat surface reflectance scaling factors

red_scaled = Float(red) * 0.0000275 - 0.2
nir_scaled = Float(nir) * 0.0000275 - 0.2

# Calculate NDVI

denominator = nir_scaled + red_scaled

ndvi = (nir_scaled - red_scaled) / SetNull(
    denominator == 0, denominator
)

# Remove NDVI values outside the valid range

ndvi = SetNull((ndvi < -1) | (ndvi > 1), ndvi)

# Save NDVI raster

ndvi_path = os.path.join(output_folder, "Chicago_NDVI.tif")

ndvi.save(ndvi_path)

print("NDVI calculated successfully!")
print(ndvi_path)


# In[13]:


# Calculate Land Surface Temperature in Celsius

thermal = Raster(
    os.path.join(output_folder, "Chicago_Thermal.tif")
)

# Apply Landsat surface temperature scaling

lst_kelvin = Float(SetNull(thermal == 0, thermal)) * 0.00341802 + 149.0

# Convert Kelvin to Celsius

lst_celsius = lst_kelvin - 273.15

# Save the LST raster

lst_path = os.path.join(output_folder, "Chicago_LST.tif")

lst_celsius.save(lst_path)

print("Land Surface Temperature calculated successfully!")
print(lst_path)


# In[14]:


# Identify land pixels using QA_PIXEL bit 7

land_mask = BitwiseAnd(Raster(qa_pixel), 128) == 0

# Remove water from NDVI

ndvi_land = SetNull(land_mask == 0, Raster(ndvi_path))

ndvi_land_path = os.path.join(
    output_folder, "Chicago_NDVI_Land.tif"
)

ndvi_land.save(ndvi_land_path)

# Remove water from LST

lst_land = SetNull(land_mask == 0, Raster(lst_path))

lst_land_path = os.path.join(
    output_folder, "Chicago_LST_Land.tif"
)

lst_land.save(lst_land_path)

print("Water removed from NDVI successfully!")
print("Water removed from LST successfully!")


# In[17]:


# Calculate descriptive statistics

datasets = {
    "NDVI": ndvi_land_path,
    "LST (Celsius)": lst_land_path
}

results = []

for name, path in datasets.items():

    arcpy.management.CalculateStatistics(path, 1, 1)

    stats = {"Dataset": name}

    for prop in ["MINIMUM", "MAXIMUM", "MEAN", "STD"]:

        value = arcpy.management.GetRasterProperties(
            path, prop
        ).getOutput(0)

        stats[prop] = float(value)

    results.append(stats)

# Display statistics as a table

stats_df = pd.DataFrame(results)

stats_df.round(4)


# In[18]:


# Export descriptive statistics to CSV

stats_path = os.path.join(
    output_folder, "Chicago_Descriptive_Statistics.csv"
)

stats_df.round(4).to_csv(stats_path, index=False)

print("Statistics exported successfully!")
print(stats_path)


# In[19]:


# Prepare NDVI and LST for correlation analysis

ndvi_raster = Raster(ndvi_land_path)
lst_raster = Raster(lst_land_path)

# Check raster dimensions and alignment

assert ndvi_raster.width == lst_raster.width
assert ndvi_raster.height == lst_raster.height

assert np.allclose(
    [ndvi_raster.extent.XMin, ndvi_raster.extent.YMin,
     ndvi_raster.extent.XMax, ndvi_raster.extent.YMax],
    [lst_raster.extent.XMin, lst_raster.extent.YMin,
     lst_raster.extent.XMax, lst_raster.extent.YMax],
    rtol=0, atol=0.001
)

# Convert rasters to NumPy arrays

ndvi_array = arcpy.RasterToNumPyArray(
    ndvi_raster, nodata_to_value=-9999
)

lst_array = arcpy.RasterToNumPyArray(
    lst_raster, nodata_to_value=-9999
)

# Identify matching valid pixels

valid = (
    (ndvi_array != -9999) &
    (lst_array != -9999) &
    np.isfinite(ndvi_array) &
    np.isfinite(lst_array)
)

ndvi_values = ndvi_array[valid]
lst_values = lst_array[valid]

print("Data preparation successful!")
print("Total valid pixel pairs:", len(ndvi_values))


# In[20]:


# Calculate Pearson correlation

correlation = np.corrcoef(ndvi_values, lst_values)[0, 1]

# Calculate coefficient of determination

r_squared = correlation ** 2

print("NDVI and LST Correlation Results")
print("-" * 40)
print("Total pixel pairs:", len(ndvi_values))
print(f"Pearson correlation (r): {correlation:.4f}")
print(f"R-squared: {r_squared:.4f}")
print(f"R-squared percentage: {r_squared * 100:.2f}%")


# In[21]:


# Create NDVI and LST scatter plot

# Select 10,000 random pixel pairs for visualization

rng = np.random.default_rng(42)

sample = rng.choice(
    len(ndvi_values),
    size=min(10000, len(ndvi_values)),
    replace=False
)

x = ndvi_values[sample]
y = lst_values[sample]

# Calculate regression line using all valid pixels

slope, intercept = np.polyfit(
    ndvi_values, lst_values, 1
)

x_line = np.linspace(x.min(), x.max(), 100)
y_line = slope * x_line + intercept

# Create scatter plot

plt.figure(figsize=(10, 7))

plt.scatter(
    x, y,
    color="forestgreen",
    alpha=0.2,
    s=8,
    label="Sampled pixels"
)

plt.plot(
    x_line, y_line,
    color="red",
    linewidth=2,
    label=f"Regression line (r = {correlation:.4f})"
)

plt.xlabel("Normalized Difference Vegetation Index (NDVI)")
plt.ylabel("Land Surface Temperature (°C)")
plt.title("Relationship Between NDVI and LST in Chicago\nJuly 30, 2026")

plt.legend()
plt.grid(alpha=0.2)
plt.tight_layout()

# Save the scatter plot

plt.savefig(
    os.path.join(output_folder, "Chicago_NDVI_LST_Scatter.png"),
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# In[22]:


# Calculate and display the regression equation

print("Linear Regression Results")
print("-" * 40)

print(f"Slope: {slope:.4f}")
print(f"Intercept: {intercept:.4f}")

print(f"Regression equation: LST = {intercept:.4f} + ({slope:.4f} * NDVI)")

# Estimated temperature change per 0.1 increase in NDVI

temperature_change = slope * 0.1

print(f"LST change per 0.1 increase in NDVI: {temperature_change:.4f} °C")


# In[23]:


# Export correlation and regression results

regression_df = pd.DataFrame({
    "Valid_Pixel_Pairs": [len(ndvi_values)],
    "Pearson_Correlation": [correlation],
    "R_Squared": [r_squared],
    "R_Squared_Percentage": [r_squared * 100],
    "Slope": [slope],
    "Intercept": [intercept],
    "LST_Change_Per_0.1_NDVI": [temperature_change]
})

regression_path = os.path.join(
    output_folder, "Chicago_Regression_Results.csv"
)

regression_df.round(4).to_csv(
    regression_path, index=False
)

print("Regression results exported successfully!")


# In[24]:


# Classify land surface temperature

mean_lst = float(
    stats_df.loc[stats_df["Dataset"] == "LST (Celsius)", "MEAN"].iloc[0]
)

std_lst = float(
    stats_df.loc[stats_df["Dataset"] == "LST (Celsius)", "STD"].iloc[0]
)

# Define temperature thresholds

t1 = mean_lst - 1.5 * std_lst
t2 = mean_lst - 0.5 * std_lst
t3 = mean_lst + 0.5 * std_lst
t4 = mean_lst + 1.5 * std_lst

# Classify temperature into five categories

lst_land_raster = Raster(lst_land_path)

heat_classes = Con(lst_land_raster < t1, 1,
               Con(lst_land_raster < t2, 2,
               Con(lst_land_raster < t3, 3,
               Con(lst_land_raster < t4, 4, 5))))

# Save classified raster

heat_class_path = os.path.join(
    output_folder, "Chicago_Heat_Classification.tif"
)

heat_classes.save(heat_class_path)

print("Heat classification completed successfully!")
print(heat_class_path)


# In[25]:


# Calculate area and percentage of each heat class

heat_array = arcpy.RasterToNumPyArray(
    heat_class_path, nodata_to_value=0
)

# Keep only valid temperature classes

heat_values = heat_array[
    (heat_array >= 1) & (heat_array <= 5)
]

total_pixels = len(heat_values)

class_names = {
    1: "Very Cool",
    2: "Cool",
    3: "Moderate",
    4: "Hot",
    5: "Very Hot"
}

heat_results = []

for class_id, name in class_names.items():

    count = np.sum(heat_values == class_id)

    area_km2 = count * 900 / 1000000

    percentage = count / total_pixels * 100

    heat_results.append({
        "Class": name,
        "Pixel_Count": count,
        "Area_km2": area_km2,
        "Percentage": percentage
    })

# Create results table

heat_df = pd.DataFrame(heat_results)

heat_df.round(2)


# In[26]:


# Create surface temperature classification chart

colors = [
    "#2166ac",
    "#67a9cf",
    "#e5cc65",
    "#ef8a62",
    "#b2182b"
]

plt.figure(figsize=(10, 6))

bars = plt.bar(
    heat_df["Class"],
    heat_df["Percentage"],
    color=colors,
    edgecolor="black"
)

# Add percentage labels

for bar, value in zip(bars, heat_df["Percentage"]):

    plt.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 0.5,
        f"{value:.2f}%",
        ha="center"
    )

plt.xlabel("Surface Temperature Class")
plt.ylabel("Percentage of Valid Land Area (%)")

plt.title(
    "Surface Temperature Distribution in Chicago\nJuly 30, 2026"
)

plt.ylim(0, 45)
plt.grid(axis="y", alpha=0.2)
plt.tight_layout()

# Save chart

plt.savefig(
    os.path.join(output_folder, "Chicago_Heat_Distribution.png"),
    dpi=300,
    bbox_inches="tight"
)

# Export classification statistics

heat_df.round(2).to_csv(
    os.path.join(output_folder, "Chicago_Heat_Statistics.csv"),
    index=False
)

plt.show()


# In[27]:


# Create Chicago NDVI map

ndvi_map = np.ma.masked_where(
    (ndvi_array == -9999) | ~np.isfinite(ndvi_array),
    ndvi_array
)

extent = [
    ndvi_raster.extent.XMin,
    ndvi_raster.extent.XMax,
    ndvi_raster.extent.YMin,
    ndvi_raster.extent.YMax
]

fig, ax = plt.subplots(figsize=(10, 12))

image = ax.imshow(
    ndvi_map,
    cmap="RdYlGn",
    vmin=-0.2,
    vmax=1,
    extent=extent
)

# Add color legend

cbar = fig.colorbar(
    image, ax=ax, shrink=0.65, pad=0.03
)

cbar.set_label("NDVI")

# Add map title and coordinate labels

ax.set_title(
    "Vegetation Distribution in Chicago\nJuly 30, 2026",
    fontsize=16
)

ax.set_xlabel("Easting (m)")
ax.set_ylabel("Northing (m)")

ax.ticklabel_format(style="plain")

ax.set_aspect("equal")

# Add north arrow

ax.annotate(
    "N",
    xy=(0.93, 0.95),
    xytext=(0.93, 0.85),
    xycoords="axes fraction",
    ha="center",
    fontsize=14,
    arrowprops=dict(facecolor="black", width=3)
)

fig.text(
    0.5, 0.03,
    "Source: Landsat 9 Collection 2 Level 2\n"
    "Projection: WGS 1984 UTM Zone 16N",
    ha="center",
    fontsize=10
)

plt.tight_layout(rect=[0, 0.07, 1, 1])

# Save NDVI map

plt.savefig(
    os.path.join(output_folder, "Chicago_NDVI_Map.png"),
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# In[28]:


# Create Chicago Land Surface Temperature map

lst_map = np.ma.masked_where(
    (lst_array == -9999) | ~np.isfinite(lst_array),
    lst_array
)

fig, ax = plt.subplots(figsize=(10, 12))

image = ax.imshow(
    lst_map,
    cmap="RdYlBu_r",
    vmin=25,
    vmax=50,
    extent=extent
)

# Add temperature legend

cbar = fig.colorbar(
    image, ax=ax, shrink=0.65, pad=0.03,
    extend="both"
)

cbar.set_label("Land Surface Temperature (°C)")

# Add title and coordinate labels

ax.set_title(
    "Land Surface Temperature in Chicago\nJuly 30, 2026",
    fontsize=16
)

ax.set_xlabel("Easting (m)")
ax.set_ylabel("Northing (m)")
ax.ticklabel_format(style="plain")
ax.set_aspect("equal")

# Add north arrow

ax.annotate(
    "N",
    xy=(0.93, 0.95),
    xytext=(0.93, 0.85),
    xycoords="axes fraction",
    ha="center",
    fontsize=14,
    arrowprops=dict(facecolor="black", width=3)
)

# Add 5 km scale bar

xmin, xmax, ymin, ymax = extent

sx = xmin + 0.05 * (xmax - xmin)
sy = ymin + 0.05 * (ymax - ymin)

ax.plot(
    [sx, sx + 5000],
    [sy, sy],
    color="black",
    linewidth=3
)

ax.text(
    sx + 2500, sy + 500,
    "5 km",
    ha="center"
)

# Add data source

fig.text(
    0.5, 0.03,
    "Source: Landsat 9 Collection 2 Level 2\n"
    "Projection: WGS 1984 UTM Zone 16N",
    ha="center",
    fontsize=10
)

plt.tight_layout(rect=[0, 0.07, 1, 1])

# Save temperature map

plt.savefig(
    os.path.join(output_folder, "Chicago_LST_Map.png"),
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# In[29]:


# Create Chicago heat classification map

from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch

heat_map = np.ma.masked_where(
    (heat_array < 1) | (heat_array > 5),
    heat_array
)

# Define classification colors

heat_colors = [
    "#2166ac",
    "#67a9cf",
    "#e5cc65",
    "#ef8a62",
    "#b2182b"
]

cmap = ListedColormap(heat_colors)
norm = BoundaryNorm(
    [0.5, 1.5, 2.5, 3.5, 4.5, 5.5],
    cmap.N
)

# Create map

fig, ax = plt.subplots(figsize=(10, 12))

ax.imshow(
    heat_map,
    cmap=cmap,
    norm=norm,
    extent=extent,
    interpolation="nearest"
)

# Create classification legend

labels = [
    f"Very Cool: below {t1:.2f}°C",
    f"Cool: {t1:.2f}–{t2:.2f}°C",
    f"Moderate: {t2:.2f}–{t3:.2f}°C",
    f"Hot: {t3:.2f}–{t4:.2f}°C",
    f"Very Hot: {t4:.2f}°C and above"
]

legend_items = [
    Patch(facecolor=color, label=label)
    for color, label in zip(heat_colors, labels)
]

ax.legend(
    handles=legend_items,
    loc="center left",
    bbox_to_anchor=(1.02, 0.5),
    title="Temperature Classes"
)

# Add map title and coordinate labels

ax.set_title(
    "Surface Heat Classification in Chicago\nJuly 30, 2026",
    fontsize=16
)

ax.set_xlabel("Easting (m)")
ax.set_ylabel("Northing (m)")
ax.ticklabel_format(style="plain")
ax.set_aspect("equal")

# Add north arrow

ax.annotate(
    "N",
    xy=(0.93, 0.95),
    xytext=(0.93, 0.85),
    xycoords="axes fraction",
    ha="center",
    fontsize=14,
    arrowprops=dict(facecolor="black", width=3)
)

# Add 5 km scale bar

ax.plot(
    [sx, sx + 5000],
    [sy, sy],
    color="black",
    linewidth=3
)

ax.text(
    sx + 2500, sy + 500,
    "5 km",
    ha="center"
)

# Add data source

fig.text(
    0.5, 0.03,
    "Source: Landsat 9 Collection 2 Level 2\n"
    "Projection: WGS 1984 UTM Zone 16N",
    ha="center",
    fontsize=10
)

plt.tight_layout(rect=[0, 0.07, 1, 1])

# Save classification map

plt.savefig(
    os.path.join(output_folder, "Chicago_Heat_Classification_Map.png"),
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# In[30]:


# Create a combined map layout

fig, axes = plt.subplots(1, 3, figsize=(18, 10))

# Map 1: NDVI

im1 = axes[0].imshow(
    ndvi_map,
    cmap="RdYlGn",
    vmin=-0.2,
    vmax=1,
    extent=extent
)

axes[0].set_title("A. Vegetation Distribution (NDVI)")

fig.colorbar(
    im1, ax=axes[0],
    orientation="horizontal",
    shrink=0.85,
    pad=0.03
)

# Map 2: Land Surface Temperature

im2 = axes[1].imshow(
    lst_map,
    cmap="RdYlBu_r",
    vmin=25,
    vmax=50,
    extent=extent
)

axes[1].set_title("B. Land Surface Temperature")

cbar = fig.colorbar(
    im2, ax=axes[1],
    orientation="horizontal",
    shrink=0.85,
    pad=0.03,
    extend="both"
)

cbar.set_label("Temperature (°C)")

# Map 3: Heat Classification

axes[2].imshow(
    heat_map,
    cmap=cmap,
    norm=norm,
    extent=extent,
    interpolation="nearest"
)

axes[2].set_title("C. Surface Heat Classification")

axes[2].legend(
    handles=legend_items,
    loc="upper center",
    bbox_to_anchor=(0.5, -0.02),
    fontsize=9
)

# Format all three maps

for ax in axes:

    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])

    # North arrow (grid north)

    ax.annotate(
        "N",
        xy=(0.92, 0.95),
        xytext=(0.92, 0.85),
        xycoords="axes fraction",
        ha="center",
        arrowprops=dict(facecolor="black", width=2)
    )

    # Scale bar

    ax.plot(
        [sx, sx + 5000],
        [sy, sy],
        color="black",
        linewidth=3
    )

    ax.text(
        sx + 2500, sy + 500,
        "5 km",
        ha="center"
    )

# Main title

fig.suptitle(
    "Urban Surface Heat and Vegetation Analysis in Chicago\n"
    "July 30, 2026",
    fontsize=20,
    fontweight="bold"
)

fig.text(
    0.5, 0.02,
    "Source: Landsat 9 Collection 2 Level 2 | "
    "WGS 1984 UTM Zone 16N\n"
    "White areas represent excluded pixels or areas outside Chicago.",
    ha="center",
    fontsize=10
)

plt.tight_layout(rect=[0, 0.08, 1, 0.92])

# Save combined map

plt.savefig(
    os.path.join(output_folder, "Chicago_Combined_Maps.png"),
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# In[31]:


# Verify final project outputs

output_files = [
    "Chicago_NDVI_Land.tif",
    "Chicago_LST_Land.tif",
    "Chicago_Heat_Classification.tif",
    "Chicago_Descriptive_Statistics.csv",
    "Chicago_Regression_Results.csv",
    "Chicago_Heat_Statistics.csv",
    "Chicago_NDVI_LST_Scatter.png",
    "Chicago_Heat_Distribution.png",
    "Chicago_NDVI_Map.png",
    "Chicago_LST_Map.png",
    "Chicago_Heat_Classification_Map.png",
    "Chicago_Combined_Maps.png"
]

for file in output_files:

    path = os.path.join(output_folder, file)

    if os.path.exists(path):
        print(f"FOUND: {file}")
    else:
        print(f"MISSING: {file}")


# In[32]:


# Create final polished combined map

fig = plt.figure(figsize=(18, 11))

gs = fig.add_gridspec(
    2, 3,
    height_ratios=[10, 1.5],
    hspace=0.05,
    wspace=0.12
)

axes = [fig.add_subplot(gs[0, i]) for i in range(3)]

# NDVI map

im1 = axes[0].imshow(
    ndvi_map, cmap="RdYlGn",
    vmin=-0.2, vmax=1,
    extent=extent
)

axes[0].set_title("A. Vegetation Distribution", fontsize=14)

# LST map

im2 = axes[1].imshow(
    lst_map, cmap="RdYlBu_r",
    vmin=25, vmax=50,
    extent=extent
)

axes[1].set_title("B. Land Surface Temperature", fontsize=14)

# Heat classification map

axes[2].imshow(
    heat_map, cmap=cmap,
    norm=norm, extent=extent,
    interpolation="nearest"
)

axes[2].set_title("C. Surface Heat Classification", fontsize=14)

# Format all maps consistently

for ax in axes:

    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])

    ax.annotate(
        "N",
        xy=(0.92, 0.95),
        xytext=(0.92, 0.85),
        xycoords="axes fraction",
        ha="center",
        arrowprops=dict(facecolor="black", width=2)
    )

    ax.plot(
        [sx, sx + 5000], [sy, sy],
        color="black", linewidth=3
    )

    ax.text(sx + 2500, sy + 500, "5 km", ha="center")

# Create separate legend spaces

legend_axes = [
    fig.add_subplot(gs[1, i]) for i in range(3)
]

for ax in legend_axes:
    ax.axis("off")

cax1 = legend_axes[0].inset_axes([0.1, 0.65, 0.8, 0.15])
cax2 = legend_axes[1].inset_axes([0.1, 0.65, 0.8, 0.15])

fig.colorbar(
    im1, cax=cax1,
    orientation="horizontal"
).set_label("NDVI")

fig.colorbar(
    im2, cax=cax2,
    orientation="horizontal",
    extend="both"
).set_label("Temperature (°C)")

legend_axes[2].legend(
    handles=legend_items,
    loc="center",
    fontsize=10,
    frameon=False
)

# Main title

fig.suptitle(
    "Urban Surface Heat and Vegetation Analysis in Chicago\n"
    "July 30, 2026",
    fontsize=22,
    fontweight="bold"
)

fig.text(
    0.5, 0.03,
    "Source: Landsat 9 Collection 2 Level 2 | "
    "WGS 1984 UTM Zone 16N\n"
    "White areas represent excluded pixels or areas outside Chicago.",
    ha="center",
    fontsize=11
)

# Save final polished map

plt.savefig(
    os.path.join(output_folder, "Chicago_Final_Combined_Map.png"),
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# In[33]:


# Calculate thresholds for combined heat-risk analysis

lst_threshold = np.percentile(lst_values, 75)
ndvi_threshold = np.percentile(ndvi_values, 25)

print("Heat Risk Classification Thresholds")
print("-" * 45)

print(f"High temperature threshold: {lst_threshold:.2f} °C")
print(f"Low vegetation threshold: {ndvi_threshold:.4f}")


# In[34]:


# Identify high temperature and low vegetation pixels

high_temperature = lst_values >= lst_threshold
low_vegetation = ndvi_values <= ndvi_threshold

# Classify combined potential heat risk

risk_values = np.ones(len(lst_values), dtype=np.int16)

# Moderate risk: only one condition is present

risk_values[high_temperature | low_vegetation] = 2

# High risk: both conditions are present

risk_values[high_temperature & low_vegetation] = 3

print("Combined heat-risk classification successful!")
print("-" * 45)

print("Low risk pixels:", np.sum(risk_values == 1))
print("Moderate risk pixels:", np.sum(risk_values == 2))
print("High risk pixels:", np.sum(risk_values == 3))

print("Total classified pixels:", len(risk_values))


# In[35]:


# Restore classified pixels to their spatial positions

risk_array = np.zeros(ndvi_array.shape, dtype=np.int16)

risk_array[valid] = risk_values

# Use the NDVI raster as a spatial reference

reference_raster = arcpy.Raster(
    os.path.join(output_folder, "Chicago_NDVI_Land.tif")
)

lower_left = arcpy.Point(
    reference_raster.extent.XMin,
    reference_raster.extent.YMin
)

# Convert NumPy array to raster

risk_raster = arcpy.NumPyArrayToRaster(
    risk_array,
    lower_left,
    reference_raster.meanCellWidth,
    reference_raster.meanCellHeight,
    value_to_nodata=0
)

# Save the heat-risk raster

risk_path = os.path.join(
    output_folder, "Chicago_Combined_Heat_Risk.tif"
)

risk_raster.save(risk_path)

arcpy.management.DefineProjection(
    risk_path,
    reference_raster.spatialReference
)

print("Combined heat-risk raster created successfully!")
print(risk_path)


# In[36]:


# Create combined potential heat-risk map

from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch

risk_colors = ["#32965D", "#F4D35E", "#B2182B"]

risk_cmap = ListedColormap(risk_colors)
risk_cmap.set_bad("white")

risk_norm = BoundaryNorm(
    [0.5, 1.5, 2.5, 3.5], risk_cmap.N
)

# Mask excluded pixels

risk_display = np.ma.masked_equal(risk_array, 0)

# Define geographical extent

ext = reference_raster.extent

fig, ax = plt.subplots(figsize=(10, 12))

ax.imshow(
    risk_display,
    cmap=risk_cmap,
    norm=risk_norm,
    extent=[ext.XMin, ext.XMax, ext.YMin, ext.YMax],
    interpolation="nearest"
)

# Add title and coordinate labels

ax.set_title(
    "Potential Surface Heat Risk in Chicago\nJuly 30, 2026",
    fontsize=16
)

ax.set_xlabel("Easting (m)")
ax.set_ylabel("Northing (m)")

# Add legend

legend_items = [
    Patch(facecolor=risk_colors[0], label="Low potential risk"),
    Patch(facecolor=risk_colors[1], label="Moderate potential risk"),
    Patch(facecolor=risk_colors[2], label="High potential risk")
]

ax.legend(
    handles=legend_items,
    loc="center left",
    bbox_to_anchor=(1.02, 0.5),
    title="Heat Risk Categories"
)

# Add north arrow

ax.annotate(
    "N",
    xy=(0.94, 0.95),
    xytext=(0.94, 0.85),
    xycoords="axes fraction",
    ha="center",
    fontsize=14,
    arrowprops=dict(facecolor="black", width=4)
)

# Add 5 km scale bar

x = ext.XMin + 1500
y = ext.YMin + 1500

ax.plot([x, x + 5000], [y, y], color="black", linewidth=4)
ax.text(x + 2500, y + 500, "5 km", ha="center")

# Add data source

fig.text(
    0.5, 0.03,
    "Source: Landsat 9 Collection 2 Level 2\n"
    "Projection: WGS 1984 UTM Zone 16N\n"
    "Classification based on LST and NDVI percentiles.",
    ha="center",
    fontsize=10
)

plt.tight_layout(rect=[0, 0.08, 1, 1])

# Save final map

plt.savefig(
    os.path.join(output_folder, "Chicago_Combined_Heat_Risk_Map.png"),
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# In[37]:


# Calculate area and percentage of each heat-risk category

risk_labels = [
    "Low potential risk",
    "Moderate potential risk",
    "High potential risk"
]

pixel_area = (
    reference_raster.meanCellWidth *
    reference_raster.meanCellHeight
) / 1000000

risk_summary = []

for code, label in enumerate(risk_labels, start=1):

    count = np.sum(risk_values == code)

    area = count * pixel_area

    percentage = (count / len(risk_values)) * 100

    risk_summary.append([
        label, count, area, percentage
    ])

risk_df = pd.DataFrame(
    risk_summary,
    columns=[
        "Risk Category",
        "Pixel Count",
        "Area (km²)",
        "Percentage (%)"
    ]
)

# Save results as CSV

risk_df.to_csv(
    os.path.join(
        output_folder,
        "Chicago_Combined_Heat_Risk_Statistics.csv"
    ),
    index=False
)

risk_df.round(2)


# In[38]:


# Visualize combined potential heat-risk distribution

fig, ax = plt.subplots(figsize=(10, 6))

colors = ["#32965D", "#F4D35E", "#B2182B"]

bars = ax.bar(
    ["Low", "Moderate", "High"],
    risk_df["Percentage (%)"],
    color=colors,
    edgecolor="black"
)

# Add percentage labels
for bar in bars:
    height = bar.get_height()

    ax.text(
        bar.get_x() + bar.get_width() / 2,
        height + 1,
        f"{height:.2f}%",
        ha="center",
        fontsize=12
    )

ax.set_title(
    "Potential Surface Heat Risk Distribution in Chicago\n"
    "July 30, 2026",
    fontsize=15
)

ax.set_xlabel("Potential Heat Risk Category")
ax.set_ylabel("Percentage of Valid Land Area (%)")
ax.set_ylim(0, 70)

ax.grid(axis="y", alpha=0.25)
ax.set_axisbelow(True)

plt.tight_layout()

# Save the chart
plt.savefig(
    os.path.join(
        output_folder,
        "Chicago_Combined_Heat_Risk_Chart.png"
    ),
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# ## 6. Results and Discussion
# 
# ### 6.1 Vegetation Distribution (NDVI)
# 
# The Normalized Difference Vegetation Index (NDVI) was used to examine the spatial distribution of vegetation across Chicago. The results showed considerable variation in vegetation levels throughout the study area.
# 
# Higher NDVI values were observed in areas associated with parks, green spaces and other vegetated surfaces. Lower NDVI values were generally observed in densely developed areas, transportation corridors and locations with extensive impervious surfaces.
# 
# The vegetation distribution map showed that several southern parts of Chicago had relatively higher vegetation levels compared to some central and western areas.
# 
# These spatial differences are important because vegetation can help reduce surface temperatures through shading and evapotranspiration.
# 
# ### 6.2 Land Surface Temperature Distribution
# 
# Land Surface Temperature (LST) was calculated from the Landsat 9 thermal band to examine spatial variations in surface heating across Chicago on July 30, 2026.
# 
# The results showed that surface temperatures were not evenly distributed throughout the city. Relatively high temperatures were concentrated in several central and western areas, while cooler temperatures were observed along portions of the Lake Michigan shoreline and in areas with higher vegetation levels.
# 
# The observed temperature differences may be associated with variations in vegetation, impervious surfaces, building density and proximity to water bodies.
# 
# Built-up surfaces such as roads, rooftops and parking lots can absorb and retain solar energy, contributing to higher surface temperatures. Vegetated surfaces can provide cooling through shading and evapotranspiration.
# 
# ### 6.3 Relationship Between NDVI and Land Surface Temperature
# 
# Correlation and linear regression analyses were conducted to investigate the relationship between vegetation and land surface temperature.
# 
# The Pearson correlation coefficient was -0.4924, indicating a moderate negative relationship between NDVI and land surface temperature.
# 
# The downward trend in the regression scatter plot showed that surface temperatures generally decreased as NDVI increased.
# 
# The coefficient of determination (R²) was approximately 0.2425, indicating that about 24.25% of the variation in land surface temperature was explained by NDVI in the simple linear regression model.
# 
# This suggests that vegetation is an important factor associated with surface temperature variation. However, vegetation alone does not explain all the observed temperature differences.
# 
# Other factors, including building materials, impervious surface coverage, urban development patterns and proximity to Lake Michigan, may also influence surface temperatures.
# 
# The observed relationship does not establish causation, but it highlights the potential importance of vegetation in urban heat mitigation.
# 
# ### 6.4 Surface Temperature Classification
# 
# Land surface temperatures were classified into five categories to better understand the spatial distribution of relatively cool and hot surfaces across Chicago.
# 
# | Temperature Class | Temperature Range | Percentage |
# |---|---|---:|
# | Very Cool | Below 32.28°C | 7.82% |
# | Cool | 32.28–35.85°C | 20.79% |
# | Moderate | 35.85–39.42°C | 38.31% |
# | Hot | 39.42–42.99°C | 29.24% |
# | Very Hot | 42.99°C and above | 3.85% |
# 
# The moderate temperature category occupied the largest proportion of the analyzed land area, accounting for 38.31%.
# 
# The hot and very hot categories together accounted for approximately 33.09% of the analyzed land area. Meanwhile, the cool and very cool categories represented approximately 28.61%.
# 
# The classified temperature map revealed concentrations of relatively hot surfaces in several central and western parts of Chicago. Cooler surfaces were more common in some vegetated areas and locations near Lake Michigan.
# 
# This classification provides a useful way of identifying areas that may require further investigation and targeted urban heat mitigation strategies.
# 
# The percentages are based on valid land pixels and exclude masked or invalid observations. Minor differences in the total percentage are due to rounding.
# 
# ### 6.5 Combined Potential Surface Heat Risk Analysis
# 
# As an additional component of the project, NDVI and land surface temperature were combined to identify locations experiencing both relatively high surface temperatures and low vegetation levels.
# 
# The 75th percentile of land surface temperature and the 25th percentile of NDVI were used to establish the classification thresholds.
# 
# The calculated thresholds were:
# 
# - High surface temperature: 40.17°C or above.
# - Low vegetation: NDVI of 0.2031 or below.
# 
# Three potential surface heat risk categories were established:
# 
# - Low potential risk: Neither condition was present.
# - Moderate potential risk: Only one condition was present.
# - High potential risk: Both conditions were present.
# 
# The results are presented below.
# 
# | Risk Category | Pixel Count | Area (km²) | Percentage |
# |---|---:|---:|---:|
# | Low potential risk | 345,773 | 311.20 | 59.75% |
# | Moderate potential risk | 176,455 | 158.81 | 30.49% |
# | High potential risk | 56,485 | 50.84 | 9.76% |
# | Total | 578,713 | 520.84 | 100.00% |
# 
# The results showed that approximately 59.75% of the analyzed land area fell within the low potential risk category, while 30.49% was classified as moderate potential risk.
# 
# Approximately 9.76%, equivalent to 50.84 km², was classified as high potential risk because these locations experienced both relatively high surface temperatures and low vegetation levels.
# 
# Together, the moderate and high potential risk categories accounted for approximately 40.25% of the analyzed land area.
# 
# The combined classification provides additional information beyond the individual NDVI and temperature maps by identifying locations where two unfavorable environmental conditions occur together.
# 
# This approach demonstrates how Python can integrate multiple raster datasets to support environmental assessment and spatial decision-making.
# 
# However, the classification represents relative surface heat conditions rather than actual human health risk.
# 
# ### 6.6 Implications for Urban Planning and Sustainability
# 
# The findings of this study have potential applications in urban planning, environmental management and sustainability.
# 
# The identification of areas with high surface temperatures and low vegetation levels could help urban planners prioritize locations for further assessment and environmental improvement.
# 
# Potential heat mitigation strategies include:
# 
# - Increasing urban tree canopy coverage.
# - Establishing additional parks and green spaces.
# - Promoting green roofs and other green infrastructure.
# - Using reflective roofing and pavement materials.
# - Protecting existing vegetation.
# - Incorporating surface heat information into urban development plans.
# 
# The results highlight the importance of considering vegetation distribution when developing strategies to reduce urban surface heating and improve environmental conditions.
# 
# ### 6.7 Advantages of the Python-Based Approach
# 
# One of the major advantages of this project was the use of Python to automate geospatial analysis.
# 
# ArcPy was used for spatial data processing and raster operations, while NumPy supported numerical calculations and raster classification.
# 
# Pandas was used to organize statistical results, and Matplotlib was used to produce maps, charts and graphical visualizations.
# 
# The Python-based workflow provided several advantages:
# 
# - Reduced repetitive manual processing.
# - Improved consistency across analytical steps.
# - Supported reproducibility of the analysis.
# - Allowed the integration of spatial and statistical methods.
# - Enabled automated generation of maps, charts and tables.
# - Provided a workflow that could be adapted to other cities and satellite acquisition dates.
# 
# The combined potential surface heat risk analysis was an additional creative component that demonstrated how multiple environmental variables could be integrated using Python.
# 
# ### 6.8 Limitations of the Study
# 
# Although the project produced useful results, several limitations should be considered.
# 
# First, the analysis was based on a single Landsat 9 satellite acquisition date. Therefore, the results represent surface conditions on July 30, 2026, rather than long-term or seasonal temperature patterns.
# 
# Second, land surface temperature measures the temperature of the Earth's surface and does not directly represent the air temperature experienced by people.
# 
# Third, NDVI measures vegetation greenness and does not directly measure tree canopy coverage, vegetation type or vegetation height.
# 
# Fourth, although the Landsat surface temperature product is distributed at a 30-meter pixel size, the original thermal observations have a coarser spatial resolution. Small-scale temperature variations may therefore not be fully captured.
# 
# Fifth, the combined potential heat-risk classification was based only on vegetation and surface temperature. Population density, socioeconomic characteristics, human exposure and other vulnerability indicators were not included.
# 
# Sixth, spatial autocorrelation among neighboring pixels may affect the interpretation of conventional statistical relationships.
# 
# Finally, the analysis was restricted to Chicago's municipal boundary. A rural reference area was not included, meaning that the study examined surface heat variation within Chicago rather than directly quantifying urban-rural heat island intensity.
# 
# Future research could incorporate multiple satellite acquisition dates, land use and land cover information, population data, air temperature measurements and surrounding rural areas to provide a more comprehensive assessment.

# ## 7. Conclusion
# 
# This project demonstrated the application of Python and geospatial analysis to investigate urban surface heat and vegetation distribution in Chicago using Landsat 9 imagery acquired on July 30, 2026.
# 
# Python libraries, including ArcPy, NumPy, Pandas and Matplotlib, were used to process satellite imagery, calculate NDVI and land surface temperature (LST), perform statistical analysis, classify surface temperatures and produce maps and charts.
# 
# The results revealed considerable spatial variation in vegetation and surface temperatures across Chicago. The correlation coefficient of -0.4924 indicated a moderate negative relationship between NDVI and land surface temperature, suggesting that areas with higher vegetation levels generally experienced lower surface temperatures.
# 
# The surface temperature classification showed that 33.09% of the valid land area fell within the hot and very hot categories.
# 
# An additional combined analysis of vegetation and surface temperature identified areas of potential surface heat risk. Approximately 9.76% (50.84 km²) of the analyzed land area was classified as high potential risk, while 30.49% was classified as moderate potential risk.
# 
# These findings demonstrate the potential importance of vegetation in reducing urban surface heating. Urban planning strategies such as tree planting, green infrastructure development and reflective construction materials could help address excessive surface heating.
# 
# One of the main achievements of this project was developing a Python-based workflow that integrates satellite image processing, spatial analysis, statistical analysis, raster classification and cartographic visualization.
# 
# However, the analysis was limited to a single satellite acquisition date. The potential heat-risk classification represents relative surface conditions rather than actual human health risk. Future studies could incorporate multiple acquisition dates, population density, socioeconomic information, land use data and air temperature measurements.
# 
# Overall, this project strengthened my understanding of Python programming for GIS and demonstrated how automated geospatial workflows can support environmental assessment, sustainable urban planning and informed decision-making.

# ## 8. Data Sources and Metadata
# 
# ### 8.1 Landsat 9 Satellite Imagery
# 
# | Metadata Item | Description |
# |---|---|
# | Data provider | United States Geological Survey (USGS) |
# | Satellite | Landsat 9 |
# | Sensor | OLI-2 and TIRS-2 |
# | Product | Landsat Collection 2 Level 2 |
# | Acquisition date | July 30, 2026 |
# | Processing date | July 31, 2026 |
# | Scene ID | LC09_L2SP_023031_20260730_20260731_02_T1 |
# | WRS Path | 023 |
# | WRS Row | 031 |
# | Pixel size | 30 meters |
# | Coordinate system | WGS 1984 UTM Zone 16N |
# | EPSG code | 32616 |
# | Data format | GeoTIFF |
# | Data source | USGS EarthExplorer |
# 
# ### 8.2 Satellite Bands and Quality Assessment Data
# 
# | Dataset | Purpose |
# |---|---|
# | SR_B4 | Red reflectance for NDVI calculation |
# | SR_B5 | Near-infrared reflectance for NDVI calculation |
# | ST_B10 | Land surface temperature calculation |
# | QA_PIXEL | Identification and exclusion of invalid observations |
# | QA_RADSAT | Radiometric saturation quality information |
# | MTL.txt | Satellite product metadata |
# 
# ### 8.3 Chicago Municipal Boundary
# 
# | Metadata Item | Description |
# |---|---|
# | Data provider | City of Chicago |
# | Dataset | Boundaries - City |
# | Data source | Chicago Data Portal |
# | Original format | GeoJSON |
# | Processed format | Shapefile |
# | Geometry type | Polygon |
# | Processing coordinate system | WGS 1984 UTM Zone 16N |
# | Purpose | Defining the study area and extracting satellite imagery within Chicago |
# 
# ### 8.4 Software and Python Libraries
# 
# - ArcGIS Pro
# - Jupyter Notebook
# - Python 3
# - ArcPy
# - NumPy
# - Pandas
# - Matplotlib
# 
# ### 8.5 Output Data
# 
# The project generated geospatial raster datasets, maps,
# statistical tables, regression plots and classified
# surface temperature and potential heat-risk maps.
# 
# The original satellite metadata file was retained
# in the project Data folder to support documentation
# and reproducibility.
# 
# Although the Landsat surface temperature product is
# distributed at a 30-meter pixel size, the original
# thermal observations have a spatial resolution of
# approximately 100 meters.

# ## 9. References
# 
# 1. United States Geological Survey (USGS).
#    Landsat 9 Collection 2 Level 2 satellite imagery.
#    https://earthexplorer.usgs.gov/
# 
# 2. United States Geological Survey (USGS).
#    Landsat Missions.
#    https://www.usgs.gov/landsat-missions
# 
# 3. City of Chicago.
#    Chicago Data Portal: Boundaries - City.
#    https://data.cityofchicago.org/
# 
# 4. Esri. ArcGIS Pro and ArcPy Documentation.
#    https://pro.arcgis.com/
# 
# 5. NumPy Documentation.
#    https://numpy.org/doc/
# 
# 6. Pandas Documentation.
#    https://pandas.pydata.org/docs/
# 
# 7. Matplotlib Documentation.
#    https://matplotlib.org/stable/
# 
# ## 10. Acknowledgements
# 
# I would like to express my appreciation to my course
# instructor, Dr. Parth Bhatt, for his guidance, support
# and valuable learning resources throughout the Python
# for GIS course. The knowledge and practical skills
# gained during the semester contributed significantly
# to the completion of this project.
# 
# I also acknowledge Michigan Technological University
# for providing access to ArcGIS Pro and other academic
# resources that supported this project.
# 
# Special thanks go to the United States Geological
# Survey (USGS) and the City of Chicago for providing
# publicly accessible geospatial datasets.
# 
# ## 11. Artificial Intelligence Disclosure
# 
# ChatGPT was used to assist with Python coding, debugging,
# data interpretation and project documentation. All analyses
# were performed in Jupyter Notebook using actual geospatial
# datasets.

# In[ ]:




