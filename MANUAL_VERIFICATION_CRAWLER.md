
# Instructions for Manual Verification

# Goal
Verify that `CrawlerService` (used in Keyword Search) now correctly handles JS-rendered pages and retries with enhanced parameters.

# Steps
1.  **Select a JS-Heavy Target**:
    *   Choose a URL that requires JavaScript to load content (e.g., a modern SPA or a news site with anti-bot, like toutiao.com or similar).
    *   *Example*: `https://www.toutiao.com` (or any site known to return empty HTML without JS).

2.  **Run Keyword Search**:
    *   Go to "Knowledge Base" (or Retrieval) -> "Keyword Search".
    *   Enter a keyword relevant to the site (e.g., "今日头条").
    *   Ensure the system triggers a crawl (this might depend on your specific search config).
    *   *Alternative*: Use the `debug_keyword_crawl.py` script if available, pointing to a specific URL.

3.  **Check Logs**:
    *   Monitor the backend console/logs.
    *   Look for logs indicating retry: `"第 1 次重试: ..."` or `"切换移动端 UA 重试: ..."`.
    *   Look for `"Playwright ..."` or content length warnings if it fails initially.

4.  **Verify Result**:
    *   Check the "Knowledge Base" document list.
    *   Open the document derived from the URL.
    *   Confirm the content is populated and readable (not just "Please enable JS").
