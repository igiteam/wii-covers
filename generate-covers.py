#!/usr/bin/env python3
"""
Wii Games Grid Generator - OPTIMIZED
Uses paged/virtual scrolling so search only renders matching games
"""

import json
import os
import re

# Configuration
JSON_FILE = "wiigames.json"
OUTPUT_HTML = "index.html"
PLACEHOLDER_IMAGE = "https://raw.githubusercontent.com/igiteam/wii-covers/main/covers/wii-cover-default.png"
RAW_BASE_URL = "https://raw.githubusercontent.com/igiteam/wii-covers/main/covers"
ITEMS_PER_PAGE = 100


def load_games_data():
    """Load games from JSON file and remove duplicates by TITLE"""
    if not os.path.exists(JSON_FILE):
        print(f"❌ Error: {JSON_FILE} not found!")
        print("Please run the cover downloader first to generate the JSON file.")
        return None

    with open(JSON_FILE, "r", encoding="utf-8") as f:
        games = json.load(f)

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
    return unique_games


def slugify_title(title: str) -> str:
    slug = title.lower()
    slug = re.sub(r"[^a-z0-9\s-]", "", slug)
    slug = re.sub(r"\s+", "-", slug)
    slug = re.sub(r"-+", "-", slug)
    return slug.strip("-")


