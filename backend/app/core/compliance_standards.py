"""
合规标准模板配置
"""
from typing import Dict, Any
from app.models.task import DestructionMethod


# 合规标准配置
COMPLIANCE_STANDARDS: Dict[str, Dict[str, Any]] = {
    "GB/T 35273": {
        "name": "GB/T 35273-2020 信息安全技术 个人信息安全规范",
        "description": "中国国家标准，个人信息安全规范",
        "methods": [
            DestructionMethod.MULTI_OVERWRITE,
            DestructionMethod.PHYSICAL_DESTRUCTION
        ],
        "overwrite_rounds": 3,
        "verify_required": True
    },
    "NIST SP 800-88": {
        "name": "NIST Special Publication 800-88",
        "description": "美国国家标准与技术研究院数据销毁指南",
        "methods": [
            DestructionMethod.NIST_SP_800_88,
            DestructionMethod.CRYPTO_ERASE,
            DestructionMethod.PHYSICAL_DESTRUCTION
        ],
        "overwrite_rounds": 7,
        "verify_required": True
    },
    "DoD 5220.22-M": {
        "name": "DoD 5220.22-M National Industrial Security Program",
        "description": "美国国防部数据销毁标准",
        "methods": [
            DestructionMethod.DOD_5220_22_M,
            DestructionMethod.PHYSICAL_DESTRUCTION
        ],
        "overwrite_rounds": 3,
        "verify_required": True
    },
    "ISO/IEC 27040": {
        "name": "ISO/IEC 27040:2015 Information technology — Security techniques — Storage security",
        "description": "国际标准化组织存储安全标准",
        "methods": [
            DestructionMethod.MULTI_OVERWRITE,
            DestructionMethod.CRYPTO_ERASE,
            DestructionMethod.PHYSICAL_DESTRUCTION
        ],
        "overwrite_rounds": 3,
        "verify_required": True
    },
    "PCI DSS": {
        "name": "Payment Card Industry Data Security Standard",
        "description": "支付卡行业数据安全标准",
        "methods": [
            DestructionMethod.MULTI_OVERWRITE,
            DestructionMethod.CRYPTO_ERASE
        ],
        "overwrite_rounds": 3,
        "verify_required": True
    },
    "HIPAA": {
        "name": "Health Insurance Portability and Accountability Act",
        "description": "美国健康保险流通与责任法案",
        "methods": [
            DestructionMethod.MULTI_OVERWRITE,
            DestructionMethod.PHYSICAL_DESTRUCTION
        ],
        "overwrite_rounds": 3,
        "verify_required": True
    }
}


def get_standard_config(standard_name: str) -> Dict[str, Any]:
    """获取合规标准配置"""
    return COMPLIANCE_STANDARDS.get(standard_name, {})


def list_all_standards() -> Dict[str, Dict[str, Any]]:
    """列出所有合规标准"""
    return COMPLIANCE_STANDARDS





