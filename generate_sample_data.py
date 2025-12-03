"""
Sample Data Generator
Creates realistic AdTech/Marketing data for demo purposes
"""
import polars as pl
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import random


def generate_sample_data(
    num_days: int = 60,
    num_campaigns: int = 8,
    num_channels: int = 5,
    output_path: str = "data/sample_adtech_data.csv"
) -> str:
    """Generate realistic AdTech sample data"""
    
    # Create output directory
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    
    # Define campaigns and channels
    campaigns = [
        "Summer_Sale_2024",
        "Brand_Awareness_Q4",
        "Product_Launch_Pro",
        "Retargeting_High_Intent",
        "Loyalty_Program",
        "Holiday_Special",
        "Flash_Sale_Weekend",
        "New_Customer_Acquisition"
    ][:num_campaigns]
    
    channels = [
        "Google_Ads",
        "Facebook",
        "Instagram",
        "TikTok",
        "LinkedIn"
    ][:num_channels]
    
    devices = ["Mobile", "Desktop", "Tablet"]
    regions = ["North", "South", "East", "West", "Central"]
    
    # Generate date range
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=num_days)
    dates = [start_date + timedelta(days=i) for i in range(num_days)]
    
    # Generate data
    data = []
    
    for date in dates:
        for campaign in campaigns:
            for channel in channels:
                # Base metrics with some randomness
                # Add seasonality (weekends have different performance)
                weekday = date.weekday()
                is_weekend = weekday >= 5
                
                # Add trend (slight improvement over time)
                day_idx = (date - start_date).days
                trend_factor = 1 + (day_idx / num_days) * 0.1
                
                # Base impressions with variation
                base_imps = random.randint(50000, 200000)
                if is_weekend:
                    base_imps = int(base_imps * 1.2)  # More traffic on weekends
                base_imps = int(base_imps * trend_factor)
                
                # CTR varies by channel
                channel_ctr = {
                    "Google_Ads": 0.025,
                    "Facebook": 0.018,
                    "Instagram": 0.022,
                    "TikTok": 0.03,
                    "LinkedIn": 0.012
                }
                base_ctr = channel_ctr.get(channel, 0.02)
                ctr = base_ctr * random.uniform(0.7, 1.3)
                
                # Calculate clicks
                clicks = int(base_imps * ctr)
                
                # Spend varies by channel
                channel_cpm = {
                    "Google_Ads": 5.0,
                    "Facebook": 8.0,
                    "Instagram": 10.0,
                    "TikTok": 6.0,
                    "LinkedIn": 15.0
                }
                base_cpm = channel_cpm.get(channel, 7.0)
                cpm = base_cpm * random.uniform(0.8, 1.2)
                spend = (base_imps / 1000) * cpm
                
                # Conversion rate varies by campaign type
                if "Retargeting" in campaign:
                    conv_rate = 0.05 * random.uniform(0.8, 1.2)
                elif "Flash" in campaign or "Sale" in campaign:
                    conv_rate = 0.04 * random.uniform(0.8, 1.2)
                else:
                    conv_rate = 0.025 * random.uniform(0.8, 1.2)
                
                conversions = int(clicks * conv_rate)
                
                # Revenue per conversion varies by campaign
                if "Loyalty" in campaign:
                    avg_revenue = 150 * random.uniform(0.8, 1.2)
                elif "Product_Launch" in campaign:
                    avg_revenue = 200 * random.uniform(0.8, 1.2)
                else:
                    avg_revenue = 75 * random.uniform(0.8, 1.2)
                
                revenue = conversions * avg_revenue
                
                # Add some anomalies
                if random.random() < 0.02:  # 2% chance of anomaly
                    if random.random() < 0.5:
                        # Spike
                        clicks = int(clicks * random.uniform(2, 3))
                        conversions = int(conversions * random.uniform(1.5, 2))
                    else:
                        # Drop
                        clicks = int(clicks * random.uniform(0.2, 0.5))
                        conversions = int(conversions * random.uniform(0.3, 0.6))
                
                # Device split
                device = random.choices(
                    devices, 
                    weights=[0.55, 0.35, 0.10]
                )[0]
                
                # Region
                region = random.choice(regions)
                
                data.append({
                    'date': date,
                    'campaign': campaign,
                    'channel': channel,
                    'device': device,
                    'region': region,
                    'impressions': base_imps,
                    'clicks': clicks,
                    'spend': round(spend, 2),
                    'conversions': conversions,
                    'revenue': round(revenue, 2)
                })
    
    # Create DataFrame
    df = pl.DataFrame(data)
    
    # Save to CSV
    df.write_csv(output_path)
    
    print(f"✅ Generated sample data: {output_path}")
    print(f"   📊 Rows: {len(df)}")
    print(f"   📅 Date range: {start_date} to {end_date}")
    print(f"   🎯 Campaigns: {num_campaigns}")
    print(f"   📢 Channels: {num_channels}")
    
    # Print summary stats
    print(f"\n📈 Summary Stats:")
    print(f"   Total Impressions: {df['impressions'].sum():,}")
    print(f"   Total Clicks: {df['clicks'].sum():,}")
    print(f"   Total Spend: ${df['spend'].sum():,.2f}")
    print(f"   Total Conversions: {df['conversions'].sum():,}")
    print(f"   Total Revenue: ${df['revenue'].sum():,.2f}")
    
    return output_path


if __name__ == "__main__":
    generate_sample_data()
