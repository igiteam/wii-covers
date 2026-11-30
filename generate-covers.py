#!/usr/bin/env python3
"""
Wii Games Grid Generator
Creates an Xemu-style grid website from your Wii games JSON
Shows title as text overlay when image fails to load
"""

import json
import os

# Configuration
JSON_FILE = "wiigames.json"
OUTPUT_HTML = "index.html"
PLACEHOLDER_IMAGE = "https://raw.githubusercontent.com/igiteam/wii-covers/main/covers/wii-cover-default.png"
RAW_BASE_URL = "https://raw.githubusercontent.com/igiteam/wii-covers/main/covers"


def load_games_data():
    """Load games from JSON file and remove duplicates by TITLE"""
    if not os.path.exists(JSON_FILE):
        print(f"❌ Error: {JSON_FILE} not found!")
        print("Please run the cover downloader first to generate the JSON file.")
        return None

    with open(JSON_FILE, "r", encoding="utf-8") as f:
        games = json.load(f)

    # Debug: Check for Call of Duty
    cod_games = [g for g in games if "call of duty" in str(g.get("title", "")).lower()]
    if cod_games:
        print(f"🔍 Found {len(cod_games)} Call of Duty games in JSON:")
        for g in cod_games:
            print(f"   - {g.get('title', '')}")

    # Remove duplicates by TITLE (keep first occurrence)
    seen_titles = set()
    unique_games = []
    for game in games:
        title = str(game.get("title", "")).lower().strip()
        if title and title not in seen_titles:
            seen_titles.add(title)
            unique_games.append(game)

    if len(unique_games) < len(games):
        print(f"✅ Removed {len(games) - len(unique_games)} duplicates by title")

    print(f"✅ Loaded {len(unique_games)} unique games from {JSON_FILE}")

    # Debug: Check if Call of Duty survived deduplication
    cod_unique = [g for g in unique_games if "call of duty" in str(g.get("title", "")).lower()]
    if cod_unique:
        print(f"🔍 After deduplication: {len(cod_unique)} Call of Duty games")
        for g in cod_unique:
            print(f"   - {g.get('title', '')}")

    return unique_games


