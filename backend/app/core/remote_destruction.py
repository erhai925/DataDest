"""
远程销毁服务 - 支持远程触发销毁命令
适用于笔记本电脑等移动设备
"""
import subprocess
import socket
import json
from typing import Dict, Any, Optional, List
from datetime import datetime


class RemoteDestructionService:
    """远程销毁服务类"""
    
    def __init__(self):
        self.default_port = 8888
        self.timeout = 30  # 超时时间（秒）
    
    def send_destruction_command(
        self,
        target_ip: str,
        target_port: int = None,
        command: str = "destroy",
        device_path: str = None,
        method: str = "overwrite",
        rounds: int = 3,
        auth_token: str = None
    ) -> Dict[str, Any]:
        """
        发送远程销毁命令
        
        Args:
            target_ip: 目标设备IP地址
            target_port: 目标设备端口（默认8888）
            command: 销毁命令（destroy/verify/cancel）
            device_path: 设备或文件路径
            method: 销毁方法
            rounds: 覆写轮数
            auth_token: 认证令牌
        
        Returns:
            执行结果
        """
        result = {
            "success": False,
            "target_ip": target_ip,
            "command": command,
            "error": None,
            "response": None,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        try:
            port = target_port or self.default_port
            
            # 构建命令数据
            command_data = {
                "command": command,
                "device_path": device_path,
                "method": method,
                "rounds": rounds,
                "auth_token": auth_token,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            # 通过TCP连接发送命令
            # 实际实现需要目标设备运行销毁代理服务
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(self.timeout)
                sock.connect((target_ip, port))
                
                # 发送命令
                message = json.dumps(command_data).encode('utf-8')
                sock.sendall(message)
                
                # 接收响应
                response = sock.recv(4096).decode('utf-8')
                response_data = json.loads(response)
                
                sock.close()
                
                result["success"] = response_data.get("success", False)
                result["response"] = response_data
                result["message"] = response_data.get("message", "命令已发送")
                
            except socket.timeout:
                result["error"] = f"连接超时: {target_ip}:{port}"
            except socket.error as e:
                result["error"] = f"连接错误: {str(e)}"
            except json.JSONDecodeError:
                result["error"] = "响应格式错误"
            
        except Exception as e:
            result["error"] = str(e)
        
        return result
    
    def verify_remote_device(self, target_ip: str, target_port: int = None) -> Dict[str, Any]:
        """
        验证远程设备是否在线
        
        Args:
            target_ip: 目标设备IP地址
            target_port: 目标设备端口
        
        Returns:
            验证结果
        """
        result = {
            "online": False,
            "target_ip": target_ip,
            "error": None
        }
        
        try:
            port = target_port or self.default_port
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            connection = sock.connect_ex((target_ip, port))
            sock.close()
            
            result["online"] = (connection == 0)
            
        except Exception as e:
            result["error"] = str(e)
        
        return result
    
    def cancel_remote_destruction(
        self,
        target_ip: str,
        target_port: int = None,
        task_id: str = None,
        auth_token: str = None
    ) -> Dict[str, Any]:
        """
        取消远程销毁任务
        
        Args:
            target_ip: 目标设备IP地址
            target_port: 目标设备端口
            task_id: 任务ID
            auth_token: 认证令牌
        
        Returns:
            取消结果
        """
        return self.send_destruction_command(
            target_ip=target_ip,
            target_port=target_port,
            command="cancel",
            auth_token=auth_token
        )


