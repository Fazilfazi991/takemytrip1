import os
import re

# correct directory path
BASE_DIR = r"c:/Users/Perfect Elect/Downloads/takemytrip-main/takemytrip-main"

def process_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    original_content = content
    filename = os.path.basename(filepath)

    # 1. Update <title> in tour/package pages
    if "tour-" in filename or "package-" in filename:
        # Regex to capture title content before " - Take My Trip" or just the whole title
        # Avoid double prefixing
        def title_replacement(match):
            text = match.group(1)
            if "Take My Trip" in text and text.strip().startswith("Take My Trip"):
                return match.group(0) # Already present
            return f"<title>Take My Trip {text}</title>"
        
        content = re.sub(r"<title>(.*?)</title>", title_replacement, content)

        # 2. Update <h1> in tour/package pages
        # Check if h1 looks like a package name (not "Our Tour Packages" or generic)
        def h1_replacement(match):
            text = match.group(1)
            # Exclude known generic headers
            generics = ["Our Tour Packages", "City Tours", "Can't Find What You're Looking For?", "Privacy Policy", "Terms & Conditions", "Contact Us", "Dubai", "About Us"]
            if any(g.lower() in text.lower() for g in generics) and text.strip() in generics: # strict match for generics to avoid false positives?
                 # "City Tours" is a category but also a package name "Dubai City Tour". 
                 # In tour-city-tours.html, h1 is "City Tours". User said "add take my trip in front of all thepckage names".
                 # "City Tours" page lists packages. So "Take My Trip City Tours" is arguably correct if it's treated as a product category.
                 # Let's apply it generally but skip obvious UI text.
                 pass
            
            if "Take My Trip" in text:
                return match.group(0)
            
            # Simple heuristic: if it's a tour page, H1 is likely the package name
            return f"<h1>Take My Trip {text}</h1>"

        # Apply to H1 specifically on tour/package pages
        content = re.sub(r"<h1>(.*?)</h1>", h1_replacement, content)
        
        # Also Update specific class-based titles if they exist in these pages (e.g. cross-sells)
        # See step 3

    # 3. Update .card-title, .hero-card-title, .experience-name, .package-title across ALL files
    # These are usually package names in lists/grids
    
    classes_to_update = ["card-title", "hero-card-title", "experience-name"]
    
    for cls in classes_to_update:
        pattern = f'class="{cls}">(.*?)<'
        def class_replacement(match):
            text = match.group(1)
            if "Take My Trip" in text:
                return match.group(0)
            return f'class="{cls}">Take My Trip {text}<'
        
        content = re.sub(pattern, class_replacement, content)

    # 4. Special cases or missed patterns?
    # In package-dubai-city-tour.html, h1 has style: <h1 style="...">Dubai City Tour</h1>
    # My regex above r"<h1>(.*?)</h1>" won't match attributes.
    # Need robust regex for tags with attributes.
    
    def tag_with_attrs_replacement(tag, match):
        attrs = match.group(1)
        text = match.group(2)
        if "Take My Trip" in text:
            return match.group(0)
        # Skip if text is empty or just whitespace
        if not text.strip():
            return match.group(0)
        
        # Filter generics again just in case
        generics = ["Overview", "Tour Highlights", "What's Included?", "Important Information", "Tour Gallery", "Can't Find What You're Looking For?", "Need a Custom Tour?", "Our Story", "Why choose us?", "Explore Our Experiences", "Start Your Journey", "Contact Us", "Quick Links", "Popular Tours"]
        if text.strip() in generics:
            return match.group(0)

        return f"<{tag}{attrs}>Take My Trip {text}</{tag}>"

    # H1 with attributes
    if "tour-" in filename or "package-" in filename:
         content = re.sub(r"<h1(.*?)>(.*?)</h1>", lambda m: tag_with_attrs_replacement("h1", m), content, flags=re.DOTALL)

    if content != original_content:
        print(f"Updating {filename}...")
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
    else:
        print(f"No changes for {filename}")

def main():
    print("Starting update process...")
    processed_count = 0
    for root, dirs, files in os.walk(BASE_DIR):
        for file in files:
            if file.endswith(".html"):
                process_file(os.path.join(root, file))
                processed_count += 1
    print(f"Processed {processed_count} files.")

if __name__ == "__main__":
    main()
