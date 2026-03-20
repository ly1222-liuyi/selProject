"""
安全管理 API路由
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import get_db
from app.models.security_report import SecurityReport
from pydantic import BaseModel
from datetime import datetime

router = APIRouter(prefix="/api/security", tags=["security"])

# --- Response Models ---
class SecurityReportSummary(BaseModel):
    id: str
    domain: str
    task_id: str
    status: str
    start_time: datetime
    end_time: datetime
    pages_scanned: int
    issues_count: int
    external_links_count: int
    issues_summary: Optional[dict] = None
    created_at: datetime

    class Config:
        from_attributes = True

class SecurityReportDetail(SecurityReportSummary):
    issues: List[dict]
    external_links: List[dict]
    scanned_pages: Optional[List[dict]] = None

class SecurityReportListResponse(BaseModel):
    total: int
    items: List[SecurityReportSummary]

class SecurityReportCreate(BaseModel):
    domain: str
    task_id: str
    status: str
    start_time: datetime
    end_time: datetime
    pages_scanned: int
    issues_count: int
    external_links_count: int
    issues: List[dict]
    external_links: List[dict]
    issues_summary: Optional[dict] = None
    scanned_pages: Optional[List[dict]] = None

# --- Endpoints ---

@router.post("/reports", response_model=SecurityReportDetail)
def create_security_report(report_in: SecurityReportCreate, db: Session = Depends(get_db)):
    """
    手动创建/存当安全扫描报告
    支持自动按域名拆分报告，并覆盖已存在的同域名报告
    """
    from urllib.parse import urlparse
    import uuid

    reports_to_create = []
    
    # 1. 确定要保存的域名列表
    if report_in.scanned_pages:
        # 如果提供了扫描页面列表，从中提取所有唯一的域名
        domains = set()
        domain_pages = {} # domain -> list of pages
        
        # 首先添加主域名
        main_domain = report_in.domain
        domains.add(main_domain)
        
        for page in report_in.scanned_pages:
            url = page.get('url', '')
            if not url:
                continue
            
            try:
                parsed = urlparse(url)
                netloc = parsed.netloc
                if not netloc:
                    continue
                
                # 移除端口
                if ':' in netloc:
                    netloc = netloc.split(':')[0]
                
                domains.add(netloc)
                
                if netloc not in domain_pages:
                    domain_pages[netloc] = []
                domain_pages[netloc].append(page)
            except:
                pass
        
        # 为每个发现的域名创建报告数据
        for domain in domains:
            # 过滤属于该域名的数据
            domain_specific_issues = [
                i for i in report_in.issues 
                if domain in i.get('url', '') or domain in i.get('evidence', '') or domain in urlparse(i.get('url', '')).netloc
            ]
            
            domain_specific_links = [
                l for l in report_in.external_links 
                if domain in l.get('found_on', '') or domain in urlparse(l.get('found_on', '')).netloc
            ]
            
            # 计算该域名的统计数据
            domain_pages_list = domain_pages.get(domain, [])
            print(f"DEBUG: Domain {domain} has {len(domain_pages_list)} pages")
            
            # 只有当该域名有实际扫描内容或者是主域名时才保存
            if domain_pages_list or domain == main_domain:
                # 重新计算摘要
                summary = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0, 'info': 0}
                for issue in domain_specific_issues:
                    severity = issue.get('severity', 'info')
                    if severity in summary:
                        summary[severity] += 1
                
                reports_to_create.append({
                    "domain": domain,
                    "task_id": report_in.task_id, # 保持相同的 task_id 关联
                    "status": report_in.status,
                    "start_time": report_in.start_time,
                    "end_time": report_in.end_time,
                    "pages_scanned": len(domain_pages_list) if domain_pages_list else (report_in.pages_scanned if domain == main_domain else 0),
                    "issues_count": len(domain_specific_issues),
                    "external_links_count": len(domain_specific_links),
                    "issues": domain_specific_issues,
                    "external_links": domain_specific_links,
                    "scanned_pages": domain_pages_list, # 保存该域名对应的扫描页面
                    "issues_summary": summary
                })
    else:
        # 如果没有扫描页面详情，只需保存原本的单一报告
        reports_to_create.append(report_in.dict(exclude={'scanned_pages'}))

    # 2. 保存所有报告（使用 Upsert 逻辑：按域名覆盖）
    created_reports = []
    
    for report_data in reports_to_create:
        # 按域名查找是否存在
        existing = db.query(SecurityReport).filter(SecurityReport.domain == report_data['domain']).first()
        
        if existing:
            # 更新现有报告
            existing.task_id = report_data['task_id']
            existing.status = report_data['status']
            existing.start_time = report_data['start_time']
            existing.end_time = report_data['end_time']
            existing.pages_scanned = report_data['pages_scanned']
            existing.issues_count = report_data['issues_count']
            existing.external_links_count = report_data['external_links_count']
            existing.issues = report_data['issues']
            existing.external_links = report_data['external_links']
            existing.issues_summary = report_data['issues_summary']
            existing.scanned_pages = report_data.get('scanned_pages', [])
            existing.created_at = datetime.now() # 更新“创建时间”以使其排到最前
            
            db.add(existing)
            created_reports.append(existing)
        else:
            # 创建新报告
            new_report = SecurityReport(
                domain=report_data['domain'],
                task_id=report_data['task_id'],
                status=report_data['status'],
                start_time=report_data['start_time'],
                end_time=report_data['end_time'],
                pages_scanned=report_data['pages_scanned'],
                issues_count=report_data['issues_count'],
                external_links_count=report_data['external_links_count'],
                issues=report_data['issues'],
                external_links=report_data['external_links'],
                scanned_pages=report_data.get('scanned_pages', []),
                issues_summary=report_data['issues_summary']
            )
            db.add(new_report)
            created_reports.append(new_report)
    
    db.commit()
    
    # 刷新以获取 ID
    for r in created_reports:
        db.refresh(r)
        
    # 返回主域名的报告，或者第一个报告
    main_report = next((r for r in created_reports if r.domain == report_in.domain), created_reports[0])
    
    return SecurityReportDetail(
        id=str(main_report.id),
        domain=main_report.domain,
        task_id=main_report.task_id,
        status=main_report.status,
        start_time=main_report.start_time,
        end_time=main_report.end_time,
        pages_scanned=main_report.pages_scanned,
        issues_count=main_report.issues_count,
        external_links_count=main_report.external_links_count,
        issues_summary=main_report.issues_summary,
        created_at=main_report.created_at,
        issues=main_report.issues,
        external_links=main_report.external_links,
        scanned_pages=main_report.scanned_pages or []
    )

@router.get("/reports", response_model=SecurityReportListResponse)
def list_security_reports(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    domain: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取所有安全扫描报告列表"""
    query = db.query(SecurityReport)
    
    if domain:
        query = query.filter(SecurityReport.domain.ilike(f"%{domain}%"))
    
    total = query.count()
    
    # 按创建时间倒序
    reports = query.order_by(desc(SecurityReport.created_at))\
                   .offset((page - 1) * page_size)\
                   .limit(page_size)\
                   .all()
    
    # 转换ID为字符串
    items = []
    for r in reports:
        item = SecurityReportSummary(
            id=str(r.id),
            domain=r.domain,
            task_id=r.task_id,
            status=r.status,
            start_time=r.start_time,
            end_time=r.end_time,
            pages_scanned=r.pages_scanned,
            issues_count=r.issues_count,
            external_links_count=r.external_links_count,
            issues_summary=r.issues_summary,
            created_at=r.created_at
        )
        items.append(item)

    return {"total": total, "items": items}

@router.get("/reports/{report_id}", response_model=SecurityReportDetail)
def get_security_report(report_id: str, db: Session = Depends(get_db)):
    """获取单个安全扫描报告详情"""
    report = db.query(SecurityReport).filter(SecurityReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="报告不存在")
    
    # 手动转换为Pydantic模型，处理UUID
    return SecurityReportDetail(
        id=str(report.id),
        domain=report.domain,
        task_id=report.task_id,
        status=report.status,
        start_time=report.start_time,
        end_time=report.end_time,
        pages_scanned=report.pages_scanned,
        issues_count=report.issues_count,
        external_links_count=report.external_links_count,
        issues_summary=report.issues_summary,
        created_at=report.created_at,
        issues=report.issues,
        external_links=report.external_links,
        scanned_pages=report.scanned_pages or []
    )

@router.delete("/reports/{report_id}")
def delete_security_report(report_id: str, db: Session = Depends(get_db)):
    """删除安全扫描报告"""
    report = db.query(SecurityReport).filter(SecurityReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="报告不存在")
    
    db.delete(report)
    db.commit()
    return {"success": True, "message": "删除成功"}
