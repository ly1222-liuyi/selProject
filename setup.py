"""
项目设置脚本
用于验证环境和初始化项目
"""

import sys
import subprocess


def check_python_version():
    """检查Python版本"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 11):
        print(f"❌ Python版本过低: {version.major}.{version.minor}")
        print("   需要Python 3.11或更高版本")
        return False
    print(f"✅ Python版本: {version.major}.{version.minor}.{version.micro}")
    return True


def check_docker():
    """检查Docker是否安装"""
    try:
        result = subprocess.run(
            ["docker", "--version"],
            capture_output=True,
            text=True,
            check=True
        )
        print(f"✅ Docker已安装: {result.stdout.strip()}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("⚠️  Docker未安装或未运行")
        print("   请安装Docker Desktop: https://www.docker.com/products/docker-desktop")
        return False


def check_docker_compose():
    """检查Docker Compose是否可用"""
    try:
        result = subprocess.run(
            ["docker", "compose", "version"],
            capture_output=True,
            text=True,
            check=True
        )
        print(f"✅ Docker Compose已安装: {result.stdout.strip()}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("⚠️  Docker Compose未安装")
        return False


def main():
    """主函数"""
    print("=" * 60)
    print("Campus Knowledge Agent - 环境检查")
    print("=" * 60)
    print()
    
    checks = [
        ("Python版本", check_python_version()),
        ("Docker", check_docker()),
        ("Docker Compose", check_docker_compose()),
    ]
    
    print()
    print("=" * 60)
    print("检查结果:")
    print("=" * 60)
    
    all_passed = all(result for _, result in checks)
    
    if all_passed:
        print("✅ 所有检查通过！")
        print()
        print("下一步:")
        print("1. 复制环境变量: cp .env.example .env")
        print("2. 编辑.env文件，填入必要配置")
        print("3. 启动Docker服务: docker compose up -d")
        print("4. 安装Python依赖: pip install -r requirements.txt")
        print("5. 运行应用: python -m app.main")
    else:
        print("⚠️  部分检查未通过，请先解决上述问题")
    
    print("=" * 60)


if __name__ == "__main__":
    main()
