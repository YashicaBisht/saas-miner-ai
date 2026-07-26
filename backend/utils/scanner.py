import os
import re
import zipfile
import shutil
import urllib.request
import ast
import json
from pathlib import Path

def parse_github_url(url: str) -> dict:
    """
    Parses a GitHub URL into owner, repo, and branch.
    Handles formats like:
      - https://github.com/owner/repo
      - https://github.com/owner/repo.git
      - https://github.com/owner/repo/tree/branch-name
    """
    url = url.strip()
    if url.endswith(".git"):
        url = url[:-4]
    
    # Remove trailing slash
    if url.endswith("/"):
        url = url[:-1]
        
    pattern = r"github\.com/([^/]+)/([^/]+)(/tree/([^/]+))?"
    match = re.search(pattern, url)
    if not match:
        return {}
    
    owner = match.group(1)
    repo = match.group(2)
    branch = match.group(4) or "main" # default branch
    
    return {
        "owner": owner,
        "repo": repo,
        "branch": branch,
        "zip_url": f"https://github.com/{owner}/{repo}/archive/refs/heads/{branch}.zip",
        "fallback_zip_url": f"https://github.com/{owner}/{repo}/archive/refs/heads/master.zip",
        "repo_name": repo
    }

def download_and_extract_repo(url: str, dest_dir: str) -> str:
    """
    Downloads a repository from a git URL (zip format) or scans it locally if it's a local folder path.
    Returns the path to the directory containing the repository files.
    """
    # Check if URL is actually a local directory
    if os.path.isdir(url):
        print(f"URL points to a local directory: {url}")
        return os.path.abspath(url)
        
    info = parse_github_url(url)
    if not info:
        raise ValueError(f"Could not parse GitHub URL: {url}. Ensure it is a valid GitHub URL or local path.")
        
    os.makedirs(dest_dir, exist_ok=True)
    zip_path = os.path.join(dest_dir, f"{info['repo']}_{info['branch']}.zip")
    extract_path = os.path.join(dest_dir, f"{info['repo']}_{info['branch']}_extracted")
    
    # Clean previous extraction
    if os.path.exists(extract_path):
        shutil.rmtree(extract_path)
    if os.path.exists(zip_path):
        os.remove(zip_path)
        
    # Download zip file
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    
    try:
        print(f"Downloading repository zip from {info['zip_url']}...")
        req = urllib.request.Request(info['zip_url'], headers=headers)
        with urllib.request.urlopen(req, timeout=30) as response, open(zip_path, 'wb') as out_file:
            shutil.copyfileobj(response, out_file)
    except Exception as e:
        print(f"Primary zip download failed: {e}. Trying fallback master.zip...")
        try:
            req = urllib.request.Request(info['fallback_zip_url'], headers=headers)
            with urllib.request.urlopen(req, timeout=30) as response, open(zip_path, 'wb') as out_file:
                shutil.copyfileobj(response, out_file)
        except Exception as e2:
            raise RuntimeError(f"Failed to download repository zip from GitHub: {e2}")
            
    # Extract zip file
    print(f"Extracting zip to {extract_path}...")
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_path)
        
    # Remove zip file after extraction
    try:
        os.remove(zip_path)
    except:
        pass
        
    # GitHub zips put everything inside a single subfolder like repo-name-branch-name
    subdirs = [os.path.join(extract_path, d) for d in os.listdir(extract_path) if os.path.isdir(os.path.join(extract_path, d))]
    if len(subdirs) == 1:
        return subdirs[0]
        
    return extract_path

class PythonASTScanner(ast.NodeVisitor):
    def __init__(self):
        self.imports = []
        self.classes = []
        self.functions = []
        self.routes = []

    def visit_Import(self, node):
        for name in node.names:
            self.imports.append(name.name)
        self.generic_visit(node)

    def visit_ImportFrom(self, node):
        if node.module:
            self.imports.append(node.module)
        self.generic_visit(node)

    def visit_ClassDef(self, node):
        self.classes.append(node.name)
        self.generic_visit(node)

    def visit_FunctionDef(self, node):
        self.functions.append(node.name)
        # Check decorators for API routes
        for dec in node.decorator_list:
            dec_str = ""
            if isinstance(dec, ast.Call):
                if isinstance(dec.func, ast.Attribute):
                    dec_str = f"{dec.func.value.id if hasattr(dec.func.value, 'id') else ''}.{dec.func.attr}"
                elif isinstance(dec.func, ast.Name):
                    dec_str = dec.func.id
            elif isinstance(dec, ast.Attribute):
                dec_str = f"{dec.value.id if hasattr(dec.value, 'id') else ''}.{dec.attr}"
            elif isinstance(dec, ast.Name):
                dec_str = dec.id
                
            if any(route_dec in dec_str.lower() for route_dec in ["get", "post", "put", "delete", "route", "patch"]):
                # Extract route path if possible
                route_path = ""
                if isinstance(dec, ast.Call) and len(dec.args) > 0:
                    if isinstance(dec.args[0], ast.Constant): # python 3.8+
                        route_path = str(dec.args[0].value)
                    elif isinstance(dec.args[0], ast.Str): # python < 3.8
                        route_path = dec.args[0].s
                self.routes.append({
                    "method": dec_str.split(".")[-1].upper() if "." in dec_str else "ROUTE",
                    "path": route_path,
                    "handler": node.name
                })
        self.generic_visit(node)

