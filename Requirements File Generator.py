import os
import ast
import sys
import pkgutil
from importlib.metadata import distributions, PackageNotFoundError

# -------------------------------
# 配置
PROJECT_DIR = r""  # 项目目录
OUTPUT_FILE = "requirements.txt"  # 输出文件
# -------------------------------

def is_std_lib(module_name):
    """判断是否为标准库"""
    if module_name in sys.builtin_module_names:
        return True
    loader = pkgutil.find_loader(module_name)
    return loader is None or 'site-packages' not in getattr(loader, 'path', '') if loader else False

def find_imported_packages(project_dir):
    """扫描项目中实际 import 的包"""
    imported_packages = set()
    for root, _, files in os.walk(project_dir):
        for file in files:
            # ✅ 扫描所有 Python 文件
            if file.endswith(".py"):
                path = os.path.join(root, file)
                try:
                    with open(path, encoding="utf-8") as f:
                        tree = ast.parse(f.read(), filename=file)
                        for node in ast.walk(tree):
                            if isinstance(node, ast.Import):
                                for n in node.names:
                                    imported_packages.add(n.name.split(".")[0].lower())
                            elif isinstance(node, ast.ImportFrom):
                                if node.module:
                                    imported_packages.add(node.module.split(".")[0].lower())
                except Exception:
                    continue
    # 过滤掉标准库
    imported_packages = {pkg for pkg in imported_packages if not is_std_lib(pkg)}
    return imported_packages

# 构建 name -> distribution 的字典
dist_map = {dist.metadata["Name"].lower(): dist for dist in distributions()}

def get_package_versions(packages):
    """获取包的版本"""
    pkg_versions = []
    for pkg in sorted(packages):
        dist = dist_map.get(pkg)
        if dist:
            version = dist.version
            pkg_versions.append(f"{dist.metadata['Name']}=={version}")
        else:
            # 如果环境里找不到，保留包名，不写版本
            pkg_versions.append(pkg)
    return pkg_versions

def main():
    imported_packages = find_imported_packages(PROJECT_DIR)
    pkg_versions = get_package_versions(imported_packages)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(pkg_versions))

    print(f"✅ 生成完成: {OUTPUT_FILE}，共 {len(pkg_versions)} 个依赖包")
    print("\n".join(pkg_versions))

if __name__ == "__main__":
    main()
