"""
Elegant Hong Kong Rainfall Radar Visualization

Optimized version with:
- Shorter animation duration with fewer frames per season
- Smoother color morphing and shape interpolation
- Muted, elegant color palette
- Gentle easing functions for natural transitions
- Cleaner, more refined presentation
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import pandas as pd
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import warnings
warnings.filterwarnings('ignore')

def create_hong_kong_sample_data() -> pd.DataFrame:
    """Create realistic Hong Kong rainfall sample data with seasonal patterns."""
    
    print("🌧️ Generating Hong Kong rainfall sample data...")
    
    dates = pd.date_range('2024-01-01', '2024-12-31', freq='D')
    rainfall_data = []
    seasons = []
    
    for date in dates:
        month = date.month
        
        # Seasonal classification
        if month in [3, 4, 5]:
            season = 'Spring'
            base_prob = 0.25
            base_amount = 8.0
        elif month in [6, 7, 8, 9]:
            season = 'Summer'
            base_prob = 0.45
            base_amount = 25.0
        elif month in [10, 11]:
            season = 'Autumn'
            base_prob = 0.30
            base_amount = 12.0
        else:
            season = 'Winter'
            base_prob = 0.15
            base_amount = 3.0
        
        # Generate rainfall with realistic patterns
        if np.random.random() < base_prob:
            amount = base_amount * (0.3 + np.random.exponential(0.7))
            
            # Extreme weather events
            if season == 'Summer' and np.random.random() < 0.03:
                amount *= np.random.uniform(4, 8)  # Typhoon
            elif np.random.random() < 0.02:
                amount *= np.random.uniform(2, 4)  # Heavy storm
                
            rainfall_data.append(min(amount, 250))
        else:
            rainfall_data.append(0.0)
        
        seasons.append(season)
    
    df = pd.DataFrame({
        'date': dates,
        'rainfall_mm': rainfall_data,
        'season': seasons
    })
    
    print(f"✅ Generated {len(df)} days of data, {df['rainfall_mm'].sum():.1f}mm total rainfall")
    return df

class ElegantRadarVisualizer:
    """Elegant, optimized radar visualizer with muted colors and smooth transitions."""
    
    def __init__(self):
        # Muted, elegant color palette
        self.season_colors = {
            'Spring': {
                'primary': '#8FBC8F',    # Muted green
                'accent': '#7FB069',     # Soft green
                'glow': '#A8D8A8',      # Very light green
                'background': '#F8FFF8'  # Subtle background
            },
            'Summer': {
                'primary': '#4682B4',    # Muted blue
                'accent': '#5B9BD5',     # Soft blue
                'glow': '#87CEEB',       # Light blue
                'background': '#F0F8FF'  # Light blue background
            },
            'Autumn': {
                'primary': '#D2B48C',    # Muted orange/tan
                'accent': '#DAA520',     # Soft gold
                'glow': '#F0E68C',       # Light khaki
                'background': '#FFF8DC'  # Cornsilk background
            },
            'Winter': {
                'primary': '#C0C0C0',    # Soft silver
                'accent': '#B0B0B0',     # Medium gray
                'glow': '#E0E0E0',       # Light gray
                'background': '#F5F5F5'  # Very light gray
            }
        }
        
        # Animation parameters - optimized for shorter duration
        self.frames_per_season = 10      # Reduced from default
        self.transition_frames = 5       # Quick transitions
        self.total_seasons = 4
        self.pulsation_frequency = 0.3   # Gentler pulsation
        
        # Visual parameters
        self.max_radius = 0.9            # Slightly smaller for elegance
        self.glow_intensity = 0.2        # Reduced for subtlety
        self.animation_time = 0.0
    
    def ease_in_out_cubic(self, t: float) -> float:
        """Smooth cubic easing function for natural transitions."""
        if t < 0.5:
            return 4 * t * t * t
        else:
            return 1 - pow(-2 * t + 2, 3) / 2
    
    def interpolate_color(self, color1: str, color2: str, progress: float) -> str:
        """Smoothly interpolate between two hex colors."""
        # Convert hex to RGB
        def hex_to_rgb(hex_color):
            hex_color = hex_color.lstrip('#')
            return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        
        # Convert RGB to hex
        def rgb_to_hex(rgb):
            return '#{:02x}{:02x}{:02x}'.format(int(rgb[0]), int(rgb[1]), int(rgb[2]))
        
        rgb1 = hex_to_rgb(color1)
        rgb2 = hex_to_rgb(color2)
        
        # Smooth interpolation
        eased_progress = self.ease_in_out_cubic(progress)
        interpolated_rgb = tuple(
            rgb1[i] + (rgb2[i] - rgb1[i]) * eased_progress
            for i in range(3)
        )
        
        return rgb_to_hex(interpolated_rgb)
    
    def prepare_data(self, df: pd.DataFrame) -> Dict:
        """Prepare seasonal data for visualization."""
        
        seasonal_data = {}
        
        for season in ['Spring', 'Summer', 'Autumn', 'Winter']:
            season_df = df[df['season'] == season]
            
            if len(season_df) == 0:
                seasonal_data[season] = {
                    'total_precipitation': 0,
                    'rainy_days': 0,
                    'avg_intensity': 0,
                    'max_daily': 0
                }
                continue
            
            total_precip = season_df['rainfall_mm'].sum()
            rainy_days = (season_df['rainfall_mm'] > 0.1).sum()
            avg_intensity = season_df[season_df['rainfall_mm'] > 0.1]['rainfall_mm'].mean()
            if pd.isna(avg_intensity):
                avg_intensity = 0
            max_daily = season_df['rainfall_mm'].max()
            
            seasonal_data[season] = {
                'total_precipitation': total_precip,
                'rainy_days': rainy_days,
                'avg_intensity': avg_intensity,
                'max_daily': max_daily
            }
        
        # Normalize for visualization
        max_precip = max([data['total_precipitation'] for data in seasonal_data.values()] + [1])
        max_rainy = max([data['rainy_days'] for data in seasonal_data.values()] + [1])
        max_intensity = max([data['avg_intensity'] for data in seasonal_data.values()] + [1])
        
        for season, data in seasonal_data.items():
            # More conservative scaling for elegance
            data['norm_radius'] = 0.2 + (data['total_precipitation'] / max_precip) * 0.6
            data['complexity'] = max(8, min(16, 8 + int((data['rainy_days'] / max_rainy) * 8)))
            data['pulsation'] = 0.05 + (data['avg_intensity'] / max_intensity) * 0.15  # Very gentle
            
            # Generate smooth radar points
            num_points = data['complexity']
            angles = np.linspace(0, 2 * np.pi, num_points, endpoint=False)
            
            base_radius = data['norm_radius']
            radii = []
            for i, angle in enumerate(angles):
                # Gentler variation for smoother appearance
                variation = 0.05 * base_radius * np.sin(2 * angle + i * 0.3)
                radius = base_radius + variation
                radii.append(max(0.1, radius))
            
            data['angles'] = angles
            data['radii'] = radii
        
        return seasonal_data
    
    def create_elegant_radar(self, ax, season: str, seasonal_data: Dict, 
                            animation_progress: float = 0.0, transition_data=None):
        """Create an elegant radar chart directly on the axis."""
        
        data = seasonal_data[season]
        colors = self.season_colors[season]
        
        # Gentle pulsation
        pulsation = 1.0 + data['pulsation'] * np.sin(2 * np.pi * self.pulsation_frequency * self.animation_time)
        
        # Use transition data if provided (for smooth season changes)
        if transition_data:
            angles = transition_data['angles']
            radii = np.array(transition_data['radii']) * pulsation
            colors = transition_data['colors']
        else:
            angles = data['angles']
            radii = np.array(data['radii']) * pulsation
        
        # Subtle glow effect
        for glow_level in range(2, 0, -1):  # Reduced layers for cleaner look
            glow_alpha = self.glow_intensity * (glow_level / 2) * 0.4
            glow_radii = radii * (1 + glow_level * 0.02)
            
            glow_poly = plt.Polygon(
                [(angles[i], glow_radii[i]) for i in range(len(angles))],
                closed=True, alpha=glow_alpha,
                facecolor=colors['glow'], edgecolor='none'
            )
            ax.add_patch(glow_poly)
        
        # Main elegant polygon
        main_alpha = 0.7  # Consistent, elegant transparency
        main_poly = plt.Polygon(
            [(angles[i], radii[i]) for i in range(len(angles))],
            closed=True, alpha=main_alpha,
            facecolor=colors['primary'],
            edgecolor=colors['accent'], linewidth=1.5
        )
        ax.add_patch(main_poly)
        
        # Subtle radar spokes
        for i, (angle, radius) in enumerate(zip(angles, radii)):
            if i % 2 == 0:  # Show only every other spoke for cleaner look
                ax.plot([angle, angle], [0, radius],
                       color=colors['accent'], alpha=0.3, linewidth=1)
        
        # Elegant center point
        ax.scatter([0], [0], c=colors['primary'], s=40, alpha=0.8, zorder=10)
    
    def create_transition_data(self, from_season: str, to_season: str, 
                              seasonal_data: Dict, progress: float) -> Dict:
        """Create smooth transition between seasons."""
        
        from_data = seasonal_data[from_season]
        to_data = seasonal_data[to_season]
        from_colors = self.season_colors[from_season]
        to_colors = self.season_colors[to_season]
        
        # Smooth easing
        eased_progress = self.ease_in_out_cubic(progress)
        
        # Interpolate shapes
        from_angles = from_data['angles']
        to_angles = to_data['angles']
        from_radii = np.array(from_data['radii'])
        to_radii = np.array(to_data['radii'])
        
        # Handle different complexities by resampling
        if len(from_radii) != len(to_radii):
            common_points = max(len(from_radii), len(to_radii))
            common_angles = np.linspace(0, 2 * np.pi, common_points, endpoint=False)
            
            from_radii_interp = np.interp(common_angles, from_angles, from_radii)
            to_radii_interp = np.interp(common_angles, to_angles, to_radii)
            
            interpolated_angles = common_angles
            interpolated_radii = from_radii_interp * (1 - eased_progress) + to_radii_interp * eased_progress
        else:
            interpolated_angles = from_angles
            interpolated_radii = from_radii * (1 - eased_progress) + to_radii * eased_progress
        
        # Interpolate colors
        interpolated_colors = {
            'primary': self.interpolate_color(from_colors['primary'], to_colors['primary'], progress),
            'accent': self.interpolate_color(from_colors['accent'], to_colors['accent'], progress),
            'glow': self.interpolate_color(from_colors['glow'], to_colors['glow'], progress)
        }
        
        return {
            'angles': interpolated_angles,
            'radii': interpolated_radii,
            'colors': interpolated_colors
        }
    
    def create_elegant_animation(self, seasonal_data: Dict, save_path: Optional[str] = None):
        """Create elegant, optimized animation."""
        
        print("🎬 Creating elegant radar animation...")
        
        # Setup figure with elegant styling
        fig = plt.figure(figsize=(10, 8), facecolor='#F8F8F8')
        fig.suptitle('Hong Kong Seasonal Rainfall Patterns', 
                    fontsize=16, color='#2F2F2F', fontweight='normal', y=0.92)
        
        ax = fig.add_subplot(111, projection='polar')
        ax.set_ylim(0, self.max_radius)
        ax.set_theta_zero_location('N')
        ax.set_theta_direction(-1)
        ax.set_facecolor('#FAFAFA')
        ax.grid(True, alpha=0.2, color='#888888', linewidth=0.5)
        ax.set_xticklabels([])
        ax.set_yticklabels([])
        
        # Calculate total frames
        total_frames = (self.frames_per_season + self.transition_frames) * self.total_seasons
        
        seasons = ['Spring', 'Summer', 'Autumn', 'Winter']
        
        def animate(frame):
            ax.clear()
            ax.set_ylim(0, self.max_radius)
            ax.set_theta_zero_location('N')
            ax.set_theta_direction(-1)
            ax.set_facecolor('#FAFAFA')
            ax.grid(True, alpha=0.2, color='#888888', linewidth=0.5)
            ax.set_xticklabels([])
            ax.set_yticklabels([])
            
            # Update animation time
            self.animation_time = frame * 0.1
            
            # Calculate current season and phase
            frames_per_cycle = self.frames_per_season + self.transition_frames
            current_cycle = frame // frames_per_cycle
            frame_in_cycle = frame % frames_per_cycle
            
            current_season_idx = current_cycle % self.total_seasons
            current_season = seasons[current_season_idx]
            next_season = seasons[(current_season_idx + 1) % self.total_seasons]
            
            # Determine if we're in display or transition phase
            if frame_in_cycle < self.frames_per_season:
                # Stable display phase
                data = seasonal_data[current_season]
                colors = self.season_colors[current_season]
                
                # Create radar directly on axis
                self.create_elegant_radar(ax, current_season, seasonal_data, 
                                         frame_in_cycle / self.frames_per_season)
                
                # Season info with elegant styling
                info_text = f"{current_season}\n{data['total_precipitation']:.0f}mm"
                fig.text(0.02, 0.88, info_text, fontsize=12, color='#2F2F2F',
                        bbox=dict(boxstyle="round,pad=0.4", 
                                facecolor=colors['primary'], alpha=0.6,
                                edgecolor='none'))
            else:
                # Transition phase
                transition_frame = frame_in_cycle - self.frames_per_season
                transition_progress = transition_frame / self.transition_frames
                
                # Create smooth transition
                transition_data = self.create_transition_data(
                    current_season, next_season, seasonal_data, transition_progress)
                
                self.create_elegant_radar(ax, current_season, seasonal_data, 0, transition_data)
            
            # Add month labels with elegant styling
            months = ['J', 'F', 'M', 'A', 'M', 'J', 'J', 'A', 'S', 'O', 'N', 'D']
            month_angles = np.linspace(0, 2 * np.pi, 12, endpoint=False)
            for angle, month in zip(month_angles, months):
                ax.text(angle, self.max_radius * 1.1, month, ha='center', va='center',
                       color='#666666', fontsize=8, alpha=0.7)
            
            return []
        
        # Create animation with optimized settings
        interval = 150  # Slower frame rate for elegance (6.67 FPS)
        anim = animation.FuncAnimation(
            fig, animate, frames=total_frames,
            interval=interval, blit=False, repeat=True
        )
        
        # Save if requested
        if save_path:
            print(f"💾 Saving elegant animation to {save_path}...")
            try:
                if save_path.endswith('.gif'):
                    anim.save(save_path, writer='pillow', fps=6, dpi=100)
                elif save_path.endswith('.mp4'):
                    anim.save(save_path, writer='ffmpeg', fps=6, dpi=100)
                print("✅ Animation saved successfully")
            except Exception as e:
                print(f"⚠️ Could not save animation: {e}")
        
        print("✅ Elegant radar animation created")
        return anim, fig
    
    def create_static_overview(self, seasonal_data: Dict, save_path: Optional[str] = None):
        """Create elegant static overview."""
        
        fig, axes = plt.subplots(2, 2, figsize=(12, 10), 
                                subplot_kw=dict(projection='polar'),
                                facecolor='#F8F8F8')
        fig.suptitle('Hong Kong Seasonal Rainfall Overview', 
                    fontsize=16, color='#2F2F2F', fontweight='normal', y=0.95)
        
        seasons = ['Spring', 'Summer', 'Autumn', 'Winter']
        
        for season, ax in zip(seasons, axes.flat):
            data = seasonal_data[season]
            colors = self.season_colors[season]
            
            # Setup elegant axis
            ax.set_ylim(0, self.max_radius)
            ax.set_theta_zero_location('N')
            ax.set_theta_direction(-1)
            ax.set_facecolor('#FAFAFA')
            ax.grid(True, alpha=0.2, color='#888888', linewidth=0.5)
            ax.set_xticklabels([])
            ax.set_yticklabels([])
            
            # Elegant title
            title = f"{season}\n{data['total_precipitation']:.0f}mm"
            ax.set_title(title, color='#2F2F2F', fontweight='normal', pad=20, fontsize=11)
            
            # Create radar
            angles = data['angles']
            radii = data['radii']
            
            # Subtle glow
            for glow_level in range(2, 0, -1):
                glow_alpha = 0.1 * (glow_level / 2)
                glow_radii = np.array(radii) * (1 + glow_level * 0.02)
                
                glow_poly = plt.Polygon(
                    [(angles[i], glow_radii[i]) for i in range(len(angles))],
                    closed=True, alpha=glow_alpha,
                    facecolor=colors['glow'], edgecolor='none'
                )
                ax.add_patch(glow_poly)
            
            # Main elegant polygon
            main_poly = plt.Polygon(
                [(angles[i], radii[i]) for i in range(len(angles))],
                closed=True, alpha=0.7,
                facecolor=colors['primary'],
                edgecolor=colors['accent'], linewidth=1.5
            )
            ax.add_patch(main_poly)
            
            # Subtle spokes
            for i, (angle, radius) in enumerate(zip(angles, radii)):
                if i % 2 == 0:
                    ax.plot([angle, angle], [0, radius],
                           color=colors['accent'], alpha=0.3, linewidth=1)
            
            # Center point
            ax.scatter([0], [0], c=colors['primary'], s=40, alpha=0.8, zorder=10)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight', facecolor='#F8F8F8')
            print(f"✅ Static overview saved to {save_path}")
        
        return fig

def run_elegant_demo():
    """Run the elegant radar visualization demo."""
    
    print("🎨 Elegant Hong Kong Rainfall Radar Visualization")
    print("=" * 50)
    
    # Generate sample data
    df = create_hong_kong_sample_data()
    
    # Display summary
    print("\n📊 Seasonal Summary:")
    for season in ['Spring', 'Summer', 'Autumn', 'Winter']:
        season_data = df[df['season'] == season]
        if len(season_data) > 0:
            total = season_data['rainfall_mm'].sum()
            days = (season_data['rainfall_mm'] > 0.1).sum()
            avg = season_data[season_data['rainfall_mm'] > 0.1]['rainfall_mm'].mean()
            if pd.isna(avg):
                avg = 0
            print(f"   {season:>7}: {total:>6.0f}mm, {days:>2} rainy days, {avg:>5.1f}mm avg")
    
    # Create visualizer
    visualizer = ElegantRadarVisualizer()
    seasonal_data = visualizer.prepare_data(df)
    
    print("\n🎬 Creating elegant visualizations...")
    print("⏱️  Optimized settings:")
    print(f"   • {visualizer.frames_per_season} frames per season (stable display)")
    print(f"   • {visualizer.transition_frames} frames for transitions")
    print(f"   • Total animation: ~{(visualizer.frames_per_season + visualizer.transition_frames) * 4 * 0.15:.1f} seconds")
    print("   • Muted color palette for elegance")
    print("   • Smooth cubic easing transitions")
    
    # Create visualizations
    try:
        # Static overview first
        static_fig = visualizer.create_static_overview(seasonal_data)
        
        # Animated version
        anim, anim_fig = visualizer.create_elegant_animation(
            seasonal_data, 
            save_path='visualizations/elegant_radar_animation.gif'
        )
        
        print("\n✅ Elegant visualizations created!")
        print("\n🎯 Optimization Features:")
        print("   🔹 Reduced animation frames for shorter duration")
        print("   🔹 Smoother color morphing with cubic easing")
        print("   🔹 Muted color palette for sophisticated look")
        print("   🔹 Simplified effects for cleaner presentation")
        print("   🔹 Gentle pulsation and subtle glow effects")
        print("   🔹 Natural seasonal transitions")
        
        print("\n⏯️  Showing elegant visualizations...")
        
        # Show static first
        plt.figure(static_fig.number)
        plt.show(block=False)
        
        # Then animation
        plt.figure(anim_fig.number)
        plt.show()
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("   Showing static overview only...")
        static_fig = visualizer.create_static_overview(seasonal_data)
        plt.show()

if __name__ == "__main__":
    try:
        run_elegant_demo()
        print("\n✨ Elegant demo completed!")
        
    except KeyboardInterrupt:
        print("\n\n⏹️  Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo error: {e}")
        print("\n🔧 Troubleshooting:")
        print("   • Ensure matplotlib is installed")
        print("   • Check Python environment")