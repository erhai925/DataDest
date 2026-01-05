"""
图形验证码生成模块
"""
import random
import string
import uuid
from io import BytesIO
from typing import Tuple
from PIL import Image, ImageDraw, ImageFont
import time

# 验证码存储（使用内存存储，生产环境建议使用Redis）
captcha_store: dict[str, dict] = {}

# 验证码过期时间（秒）
CAPTCHA_EXPIRE_TIME = 300  # 5分钟


def generate_captcha_code(length: int = 4) -> str:
    """生成随机验证码字符串"""
    # 使用数字和大写字母，排除容易混淆的字符
    chars = string.digits + string.ascii_uppercase
    # 排除容易混淆的字符：0, O, 1, I, L
    chars = chars.replace('0', '').replace('O', '').replace('1', '').replace('I', '').replace('L', '')
    return ''.join(random.choice(chars) for _ in range(length))


def generate_captcha_image(code: str, width: int = 120, height: int = 40) -> BytesIO:
    """生成验证码图片"""
    # 创建图片
    image = Image.new('RGB', (width, height), color=(255, 255, 255))
    draw = ImageDraw.Draw(image)
    
    # 尝试加载字体，如果失败则使用默认字体
    try:
        # 尝试使用系统字体
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 24)
    except:
        try:
            font = ImageFont.truetype("arial.ttf", 24)
        except:
            font = ImageFont.load_default()
    
    # 绘制干扰线
    for _ in range(3):
        x1 = random.randint(0, width)
        y1 = random.randint(0, height)
        x2 = random.randint(0, width)
        y2 = random.randint(0, height)
        draw.line([(x1, y1), (x2, y2)], fill=(random.randint(100, 200), random.randint(100, 200), random.randint(100, 200)), width=1)
    
    # 绘制干扰点
    for _ in range(50):
        x = random.randint(0, width)
        y = random.randint(0, height)
        draw.point((x, y), fill=(random.randint(100, 200), random.randint(100, 200), random.randint(100, 200)))
    
    # 绘制验证码文字
    char_width = width // len(code)
    for i, char in enumerate(code):
        # 随机颜色（深色）
        color = (random.randint(0, 100), random.randint(0, 100), random.randint(0, 100))
        # 随机位置
        x = i * char_width + random.randint(5, 15)
        y = random.randint(5, 10)
        # 随机旋转角度
        angle = random.randint(-15, 15)
        
        # 创建文字图片
        char_img = Image.new('RGBA', (30, 30), (255, 255, 255, 0))
        char_draw = ImageDraw.Draw(char_img)
        char_draw.text((5, 5), char, fill=color, font=font)
        
        # 旋转文字
        if angle != 0:
            char_img = char_img.rotate(angle, expand=False)
        
        # 粘贴到主图片
        image.paste(char_img, (x, y), char_img)
    
    # 保存到BytesIO
    buffer = BytesIO()
    image.save(buffer, format='PNG')
    buffer.seek(0)
    return buffer


def create_captcha() -> Tuple[str, BytesIO]:
    """创建验证码，返回验证码ID和图片"""
    # 生成验证码字符串
    code = generate_captcha_code()
    
    # 生成唯一ID
    captcha_id = str(uuid.uuid4())
    
    # 生成图片
    image = generate_captcha_image(code)
    
    # 存储验证码（转换为小写以便验证时不区分大小写）
    captcha_store[captcha_id] = {
        'code': code.upper(),  # 存储为大写
        'created_at': time.time()
    }
    
    # 清理过期验证码
    _clean_expired_captchas()
    
    return captcha_id, image


def verify_captcha(captcha_id: str, user_input: str) -> bool:
    """验证验证码"""
    if not captcha_id or not user_input:
        return False
    
    # 获取存储的验证码
    stored = captcha_store.get(captcha_id)
    if not stored:
        return False
    
    # 检查是否过期
    if time.time() - stored['created_at'] > CAPTCHA_EXPIRE_TIME:
        # 删除过期验证码
        captcha_store.pop(captcha_id, None)
        return False
    
    # 验证（不区分大小写）
    is_valid = stored['code'].upper() == user_input.upper()
    
    # 验证后删除验证码（一次性使用）
    if captcha_id in captcha_store:
        captcha_store.pop(captcha_id, None)
    
    return is_valid


def _clean_expired_captchas():
    """清理过期的验证码"""
    current_time = time.time()
    expired_ids = [
        captcha_id for captcha_id, data in captcha_store.items()
        if current_time - data['created_at'] > CAPTCHA_EXPIRE_TIME
    ]
    for captcha_id in expired_ids:
        captcha_store.pop(captcha_id, None)






