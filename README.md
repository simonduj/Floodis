# 🌊 FLOODIS - Advanced Flood Prediction Dashboard

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Folium](https://img.shields.io/badge/Folium-Interactive%20Maps-orange)](https://python-visualization.github.io/folium/)
[![OpenStreetMap](https://img.shields.io/badge/Data-OpenStreetMap-red)](https://www.openstreetmap.org/)

**FLOODIS** is an advanced, interactive flood prediction system that combines real-world geographic data with physics-based hydrological modeling to create dynamic flood visualizations. Built for the Belgium region (specifically Liège), it provides real-time parameter adjustment and immediate visual feedback for flood risk assessment.

## 🎯 Key Features

- **🌧️ Interactive Parameters**: Real-time adjustment of rainfall intensity, runoff coefficient, and river capacity
- **🗺️ Real Geographic Data**: Uses OpenStreetMap data for accurate elevation and land cover mapping  
- **💧 Physics-Based Modeling**: Hydrological simulation based on precipitation, runoff, and drainage calculations
- **⏰ Temporal Progression**: Hour-by-hour flood development visualization (0-7 hours)
- **🌐 Web Dashboard**: Interactive Leaflet/Folium map with parameter controls
- **📊 Live Statistics**: Real-time flood area, water level, and risk assessment

## 📋 Quick Start

### Prerequisites

- Python 3.8 or higher
- Internet connection (for OpenStreetMap data download)

### Installation

1. **Clone the repository:**
```bash
git clone https://github.com/simonduj/Floodis.git
cd Floodis
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Run the application:**
```bash
python main.py
```

The interactive dashboard will automatically open in your default web browser! 🚀

## 🏗️ Architecture Overview

```mermaid
graph TD
    A["🌧️ User Input<br/>Parameters"] --> B["🎯 Parameter<br/>Processing"]
    B --> C["🌍 Geographic Data<br/>OpenStreetMap"]
    B --> D["💧 Hydrological<br/>Model"]
    
    C --> E["🗺️ Elevation Maps<br/>& Land Cover"]
    D --> F["⏰ Time-based<br/>Simulation"]
    
    E --> G["🔄 Flood<br/>Calculation"]
    F --> G
    
    G --> H["🎨 Visualization<br/>Generation"]
    H --> I["🌐 Interactive<br/>Web Dashboard"]
    
    style A fill:#e1f5fe
    style I fill:#c8e6c9
    style G fill:#fff3e0
    style D fill:#f3e5f5
```

## 🔄 Data Flow Pipeline

```mermaid
graph LR
    subgraph "📥 Input Parameters"
        A1["🌧️ Rainfall Intensity<br/>(mm/h)"]
        A2["🏞️ Runoff Coefficient<br/>(0.3-0.75)"]
        A3["🌊 River Capacity<br/>(m³/s)"]
        A4["⏰ Time Hour<br/>(0-7)"]
    end
    
    subgraph "🔧 Processing Pipeline"
        B1["🌍 OSM Data<br/>Download"]
        B2["🗺️ Map Generation<br/>Elevation & Land Cover"]
        B3["💧 Hydrological<br/>Simulation"]
        B4["🎨 Flood Visualization<br/>Color Mapping"]
    end
    
    subgraph "📤 Outputs"
        C1["🌐 Interactive Map<br/>Leaflet/Folium"]
        C2["📊 Statistics<br/>Area, Water Level"]
        C3["🎯 Real-time Updates<br/>Parameter Changes"]
    end
    
    A1 --> B3
    A2 --> B3
    A3 --> B3
    A4 --> B4
    
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> C1
    B3 --> C2
    C1 --> C3
    
    style A1 fill:#ffebee
    style A2 fill:#e8f5e8
    style A3 fill:#e3f2fd
    style A4 fill:#fff3e0
    style C1 fill:#c8e6c9
    style C2 fill:#f3e5f5
    style C3 fill:#fff9c4
```

## 🔧 System Components

```mermaid
classDiagram
    class FastParametersDashboard {
        +region: str
        +osm_viewer: OSMBelgiumFloodViewer
        +hydro_model: HydrologicalFloodModel
        +flood_scenarios: dict
        +create_optimized_scenarios()
        +launch_dashboard()
        +_enhance_parameter_effects()
        +_create_dramatic_flood_image()
    }
    
    class OSMBelgiumFloodViewer {
        +region: str
        +regions: dict
        +download_osm_data()
        +create_realistic_maps_from_osm()
        +query_overpass_api()
    }
    
    class HydrologicalFloodModel {
        +region: str
        +run_precipitation_flood_simulation()
        +calculate_discharge()
        +simulate_flood_progression()
    }
    
    class PrecipitationParameters {
        +rainfall_intensity_mm_h: float
        +runoff_coefficient: float
        +river_capacity_m3_s: float
        +storm_duration_hours: float
        +catchment_area_km2: float
    }
    
    FastParametersDashboard --> OSMBelgiumFloodViewer
    FastParametersDashboard --> HydrologicalFloodModel
    HydrologicalFloodModel --> PrecipitationParameters
    
    note for FastParametersDashboard "Main orchestrator that creates<br/>interactive flood dashboard"
    note for OSMBelgiumFloodViewer "Downloads real geographic data<br/>from OpenStreetMap"
    note for HydrologicalFloodModel "Physics-based flood simulation<br/>using precipitation parameters"
```

## 📊 Input Parameters

### 🌧️ Rainfall Intensity (20-100 mm/h)
- **Low (20-40 mm/h)**: Light to moderate rain, minimal flooding
- **Medium (40-70 mm/h)**: Heavy rain, moderate flood risk
- **High (70-100 mm/h)**: Extreme precipitation, high flood risk

### 🏞️ Runoff Coefficient (0.35-0.75)
- **0.35**: Rural/forested areas with high infiltration
- **0.55**: Mixed urban/rural areas  
- **0.75**: Dense urban areas with low infiltration

### 🌊 River Capacity (100-180 m³/s)
- **100 m³/s**: Low capacity, prone to overflow
- **180 m³/s**: High capacity, better flood protection

### ⏰ Time Progression (0-7 hours)
Hour-by-hour flood development showing:
- **Hour 0**: Initial conditions
- **Hours 1-3**: Water accumulation
- **Hours 4-6**: Peak flooding
- **Hour 7**: Sustained flood levels

## 🎨 Visual Effects

The dashboard uses **parameter-sensitive color mapping**:

- **🔵 Blue Intensity**: Reflects runoff coefficient (higher runoff = more intense blue)
- **🔴 Red Warning**: Indicates low river capacity (capacity < 150 m³/s)
- **⚫ Darkness**: Represents rainfall intensity (higher rainfall = darker colors)
- **📏 Flood Extent**: Shows affected area based on all parameters combined

## 📁 Project Structure

```
FLOODIS/
├── 📄 main.py                    # Main entry point
├── 📄 requirements.txt           # Python dependencies
├── 📄 README.md                  # This file
├── 📁 src/                       # Source code
│   ├── fast_parameters_dashboard.py    # Main dashboard logic
│   ├── openstreetmap_flood_viewer.py   # Geographic data handling
│   └── precipitation_flood_model.py    # Hydrological modeling
├── 📁 output/                    # Generated dashboards
│   └── fast_dashboard/           # Dashboard HTML files
└── 📁 docs/                      # Documentation
```

## 🛠️ Technical Details

### Dependencies
- **Folium**: Interactive web maps
- **NumPy**: Numerical computations
- **Pillow (PIL)**: Image processing
- **Matplotlib**: Color mapping
- **Requests**: OpenStreetMap API calls
- **SciPy**: Scientific computations

### Geographic Data Sources
- **OpenStreetMap**: Rivers, elevation, land cover
- **Overpass API**: Real-time geographic data queries
- **Coverage**: Belgium (Liège - Meuse Valley region)

### Hydrological Model
The system implements a **physics-based flood model** considering:

1. **Precipitation Input**: Rainfall intensity over time
2. **Surface Runoff**: Based on land cover and runoff coefficient  
3. **River Discharge**: Channel capacity and flow calculations
4. **Flood Propagation**: Water level rise and lateral spreading
5. **Temporal Evolution**: Hour-by-hour progression simulation

### Performance Optimizations
- **36 Pre-computed Scenarios**: Fast parameter switching
- **Smart Parameter Matching**: Interpolation between available scenarios
- **Efficient Image Encoding**: Base64 embedded flood overlays
- **Optimized Generation**: 8-hour simulations instead of 12

## 🧪 Usage Examples

### Basic Usage
```python
from src.fast_parameters_dashboard import FastParametersDashboard

# Create dashboard for Liège region
dashboard = FastParametersDashboard('liege')

# Launch interactive dashboard
dashboard.launch_dashboard()
```

### Parameter Testing Scenarios

**🌧️ Light Rain Scenario:**
- Rainfall: 20 mm/h
- Runoff: 0.35
- Capacity: 180 m³/s
- Expected: Minimal flooding, mostly contained

**⛈️ Extreme Flood Scenario:**
- Rainfall: 100 mm/h  
- Runoff: 0.75
- Capacity: 100 m³/s
- Expected: Severe widespread flooding

**🔄 Parameter Sensitivity Test:**
1. Set medium values (Rainfall: 50, Runoff: 0.55, Capacity: 180)
2. Change only runoff: 0.35 → 0.75 (observe blue intensity change)
3. Change only capacity: 180 → 100 (observe red warning color)
4. Use time slider: 0 → 7 (observe flood progression)

## 🌍 Regional Focus: Belgium (Liège)

The system is calibrated for the **Liège - Meuse Valley** region:

- **Historic Context**: Site of severe flooding in July 2021
- **Geographic Features**: Meuse River valley, mixed urban/rural terrain
- **Elevation Range**: 20-500m above sea level
- **Catchment Area**: ~180 km² analysis region
- **Climate**: Temperate oceanic climate with intense rainfall events

## 🔬 Scientific Background

### Flood Modeling Approach
FLOODIS implements a **simplified 2D flood inundation model** based on:

1. **Manning's Equation**: For flow velocity calculations
2. **Continuity Equation**: Water mass conservation
3. **DEM-based Flow Direction**: Topography-driven water routing
4. **Empirical Runoff Curves**: Land use dependent infiltration

### Model Limitations
- **Simplified Hydraulics**: Not full shallow water equations
- **Static Infrastructure**: No dynamic barriers or pumping stations
- **Uniform Rainfall**: Spatial distribution not modeled
- **No Real-time Data**: Uses synthetic but realistic scenarios

### Validation
- **Historical Calibration**: Based on 2021 Belgium flood patterns
- **Parameter Ranges**: Derived from regional hydrological studies
- **Visual Validation**: Flood extent matches expected topographic patterns

## 🤝 Contributing

We welcome contributions! Please see our contributing guidelines:

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/amazing-feature`
3. **Commit changes**: `git commit -m 'Add amazing feature'`
4. **Push to branch**: `git push origin feature/amazing-feature`
5. **Open a Pull Request**

### Development Setup
```bash
# Clone for development
git clone https://github.com/simonduj/Floodis.git
cd Floodis

# Install in development mode
pip install -e .

# Run tests (if available)
python -m pytest tests/
```

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **OpenStreetMap**: For providing free, open geographic data
- **Folium**: For excellent interactive mapping capabilities
- **Belgium Meteorological Service**: For regional climate data insights
- **2021 Flood Victims**: In memory of those affected by the devastating floods

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/simonduj/Floodis/issues)
- **Documentation**: This README and inline code comments
- **Email**: [Create an issue for support requests]

---

## 🚀 Quick Demo

1. **Run the application**: `python main.py`
2. **Adjust parameters**: Use the sliders in the web interface
3. **Observe changes**: Watch flood visualization update in real-time
4. **Test scenarios**: Try extreme combinations to see dramatic differences
5. **Time progression**: Use the hour slider to see flood development

**Expected Results:**
- **Parameter changes** should show immediate visual updates
- **Runoff coefficient** affects blue color intensity and spreading
- **River capacity** adds red warning colors when low
- **Time progression** shows dramatic flood growth over hours

---

*Built with ❤️ for flood risk assessment and water management*