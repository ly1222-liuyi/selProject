"""
验证项目设置
测试基础模块是否可以正常导入
"""

import sys


def test_imports():
    """测试基础模块导入"""
    print("测试模块导入...")
    
    tests = []
    
    # 测试配置模块
    try:
        from app.config import settings
        print(f"✅ 配置模块导入成功")
        print(f"   - 应用名称: {settings.app_name}")
        print(f"   - 版本: {settings.app_version}")
        tests.append(True)
    except Exception as e:
        print(f"❌ 配置模块导入失败: {e}")
        tests.append(False)
    
    # 测试数据库模块
    try:
        from app.database import Base, engine
        print(f"✅ 数据库模块导入成功")
        tests.append(True)
    except Exception as e:
        print(f"❌ 数据库模块导入失败: {e}")
        tests.append(False)
    
    # 测试Redis客户端模块
    try:
        from app.redis_client import get_redis_client
        print(f"✅ Redis客户端模块导入成功")
        tests.append(True)
    except Exception as e:
        print(f"❌ Redis客户端模块导入失败: {e}")
        tests.append(False)
    
    # 测试Qdrant客户端模块
    try:
        from app.qdrant_client import get_qdrant_client
        print(f"✅ Qdrant客户端模块导入成功")
        tests.append(True)
    except Exception as e:
        print(f"❌ Qdrant客户端模块导入失败: {e}")
        tests.append(False)
    
    # 测试FastAPI应用
    try:
        from app.main import app
        print(f"✅ FastAPI应用导入成功")
        tests.append(True)
    except Exception as e:
        print(f"❌ FastAPI应用导入失败: {e}")
        tests.append(False)
    
    return all(tests)


def main():
    """主函数"""
    print("=" * 60)
    print("Campus Knowledge Agent - 设置验证")
    print("=" * 60)
    print()
    
    success = test_imports()
    
    print()
    print("=" * 60)
    if success:
        print("✅ 所有模块导入成功！")
        print()
        print("项目基础设施已正确设置。")
        print()
        print("注意: 某些功能需要Docker服务运行:")
        print("  - PostgreSQL (数据库)")
        print("  - Redis (缓存)")
        print("  - Qdrant (向量数据库)")
        print()
        print("启动Docker服务: docker compose up -d")
    else:
        print("❌ 部分模块导入失败")
        print()
        print("可能的原因:")
        print("1. 依赖未安装: pip install -r requirements.txt")
        print("2. Python版本不兼容 (需要3.11+)")
    print("=" * 60)
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
