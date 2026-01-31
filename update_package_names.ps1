$files = Get-ChildItem -Path "c:\Users\Perfect Elect\Downloads\takemytrip-main\takemytrip-main" -Filter "*.html" -Recurse

# Define exclusions regex pattern
$genericH1s = "Our Tour Packages|Contact Us|Privacy Policy|Terms & Conditions|Blog|Start Your Journey|Explore Our Experiences|About Us|DUBAI|Take My Trip"
$genericTitles = "Take My Trip|Home|Packages|Blog|Contact|Privacy Policy|Terms|About Us" 
# "Home" might be in title? "Take My Trip Tourism - Curated..." 
# Titles usually start with "Package Name - Take My Trip..."
# So if I prepend, it becomes "Take My Trip Package Name - Take My Trip..."
# I should replace `<title>` content start if it's not generic.

foreach ($file in $files) {
    try {
        $content = Get-Content $file.FullName -Raw
        $originalContent = $content

        # 1. Update <title>
        # Match <title>Content...</title>
        # We want to prepend "Take My Trip " if it's not already there and not a generic page title.
        # But titles are messy. "Dubai City Tour - Take My Trip Tourism"
        # We want "Take My Trip Dubai City Tour - Take My Trip Tourism"
        # Exclude if starts with "Take My Trip" or is just "Take My Trip Tourism..."
        
        $content = $content -replace '<title>(?!\s*(?:Take My Trip|Home|Packages|Contact|Blog|Privacy|Terms))(\s*.*?)</title>', '<title>Take My Trip $1</title>'


        # 2. Update <h1>
        # Exclude generics
        $content = $content -replace "<h1>(?!\s*(?:$genericH1s))(\s*.*?)</h1>", '<h1>Take My Trip $1</h1>'

        # 3. Update classes
        # card-title, hero-card-title, experience-name
        $content = $content -replace 'class="card-title">(?!\s*Take My Trip)(\s*.*?)<', 'class="card-title">Take My Trip $1<'
        $content = $content -replace 'class="hero-card-title">(?!\s*Take My Trip)(\s*.*?)<', 'class="hero-card-title">Take My Trip $1<'
        $content = $content -replace 'class="experience-name">(?!\s*Take My Trip)(\s*.*?)<', 'class="experience-name">Take My Trip $1<'

        if ($content -ne $originalContent) {
            Write-Host "Updating $($file.Name)"
            Set-Content -Path $file.FullName -Value $content -Encoding UTF8
        }
    }
    catch {
        Write-Host "Error processing $($file.Name): $_"
    }
}
