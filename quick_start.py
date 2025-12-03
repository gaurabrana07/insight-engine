"""
Quick Start Script for Automated Insight Engine
Run this to generate sample data and test the pipeline
"""
import sys
import os

# Add project to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    print("\n" + "="*60)
    print("🚀 AUTOMATED INSIGHT ENGINE - Quick Start")
    print("="*60)
    
    # Step 1: Generate sample data
    print("\n📊 Step 1: Generating sample AdTech data...")
    from generate_sample_data import generate_sample_data
    data_path = generate_sample_data(num_days=60, num_campaigns=6, num_channels=4)
    
    # Step 2: Run pipeline
    print("\n⚙️ Step 2: Running insight pipeline...")
    from pipeline import InsightPipeline
    
    pipeline = InsightPipeline()
    result = pipeline.run_full_pipeline(
        data_path,
        story_type="growth",
        output_name="demo_report"
    )
    
    # Step 3: Display results
    print("\n" + "="*60)
    print("✅ REPORT GENERATED SUCCESSFULLY!")
    print("="*60)
    
    print(f"\n📁 Output Files:")
    print(f"   • PPTX: {result['output']['pptx']}")
    if result['output'].get('pdf'):
        print(f"   • PDF: {result['output']['pdf']}")
    print(f"   • Evidence: {result['output']['evidence']}")
    
    print(f"\n⏱️ Timing Breakdown:")
    for step, time_taken in result['timing'].items():
        print(f"   • {step}: {time_taken:.2f}s")
    
    print(f"\n📈 Story: {result['story']['title']}")
    print(f"   {result['story']['summary']}")
    
    print(f"\n💡 Top Insights ({len(result['insights'])} total):")
    for i, insight in enumerate(result['insights'][:5], 1):
        impact_icon = "✅" if insight['impact'] == 'positive' else "⚠️" if insight['impact'] == 'warning' else "❌"
        print(f"   {i}. {impact_icon} {insight['headline']}")
        print(f"      Confidence: {insight['confidence']}%")
        if insight.get('action'):
            print(f"      Action: {insight['action']}")
    
    print("\n" + "="*60)
    print("🎯 NEXT STEPS:")
    print("="*60)
    print("1. Open the generated PPTX file to view the presentation")
    print("2. Start the web server: python main.py")
    print("3. Open index.html in browser to use the web UI")
    print("="*60 + "\n")
    
    return result

if __name__ == "__main__":
    main()
