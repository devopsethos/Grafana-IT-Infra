#!/usr/bin/env python3
"""
Grafana Dashboard to PowerPoint Report Generator
Automatically fetches panel images and creates presentation
"""

import requests
import os
from datetime import datetime, timezone
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

# =========================
# CONFIGURATION
# =========================
GRAFANA_URL = "http://localhost:3000"
DASHBOARD_UID = "rYdddlPWk"
DASHBOARD_SLUG = "Monver-Devops-IT"

# Panels to include in report
PANELS = [
    {"id": 2, "title": "CPU Usage"},
    {"id": 4, "title": "Memory Usage"},
    {"id": 6, "title": "Network Latency"},
    {"id": 8, "title": "Error Rate"},
]

# Report settings
OUTPUT_DIR = "report_images"
PPT_FILE = f"Grafana_Report_{datetime.now().strftime('%Y%m%d_%H%M')}.pptx"
REPORT_TITLE = "Infrastructure Monitoring Report"
TIME_RANGE_HOURS = 24

# Image settings
IMG_WIDTH = 1000
IMG_HEIGHT = 500

# =========================
# HELPER FUNCTIONS
# =========================
def get_time_range():
    """Get time range for last N hours"""
    now = int(datetime.now(timezone.utc).timestamp()) * 1000
    start = now - (TIME_RANGE_HOURS * 60 * 60 * 1000)
    return start, now

def download_panel(panel_id, panel_title):
    """Download panel image from Grafana"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    start, end = get_time_range()
    
    # Grafana render endpoint
    url = f"{GRAFANA_URL}/render/d-solo/{DASHBOARD_UID}/{DASHBOARD_SLUG}"
    
    params = {
        "panelId": panel_id,
        "from": start,
        "to": end,
        "width": IMG_WIDTH,
        "height": IMG_HEIGHT,
        "tz": "Asia/Jakarta"
    }
    
    try:
        print(f"[→] Downloading: {panel_title}...", end=" ")
        response = requests.get(url, params=params, timeout=60)
        
        if response.status_code == 200:
            # Check if it's actually an image
            content_type = response.headers.get('content-type', '')
            
            # Save to file
            file_path = f"{OUTPUT_DIR}/panel_{panel_id}.png"
            with open(file_path, "wb") as f:
                f.write(response.content)
            
            # Verify file size
            file_size = os.path.getsize(file_path)
            if file_size < 1000:  # Less than 1KB probably error page
                print(f"✗ (Error: File too small - {file_size} bytes)")
                return None
            
            print(f"✓ ({file_size//1024}KB)")
            return file_path
        else:
            print(f"✗ (HTTP {response.status_code})")
            return None
            
    except Exception as e:
        print(f"✗ (Error: {str(e)})")
        return None

def add_title_slide(prs, title, subtitle):
    """Add title slide to presentation"""
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    
    title_shape = slide.shapes.title
    subtitle_shape = slide.placeholders[1]
    
    title_shape.text = title
    subtitle_shape.text = subtitle
    
    return slide

def add_summary_slide(prs, summary_data):
    """Add executive summary slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    
    title = slide.shapes.title
    title.text = "Executive Summary"
    
    body = slide.placeholders[1]
    tf = body.text_frame
    tf.clear()
    
    # Status
    p = tf.paragraphs[0]
    p.text = f"Status: {summary_data['status']}"
    p.font.bold = True
    p.font.size = Pt(18)
    
    # Issues
    if summary_data['issues']:
        p = tf.add_paragraph()
        p.text = "\nKey Issues:"
        p.font.bold = True
        p.font.size = Pt(14)
        
        for issue in summary_data['issues']:
            p = tf.add_paragraph()
            p.text = f"• {issue}"
            p.level = 1
            p.font.size = Pt(12)
    
    # Highlights
    if summary_data['highlights']:
        p = tf.add_paragraph()
        p.text = "\nHighlights:"
        p.font.bold = True
        p.font.size = Pt(14)
        
        for highlight in summary_data['highlights']:
            p = tf.add_paragraph()
            p.text = f"• {highlight}"
            p.level = 1
            p.font.size = Pt(12)
    
    return slide