def generate_html(games):
    """Generate the grid website HTML"""

    games.sort(key=lambda x: str(x.get("title", "")).lower())

    total_games = len(games)
    safe_placeholder = PLACEHOLDER_IMAGE.replace('"', "&quot;")

    html = f"""<!DOCTYPE html>
<html lang="en">

<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Wii Games Collection</title>

  <link rel="icon" href="https://raw.githubusercontent.com/igiteam/wii-covers/refs/heads/main/dolphin-wii_-icon.png" type="image/png">
  <link rel="apple-touch-icon" href="https://raw.githubusercontent.com/igiteam/wii-covers/refs/heads/main/dolphin-wii_-icon.png" sizes="180x180">
  <link rel="icon" type="image/png" href="https://raw.githubusercontent.com/igiteam/wii-covers/refs/heads/main/dolphin-wii_-icon.png" sizes="192x192">
  <link rel="icon" type="image/png" href="https://raw.githubusercontent.com/igiteam/wii-covers/refs/heads/main/dolphin-wii_-icon.png" sizes="512x512">
  <meta itemprop="name" content="Wii Games Collection">
  <meta property="og:title" content="Wii Games Collection">
  <meta property="og:url" content="">
  <meta property="og:type" content="website">
  <meta name="twitter:title" content="Wii Games Collection">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="apple-touch-icon" href="https://raw.githubusercontent.com/igiteam/wii-covers/refs/heads/main/dolphin-wii_-icon.png" sizes="180x180">

  <style>
    body {{
      background-color: #1a1a1a;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
      margin: 4px 20px;
      padding: 0;
    }}

    #results {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
      gap: 10px;
      max-width: 1400px;
      margin: 0 auto;
      background-color: #1a1a1a;
      margin-top: 4px;
      z-index: 1000;
    }}

    .title-card-link {{
      display: block;
      text-decoration: none;
      color: inherit;
      min-width: 0;
    }}

    .title-card {{
      background: #2a2a2a;
      border-radius: 8px;
      overflow: hidden;
      transition: transform 0.2s;
    }}

    .title-card:hover {{
      transform: scale(1.05);
      z-index: 10;
    }}

    .title-card-container {{
      width: 100%;
      position: relative;
    }}

    .title-card-image-container {{
      width: 100%;
      aspect-ratio: 3/4;
      overflow: hidden;
      position: relative;
      background-color: #1a1a1a;
    }}

    .title-card-image-container img {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      transition: opacity 0.3s;
    }}

    /* Style for when image fails to load */
    .title-card-image-container img.error {{
      opacity: 0;
    }}

    .title-card-image-container .fallback-title {{
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      display: flex;
      align-items: center;
      justify-content: center;
      text-align: center;
      padding: 10px;
      box-sizing: border-box;
      background: linear-gradient(135deg, #2a2a2a 0%, #1a1a1a 100%);
      color: #888;
      font-size: 14px;
      font-weight: 500;
      word-break: break-word;
      border: 1px solid #333;
    }}

    .fill-color-Playable {{
      background-color: #42991b !important;
      color: white !important;
      font-weight: 700 !important;
    }}

    .card-body {{
      flex: 1 1 auto;
      min-height: 1px;
      padding: 0.5rem 1.25rem !important;
    }}

    .text-center {{
      text-align: center !important;
    }}

    .py-1 {{
      padding-top: 0.25rem !important;
      padding-bottom: 0.25rem !important;
    }}

    .my-0 {{
      margin-top: 0 !important;
      margin-bottom: 0 !important;
    }}

    small {{
      font-size: 80%;
    }}

    a {{
      text-decoration: none;
      color: inherit;
    }}

    /* Search container */
    #saved-search-container {{
      position: sticky;
      top: 0;
      z-index: 10000;
      background-color: #1a1a1a;
      margin-left: auto;
      margin-right: auto;
      margin: 8px 0px;
    }}

    #saved-search-input {{
      padding: 10px;
      width: calc(100% - 20px);
      border: 1px solid #555;
      border-radius: 4px;
      background: #444;
      color: white;
      flex: 1;
    }}

    .search-row {{
      display: flex;
      align-items: center;
      gap: 10px;
    }}

    .icon {{
      width: 34px;
      height: 34px;
      border-radius: 4px;
      object-fit: cover;
    }}

    #saved-search-input::placeholder {{
      color: #aaa;
    }}

    #saved-results-count {{
      color: white;
      font-size: 14px;
      text-align: center;
      margin-top: 5px;
    }}

    .hidden-game {{
      display: none !important;
    }}

    /* Disable green highlight on search */
    .title-card-link.highlight-saved,
    .highlight-saved {{
      border: none !important;
      box-shadow: none !important;
    }}
  </style>
</head>

<body>
  <div id="saved-search-container">
    <div class="search-row">
      <img src="https://raw.githubusercontent.com/igiteam/wii-covers/refs/heads/main/dolphin-wii-icon.png" class="icon" alt="Wii logo">
      <input type="text" id="saved-search-input" placeholder="Search {total_games} games... (Press '/' to focus)">
      <a href="https://github.com/igiteam/wiimote" target="_blank">
        <img class="icon" src="https://raw.githubusercontent.com/igiteam/wii-covers/refs/heads/main/wiimote-icon.png" alt="Wiimote">
      </a>
      <a href="https://igiteam.github.io/wiimagazines" target="_blank">
        <img class="icon" src="https://raw.githubusercontent.com/igiteam/wii-covers/refs/heads/main/nintendo-magazine.png" alt="Nintendo Magazine">
      </a>
    </div>
    <div id="saved-results-count"></div>
  </div>

  <div class="row" id="results">
"""

    for game in games:
        title = str(game.get("title", "")).replace('"', "&quot;")
        raw_cover = str(game.get("cover_url") or "").strip()
        raw_3d = str(game.get("3d_cover_url") or "").strip()

        if raw_cover and raw_cover != PLACEHOLDER_IMAGE:
            cover_url = raw_cover.replace('"', "&quot;")
            has_real_cover = True
        elif raw_3d and raw_3d != PLACEHOLDER_IMAGE:
            cover_url = raw_3d.replace('"', "&quot;")
            has_real_cover = True
        else:
            cover_url = safe_placeholder
            has_real_cover = False

        # If no real cover, show title overlay immediately
        title_display = "flex" if not has_real_cover else "none"

        html += f"""
        <div class="col px-1 mb-4 title-card" data-title-name="{title}" data-title-status="Play">
          <a target="_blank" rel="noopener noreferrer" href="https://github.com/igiteam/wii-covers">
            <div class="mx-auto title-card-container">
              <div class="title-card-image-container" style="position: relative;">
                <img
                  src="{cover_url}"
                  loading="lazy"
                  title="{title}"
                  data-fallback-src="{safe_placeholder}"
                  onerror="
                    if (!this.dataset.fallbackApplied) {{
                      this.dataset.fallbackApplied = '1';
                      this.classList.add('error');
                      if (this.dataset.fallbackSrc && this.src !== this.dataset.fallbackSrc) {{
                        this.src = this.dataset.fallbackSrc;
                      }}
                      const fb = this.parentNode.querySelector('.fallback-title');
                      if (fb) fb.style.display = 'flex';
                    }}
                  ">
                <div class="fallback-title" style="display: {title_display}; position: absolute; bottom: 0; left: 0; right: 0; background: linear-gradient(transparent, rgba(0,0,0,0.9)); color: white; padding: 15px 8px 8px 8px; font-size: 12px; text-align: center; font-weight: 500;">{title}</div>
              </div>
              <div class="fill-color-Playable card-body text-center py-1 my-0"><small><strong>Play</strong></small></div>
            </div>
          </a>
        </div>"""

    html += f"""
  </div>

    <script>
      const resultsContainer = document.getElementById('results');
      const searchInput = document.getElementById('saved-search-input');
      const resultsCount = document.getElementById('saved-results-count');

      // Convert title cards to links - Wii style!
      function wrapCardsWithLinks() {{
        document.querySelectorAll('.title-card').forEach(card => {{
          if (card.parentElement?.classList.contains('title-card-link')) return;

          const serial = card.getAttribute('data-serial');
          const title = card.getAttribute('data-title-name');
          const status = card.getAttribute('data-title-status');

          // Remove any existing inner link
          const existingInnerLink = card.querySelector('a');
          if (existingInnerLink) {{
            while (existingInnerLink.firstChild) {{
              card.insertBefore(existingInnerLink.firstChild, existingInnerLink);
            }}
            existingInnerLink.remove();
          }}

          let url_path = '';
          if (title) {{
            url_path = title
              .toLowerCase()
              .replace(/[^\\w\\s-]/g, '')
              .replace(/\\s+/g, '-')
              .replace(/-+/g, '-')
              .replace(/^-|-$/g, '');
          }} else if (serial) {{
            url_path = serial;
          }}

          if (url_path) {{
            const urlParams = new URLSearchParams(window.location.search);
            const targetUrl = urlParams.get('url');
            const link = document.createElement('a');

            if (targetUrl) {{
              link.href = targetUrl.replace(/\\/$/, '') + '/wii/' + url_path;
            }} else {{
              link.href = 'https://meyt.macosxjs.com/search/' + url_path + ' wii';
            }}

            link.className = 'title-card-link';
            link.rel = 'noopener noreferrer';
            link.target = '_blank';
            link.style.display = 'block';
            link.style.textDecoration = 'none';
            link.style.color = 'inherit';

            // Copy data attributes to link for search
            if (title) link.setAttribute('data-title-name', title);
            if (serial) link.setAttribute('data-serial', serial);
            if (status) link.setAttribute('data-title-status', status);

            // Wrap the card with the new link
            card.parentNode.insertBefore(link, card);
            link.appendChild(card);

            const badge = card.querySelector('.fill-color-Playable, .status-badge');
            if (badge && status) {{
              badge.classList.add('status-' + status.toLowerCase());
            }}
          }}
        }});
      }}

      wrapCardsWithLinks();

      // Save original alphabetical order of wrapped card links
      const originalLinks = Array.from(
        resultsContainer.querySelectorAll(':scope > .title-card-link')
      );

      // Keep ?search= synced with the input bar in real time
      function syncSearchParamToUrl(rawValue) {{
        try {{
          const url = new URL(window.location.href);
          const trimmed = rawValue.trim();
          if (trimmed) {{
            url.searchParams.set('search', trimmed);
          }} else {{
            url.searchParams.delete('search');
          }}
          window.history.replaceState(null, '', url.toString());
        }} catch (err) {{
          // Ignore history restrictions if opened in restricted context
        }}
      }}

      // Apply search filter, move matches to top, and optionally update URL query string
      function applySearchFilter(rawValue, updateUrl = true) {{
        const searchTerm = rawValue.toLowerCase().trim();

        if (updateUrl) {{
          syncSearchParamToUrl(rawValue);
        }}

        const matchingLinks = [];
        const remainingLinks = [];

        originalLinks.forEach(link => {{
          const card = link.querySelector('.title-card');
          const title = (
            link.getAttribute('data-title-name') ||
            card?.getAttribute('data-title-name') ||
            ''
          ).toLowerCase();

          if (searchTerm && title.includes(searchTerm)) {{
            matchingLinks.push(link);
          }} else {{
            remainingLinks.push(link);
          }}
        }});

        const orderedLinks = searchTerm
          ? [...matchingLinks, ...remainingLinks]
          : originalLinks;

        orderedLinks.forEach(link => {{
          const isMatch = matchingLinks.includes(link);
          link.classList.toggle('hidden-game', !!searchTerm && !isMatch);
          resultsContainer.appendChild(link);
        }});

        resultsCount.textContent =
          searchTerm ? `Found ${{matchingLinks.length}} game${{matchingLinks.length !== 1 ? 's' : ''}}` : '';
      }}

      function applySearchFromUrl() {{
        const params = new URLSearchParams(window.location.search);
        const initialSearch = params.get('search');
        if (initialSearch && initialSearch.trim() !== '') {{
          searchInput.value = initialSearch;
          applySearchFilter(initialSearch, false);
        }}
      }}

      applySearchFromUrl();
      if (document.readyState === 'loading') {{
        document.addEventListener('DOMContentLoaded', function() {{
          wrapCardsWithLinks();
          applySearchFromUrl();
        }});
      }}
      setTimeout(function() {{
        wrapCardsWithLinks();
        applySearchFromUrl();
      }}, 500);

      // Real-time search + URL sync
      searchInput.addEventListener('input', function (e) {{
        applySearchFilter(e.target.value, true);
      }});

      // Keyboard shortcuts: '/' focuses search, 'Escape' clears search and URL param
      document.addEventListener('keydown', function(e) {{
        if (e.key === '/' && document.activeElement !== searchInput) {{
          e.preventDefault();
          searchInput.focus();
        }}
        if (e.key === 'Escape' && document.activeElement === searchInput) {{
          searchInput.value = '';
          applySearchFilter('', true);
          searchInput.blur();
        }}
      }});
  </script>
</body>

</html>
"""

    return html


def main():
    print("🎮 Wii Games Grid Generator (Xemu Style)")
    print("=" * 50)

    games = load_games_data()
    if not games:
        return

    print("🔄 Generating grid website...")
    html_content = generate_html(games)

    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"✅ Website generated: {OUTPUT_HTML}")
    print(f"\n📊 Statistics:")
    print(f"   - Total games: {len(games)}")
    print(f"   - With 2D covers: {sum(1 for g in games if g.get('cover_url') != PLACEHOLDER_IMAGE)}")
    print(f"   - With 3D covers: {sum(1 for g in games if g.get('3d_cover_url') != PLACEHOLDER_IMAGE)}")


if __name__ == "__main__":
    main()
