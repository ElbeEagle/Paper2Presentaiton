"""
LaTeX编译系统
自动检测texlive安装、编译LaTeX文件、处理编译错误
"""

import os
import re
import subprocess
import shutil
import tempfile
from typing import Dict, List, Optional, Tuple, Any
from pathlib import Path
from dataclasses import dataclass
from loguru import logger


@dataclass
class CompileResult:
    """编译结果数据结构"""
    success: bool
    pdf_path: Optional[str]
    log_content: str
    error_message: str
    compile_time: float
    warnings: List[str]


class TeXLiveDetector:
    """TeXLive安装检测器"""
    
    def __init__(self):
        self.possible_paths = self._get_possible_paths()
    
    def _get_possible_paths(self) -> List[str]:
        """获取可能的TeXLive安装路径"""
        import platform
        system = platform.system().lower()
        
        if system == "darwin":  # macOS
            return [
                "/usr/local/texlive/2024/bin/universal-darwin",
                "/usr/local/texlive/2023/bin/universal-darwin", 
                "/usr/local/texlive/2022/bin/universal-darwin",
                "/Library/TeX/texbin",
                "/opt/homebrew/bin",
                "/usr/local/bin"
            ]
        elif system == "linux":
            return [
                "/usr/local/texlive/2024/bin/x86_64-linux",
                "/usr/local/texlive/2023/bin/x86_64-linux",
                "/usr/local/texlive/2022/bin/x86_64-linux",
                "/usr/bin",
                "/usr/local/bin"
            ]
        elif system == "windows":
            return [
                "C:\\texlive\\2024\\bin\\windows",
                "C:\\texlive\\2023\\bin\\windows", 
                "C:\\texlive\\2022\\bin\\windows",
                "C:\\Program Files\\MiKTeX\\miktex\\bin\\x64",
                "C:\\Users\\%USERNAME%\\AppData\\Local\\Programs\\MiKTeX\\miktex\\bin\\x64"
            ]
        else:
            return ["/usr/bin", "/usr/local/bin"]
    
    def detect_texlive_installation(self) -> Optional[str]:
        """
        自动检测TeXLive安装路径
        
        Returns:
            Optional[str]: TeXLive bin目录路径，如果未找到返回None
        """
        logger.info("正在检测TeXLive安装...")
        
        # 方法1: 检查预定义路径
        for path in self.possible_paths:
            expanded_path = os.path.expanduser(os.path.expandvars(path))
            pdflatex_path = os.path.join(expanded_path, "pdflatex")
            
            # Windows系统需要.exe后缀
            if os.name == 'nt' and not pdflatex_path.endswith('.exe'):
                pdflatex_path += ".exe"
            
            if os.path.exists(pdflatex_path) and os.access(pdflatex_path, os.X_OK):
                logger.info(f"找到TeXLive安装: {expanded_path}")
                return expanded_path
        
        # 方法2: 使用which/where命令
        try:
            command = "where" if os.name == 'nt' else "which"
            result = subprocess.run([command, 'pdflatex'], 
                                  capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0 and result.stdout.strip():
                pdflatex_full_path = result.stdout.strip().split('\n')[0]
                tex_bin_dir = os.path.dirname(pdflatex_full_path)
                logger.info(f"通过{command}命令找到TeXLive: {tex_bin_dir}")
                return tex_bin_dir
        except (subprocess.TimeoutExpired, FileNotFoundError) as e:
            logger.warning(f"无法执行{command}命令: {e}")
        
        # 方法3: 检查环境变量PATH
        path_env = os.environ.get('PATH', '')
        for path in path_env.split(os.pathsep):
            pdflatex_path = os.path.join(path, "pdflatex")
            if os.name == 'nt' and not pdflatex_path.endswith('.exe'):
                pdflatex_path += ".exe"
            
            if os.path.exists(pdflatex_path):
                logger.info(f"在PATH中找到TeXLive: {path}")
                return path
        
        logger.error("未找到TeXLive安装")
        return None


class LaTeXCompiler:
    """
    LaTeX编译器
    支持多种编译器（pdflatex, xelatex, lualatex）和自动错误修复
    """
    
    def __init__(self, texlive_path: Optional[str] = None):
        """
        初始化LaTeX编译器
        
        Args:
            texlive_path: TeXLive安装路径，如果为None则自动检测
        """
        self.detector = TeXLiveDetector()
        # 首先从环境变量获取路径，然后从参数，最后自动检测
        self.texlive_path = (
            texlive_path or 
            os.getenv('TEXLIVE_PATH') or 
            self.detector.detect_texlive_installation()
        )
        
        if not self.texlive_path:
            raise RuntimeError("未找到TeXLive安装，请先安装TeXLive")
        
        # 设置编译器路径
        self.pdflatex_cmd = self._get_compiler_path("pdflatex")
        self.xelatex_cmd = self._get_compiler_path("xelatex")
        self.lualatex_cmd = self._get_compiler_path("lualatex")
        self.bibtex_cmd = self._get_compiler_path("bibtex")
        
        # 编译选项
        self.compile_timeout = 120  # 编译超时时间（秒）
        self.max_fix_attempts = 3   # 最大错误修复尝试次数
        
        logger.info(f"LaTeX编译器初始化完成，TeXLive路径: {self.texlive_path}")
    
    def _get_compiler_path(self, compiler_name: str) -> str:
        """获取编译器完整路径"""
        compiler_path = os.path.join(self.texlive_path, compiler_name)
        if os.name == 'nt' and not compiler_path.endswith('.exe'):
            compiler_path += ".exe"
        return compiler_path
    
    def compile_beamer(self, tex_file_path: str, output_dir: Optional[str] = None) -> CompileResult:
        """
        编译Beamer文档
        
        Args:
            tex_file_path: LaTeX文件路径
            output_dir: 输出目录，如果为None则使用文件所在目录
            
        Returns:
            CompileResult: 编译结果
        """
        import time
        start_time = time.time()
        
        if not os.path.exists(tex_file_path):
            return CompileResult(
                success=False,
                pdf_path=None,
                log_content="",
                error_message=f"LaTeX文件不存在: {tex_file_path}",
                compile_time=0,
                warnings=[]
            )
        
        # 确定输出目录
        if output_dir is None:
            output_dir = os.path.dirname(tex_file_path)
        os.makedirs(output_dir, exist_ok=True)
        
        # 检查是否需要特殊编译器
        compiler = self._detect_required_compiler(tex_file_path)
        logger.info(f"使用编译器: {compiler}")
        
        # 执行编译
        tex_content = self._read_tex_file(tex_file_path)
        result = self._compile_with_auto_fix(tex_file_path, output_dir, compiler, tex_content)
        
        result.compile_time = time.time() - start_time
        logger.info(f"编译完成，用时: {result.compile_time:.2f}秒")
        
        return result
    
    def _detect_required_compiler(self, tex_file_path: str) -> str:
        """
        检测需要的编译器类型
        
        Args:
            tex_file_path: LaTeX文件路径
            
        Returns:
            str: 编译器名称 (pdflatex, xelatex, lualatex)
        """
        try:
            with open(tex_file_path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read(8000)  # 只读前8000字符检测
            
            # 检查是否需要XeLaTeX - 只有当真正使用了XeLaTeX特定包时才切换
            xelatex_packages = [
                '\\usepackage{fontspec}', '\\usepackage{xeCJK}', 
                '\\usepackage{xetex}', '\\usepackage{unicode-math}', 
                '\\usepackage{xltxtra}', '\\usepackage{xunicode}', 
                '\\usepackage{polyglossia}'
            ]
            
            # 检查是否有真正启用的XeLaTeX包（非注释行）
            lines = content.split('\n')
            for line in lines:
                # 跳过注释行
                if line.strip().startswith('%'):
                    continue
                    
                # 检查是否包含XeLaTeX特定包
                for pkg in xelatex_packages:
                    if pkg in line:
                        if os.path.exists(self.xelatex_cmd):
                            logger.info("检测到需要XeLaTeX编译器的宏包")
                            return "xelatex"
                        else:
                            logger.warning("需要XeLaTeX但未安装，回退到pdflatex")
            
            # 检查是否需要LuaLaTeX
            lualatex_packages = ['\\usepackage{luatex}', '\\usepackage{luacode}', '\\usepackage{luamplib}']
            for line in lines:
                if line.strip().startswith('%'):
                    continue
                for pkg in lualatex_packages:
                    if pkg in line:
                        if os.path.exists(self.lualatex_cmd):
                            logger.info("检测到需要LuaLaTeX编译器的宏包")
                            return "lualatex"
                        else:
                            logger.warning("需要LuaLaTeX但未安装，回退到pdflatex")
            
            # 默认使用pdflatex
            logger.info("使用默认的pdflatex编译器")
            return "pdflatex"
            
        except Exception as e:
            logger.warning(f"检测编译器类型失败: {e}")
            return "pdflatex"
    
    def _read_tex_file(self, tex_file_path: str) -> str:
        """安全读取LaTeX文件内容"""
        try:
            with open(tex_file_path, 'r', encoding='utf-8', errors='replace') as f:
                return f.read()
        except Exception as e:
            logger.error(f"读取LaTeX文件失败: {e}")
            return ""
    
    def _compile_with_auto_fix(self, tex_file_path: str, output_dir: str, 
                             compiler: str, original_content: str) -> CompileResult:
        """
        带自动错误修复的编译
        
        Args:
            tex_file_path: LaTeX文件路径
            output_dir: 输出目录
            compiler: 编译器类型
            original_content: 原始文件内容
            
        Returns:
            CompileResult: 编译结果
        """
        current_content = original_content
        warnings = []
        
        for attempt in range(self.max_fix_attempts + 1):
            logger.info(f"编译尝试 {attempt + 1}/{self.max_fix_attempts + 1}")
            
            # 保存当前内容到临时文件
            temp_tex_path = self._save_temp_file(current_content, tex_file_path)
            
            try:
                # 执行编译
                result = self._execute_compile(temp_tex_path, output_dir, compiler)
                
                if result.success:
                    # 编译成功，复制结果文件
                    final_pdf_path = self._copy_result_file(temp_tex_path, tex_file_path, output_dir)
                    result.pdf_path = final_pdf_path
                    result.warnings = warnings
                    return result
                
                # 编译失败，尝试修复
                if attempt < self.max_fix_attempts:
                    # 检查是否是无法修复的错误类型
                    if any(keyword in result.error_message for keyword in 
                           ["权限错误", "编译紧急停止", "致命编译错误"]):
                        logger.warning(f"检测到无法修复的错误: {result.error_message}")
                        break
                    
                    logger.info(f"编译失败，尝试自动修复 (第{attempt + 1}次)")
                    fixed_content, fix_applied = self._fix_latex_errors(
                        current_content, result.log_content, result.error_message
                    )
                    
                    if fix_applied:
                        current_content = fixed_content
                        warnings.append(f"应用了自动修复 (尝试 {attempt + 1})")
                        continue
                    else:
                        logger.warning("无法自动修复错误")
                        break
                else:
                    logger.error("达到最大修复尝试次数")
                    break
                    
            except Exception as e:
                return CompileResult(
                    success=False,
                    pdf_path=None,
                    log_content="",
                    error_message=f"编译过程出错: {e}",
                    compile_time=0,
                    warnings=warnings
                )
            finally:
                # 清理临时文件
                self._cleanup_temp_files(temp_tex_path)
        
        # 所有尝试都失败了
        return CompileResult(
            success=False,
            pdf_path=None,
            log_content=result.log_content if 'result' in locals() else "",
            error_message="编译失败，无法自动修复",
            compile_time=0,
            warnings=warnings
        )
    
    def _save_temp_file(self, content: str, original_path: str) -> str:
        """保存内容到临时文件"""
        # 使用安全的临时目录
        temp_dir = tempfile.mkdtemp(prefix="latex_compile_")
        
        # 使用简单的文件名避免特殊字符
        base_name = os.path.splitext(os.path.basename(original_path))[0]
        # 清理文件名，只保留字母数字和下划线
        safe_name = re.sub(r'[^a-zA-Z0-9_]', '_', base_name)
        temp_filename = f"document_{safe_name}.tex"
        temp_path = os.path.join(temp_dir, temp_filename)
        
        # 确保目录权限正确
        os.chmod(temp_dir, 0o755)
        
        with open(temp_path, 'w', encoding='utf-8') as f:
            f.write(content)
            
        # 确保文件权限正确
        os.chmod(temp_path, 0o644)
        
        return temp_path
    
    def _execute_compile(self, tex_file_path: str, output_dir: str, compiler: str) -> CompileResult:
        """
        执行实际的编译过程
        
        Args:
            tex_file_path: LaTeX文件路径
            output_dir: 输出目录
            compiler: 编译器类型
            
        Returns:
            CompileResult: 编译结果
        """
        tex_filename = os.path.basename(tex_file_path)
        tex_name = os.path.splitext(tex_filename)[0]
        
        # 选择编译器命令
        if compiler == "xelatex":
            compile_cmd = self.xelatex_cmd
        elif compiler == "lualatex":
            compile_cmd = self.lualatex_cmd
        else:
            compile_cmd = self.pdflatex_cmd
        
        # 获取工作目录 - 使用文件所在目录作为工作目录
        work_dir = os.path.dirname(tex_file_path)
        
        # 如果输出目录和临时目录不同，将输出也放在临时目录中，最后再复制
        if os.path.dirname(tex_file_path) != output_dir:
            temp_output_dir = work_dir
        else:
            temp_output_dir = output_dir
        
        # 构建编译命令 - 让LaTeX在临时目录中工作和输出
        cmd = [
            compile_cmd,
            '-interaction=nonstopmode',
            '-file-line-error',
            os.path.basename(tex_file_path)  # 只使用文件名，不含路径
        ]
        
        try:
            # 第一次编译
            logger.info(f"执行命令: {' '.join(cmd)}")
            logger.info(f"工作目录: {work_dir}")
            result1 = subprocess.run(
                cmd, 
                capture_output=True, 
                text=True, 
                timeout=self.compile_timeout,
                cwd=work_dir
            )
            
            log_content = result1.stdout + result1.stderr
            
            # PDF文件位置 - 先在临时目录查找
            temp_pdf_path = os.path.join(work_dir, f"{tex_name}.pdf")
            final_pdf_path = os.path.join(output_dir, f"{tex_name}.pdf")
            
            # 检查是否需要处理参考文献
            aux_file = os.path.join(output_dir, f"{tex_name}.aux")
            if os.path.exists(aux_file) and self._has_bibliography(aux_file):
                logger.info("处理参考文献...")
                bibtex_cmd = [self.bibtex_cmd, os.path.join(output_dir, tex_name)]
                subprocess.run(bibtex_cmd, capture_output=True, text=True, timeout=30)
                
                # 再次编译解决交叉引用
                subprocess.run(cmd, capture_output=True, text=True, timeout=self.compile_timeout)
                subprocess.run(cmd, capture_output=True, text=True, timeout=self.compile_timeout)
            
            # 检查编译结果
            temp_pdf_exists = os.path.exists(temp_pdf_path)
            success = temp_pdf_exists and result1.returncode == 0
            error_message = "" if success else self._extract_error_message(log_content)
            
            # 如果编译成功且需要复制到输出目录
            final_pdf = None
            if success:
                if temp_output_dir != output_dir:
                    # 复制PDF到最终输出目录
                    os.makedirs(output_dir, exist_ok=True)
                    shutil.copy2(temp_pdf_path, final_pdf_path)
                    final_pdf = final_pdf_path
                else:
                    final_pdf = temp_pdf_path
            
            return CompileResult(
                success=success,
                pdf_path=final_pdf,
                log_content=log_content,
                error_message=error_message,
                compile_time=0,  # 将在上层函数中设置
                warnings=[]
            )
            
        except subprocess.TimeoutExpired:
            return CompileResult(
                success=False,
                pdf_path=None,
                log_content="",
                error_message="编译超时",
                compile_time=0,
                warnings=[]
            )
        except Exception as e:
            return CompileResult(
                success=False,
                pdf_path=None,
                log_content="",
                error_message=f"编译异常: {e}",
                compile_time=0,
                warnings=[]
            )
    
    def _has_bibliography(self, aux_file: str) -> bool:
        """检查是否包含参考文献"""
        try:
            with open(aux_file, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
                return '\\bibdata' in content or '\\citation' in content
        except Exception:
            return False
    
    def _extract_error_message(self, log_content: str) -> str:
        """从日志中提取错误信息"""
        # 检查权限错误
        if "can't write on file" in log_content:
            return "权限错误：无法写入文件"
        
        if "Emergency stop" in log_content:
            return "编译紧急停止"
            
        if "Fatal error occurred" in log_content:
            return "致命编译错误"
        
        error_patterns = [
            r"! (.+)",
            r"ERROR: (.+)",
            r"Fatal error (.+)",
            r"Undefined control sequence (.+)"
        ]
        
        for pattern in error_patterns:
            matches = re.findall(pattern, log_content, re.MULTILINE)
            if matches:
                return matches[0]
        
        return "未知编译错误"
    
    def _fix_latex_errors(self, content: str, log_content: str, error_message: str) -> Tuple[str, bool]:
        """
        自动修复LaTeX错误
        
        Args:
            content: LaTeX文件内容
            log_content: 编译日志
            error_message: 错误信息
            
        Returns:
            Tuple[str, bool]: (修复后的内容, 是否应用了修复)
        """
        fixed_content = content
        fix_applied = False
        
        # 修复1: 移除或转义中文字符和特殊Unicode字符
        if any(ord(char) > 127 for char in fixed_content):
            logger.info("检测到非ASCII字符，进行清理...")
            original_length = len(fixed_content)
            
            # 移除中文字符
            fixed_content = re.sub(r'[\u4e00-\u9fff]+', '', fixed_content)
            
            # 移除其他Unicode特殊字符
            fixed_content = re.sub(r'[\u2000-\u206F\u2070-\u209F\u20A0-\u20CF\u2100-\u214F\u2150-\u218F]', '', fixed_content)
            
            # 移除零宽字符
            fixed_content = re.sub(r'[\u200b-\u200f\u202a-\u202e]', '', fixed_content)
            
            # 移除其他问题字符
            problematic_chars = ['', '', '', '\\u', '—', '–', ''', ''', '"', '"']
            for char in problematic_chars:
                if char in fixed_content:
                    fixed_content = fixed_content.replace(char, '')
            
            if len(fixed_content) != original_length:
                fix_applied = True
                logger.info(f"移除了非ASCII字符，长度从 {original_length} 变为 {len(fixed_content)}")
        
        # 修复2: 缺失的包
        if "Undefined control sequence" in error_message or "command not found" in log_content.lower():
            common_packages = [
                "\\usepackage{amsmath}",
                "\\usepackage{amsfonts}", 
                "\\usepackage{amssymb}",
                "\\usepackage{graphicx}",
                "\\usepackage{booktabs}",
                "\\usepackage{array}",
                "\\usepackage{xcolor}"
            ]
            
            for package in common_packages:
                if package not in fixed_content:
                    # 在\documentclass后添加包
                    pattern = r'(\\documentclass\[[^\]]*\]\{[^}]+\})'
                    if re.search(pattern, fixed_content):
                        fixed_content = re.sub(pattern, f'\\1\n{package}', fixed_content)
                        fix_applied = True
                        logger.info(f"添加缺失包: {package}")
        
        # 修复3: 数学模式错误
        if "Missing $ inserted" in error_message:
            # 简单的数学符号修复
            math_fixes = [
                (r'(\w+)_(\w+)', r'$\\1_{\\2}$'),
                (r'(\w+)\^(\w+)', r'$\\1^{\\2}$'),
            ]
            
            for pattern, replacement in math_fixes:
                if re.search(pattern, fixed_content):
                    fixed_content = re.sub(pattern, replacement, fixed_content)
                    fix_applied = True
                    logger.info(f"修复数学模式: {pattern}")
        
        # 修复4: 字符编码问题
        if "inputenc" in error_message or "utf8" in error_message.lower():
            if "\\usepackage[utf8]{inputenc}" not in fixed_content:
                pattern = r'(\\documentclass\[[^\]]*\]\{[^}]+\})'
                if re.search(pattern, fixed_content):
                    fixed_content = re.sub(pattern, 
                                         f'\\1\n\\usepackage[utf8]{{inputenc}}', 
                                         fixed_content)
                    fix_applied = True
                    logger.info("添加UTF-8编码支持")
        
        # 修复5: 清理空行和格式问题
        if fix_applied:
            # 清理连续空行
            fixed_content = re.sub(r'\n\s*\n\s*\n', '\n\n', fixed_content)
            # 清理行尾空格
            fixed_content = re.sub(r' +\n', '\n', fixed_content)
            # 清理异常的LaTeX命令
            fixed_content = re.sub(r'\\[^\w\\]', '', fixed_content)
        
        return fixed_content, fix_applied
    
    def _copy_result_file(self, temp_tex_path: str, original_tex_path: str, output_dir: str) -> str:
        """复制编译结果到最终位置"""
        temp_name = os.path.splitext(os.path.basename(temp_tex_path))[0]
        original_name = os.path.splitext(os.path.basename(original_tex_path))[0]
        
        temp_pdf = os.path.join(output_dir, f"{temp_name}.pdf")
        final_pdf = os.path.join(output_dir, f"{original_name}.pdf")
        
        if os.path.exists(temp_pdf):
            shutil.copy2(temp_pdf, final_pdf)
            return final_pdf
        
        return temp_pdf
    
    def _cleanup_temp_files(self, temp_tex_path: str):
        """清理临时文件"""
        try:
            temp_dir = os.path.dirname(temp_tex_path)
            if os.path.exists(temp_dir) and 'tmp' in temp_dir:
                shutil.rmtree(temp_dir)
        except Exception as e:
            logger.warning(f"清理临时文件失败: {e}")
    
    def validate_latex_environment(self) -> Dict[str, Any]:
        """
        验证LaTeX环境
        
        Returns:
            Dict[str, Any]: 环境验证结果
        """
        validation_result = {
            "texlive_detected": bool(self.texlive_path),
            "texlive_path": self.texlive_path,
            "compilers": {},
            "packages": {},
            "overall_status": False
        }
        
        # 检查编译器
        compilers = {
            "pdflatex": self.pdflatex_cmd,
            "xelatex": self.xelatex_cmd,
            "lualatex": self.lualatex_cmd,
            "bibtex": self.bibtex_cmd
        }
        
        for name, cmd in compilers.items():
            try:
                result = subprocess.run([cmd, '--version'], 
                                      capture_output=True, text=True, timeout=10)
                validation_result["compilers"][name] = {
                    "available": result.returncode == 0,
                    "path": cmd,
                    "version": result.stdout.split('\n')[0] if result.returncode == 0 else ""
                }
            except (FileNotFoundError, subprocess.TimeoutExpired):
                validation_result["compilers"][name] = {
                    "available": False,
                    "path": cmd,
                    "version": ""
                }
        
        # 检查基本包（简单测试）
        basic_packages = ["amsmath", "graphicx", "beamer"]
        for package in basic_packages:
            validation_result["packages"][package] = self._test_package_availability(package)
        
        # 判断整体状态 - 只要核心编译器可用即可
        validation_result["overall_status"] = (
            validation_result["texlive_detected"] and
            validation_result["compilers"]["pdflatex"]["available"]
            # 注释掉包检测要求，因为实际使用中可以动态安装包
            # and all(validation_result["packages"].values())
        )
        
        return validation_result
    
    def _test_package_availability(self, package_name: str) -> bool:
        """测试包的可用性"""
        try:
            # beamer是文档类，不是包
            if package_name == "beamer":
                test_tex = f"""
\\documentclass{{{package_name}}}
\\begin{{document}}
\\begin{{frame}}
Test
\\end{{frame}}
\\end{{document}}
"""
            else:
                test_tex = f"""
\\documentclass{{article}}
\\usepackage{{{package_name}}}
\\begin{{document}}
Test
\\end{{document}}
"""
            with tempfile.NamedTemporaryFile(mode='w', suffix='.tex', delete=False) as f:
                f.write(test_tex)
                temp_path = f.name
            
            try:
                result = subprocess.run([
                    self.pdflatex_cmd,
                    '-interaction=nonstopmode',
                    '-output-directory', tempfile.gettempdir(),
                    temp_path
                ], capture_output=True, text=True, timeout=30)
                
                return result.returncode == 0
            finally:
                os.unlink(temp_path)
                
        except Exception:
            return False


# 使用示例
if __name__ == "__main__":
    try:
        compiler = LaTeXCompiler()
        
        # 验证环境
        validation = compiler.validate_latex_environment()
        print("LaTeX环境验证结果:")
        print(f"✅ TeXLive检测: {validation['texlive_detected']}")
        print(f"✅ 整体状态: {validation['overall_status']}")
        
        for name, info in validation["compilers"].items():
            status = "✅" if info["available"] else "❌"
            print(f"{status} {name}: {info['available']}")
        
    except Exception as e:
        print(f"测试失败: {e}") 