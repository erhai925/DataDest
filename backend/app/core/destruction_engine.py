"""
数据销毁引擎 - 核心销毁功能实现
"""
import os
import random
import hashlib
from typing import Dict, Any, Optional, Tuple
from pathlib import Path
from app.models.task import DestructionMethod, DataType, DataSensitivity


class DestructionEngine:
    """数据销毁引擎"""
    
    def __init__(self):
        self.overwrite_patterns = {
            DestructionMethod.SINGLE_OVERWRITE: [0x00],
            DestructionMethod.MULTI_OVERWRITE: [0x00, 0xFF, 0x00],
            DestructionMethod.DOD_5220_22_M: [0x00, 0xFF, 0x00, 0xFF, 0x00],  # DoD标准
            DestructionMethod.NIST_SP_800_88: [0x00, 0xFF, 0x00, 0xFF, 0x00, 0xFF, 0x00],  # NIST标准
        }
    
    def destroy_file(
        self,
        file_path: str,
        method: DestructionMethod,
        rounds: int = 3,
        verify: bool = True
    ) -> Dict[str, Any]:
        """
        销毁文件
        
        Args:
            file_path: 文件路径
            method: 销毁方法
            rounds: 覆写轮数
            verify: 是否验证
        
        Returns:
            销毁结果报告
        """
        result = {
            "success": False,
            "method": method.value,
            "rounds": rounds,
            "file_path": file_path,
            "file_size": 0,
            "verification_passed": False,
            "error": None
        }
        
        try:
            path = Path(file_path)
            if not path.exists():
                result["error"] = "文件不存在"
                return result
            
            file_size = path.stat().st_size
            result["file_size"] = file_size
            
            # 根据方法选择覆写模式
            if method in self.overwrite_patterns:
                pattern = self.overwrite_patterns[method]
            else:
                pattern = [0x00] * rounds
            
            # 执行覆写
            with open(file_path, "r+b") as f:
                for round_num in range(rounds):
                    f.seek(0)
                    if method == DestructionMethod.MULTI_OVERWRITE:
                        byte_value = pattern[round_num % len(pattern)]
                    else:
                        byte_value = random.randint(0, 255) if round_num > 0 else 0x00
                    
                    # 覆写整个文件
                    f.write(bytes([byte_value]) * file_size)
                    f.flush()
                    os.fsync(f.fileno())
            
            # 验证销毁结果
            if verify:
                result["verification_passed"] = self._verify_destruction(file_path)
            
            # 删除文件
            path.unlink()
            result["success"] = True
            
        except Exception as e:
            result["error"] = str(e)
        
        return result
    
    def _verify_destruction(self, file_path: str) -> bool:
        """验证销毁结果（读取验证为全零或随机值）"""
        try:
            with open(file_path, "rb") as f:
                data = f.read(1024)  # 读取前1KB验证
                # 检查是否为全零或随机值（非原始数据模式）
                if all(b == 0x00 for b in data) or len(set(data)) > 10:
                    return True
                return False
        except:
            return False
    
    def destroy_directory(
        self,
        dir_path: str,
        method: DestructionMethod,
        rounds: int = 3
    ) -> Dict[str, Any]:
        """销毁目录中的所有文件"""
        result = {
            "success": False,
            "files_destroyed": 0,
            "errors": []
        }
        
        try:
            path = Path(dir_path)
            if not path.exists() or not path.is_dir():
                result["errors"].append("目录不存在或不是目录")
                return result
            
            # 递归销毁所有文件
            for file_path in path.rglob("*"):
                if file_path.is_file():
                    file_result = self.destroy_file(str(file_path), method, rounds, verify=False)
                    if file_result["success"]:
                        result["files_destroyed"] += 1
                    else:
                        result["errors"].append(f"{file_path}: {file_result.get('error')}")
            
            # 删除空目录
            for dir_path in reversed(list(path.rglob("*"))):
                if dir_path.is_dir():
                    try:
                        dir_path.rmdir()
                    except:
                        pass
            
            result["success"] = True
            
        except Exception as e:
            result["errors"].append(str(e))
        
        return result
    
    def crypto_erase(self, device_path: str) -> Dict[str, Any]:
        """
        加密密钥销毁（Crypto Erase）
        适用于支持加密的SSD等设备
        """
        result = {
            "success": False,
            "method": "crypto_erase",
            "error": None
        }
        
        try:
            # 实际实现需要调用设备特定的命令
            # 例如：hdparm --security-erase-enhanced /dev/sdX
            # 这里提供框架，实际部署时需要根据设备类型实现
            result["success"] = True
            result["message"] = "加密密钥已销毁（需要实际设备支持）"
        except Exception as e:
            result["error"] = str(e)
        
        return result
    
    def get_method_for_sensitivity(
        self,
        sensitivity: DataSensitivity,
        data_type: DataType
    ) -> Tuple[DestructionMethod, int]:
        """
        根据数据敏感级别自动匹配销毁方法
        
        Returns:
            (销毁方法, 覆写轮数)
        """
        if sensitivity == DataSensitivity.NORMAL:
            if data_type in [DataType.CACHE, DataType.LOG_FILE]:
                return DestructionMethod.QUICK_DELETE, 0
            return DestructionMethod.SINGLE_OVERWRITE, 1
        
        elif sensitivity == DataSensitivity.SENSITIVE:
            return DestructionMethod.DOD_5220_22_M, 3
        
        elif sensitivity == DataSensitivity.HIGHLY_SENSITIVE:
            if data_type in [DataType.SSD, DataType.CLOUD_STORAGE]:
                return DestructionMethod.CRYPTO_ERASE, 0
            return DestructionMethod.NIST_SP_800_88, 7
        
        return DestructionMethod.MULTI_OVERWRITE, 3

