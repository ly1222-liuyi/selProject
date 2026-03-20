
import app.database as db_mod
from app.models.security_report import SecurityReport
from sqlalchemy import func

db_mod.init_engine()
db = db_mod.SessionLocal()

try:
    # 获取所有报告
    reports = db.query(SecurityReport).all()
    print(f"Total reports: {len(reports)}")
    
    # 按域名分组
    domain_map = {}
    for r in reports:
        if r.domain not in domain_map:
            domain_map[r.domain] = []
        domain_map[r.domain].append(r)
        
    deleted_count = 0
    for domain, items in domain_map.items():
        if len(items) > 1:
            # 按创建时间降序排序
            items.sort(key=lambda x: x.created_at, reverse=True)
            # 保留第一个（最新的），删除其余的
            to_delete = items[1:]
            print(f"Domain {domain}: Keeping {items[0].id} ({items[0].created_at}), Deleting {len(to_delete)} old reports")
            
            for item in to_delete:
                db.delete(item)
                deleted_count += 1
                
    db.commit()
    print(f"Cleanup complete. Deleted {deleted_count} duplicate reports.")
    
except Exception as e:
    print(f"Error: {e}")
    db.rollback()
finally:
    db.close()
