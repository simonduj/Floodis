#!/usr/bin/env python3
"""
Precipitation-Based Flood Prediction Model
Realistic flood modeling based on rainfall parameters, catchment hydrology, and drainage capacity
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
import torch
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from pathlib import Path
import json

@dataclass
class PrecipitationParameters:
    """Parameters for precipitation-based flood modeling"""
    
    # Rainfall parameters
    rainfall_intensity_mm_h: float = 20.0  # mm/hour
    storm_duration_hours: float = 6.0
    antecedent_rainfall_mm: float = 50.0  # Previous days rainfall
    
    # Catchment parameters
    catchment_area_km2: float = 150.0  # Upstream catchment area
    runoff_coefficient: float = 0.4  # 0-1, how much rain becomes runoff
    infiltration_rate_mm_h: float = 5.0  # Soil infiltration capacity
    
    # River/drainage parameters
    river_capacity_m3_s: float = 200.0  # River discharge capacity
    drainage_efficiency: float = 0.8  # Urban drainage effectiveness
    
    # Topographic parameters
    slope_factor: float = 0.05  # Average catchment slope
    soil_saturation: float = 0.3  # Initial soil moisture (0-1)
    
    # Climate scenario
    return_period_years: int = 50  # 1-in-N year event
    climate_change_factor: float = 1.2  # Future intensification

class HydrologicalFloodModel:
    """Advanced hydrological flood model based on precipitation"""
    
    def __init__(self, region: str = 'liege'):
        self.region = region
        
        # Define region-specific default parameters
        self.region_params = {
            'liege': PrecipitationParameters(
                catchment_area_km2=180.0,  # Meuse catchment
                runoff_coefficient=0.45,    # Mixed urban/rural
                river_capacity_m3_s=150.0,  # Meuse at Liège
                infiltration_rate_mm_h=4.0, # Clay soils
                drainage_efficiency=0.7,     # Older urban drainage
            ),
            'verviers': PrecipitationParameters(
                catchment_area_km2=85.0,   # Vesdre catchment  
                runoff_coefficient=0.55,   # Steeper terrain
                river_capacity_m3_s=60.0,  # Smaller river
                infiltration_rate_mm_h=3.0, # Saturated soils
                drainage_efficiency=0.6,   # Limited drainage
            ),
            'brussels': PrecipitationParameters(
                catchment_area_km2=200.0,  # Senne catchment
                runoff_coefficient=0.65,   # High urbanization
                river_capacity_m3_s=50.0,  # Canalized Senne
                infiltration_rate_mm_h=2.0, # Impermeable surfaces
                drainage_efficiency=0.85,  # Modern drainage
            )
        }
        
        print(f"🌧️  Hydrological Flood Model initialized for {region.title()}")
        
    def calculate_effective_rainfall(self, params: PrecipitationParameters, 
                                   hour: int) -> float:
        """Calculate effective rainfall accounting for infiltration and antecedent conditions"""
        
        # Base rainfall intensity (can vary by hour)
        base_intensity = params.rainfall_intensity_mm_h
        
        # Storm intensity curve (peaks in middle of storm)
        if hour <= params.storm_duration_hours:
            # Intensity varies during storm
            storm_progress = hour / params.storm_duration_hours
            intensity_multiplier = 1 + 0.5 * np.sin(storm_progress * np.pi)  # Peaks at mid-storm
            current_intensity = base_intensity * intensity_multiplier
        else:
            # Post-storm period
            current_intensity = base_intensity * 0.1  # Light residual rain
        
        # Account for antecedent rainfall (wet soils = less infiltration)
        antecedent_factor = min(1.0, params.antecedent_rainfall_mm / 100.0)
        reduced_infiltration = params.infiltration_rate_mm_h * (1 - antecedent_factor * 0.5)
        
        # Soil saturation increases over time
        cumulative_rain = hour * params.rainfall_intensity_mm_h
        saturation_increase = min(0.5, cumulative_rain / 200.0)
        current_saturation = min(1.0, params.soil_saturation + saturation_increase)
        
        # Effective rainfall = Total rain - Infiltration losses
        infiltration_loss = reduced_infiltration * (1 - current_saturation)
        effective_rainfall = max(0, current_intensity - infiltration_loss)
        
        return effective_rainfall, current_intensity, current_saturation
    
    def calculate_runoff_volume(self, effective_rainfall_mm_h: float, 
                              params: PrecipitationParameters) -> float:
        """Calculate runoff volume from effective rainfall"""
        
        # Convert rainfall to volume
        rainfall_volume_m3_h = (effective_rainfall_mm_h / 1000.0) * \
                              (params.catchment_area_km2 * 1e6)  # km2 to m2
        
        # Apply runoff coefficient
        runoff_volume_m3_h = rainfall_volume_m3_h * params.runoff_coefficient
        
        return runoff_volume_m3_h
    
    def calculate_river_level_rise(self, runoff_volume_m3_h: float,
                                 params: PrecipitationParameters,
                                 current_level: float) -> float:
        """Calculate river level rise based on discharge vs capacity"""
        
        # Convert volume to discharge rate
        discharge_m3_s = runoff_volume_m3_h / 3600.0  # per second
        
        # Account for drainage efficiency
        net_discharge = discharge_m3_s * (2.0 - params.drainage_efficiency)
        
        # If discharge exceeds river capacity, water level rises
        excess_discharge = max(0, net_discharge - params.river_capacity_m3_s)
        
        # Convert excess discharge to water level rise
        # Simplified: assume floodplain area increases level rise
        floodplain_area_m2 = params.catchment_area_km2 * 0.1 * 1e6  # 10% of catchment
        
        if excess_discharge > 0:
            # Water level rise (meters per hour)
            level_rise_m_h = (excess_discharge * 3600.0) / floodplain_area_m2
        else:
            # Water can drain, level may decrease
            drainage_rate = min(current_level * 0.1, 0.2)  # 10% drainage per hour, max 0.2m
            level_rise_m_h = -drainage_rate
        
        return level_rise_m_h, discharge_m3_s, excess_discharge
    
    def run_precipitation_flood_simulation(self, params: PrecipitationParameters,
                                         elevation_map: np.ndarray,
                                         duration_hours: int = 24) -> List[Dict]:
        """Run complete precipitation-based flood simulation"""
        
        print(f"🌧️  Running precipitation flood simulation:")
        print(f"   • Rainfall: {params.rainfall_intensity_mm_h} mm/h")
        print(f"   • Storm duration: {params.storm_duration_hours} hours")
        print(f"   • Catchment: {params.catchment_area_km2} km²")
        print(f"   • River capacity: {params.river_capacity_m3_s} m³/s")
        
        scenarios = []
        cumulative_water_level = 0.0
        
        for hour in range(duration_hours):
            # Calculate effective rainfall
            effective_rainfall, current_intensity, soil_saturation = \
                self.calculate_effective_rainfall(params, hour)
            
            # Calculate runoff
            runoff_volume = self.calculate_runoff_volume(effective_rainfall, params)
            
            # Calculate water level change
            level_rise, discharge, excess_discharge = \
                self.calculate_river_level_rise(runoff_volume, params, cumulative_water_level)
            
            # Update cumulative water level
            cumulative_water_level = max(0, cumulative_water_level + level_rise)
            
            # Create flood mask based on water level and topography
            flood_mask = self._create_flood_mask_from_water_level(
                elevation_map, cumulative_water_level, params
            )
            
            # Store scenario data
            scenario = {
                'hour': hour,
                'rainfall_intensity': current_intensity,
                'effective_rainfall': effective_rainfall,
                'runoff_volume_m3h': runoff_volume,
                'discharge_m3s': discharge,
                'excess_discharge': excess_discharge,
                'water_level_rise': level_rise,
                'cumulative_water_level': cumulative_water_level,
                'soil_saturation': soil_saturation,
                'flood_mask': flood_mask,
                'flood_area_km2': np.sum(flood_mask > 0.5) * 0.01,  # Assuming 100m pixels
            }
            
            scenarios.append(scenario)
        
        print(f"✅ Completed {duration_hours}-hour precipitation simulation")
        return scenarios
    
    def _create_flood_mask_from_water_level(self, elevation_map: np.ndarray,
                                          water_level: float,
                                          params: PrecipitationParameters) -> np.ndarray:
        """Create flood mask based on water level and topography"""
        
        # Base water level (lowest point + rise)
        base_elevation = np.min(elevation_map)
        flood_level = base_elevation + water_level
        
        # Areas below flood level
        below_flood_level = elevation_map < flood_level
        
        # Probability based on elevation difference
        elevation_diff = elevation_map - flood_level
        flood_probability = np.exp(-np.maximum(elevation_diff, 0) / 3.0)
        
        # Apply topographic constraints
        slope_effect = self._calculate_slope_effect(elevation_map)
        flood_probability *= slope_effect
        
        # Final flood mask
        flood_mask = flood_probability * below_flood_level.astype(float)
        flood_mask = np.clip(flood_mask, 0, 1)
        
        return flood_mask
    
    def _calculate_slope_effect(self, elevation_map: np.ndarray) -> np.ndarray:
        """Calculate slope effect on flooding (steeper areas drain faster)"""
        
        # Calculate slope
        gy, gx = np.gradient(elevation_map)
        slope = np.sqrt(gx**2 + gy**2)
        
        # Slope effect (flatter areas flood more easily)
        slope_effect = np.exp(-slope / 5.0)  # 5m elevation change reduces flooding
        slope_effect = np.clip(slope_effect, 0.1, 1.0)  # Minimum 10% chance even on slopes
        
        return slope_effect
    
    def create_parameter_explorer(self, elevation_map: np.ndarray):
        """Create interactive parameter explorer for precipitation scenarios"""
        
        print("🎛️  Creating precipitation parameter explorer...")
        
        # Create figure with subplots
        fig = plt.figure(figsize=(16, 12))
        
        # Main flood visualization
        ax_flood = plt.subplot2grid((3, 3), (0, 0), colspan=2, rowspan=2)
        
        # Hydrographs
        ax_hydro = plt.subplot2grid((3, 3), (0, 2))
        ax_rain = plt.subplot2grid((3, 3), (1, 2))
        
        # Parameter controls (bottom row)
        ax_controls = plt.subplot2grid((3, 3), (2, 0), colspan=3)
        ax_controls.axis('off')
        
        # Initial parameters
        initial_params = self.region_params.get(self.region, PrecipitationParameters())
        
        # Run initial simulation
        scenarios = self.run_precipitation_flood_simulation(initial_params, elevation_map, 24)
        
        # Initial plots
        im_flood = ax_flood.imshow(scenarios[0]['flood_mask'], cmap='Blues', vmin=0, vmax=1)
        ax_flood.set_title('Flood Prediction - Hour 0')
        ax_flood.axis('off')
        plt.colorbar(im_flood, ax=ax_flood, fraction=0.046)
        
        # Hydrograph
        hours = [s['hour'] for s in scenarios]
        water_levels = [s['cumulative_water_level'] for s in scenarios]
        discharges = [s['discharge_m3s'] for s in scenarios]
        
        line_level, = ax_hydro.plot(hours, water_levels, 'b-', label='Water Level (m)')
        ax_hydro.set_ylabel('Water Level (m)', color='b')
        ax_hydro.set_title('River Level')
        ax_hydro.grid(True, alpha=0.3)
        
        # Rainfall
        rain_intensities = [s['rainfall_intensity'] for s in scenarios]
        line_rain, = ax_rain.plot(hours, rain_intensities, 'g-', label='Rainfall (mm/h)')
        ax_rain.set_ylabel('Rainfall (mm/h)', color='g')
        ax_rain.set_xlabel('Hours')
        ax_rain.set_title('Rainfall Intensity')
        ax_rain.grid(True, alpha=0.3)
        
        # Create sliders
        slider_specs = [
            ('Rainfall (mm/h)', 5, 100, initial_params.rainfall_intensity_mm_h, 0.05),
            ('Storm Duration (h)', 1, 12, initial_params.storm_duration_hours, 0.1),
            ('Runoff Coeff.', 0.1, 0.9, initial_params.runoff_coefficient, 0.15),
            ('River Cap. (m³/s)', 50, 500, initial_params.river_capacity_m3_s, 0.2),
            ('Drainage Eff.', 0.3, 1.0, initial_params.drainage_efficiency, 0.25),
            ('Soil Satur.', 0.0, 1.0, initial_params.soil_saturation, 0.3),
        ]
        
        sliders = {}
        for name, min_val, max_val, init_val, y_pos in slider_specs:
            slider_ax = plt.axes([0.15, y_pos, 0.3, 0.02])
            slider = Slider(slider_ax, name, min_val, max_val, valinit=init_val)
            sliders[name] = slider
        
        # Time slider
        time_slider_ax = plt.axes([0.55, 0.25, 0.35, 0.03])
        time_slider = Slider(time_slider_ax, 'Hour', 0, 23, valinit=0, valfmt='%d')
        
        # Update function
        def update_simulation(val=None):
            # Get current parameter values
            new_params = PrecipitationParameters(
                rainfall_intensity_mm_h=sliders['Rainfall (mm/h)'].val,
                storm_duration_hours=sliders['Storm Duration (h)'].val,
                runoff_coefficient=sliders['Runoff Coeff.'].val,
                river_capacity_m3_s=sliders['River Cap. (m³/s)'].val,
                drainage_efficiency=sliders['Drainage Eff.'].val,
                soil_saturation=sliders['Soil Satur.'].val,
                catchment_area_km2=initial_params.catchment_area_km2,
                infiltration_rate_mm_h=initial_params.infiltration_rate_mm_h,
            )
            
            # Run new simulation
            new_scenarios = self.run_precipitation_flood_simulation(new_params, elevation_map, 24)
            
            # Update flood display
            hour = int(time_slider.val)
            im_flood.set_array(new_scenarios[hour]['flood_mask'])
            
            # Update hydrographs
            new_hours = [s['hour'] for s in new_scenarios]
            new_levels = [s['cumulative_water_level'] for s in new_scenarios]
            new_rain = [s['rainfall_intensity'] for s in new_scenarios]
            
            line_level.set_data(new_hours, new_levels)
            line_rain.set_data(new_hours, new_rain)
            
            # Update axis limits
            ax_hydro.relim()
            ax_hydro.autoscale_view()
            ax_rain.relim()
            ax_rain.autoscale_view()
            
            # Update title with stats
            scenario = new_scenarios[hour]
            ax_flood.set_title(f'Hour {hour}: {scenario["flood_area_km2"]:.1f} km² flooded, '
                             f'{scenario["rainfall_intensity"]:.1f} mm/h rain')
            
            fig.canvas.draw_idle()
            
            # Store scenarios for time slider
            update_simulation.scenarios = new_scenarios
        
        def update_time(val):
            if hasattr(update_simulation, 'scenarios'):
                hour = int(time_slider.val)
                scenario = update_simulation.scenarios[hour]
                im_flood.set_array(scenario['flood_mask'])
                ax_flood.set_title(f'Hour {hour}: {scenario["flood_area_km2"]:.1f} km² flooded, '
                                 f'{scenario["rainfall_intensity"]:.1f} mm/h rain')
                fig.canvas.draw_idle()
        
        # Connect sliders
        for slider in sliders.values():
            slider.on_changed(update_simulation)
        time_slider.on_changed(update_time)
        
        # Initial setup
        update_simulation.scenarios = scenarios
        
        # Add instructions
        fig.text(0.02, 0.02, 
                'Adjust precipitation parameters to see flood response • Time slider shows progression',
                fontsize=10, style='italic')
        
        plt.tight_layout()
        plt.show()

def main():
    """Demo the precipitation-based flood model"""
    
    print("🌧️  Precipitation-Based Flood Prediction Model 🌧️")
    print("=" * 60)
    
    # Create model for Liège
    model = HydrologicalFloodModel('liege')
    
    # Create simple elevation map for demo
    size = 256
    elevation = np.random.normal(100, 20, (size, size))
    
    # Add river valley
    y_center = size // 2
    for y in range(size):
        valley_effect = -30 * np.exp(-((y - y_center) / (size * 0.2))**2)
        elevation[y, :] += valley_effect
    
    elevation = np.maximum(elevation, 50)  # Minimum elevation
    
    print("\n📊 Available flood scenarios:")
    print("1. Light rain (10 mm/h)")
    print("2. Heavy rain (40 mm/h) - 2021 Belgium floods")
    print("3. Extreme rain (80 mm/h) - Climate change scenario")
    
    # Demo scenario: 2021 Belgium floods
    flood_params = PrecipitationParameters(
        rainfall_intensity_mm_h=45.0,  # Heavy rainfall like 2021
        storm_duration_hours=8.0,
        antecedent_rainfall_mm=80.0,   # Wet conditions
        catchment_area_km2=180.0,
        runoff_coefficient=0.5,
        river_capacity_m3_s=150.0,
        drainage_efficiency=0.7,
        soil_saturation=0.6,           # Saturated soils
    )
    
    print(f"\n🎯 Running 2021-style flood scenario...")
    scenarios = model.run_precipitation_flood_simulation(flood_params, elevation, 24)
    
    # Show results
    print(f"\n📈 Simulation Results:")
    peak_hour = max(scenarios, key=lambda s: s['cumulative_water_level'])
    print(f"   • Peak water level: {peak_hour['cumulative_water_level']:.2f}m at hour {peak_hour['hour']}")
    print(f"   • Max flooded area: {max(s['flood_area_km2'] for s in scenarios):.1f} km²")
    print(f"   • Peak discharge: {max(s['discharge_m3s'] for s in scenarios):.1f} m³/s")
    
    # Create interactive explorer
    model.create_parameter_explorer(elevation)

if __name__ == "__main__":
    main()