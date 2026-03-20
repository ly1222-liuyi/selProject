
import app.database
from app.models.security_report import SecurityReport
import json

def check_latest_report():
    app.database.init_engine() # Initialize
    # Access SessionLocal from the module after initialization
    db = app.database.SessionLocal()
    try:
        report = db.query(SecurityReport).order_by(SecurityReport.created_at.desc()).first()
        if report:
            print(f"Report ID: {report.id}")
            print(f"Domain: {report.domain}")
            print(f"Created At: {report.created_at}")
            
            # Print raw scanned_pages
            print(f"Scanned Pages (Raw): {report.scanned_pages}")
            print(f"Type of Scanned Pages: {type(report.scanned_pages)}")
            
            if report.scanned_pages is not None:
                try:
                    # It might be stored as a list directly if using JSON type in SQLAlchemy
                    print(f"Length of Scanned Pages: {len(report.scanned_pages)}")
                    if len(report.scanned_pages) > 0:
                        first_page = report.scanned_pages[0]
                        print(f"First Page: {first_page}")
                        print(f"Type of First Page: {type(first_page)}")
                except Exception as e:
                    print(f"Error accessing scanned_pages content: {e}")
        else:
            print("No reports found.")
    except Exception as e:
        print(f"Database error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    check_latest_report()
