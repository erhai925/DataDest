"""
销毁凭证系统 - 生成不可篡改的销毁凭证
"""
import hashlib
import json
from datetime import datetime
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.certificate import DestructionCertificate
from app.models.task import DestructionTask


class CertificateSystem:
    """销毁凭证系统（基于哈希链）"""
    
    @staticmethod
    def generate_certificate(
        db: Session,
        task: DestructionTask,
        operator_id: int,
        operator_name: str,
        verification_report: Dict[str, Any]
    ) -> DestructionCertificate:
        """
        生成销毁凭证
        
        Args:
            db: 数据库会话
            task: 销毁任务
            operator_id: 操作人ID
            operator_name: 操作人姓名
            verification_report: 验证报告
        
        Returns:
            销毁凭证对象
        """
        # 获取上一个凭证的哈希值（构建哈希链）
        last_cert = db.query(DestructionCertificate).order_by(
            DestructionCertificate.id.desc()
        ).first()
        previous_hash = last_cert.current_hash if last_cert else None
        
        # 构建凭证数据
        cert_data = {
            "task_id": task.id,
            "destruction_time": datetime.utcnow().isoformat(),
            "operator_id": operator_id,
            "operator_name": operator_name,
            "device_id": task.device_id,
            "data_type": task.data_type.value,
            "destruction_method": task.destruction_method.value if task.destruction_method else None,
            "standard_compliance": task.standard_compliance,
            "overwrite_rounds": task.overwrite_rounds,
            "verification_passed": task.verification_passed,
            "verification_report": verification_report,
            "previous_hash": previous_hash
        }
        
        # 计算当前凭证哈希
        cert_json = json.dumps(cert_data, sort_keys=True, ensure_ascii=False)
        current_hash = hashlib.sha256(cert_json.encode('utf-8')).hexdigest()
        
        # 生成凭证ID
        certificate_id = f"CERT-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{current_hash[:8].upper()}"
        
        # 创建凭证对象
        certificate = DestructionCertificate(
            certificate_id=certificate_id,
            task_id=task.id,
            destruction_time=datetime.utcnow(),
            operator_id=operator_id,
            operator_name=operator_name,
            device_id=task.device_id,
            data_type=task.data_type.value,
            destruction_method=task.destruction_method.value if task.destruction_method else "",
            standard_compliance=task.standard_compliance,
            overwrite_rounds=task.overwrite_rounds,
            verification_passed=task.verification_passed,
            verification_report=verification_report,
            verification_details=json.dumps(verification_report, ensure_ascii=False),
            previous_hash=previous_hash,
            current_hash=current_hash,
            extra_metadata={"task_name": task.task_name}
        )
        
        db.add(certificate)
        db.commit()
        db.refresh(certificate)
        
        return certificate
    
    @staticmethod
    def verify_certificate(
        db: Session,
        certificate_id: str
    ) -> Dict[str, Any]:
        """
        验证凭证的完整性和不可篡改性
        
        Returns:
            验证结果
        """
        cert = db.query(DestructionCertificate).filter(
            DestructionCertificate.certificate_id == certificate_id
        ).first()
        
        if not cert:
            return {
                "valid": False,
                "error": "凭证不存在"
            }
        
        # 重新计算哈希
        cert_data = {
            "task_id": cert.task_id,
            "destruction_time": cert.destruction_time.isoformat(),
            "operator_id": cert.operator_id,
            "operator_name": cert.operator_name,
            "device_id": cert.device_id,
            "data_type": cert.data_type,
            "destruction_method": cert.destruction_method,
            "standard_compliance": cert.standard_compliance,
            "overwrite_rounds": cert.overwrite_rounds,
            "verification_passed": cert.verification_passed,
            "verification_report": cert.verification_report,
            "previous_hash": cert.previous_hash
        }
        
        cert_json = json.dumps(cert_data, sort_keys=True, ensure_ascii=False)
        calculated_hash = hashlib.sha256(cert_json.encode('utf-8')).hexdigest()
        
        # 验证哈希链
        chain_valid = True
        if cert.previous_hash:
            prev_cert = db.query(DestructionCertificate).filter(
                DestructionCertificate.current_hash == cert.previous_hash
            ).first()
            if not prev_cert:
                chain_valid = False
        
        return {
            "valid": calculated_hash == cert.current_hash and chain_valid,
            "hash_match": calculated_hash == cert.current_hash,
            "chain_valid": chain_valid,
            "certificate": cert
        }




