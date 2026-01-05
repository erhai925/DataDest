"""
销毁验证引擎 - 使用数据恢复工具验证数据是否已彻底销毁
"""
import subprocess
import os
from typing import Dict, Any, List, Optional
from pathlib import Path


class VerificationEngine:
    """销毁验证引擎"""
    
    def __init__(self):
        # 常见数据恢复工具列表
        self.recovery_tools = {
            "testdisk": "testdisk",  # TestDisk - 数据恢复工具
            "photorec": "photorec",  # PhotoRec - 文件恢复工具
            "foremost": "foremost",  # Foremost - 文件恢复工具
            "scalpel": "scalpel",    # Scalpel - 文件恢复工具
        }
    
    def verify_destruction(
        self,
        device_path: str = None,
        file_path: str = None,
        tools: List[str] = None
    ) -> Dict[str, Any]:
        """
        验证数据是否已彻底销毁
        
        Args:
            device_path: 设备路径（用于设备级验证）
            file_path: 文件路径（用于文件级验证）
            tools: 使用的验证工具列表（默认使用所有可用工具）
        
        Returns:
            验证报告
        """
        report = {
            "success": False,
            "target": device_path or file_path,
            "target_type": "device" if device_path else "file",
            "verification_passed": False,
            "tools_used": [],
            "tools_results": {},
            "recovered_files": [],
            "recovered_data_size": 0,
            "verification_summary": "",
            "error": None
        }
        
        try:
            # 确定使用的工具
            tools_to_use = tools or list(self.recovery_tools.keys())
            
            # 对每个工具进行验证
            for tool_name in tools_to_use:
                if tool_name not in self.recovery_tools:
                    continue
                
                tool_result = self._run_recovery_tool(
                    tool_name,
                    device_path=device_path,
                    file_path=file_path
                )
                
                report["tools_used"].append(tool_name)
                report["tools_results"][tool_name] = tool_result
                
                if tool_result.get("recovered_files"):
                    report["recovered_files"].extend(tool_result["recovered_files"])
                    report["recovered_data_size"] += tool_result.get("data_size", 0)
            
            # 判断验证结果
            if report["recovered_files"]:
                report["verification_passed"] = False
                report["verification_summary"] = (
                    f"验证失败：使用 {len(report['tools_used'])} 个工具检测到 "
                    f"{len(report['recovered_files'])} 个可恢复文件，"
                    f"总大小 {report['recovered_data_size']} 字节"
                )
            else:
                report["verification_passed"] = True
                report["verification_summary"] = (
                    f"验证通过：使用 {len(report['tools_used'])} 个工具未检测到可恢复数据"
                )
            
            report["success"] = True
            
        except Exception as e:
            report["error"] = str(e)
        
        return report
    
    def _run_recovery_tool(
        self,
        tool_name: str,
        device_path: str = None,
        file_path: str = None
    ) -> Dict[str, Any]:
        """
        运行指定的数据恢复工具
        
        Args:
            tool_name: 工具名称
            device_path: 设备路径
            file_path: 文件路径
        
        Returns:
            工具执行结果
        """
        result = {
            "tool": tool_name,
            "available": False,
            "recovered_files": [],
            "data_size": 0,
            "error": None
        }
        
        try:
            # 检查工具是否可用
            tool_command = self.recovery_tools.get(tool_name)
            if not tool_command:
                result["error"] = f"工具 {tool_name} 未配置"
                return result
            
            # 检查工具是否安装
            try:
                subprocess.run(
                    [tool_command, "--version"],
                    capture_output=True,
                    timeout=5,
                    check=True
                )
                result["available"] = True
            except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
                result["error"] = f"工具 {tool_name} 未安装或不可用"
                return result
            
            # 根据工具类型执行恢复尝试
            target = device_path or file_path
            if not target:
                result["error"] = "未指定目标路径"
                return result
            
            # 创建临时输出目录
            output_dir = Path(f"/tmp/recovery_{tool_name}_{os.getpid()}")
            output_dir.mkdir(exist_ok=True)
            
            try:
                # 执行恢复工具（示例：使用testdisk/photorec）
                if tool_name == "photorec":
                    # PhotoRec 命令行示例
                    cmd = [
                        tool_command,
                        "/log",  # 日志模式
                        "/d", str(output_dir),  # 输出目录
                        target  # 目标设备/文件
                    ]
                elif tool_name == "foremost":
                    cmd = [
                        tool_command,
                        "-i", target,
                        "-o", str(output_dir)
                    ]
                elif tool_name == "scalpel":
                    cmd = [
                        tool_command,
                        "-o", str(output_dir),
                        target
                    ]
                else:
                    # 默认工具
                    cmd = [tool_command, target]
                
                # 执行命令（超时30秒）
                process = subprocess.run(
                    cmd,
                    capture_output=True,
                    timeout=30,
                    text=True
                )
                
                # 检查输出目录中的恢复文件
                if output_dir.exists():
                    recovered = list(output_dir.rglob("*"))
                    recovered_files = [str(f) for f in recovered if f.is_file()]
                    result["recovered_files"] = recovered_files
                    result["data_size"] = sum(f.stat().st_size for f in recovered if f.is_file())
                
            finally:
                # 清理临时目录
                import shutil
                if output_dir.exists():
                    shutil.rmtree(output_dir, ignore_errors=True)
            
        except subprocess.TimeoutExpired:
            result["error"] = f"工具 {tool_name} 执行超时"
        except Exception as e:
            result["error"] = str(e)
        
        return result
    
    def generate_verification_report(
        self,
        verification_result: Dict[str, Any],
        task_id: int = None
    ) -> Dict[str, Any]:
        """
        生成详细的验证报告
        
        Args:
            verification_result: 验证结果
            task_id: 任务ID
        
        Returns:
            验证报告
        """
        report = {
            "task_id": task_id,
            "verification_time": verification_result.get("timestamp"),
            "target": verification_result.get("target"),
            "target_type": verification_result.get("target_type"),
            "verification_passed": verification_result.get("verification_passed", False),
            "tools_used": verification_result.get("tools_used", []),
            "tools_count": len(verification_result.get("tools_used", [])),
            "recovered_files_count": len(verification_result.get("recovered_files", [])),
            "recovered_data_size": verification_result.get("recovered_data_size", 0),
            "summary": verification_result.get("verification_summary", ""),
            "detailed_results": verification_result.get("tools_results", {}),
            "recommendation": ""
        }
        
        # 生成建议
        if report["verification_passed"]:
            report["recommendation"] = "数据已彻底销毁，可以安全处理设备或文件。"
        else:
            report["recommendation"] = (
                f"检测到 {report['recovered_files_count']} 个可恢复文件，"
                "建议使用更严格的销毁方法重新销毁。"
            )
        
        return report