def generate_html(games):
    """Generate the grid website HTML with paged rendering & live search"""

    games.sort(key=lambda x: str(x.get("title", "")).lower())

    total_games = len(games)
    with_covers = sum(
        1
        for g in games
        if (g.get("cover_url") and g.get("cover_url") != PLACEHOLDER_IMAGE)
        or (g.get("3d_cover_url") and g.get("3d_cover_url") != PLACEHOLDER_IMAGE)
    )

    prepared_games = []
    for game in games:
        title = str(game.get("title", "")).strip()
        if not title:
            continue

        raw_cover = str(game.get("cover_url") or "").strip()
        raw_3d = str(game.get("3d_cover_url") or "").strip()

        if raw_cover and raw_cover != PLACEHOLDER_IMAGE:
            chosen_cover = raw_cover
            has_real_cover = True
        elif raw_3d and raw_3d != PLACEHOLDER_IMAGE:
            chosen_cover = raw_3d
            has_real_cover = True
        else:
            chosen_cover = PLACEHOLDER_IMAGE
            has_real_cover = False

        slug = slugify_title(title)
        prepared_games.append({
            "title": title,
            "cover_url": chosen_cover,
            "has_real_cover": has_real_cover,
            "search_url": f"https://meyt.macosxjs.com/search/{slug}%20wii",
        })

    games_json = json.dumps(prepared_games, ensure_ascii=False)
    safe_placeholder = PLACEHOLDER_IMAGE.replace('"', "&quot;")

    html = f"""<!DOCTYPE html>
<html lang="en">

<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <meta name="theme-color" content="#1a1a1a">
  <meta name="description" content="Browse and search {total_games} Wii game covers with instant filtering, zoom, and saved scroll position.">
  <title>Wii Games Collection - {total_games} Games</title>
  <link rel="icon" href="https://raw.githubusercontent.com/igiteam/wii-covers/refs/heads/main/dolphin-wii-icon.png" type="image/png">
  <link rel="apple-touch-icon" href="https://raw.githubusercontent.com/igiteam/wii-covers/refs/heads/main/dolphin-wii-icon.png" sizes="180x180">
  <link rel="icon" type="image/png" href="https://raw.githubusercontent.com/igiteam/wii-covers/refs/heads/main/dolphin-wii-icon.png" sizes="192x192">
  <link rel="icon" type="image/png" href="https://raw.githubusercontent.com/igiteam/wii-covers/refs/heads/main/dolphin-wii-icon.png" sizes="512x512">
  <meta itemprop="name" content="Wii Games Collection - {total_games} Games">
  <meta property="og:title" content="Wii Games Collection - {total_games} Games">
  <meta property="og:description" content="Browse and search {total_games} Wii game covers with instant filtering, zoom, and saved scroll position.">
  <meta property="og:image" content="https://raw.githubusercontent.com/igiteam/wii-covers/refs/heads/main/dolphin-wii-icon.png">
  <meta property="og:url" content="">
  <meta property="og:type" content="website">
  <meta name="twitter:title" content="Wii Games Collection - {total_games} Games">
  <meta name="twitter:card" content="summary_large_image">
  <style>
    :root {{
      --zoom: 1;
      color-scheme: dark;
    }}

    *, *::before, *::after {{
      box-sizing: border-box;
    }}

    html {{
      scrollbar-width: thin;
      scrollbar-color: #1a1a1a #000000;
    }}

    html, body {{
      width: 100%;
      min-height: 100vh;
      min-height: 100dvh;
      background-color: #1a1a1a;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
      margin: 0;
      padding: 0 0 calc(64px + env(safe-area-inset-bottom, 0px)) 0;
      overflow-x: hidden;
    }}

    ::-webkit-scrollbar {{
      width: 10px;
      height: 10px;
    }}

    ::-webkit-scrollbar-track {{
      background: #000000;
    }}

    ::-webkit-scrollbar-thumb {{
      background: #1a1a1a;
      border-radius: 6px;
      border: 1px solid #000000;
    }}

    ::-webkit-scrollbar-thumb:hover {{
      background: #2b2b2b;
    }}

    /* Separate top bar with 4px top/bottom and 10px left/right margins */
    #saved-search-container {{
      position: sticky;
      top: 4px;
      z-index: 1000;
      background-color: #1a1a1a;
      margin: 4px 10px;
      padding: 0;
      width: auto;
    }}

    #saved-search-input {{
      padding: 10px;
      width: 100%;
      min-width: 0;
      border: 1px solid #555;
      border-radius: 4px;
      background: #444;
      color: white;
      flex: 1;
      font-size: 16px;
    }}

    .search-row {{
      display: flex;
      align-items: center;
      gap: 10px;
      min-width: 0;
    }}

    .icon {{
      width: 34px;
      height: 34px;
      border-radius: 4px;
      object-fit: cover;
      flex-shrink: 0;
    }}

    #saved-search-input::placeholder {{
      color: #aaa;
    }}

    #saved-results-count {{
      color: white;
      font-size: 14px;
      text-align: center;
      margin-top: 5px;
      margin-bottom: 0;
      padding-bottom: 0;
    }}

    /* Separate grid container below top bar */
    #results {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(calc(200px * var(--zoom)), 1fr));
      gap: calc(10px * var(--zoom));
      max-width: 1400px;
      margin: 4px auto 0;
      padding: 0 14px;
      background-color: #1a1a1a;
      position: relative;
      z-index: 1;
    }}

    .title-card {{
      background: #2a2a2a;
      border-radius: 8px;
      overflow: hidden;
      transition: transform 0.2s;
      opacity: 0;
      animation: fadeIn 0.25s ease forwards;
    }}

    @keyframes fadeIn {{
      from {{
        opacity: 0;
        transform: translateY(8px);
      }}
      to {{
        opacity: 1;
        transform: translateY(0);
      }}
    }}

    .title-card:hover {{
      transform: scale(1.04);
      z-index: 10;
    }}

    .title-card-link {{
      display: block;
      text-decoration: none;
      color: inherit;
      min-width: 0;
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
      display: block;
      transition: opacity 0.25s;
    }}

    .title-card-image-container img.error {{
      opacity: 0.25;
    }}

    .title-card-image-container .fallback-title {{
      position: absolute;
      inset: 0;
      display: flex;
      align-items: center;
      justify-content: center;
      text-align: center;
      padding: 10px;
      box-sizing: border-box;
      background: linear-gradient(135deg, #2a2a2a 0%, #1a1a1a 100%);
      color: #ddd;
      font-size: clamp(11px, calc(13px * var(--zoom)), 17px);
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
      padding: calc(0.45rem * var(--zoom)) calc(0.75rem * var(--zoom)) !important;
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
      font-size: clamp(10px, calc(12px * var(--zoom)), 15px);
    }}

    .loading-indicator {{
      text-align: center;
      padding: 40px;
      color: #888;
      grid-column: 1 / -1;
    }}

    .loading-spinner {{
      display: inline-block;
      width: 40px;
      height: 40px;
      border: 3px solid #333;
      border-top-color: #42991b;
      border-radius: 50%;
      animation: spin 0.8s linear infinite;
    }}

    @keyframes spin {{
      to {{ transform: rotate(360deg); }}
    }}

    /* Fixed Bottom Bar: Zoom on left, Go to Top on right (no extra searchbar) */
    .bottom-bar {{
      position: fixed;
      bottom: 0;
      left: 0;
      right: 0;
      width: 100%;
      min-height: calc(46px + env(safe-area-inset-bottom, 0px));
      padding: 6px 14px calc(6px + env(safe-area-inset-bottom, 0px)) 14px;
      z-index: 10001;
      background: rgba(20, 20, 20, 0.95);
      backdrop-filter: blur(10px);
      -webkit-backdrop-filter: blur(10px);
      border-top: 1px solid rgba(255, 255, 255, 0.14);
      box-shadow: 0 -4px 16px rgba(0, 0, 0, 0.6);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }}

    .bottom-zoom {{
      display: flex;
      align-items: center;
      gap: 8px;
      min-width: 0;
    }}

    .zoom-icon {{
      color: #bbb;
      font-size: 12px;
      user-select: none;
      flex-shrink: 0;
    }}

    #zoom-slider {{
      width: 120px;
      min-width: 0;
      height: 4px;
      cursor: pointer;
      accent-color: #42991b;
    }}

    #zoom-value {{
      color: #e6e6e6;
      font-size: 12px;
      font-weight: 600;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      min-width: 40px;
      flex-shrink: 0;
    }}

    #scroll-top {{
      background: #42991b;
      color: #ffffff;
      border: none;
      border-radius: 6px;
      height: 30px;
      padding: 0 12px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 5px;
      flex-shrink: 0;
      transition: background-color 0.2s, transform 0.15s;
    }}

    #scroll-top:hover {{
      background: #357a15;
      transform: translateY(-1px);
    }}

    #scroll-top:active {{
      transform: scale(0.96);
    }}

    @media (max-width: 560px) {{
      #results {{
        padding: 0 8px;
      }}
      #zoom-slider {{
        width: 84px;
      }}
      #zoom-value {{
        font-size: 11px;
        min-width: 34px;
      }}
      #scroll-top {{
        padding: 0 10px;
        font-size: 12px;
      }}
    }}
  </style>
</head>

<body>
  <div id="saved-search-container">
    <div class="search-row">
      <img src="https://raw.githubusercontent.com/igiteam/wii-covers/refs/heads/main/dolphin-wii-icon.png" class="icon" alt="wii logo">
      <input type="text" id="saved-search-input" placeholder="Search {total_games} games... (Press '/' to focus)" autocomplete="off">
      <a href="https://github.com/igiteam/wiimote" target="_blank" rel="noopener noreferrer">
        <img src="https://raw.githubusercontent.com/igiteam/wii-covers/refs/heads/main/wiimote-icon.png" class="icon" alt="wii">
      </a>
      <a href="https://igiteam.github.io/wiimagazines" target="_blank" rel="noopener noreferrer">
        <img src="https://raw.githubusercontent.com/igiteam/wii-covers/refs/heads/main/nintendo-magazine.png" class="icon" alt="wii Magazine">
      </a>
    </div>
    <div id="saved-results-count">📊 Loading games... ({total_games} total)</div>
  </div>

  <div id="results"></div>

  <div class="bottom-bar">
    <div class="bottom-zoom">
      <span class="zoom-icon" title="Smaller covers">▫</span>
      <input type="range" id="zoom-slider" min="50" max="160" value="100" step="5" title="Card Zoom">
      <span class="zoom-icon" title="Larger covers">◻</span>
      <span id="zoom-value">100%</span>
    </div>
    <button id="scroll-top" type="button" title="Go to top">↑ Top</button>
  </div>

  <script>
    const allGames = {games_json};
    const PLACEHOLDER_IMAGE = "{safe_placeholder}";
    const ITEMS_PER_PAGE = {ITEMS_PER_PAGE};
    const ZOOM_STORAGE_KEY = 'wiigames-grid-zoom';
    const SCROLL_STORAGE_KEY = 'wiigames-scroll-y';

    const urlParams = new URLSearchParams(window.location.search);
    const customTargetUrl = urlParams.get('url');
    const customBase = customTargetUrl ? customTargetUrl.replace(/\\/$/, '') + '/wii/' : '';

    let currentIndex = 0;
    let isLoading = false;
    let searchTerm = '';
    let filteredGames = [...allGames];
    let currentZoom = 100;
    let isRestoringScroll = false;
    let scrollSaveTimer = null;

    const resultsContainer = document.getElementById('results');
    const searchInput = document.getElementById('saved-search-input');
    const resultsCount = document.getElementById('saved-results-count');
    const zoomSlider = document.getElementById('zoom-slider');
    const zoomValueEl = document.getElementById('zoom-value');
    const scrollTopBtn = document.getElementById('scroll-top');

    function loadSavedZoom() {{
      try {{
        const saved = localStorage.getItem(ZOOM_STORAGE_KEY);
        if (saved && !isNaN(saved)) {{
          currentZoom = Math.min(160, Math.max(50, parseInt(saved, 10)));
        }}
      }} catch (err) {{}}
      zoomSlider.value = currentZoom;
      zoomValueEl.textContent = currentZoom + '%';
      document.documentElement.style.setProperty('--zoom', currentZoom / 100);
    }}

    function applyZoom(newZoom) {{
      currentZoom = Math.min(160, Math.max(50, parseInt(newZoom, 10) || 100));
      document.documentElement.style.setProperty('--zoom', currentZoom / 100);
      zoomSlider.value = currentZoom;
      zoomValueEl.textContent = currentZoom + '%';
      try {{
        localStorage.setItem(ZOOM_STORAGE_KEY, String(currentZoom));
      }} catch (err) {{}}
    }}

    function saveScrollPosition() {{
      if (isRestoringScroll || searchTerm) return;
      try {{
        const y = Math.max(0, Math.round(window.scrollY || window.pageYOffset || 0));
        localStorage.setItem(SCROLL_STORAGE_KEY, String(y));
      }} catch (err) {{}}
    }}

    function clearSavedScrollPosition() {{
      try {{
        localStorage.removeItem(SCROLL_STORAGE_KEY);
      }} catch (err) {{}}
    }}

    function getGameHref(game) {{
      if (!customBase) return game.search_url;
      const slug = game.title
        .toLowerCase()
        .replace(/[^\\w\\s-]/g, '')
        .replace(/\\s+/g, '-')
        .replace(/-+/g, '-')
        .replace(/^-|-$/g, '');
      return slug ? customBase + slug : game.search_url;
    }}

    function createGameCard(game, index) {{
      const title = game.title.replace(/"/g, '&quot;').replace(/'/g, '&#39;');
      const hasRealCover = Boolean(game.has_real_cover && game.cover_url && game.cover_url !== PLACEHOLDER_IMAGE);
      const coverUrl = hasRealCover ? game.cover_url : PLACEHOLDER_IMAGE;
      const titleDisplay = hasRealCover ? 'none' : 'flex';
      const gameHref = getGameHref(game);

      const card = document.createElement('div');
      card.className = 'title-card';
      card.setAttribute('data-title-name', title);
      card.setAttribute('data-title-status', 'Play');
      card.setAttribute('data-original-index', index);

      card.innerHTML = `
        <a class="title-card-link" target="_blank" rel="noopener noreferrer" href="${{gameHref}}">
          <div class="title-card-container">
            <div class="title-card-image-container">
              <img
                src="${{coverUrl}}"
                loading="lazy"
                decoding="async"
                title="${{title}}"
                onerror="handleImageError(this)">
              <div class="fallback-title" style="display: ${{titleDisplay}};">${{title}}</div>
            </div>
            <div class="fill-color-Playable card-body text-center py-1 my-0">
              <small><strong>Play</strong></small>
            </div>
          </div>
        </a>
      `;

      return card;
    }}

    window.handleImageError = function(img) {{
      if (!img.dataset.fallbackApplied) {{
        img.dataset.fallbackApplied = '1';
        img.classList.add('error');
        if (img.src !== PLACEHOLDER_IMAGE) {{
          img.src = PLACEHOLDER_IMAGE;
        }}
      }}
      const card = img.closest('.title-card');
      if (card) {{
        const fallbackDiv = card.querySelector('.fallback-title');
        if (fallbackDiv) {{
          fallbackDiv.style.display = 'flex';
        }}
      }}
    }};

    function appendBatchSync() {{
      if (currentIndex >= filteredGames.length) return;
      const endIndex = Math.min(currentIndex + ITEMS_PER_PAGE, filteredGames.length);
      const fragment = document.createDocumentFragment();

      for (let i = currentIndex; i < endIndex; i++) {{
        fragment.appendChild(createGameCard(filteredGames[i], i));
      }}

      resultsContainer.appendChild(fragment);
      currentIndex = endIndex;
      updateResultsCount();
    }}

    function loadMoreGames() {{
      if (isLoading) return;
      if (currentIndex >= filteredGames.length) return;

      isLoading = true;

      const loadingDiv = document.createElement('div');
      loadingDiv.className = 'loading-indicator';
      loadingDiv.id = 'loading-indicator';
      loadingDiv.innerHTML = '<div class="loading-spinner"></div><div>Loading more games...</div>';
      resultsContainer.appendChild(loadingDiv);

      setTimeout(() => {{
        const loadingElem = document.getElementById('loading-indicator');
        if (loadingElem) loadingElem.remove();

        appendBatchSync();
        isLoading = false;
      }}, 30);
    }}

    function restoreSavedScroll() {{
      let savedY = 0;
      try {{
        const raw = localStorage.getItem(SCROLL_STORAGE_KEY);
        if (raw && !isNaN(raw)) {{
          savedY = Math.max(0, parseInt(raw, 10));
        }}
      }} catch (err) {{}}

      if (savedY <= 20) {{
        appendBatchSync();
        return;
      }}

      isRestoringScroll = true;
      let safetyBatches = 0;
      const maxBatches = Math.ceil(filteredGames.length / ITEMS_PER_PAGE) + 2;

      appendBatchSync();
      while (
        currentIndex < filteredGames.length &&
        document.documentElement.scrollHeight < savedY + window.innerHeight + 400 &&
        safetyBatches < maxBatches
      ) {{
        appendBatchSync();
        safetyBatches++;
      }}

      requestAnimationFrame(() => {{
        window.scrollTo(0, savedY);
        requestAnimationFrame(() => {{
          window.scrollTo(0, savedY);
          isRestoringScroll = false;
          handleScroll();
        }});
      }});
    }}

    function updateResultsCount() {{
      if (searchTerm) {{
        resultsCount.textContent = `🔍 Found ${{filteredGames.length}} game${{filteredGames.length !== 1 ? 's' : ''}} for "${{searchTerm}}" (Showing ${{currentIndex}} of ${{filteredGames.length}})`;
      }} else {{
        resultsCount.textContent = ``;
      }}
    }}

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
        // Ignore history restrictions if opened via restricted file/sandboxed context
      }}
    }}

    function filterGames(updateUrl = true) {{
      const rawVal = searchInput.value;
      const term = rawVal.toLowerCase().trim();
      searchTerm = term;

      if (updateUrl) {{
        syncSearchParamToUrl(rawVal);
      }}

      if (!term) {{
        filteredGames = [...allGames];
      }} else {{
        filteredGames = allGames.filter(game =>
          game.title.toLowerCase().includes(term)
        );
      }}

      currentIndex = 0;
      resultsContainer.innerHTML = '';
      if (!searchTerm) {{
        restoreSavedScroll();
      }} else {{
        loadMoreGames();
      }}
    }}

    function applySearchFromUrl() {{
      const params = new URLSearchParams(window.location.search);
      const initialSearch = params.get('search');
      if (initialSearch && initialSearch.trim() !== '') {{
        searchInput.value = initialSearch;
        filterGames(false);
        return true;
      }}
      return false;
    }}

    function handleScroll() {{
      const scrollPosition = window.innerHeight + window.scrollY;
      const threshold = document.body.offsetHeight - 600;

      if (scrollPosition >= threshold && !isLoading && currentIndex < filteredGames.length) {{
        loadMoreGames();
      }}

      if (!isRestoringScroll) {{
        clearTimeout(scrollSaveTimer);
        scrollSaveTimer = setTimeout(saveScrollPosition, 120);
      }}
    }}

    function scrollToTop() {{
      clearSavedScrollPosition();
      window.scrollTo({{
        top: 0,
        behavior: 'smooth'
      }});
    }}

    if (zoomSlider) {{
      zoomSlider.addEventListener('input', (e) => {{
        applyZoom(e.target.value);
      }});
    }}

    searchInput.addEventListener('input', () => {{
      filterGames(true);
    }});

    window.addEventListener('scroll', handleScroll, {{ passive: true }});
    window.addEventListener('pagehide', saveScrollPosition);
    scrollTopBtn.addEventListener('click', scrollToTop);

    document.addEventListener('keydown', function(e) {{
      if (e.key === '/' && document.activeElement !== searchInput) {{
        e.preventDefault();
        searchInput.focus();
      }}
      if (e.key === 'Escape' && document.activeElement === searchInput) {{
        searchInput.value = '';
        filterGames(true);
        searchInput.blur();
      }}
    }});

    loadSavedZoom();
    if (!applySearchFromUrl()) {{
      restoreSavedScroll();
    }}

    console.log(`🎮 Loaded {total_games} games, {with_covers} with covers`);
  </script>
</body>

</html>
"""

    return html


def main():
    print("🎮 Wii Games Grid Generator - OPTIMIZED")
    print("=" * 60)

    games = load_games_data()
    if not games:
        return

    print("🔄 Generating grid website with virtual scrolling...")
    html_content = generate_html(games)

    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(html_content)

    file_size = os.path.getsize(OUTPUT_HTML) / (1024 * 1024)
    print(f"✅ Website generated: {OUTPUT_HTML} ({file_size:.2f} MB)")
    print(f"\n📊 Statistics:")
    print(f"   - Total games: {len(games)}")
    print(f"   - With covers: {sum(1 for g in games if (g.get('cover_url') and g.get('cover_url') != PLACEHOLDER_IMAGE) or (g.get('3d_cover_url') and g.get('3d_cover_url') != PLACEHOLDER_IMAGE))}")


if __name__ == "__main__":
    main()
