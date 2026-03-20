import asyncio
import logging
import sys

# Configure logging to stdout
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', stream=sys.stdout)
logger = logging.getLogger("app.services.security_scanner")
logger.setLevel(logging.DEBUG)

from app.services.security_scanner import SecurityScanner

async def main():
    print("Starting debug scan...")
    domain = "itc.hbu.edu.cn"
    async with SecurityScanner() as scanner:
        print(f"Scanner initialized. Scanning {domain}...")
        result = await scanner.scan_site(
            domain=domain,
            max_pages=5,
            check_external_links=True,
            check_sensitive_info=True,
            check_illegal_content=True,
            check_errors=True,
            include_subdomains=False
        )
        print("Scan finished.")
        print(f"Pages scanned: {result.pages_scanned}")
        print(f"Issues: {len(result.issues)}")
        print(f"External links: {len(result.external_links)}")

if __name__ == "__main__":
    asyncio.run(main())
