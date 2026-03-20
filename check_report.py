
import app.database as db_mod
from app.models.security_report import SecurityReport
from sqlalchemy import desc

db_mod.init_engine()
db = db_mod.SessionLocal()
try:
    report = db.query(SecurityReport).filter(SecurityReport.task_id == '5ee0d117-01c4-437d-b988-a4daf8397a22').order_by(desc(SecurityReport.created_at)).first()
    if report:
        print(f"Report ID: {report.id}")
        print(f"Created At: {report.created_at}")
        print(f"Pages Scanned: {report.pages_scanned}")
        print(f"External Links: {report.external_links_count}")
        print(f"Status: {report.status}")
    else:
        print("No report found")
finally:
    db.close()