def scan_python_file(file_path: str) -> dict:
    """
    Parses a python file using the built-in AST module.
    """
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            code = f.read()
        
        tree = ast.parse(code)
        scanner = PythonASTScanner()
        scanner.visit(tree)
        
        return {
            "classes": scanner.classes,
            "functions": scanner.functions,
            "imports": list(set(scanner.imports)),
            "routes": scanner.routes
        }
    except Exception as e:
        print(f"Error AST parsing python file {file_path}: {e}")
        return {"classes": [], "functions": [], "imports": [], "routes": []}

def scan_js_ts_file(file_path: str) -> dict:
    """
    Extracts structure and route metadata from JS/TS/TSX files using regex-enhanced pattern search.
    """
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
            
        imports = re.findall(r"(?:import|from)\s+['\"]([^'\"]+)['\"]", content)
        # Add require statements
        imports.extend(re.findall(r"require\(['\"]([^'\"]+)['\"]\)", content))
        
        classes = re.findall(r"class\s+(\w+)", content)
        
        # Capture function names
        functions = re.findall(r"function\s+(\w+)", content)
        functions.extend(re.findall(r"const\s+(\w+)\s*=\s*(?:async\s*)?\([^)]*\)\s*=>", content))
        
        # Capture express/fastify route handlers
        routes = []
        route_matches = re.findall(r"(?:app|router|route)\.(get|post|put|delete|patch)\(\s*['\"]([^'\"]+)['\"]", content, re.IGNORECASE)
        for method, path in route_matches:
            routes.append({
                "method": method.upper(),
                "path": path,
                "handler": ""
            })
            
        # NestJS decorators
        nestjs_matches = re.findall(r"@(Get|Post|Put|Delete|Patch)\(\s*(?:['\"]([^'\"]+)['\"])?", content)
        for method, path in nestjs_matches:
            routes.append({
                "method": method.upper(),
                "path": path or "/",
                "handler": ""
            })
            
        return {
            "classes": list(set(classes)),
            "functions": list(set(functions)),
            "imports": list(set(imports)),
            "routes": routes
        }
    except Exception as e:
        print(f"Error scanning JS/TS file {file_path}: {e}")
        return {"classes": [], "functions": [], "imports": [], "routes": []}

