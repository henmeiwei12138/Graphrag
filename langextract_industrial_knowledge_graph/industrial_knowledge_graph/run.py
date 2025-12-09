#!/usr/bin/env python3
"""
快速启动脚本
一键运行工业知识图谱构建系统
"""

import os
import sys
import subprocess
import argparse


def check_dependencies():
    """检查依赖是否安装"""
    print("检查Python依赖...")
    
    try:
        import neo4j
        import pyvis
        import fuzzywuzzy
        print("✓ 主要依赖已安装")
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("请运行: pip install -r requirements.txt")
        return False
    
    return True


def run_tests():
    """运行测试"""
    print("运行组件测试...")
    
    try:
        result = subprocess.run([sys.executable, 'test.py'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✓ 所有测试通过")
            return True
        else:
            print("❌ 测试失败:")
            print(result.stdout)
            print(result.stderr)
            return False
    except Exception as e:
        print(f"❌ 运行测试时出错: {e}")
        return False


def run_demo(use_mock=True, clear_db=False):
    """运行演示"""
    print("启动知识图谱构建演示...")
    
    cmd = [sys.executable, 'main.py']
    if use_mock:
        cmd.append('--use-mock')
    if clear_db:
        cmd.append('--clear-db')
    
    try:
        result = subprocess.run(cmd, check=True)
        print("✓ 演示运行完成")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 演示运行失败: {e}")
        return False
    except Exception as e:
        print(f"❌ 运行演示时出错: {e}")
        return False


def show_results():
    """显示结果"""
    output_dir = "output"
    if os.path.exists(output_dir):
        print("\n生成的文件:")
        for file in os.listdir(output_dir):
            file_path = os.path.join(output_dir, file)
            size = os.path.getsize(file_path)
            print(f"  📄 {file} ({size} bytes)")
        
        # 检查HTML文件
        html_files = [f for f in os.listdir(output_dir) if f.endswith('.html')]
        if html_files:
            print("\n🌐 可在浏览器中打开以下文件查看结果:")
            for html_file in html_files:
                print(f"  📱 {output_dir}/{html_file}")
    else:
        print("❌ 输出目录不存在")


def main():
    parser = argparse.ArgumentParser(description='工业知识图谱构建系统 - 快速启动')
    parser.add_argument('--skip-tests', action='store_true', help='跳过测试')
    parser.add_argument('--no-mock', action='store_true', help='不使用模拟数据')
    parser.add_argument('--clear-db', action='store_true', help='清空数据库')
    parser.add_argument('--check-only', action='store_true', help='仅检查依赖')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("🏭 工业故障知识图谱构建系统")
    print("=" * 60)
    
    # 检查依赖
    if not check_dependencies():
        return 1
    
    if args.check_only:
        print("✅ 依赖检查完成")
        return 0
    
    # 运行测试
    if not args.skip_tests:
        if not run_tests():
            print("❌ 测试失败，退出")
            return 1
    
    # 运行演示
    if not run_demo(use_mock=not args.no_mock, clear_db=args.clear_db):
        print("❌ 演示运行失败")
        return 1
    
    # 显示结果
    show_results()
    
    print("\n" + "=" * 60)
    print("🎉 工业知识图谱构建完成!")
    print("=" * 60)
    print("\n💡 提示:")
    print("  - 查看 output/knowledge_graph.html 了解交互式知识图谱")
    print("  - 查看 output/statistics.html 了解统计信息")
    print("  - 查看 README.md 了解详细使用说明")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())