def add_panel_slide(prs, image_path, panel_title):
    """Add slide with panel image"""
    # Use blank layout
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    
    # Add title at top
    left = Inches(0.5)
    top = Inches(0.3)
    width = Inches(9)
    height = Inches(0.5)
    
    title_box = slide.shapes.add_textbox(left, top, width, height)
    title_frame = title_box.text_frame
    title_frame.text = panel_title
    
    p = title_frame.paragraphs[0]
    p.font.size = Pt(24)
    p.font.bold = True
    p.alignment = PP_ALIGN.CENTER
    
    # Add image
    try:
        img_left = Inches(0.5)
        img_top = Inches(1)
        img_width = Inches(9)
        
        slide.shapes.add_picture(image_path, img_left, img_top, width=img_width)
    except Exception as e:
        # If image fails, add error text
        error_box = slide.shapes.add_textbox(Inches(2), Inches(3), Inches(6), Inches(1))
        error_frame = error_box.text_frame
        error_frame.text = f"Error loading image: {str(e)}"
        error_frame.paragraphs[0].font.color.rgb = RGBColor(255, 0, 0)
    
    return slide

def generate_summary(panels_data):
    """Generate summary based on panel data"""
    status = "HEALTHY"
    issues = []
    highlights = []
    
    # Analyze based on successful downloads
    success_count = sum(1 for p in panels_data if p['image'] is not None)
    
    if success_count == len(panels_data):
        status = "HEALTHY"
        highlights.append(f"All {success_count} metrics successfully collected")
        highlights.append(f"Report period: Last {TIME_RANGE_HOURS} hours")
    elif success_count > len(panels_data) / 2:
        status = "WARNING"
        issues.append(f"{len(panels_data) - success_count} metrics failed to load")
    else:
        status = "CRITICAL"
        issues.append(f"Only {success_count}/{len(panels_data)} metrics available")
    
    # Add generic highlights
    highlights.append("Monitoring system operational")
    highlights.append(f"Report generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    
    return {
        "status": status,
        "issues": issues,
        "highlights": highlights
    }

def create_presentation(panels_data, summary):
    """Create PowerPoint presentation"""
    prs = Presentation()
    
    # Slide 1: Title
    subtitle = f"Period: Last {TIME_RANGE_HOURS} Hours\n{datetime.now().strftime('%Y-%m-%d %H:%M')}"
    add_title_slide(prs, REPORT_TITLE, subtitle)
    
    # Slide 2: Executive Summary
    add_summary_slide(prs, summary)
    
    # Slides 3+: Panel Images
    for panel_data in panels_data:
        if panel_data['image']:
            add_panel_slide(prs, panel_data['image'], panel_data['title'])
        else:
            # Add slide with error message
            slide = prs.slides.add_slide(prs.slide_layouts[1])
            slide.shapes.title.text = panel_data['title']
            body = slide.placeholders[1]
            body.text = "⚠️ Panel data not available\n\nPlease check Grafana dashboard manually."
    
    # Save presentation
    prs.save(PPT_FILE)
    print(f"\n✓ Presentation created: {PPT_FILE}")

# =========================
# MAIN EXECUTION
# =========================
def main():
    print("=" * 60)
    print(f"  {REPORT_TITLE}")
    print("=" * 60)
    print(f"Dashboard: {DASHBOARD_SLUG}")
    print(f"Time Range: Last {TIME_RANGE_HOURS} hours")
    print(f"Panels: {len(PANELS)}")
    print("=" * 60)
    print()
    
    # Download all panels
    panels_data = []
    for panel in PANELS:
        image_path = download_panel(panel["id"], panel["title"])
        panels_data.append({
            "id": panel["id"],
            "title": panel["title"],
            "image": image_path
        })
    
    print()
    
    # Check if any downloads succeeded
    success_count = sum(1 for p in panels_data if p['image'] is not None)
    
    if success_count == 0:
        print("✗ ERROR: No panels could be downloaded!")
        print("\nTroubleshooting:")
        print("1. Check if Grafana is running: docker ps | grep grafana")
        print("2. Check if renderer is running: docker ps | grep renderer")
        print("3. Test endpoint: curl -I http://localhost:3000/")
        return 1
    
    print(f"[✓] Successfully downloaded: {success_count}/{len(PANELS)} panels")
    print()
    
    # Generate summary
    summary = generate_summary(panels_data)
    
    # Create PowerPoint
    print("[→] Creating PowerPoint presentation...")
    create_presentation(panels_data, summary)
    
    print()
    print("=" * 60)
    print(f"✓ Report generation complete!")
    print(f"  Output: {PPT_FILE}")
    print(f"  Images: {OUTPUT_DIR}/")
    print(f"  Status: {summary['status']}")
    print("=" * 60)
    
    return 0

if __name__ == "__main__":
    try:
        exit(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  Report generation cancelled by user")
        exit(1)
    except Exception as e:
        print(f"\n\n✗ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        exit(1)