def scan_repository(dir_path: str) -> dict:
    """
    Crawls a repository directory and builds a structured description of all metadata.
    """
    languages_loc = {}
    frameworks = set()
    dependencies = {}
    apis = []
    databases = set()
    orm = None
    services = []
    middleware = []
    configuration = []
    docker_details = {"has_dockerfile": False, "ports": []}
    cicd_details = {"has_github_actions": False, "workflows": []}
    tests_found = []
    folder_structure = []
    file_summaries = []
    
    total_files = 0
    total_loc = 0
    
    # Supported extension mappings
    ext_lang = {
        ".py": "Python",
        ".ts": "TypeScript",
        ".tsx": "TypeScript (React)",
        ".js": "JavaScript",
        ".jsx": "JavaScript (React)",
        ".go": "Go",
        ".java": "Java",
        ".cs": "C#",
        ".cpp": "C++",
        ".c": "C",
        ".rs": "Rust",
        ".rb": "Ruby",
        ".php": "PHP",
        ".swift": "Swift",
        ".kt": "Kotlin",
        ".html": "HTML",
        ".css": "CSS",
    }
    
    # Scan config files
    for root, dirs, files in os.walk(dir_path):
        # Ignore common noise folders
        for noise_dir in ["node_modules", ".git", "__pycache__", "venv", ".venv", "dist", "build", "out", ".next", ".cache"]:
            if noise_dir in dirs:
                dirs.remove(noise_dir)
                
        # Calculate relative root path
        rel_root = os.path.relpath(root, dir_path)
        if rel_root == ".":
            rel_root = ""
            
        for file in files:
            file_path = os.path.join(root, file)
            rel_path = os.path.join(rel_root, file) if rel_root else file
            rel_path_posix = rel_path.replace("\\", "/")
            
            # Record config files
            if file in [".env", ".env.example", "tsconfig.json", "package.json", "requirements.txt", "docker-compose.yml", "Dockerfile", "vite.config.ts", "next.config.js"]:
                configuration.append(rel_path_posix)
                
            # Docker
            if file == "Dockerfile":
                docker_details["has_dockerfile"] = True
                try:
                    with open(file_path, "r", errors="ignore") as df:
                        df_content = df.read()
                        ports = re.findall(r"EXPOSE\s+(\d+)", df_content, re.IGNORECASE)
                        docker_details["ports"].extend([int(p) for p in ports])
                except:
                    pass
            elif file == "docker-compose.yml":
                docker_details["has_compose"] = True
                
            # GitHub CI/CD workflows
            if ".github/workflows" in rel_path_posix:
                cicd_details["has_github_actions"] = True
                cicd_details["workflows"].append(file)
                
            # Parse dependencies
            if file == "package.json":
                try:
                    with open(file_path, "r", errors="ignore") as f:
                        pj = json.load(f)
                        deps = pj.get("dependencies", {})
                        dev_deps = pj.get("devDependencies", {})
                        for k, v in deps.items():
                            dependencies[k] = v
                        for k, v in dev_deps.items():
                            dependencies[f"{k} (dev)"] = v
                        
                        # Identify JS/TS frameworks
                        if "react" in deps: frameworks.add("React")
                        if "next" in deps: frameworks.add("Next.js")
                        if "vue" in deps: frameworks.add("Vue")
                        if "express" in deps: frameworks.add("Express")
                        if "fastify" in deps: frameworks.add("Fastify")
                        if "prisma" in deps or "@prisma/client" in deps:
                            orm = "Prisma"
                            databases.add("Relational DB via Prisma")
                except:
                    pass
            elif file == "requirements.txt":
                try:
                    with open(file_path, "r", errors="ignore") as f:
                        for line in f:
                            line = line.strip()
                            if line and not line.startswith("#"):
                                parts = re.split(r"[>=<~]", line)
                                name = parts[0].strip()
                                version = parts[-1].strip() if len(parts) > 1 else "latest"
                                dependencies[name] = version
                                
                                # Identify Python frameworks
                                if name.lower() == "fastapi": frameworks.add("FastAPI")
                                if name.lower() == "django": frameworks.add("Django")
                                if name.lower() == "flask": frameworks.add("Flask")
                                if name.lower() == "sqlalchemy":
                                    orm = "SQLAlchemy"
                except:
                    pass
                    
            # Parse database drivers or keywords
            for db_keyword, db_name in [("pg", "PostgreSQL"), ("postgres", "PostgreSQL"), ("mysql", "MySQL"), ("sqlite", "SQLite"), ("pymongo", "MongoDB"), ("mongodb", "MongoDB"), ("redis", "Redis")]:
                if db_keyword in file.lower() or db_keyword in rel_path_posix.lower():
                    databases.add(db_name)
            
            # File extensions & LOC
            _, ext = os.path.splitext(file)
            if ext in ext_lang:
                lang = ext_lang[ext]
                total_files += 1
                
                # LOC check
                loc = 0
                try:
                    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                        for _ in f:
                            loc += 1
                except:
                    pass
                
                languages_loc[lang] = languages_loc.get(lang, 0) + loc
                total_loc += loc
                
                # Check if it is a test file
                if any(k in file.lower() for k in ["test_", ".test.", ".spec.", "tests"]):
                    tests_found.append(rel_path_posix)
                
                # Perform code scanning (AST or regex) for top/main code files (limit to prevent excessive processing)
                if total_files < 250: # Scan max 250 files to avoid performance bottle-necks
                    summary = None
                    if ext == ".py":
                        summary = scan_python_file(file_path)
                    elif ext in [".js", ".ts", ".jsx", ".tsx"]:
                        summary = scan_js_ts_file(file_path)
                        
                    if summary:
                        summary["file"] = rel_path_posix
                        summary["language"] = lang
                        summary["loc"] = loc
                        file_summaries.append(summary)
                        
                        # Accumulate routes
                        for route in summary.get("routes", []):
                            apis.append({
                                "method": route["method"],
                                "path": route["path"],
                                "handler": route["handler"],
                                "file": rel_path_posix
                            })
                            
                        # Detect middleware
                        if any("middleware" in imp.lower() for imp in summary.get("imports", [])) or "middleware" in file.lower():
                            middleware.append(rel_path_posix)
                        
                        # Detect services
                        if any("service" in imp.lower() for imp in summary.get("imports", [])) or "service" in file.lower():
                            services.append(rel_path_posix)
                            
        # Keep folder structure mapping
        if len(folder_structure) < 50:
            folder_structure.append(rel_root.replace("\\", "/"))
            
    # Default fallback framework/db if none detected but configuration/files exist
    if not frameworks:
        if any(f.endswith(".py") for f in configuration):
            frameworks.add("Python backend")
        if any("package.json" in f for f in configuration):
            frameworks.add("Node.js project")
            
    # Clean databases
    if not databases:
        databases.add("SQLite (Default)")
        
    return {
        "repo_name": os.path.basename(dir_path) if dir_path else "Unresolved Repository",
        "total_files": total_files,
        "total_loc": total_loc,
        "languages": languages_loc,
        "frameworks": list(frameworks),
        "folder_structure": [f for f in folder_structure if f and f != "."],
        "dependencies": dependencies,
        "apis": apis,
        "databases": list(databases),
        "orm": orm or "Not detected",
        "services": list(set(services)),
        "middleware": list(set(middleware)),
        "configuration": configuration,
        "docker": docker_details,
        "cicd": cicd_details,
        "tests": tests_found,
        "file_summaries": file_summaries[:100] # Limit to top 100 summaries for Gemini sizing
    }

# Quick test if run independently
if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        res = scan_repository(sys.argv[1])
        print(json.dumps(res, indent=2))
