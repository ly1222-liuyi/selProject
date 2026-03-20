from unittest.mock import MagicMock

from app.models.crawler_task import CrawlerTask
from app.services.simple_crawler import SimpleCrawlerService


def test_execute_crawl_task_treats_zero_max_pages_as_unlimited():
    kb_service = MagicMock()
    crawler = SimpleCrawlerService(kb_service=kb_service, task_id="test-zero-max-pages")

    task = CrawlerTask(
        name="测试即时爬取",
        target_url="https://example.com",
        schedule="",
        crawl_mode="recursive",
        max_depth=2,
        max_pages=0,
        request_interval=0,
        crawl_rules=[],
        status="active",
    )

    crawled = []

    def fake_crawl_page_with_retry(url):
        crawled.append(url)
        pages = {
            "https://example.com": {
                "success": True,
                "content": "home page content",
                "html": '<html><head><title>home</title></head><body></body></html>',
            },
            "https://example.com/page-1": {
                "success": True,
                "content": "page 1 content",
                "html": '<html><head><title>page1</title></head><body></body></html>',
            },
            "https://example.com/page-2": {
                "success": True,
                "content": "page 2 content",
                "html": '<html><head><title>page2</title></head><body></body></html>',
            },
        }
        return pages.get(url)

    crawler._crawl_page_with_retry = fake_crawl_page_with_retry
    crawler._extract_and_save_document = MagicMock(
        side_effect=[
            {"created": True, "updated": False, "skipped": False},
            {"created": True, "updated": False, "skipped": False},
            {"created": True, "updated": False, "skipped": False},
        ]
    )
    crawler._extract_links = MagicMock(
        side_effect=[
            {
                "internal": [
                    "https://example.com/page-1",
                    "https://example.com/page-2",
                ],
                "external": [],
            },
            {"internal": [], "external": []},
            {"internal": [], "external": []},
        ]
    )

    result = crawler.execute_crawl_task(task=task, max_pages=0)

    assert result["success"] is True
    assert result["pages_crawled"] == 3
    assert result["documents_created"] == 3
    assert crawled == [
        "https://example.com",
        "https://example.com/page-1",
        "https://example.com/page-2",
    ]
