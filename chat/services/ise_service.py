"""
讯飞ISE语音评测服务
提供认证token生成和XML结果解析功能
"""
import os
import base64
import hmac
import hashlib
import json
import xml.etree.ElementTree as ET
from datetime import datetime
from urllib.parse import urlencode, urlparse
import logging
from django.conf import settings

logger = logging.getLogger(__name__)


class IseService:
    """讯飞ISE语音评测服务类"""

    def __init__(self):
        self.app_id = settings.XUNFEI_ISE_APP_ID
        self.api_key = settings.XUNFEI_ISE_API_KEY
        self.api_secret = settings.XUNFEI_ISE_API_SECRET
        self.ws_url = settings.XUNFEI_ISE_WS_URL

    def generate_auth_token(self, text=""):
        """
        生成讯飞ISE WebSocket认证token
        
        Args:
            text: 评测文本（可选，用于生成评测参数）
        
        Returns:
            dict: {
                'app_id': str,
                'ws_url': str,
                'auth_url': str,  # 带认证参数的完整WebSocket URL
                'params': dict     # 评测参数（用于前端）
            }
        """
        if not self.app_id or not self.api_key or not self.api_secret:
            logger.warning("讯飞ISE配置不完整，无法生成认证token")
            return None

        try:
            # 生成WebSocket认证URL
            # 讯飞ISE使用HMAC-SHA256签名
            host = urlparse(self.ws_url).netloc
            path = urlparse(self.ws_url).path

            # 生成签名
            now = datetime.utcnow().strftime('%a, %d %b %Y %H:%M:%S GMT')
            signature_origin = f"host: {host}\ndate: {now}\nGET {path} HTTP/1.1"
            
            signature_sha = hmac.new(
                self.api_secret.encode('utf-8'),
                signature_origin.encode('utf-8'),
                digestmod=hashlib.sha256
            ).digest()
            signature = base64.b64encode(signature_sha).decode('utf-8')

            authorization_origin = f'api_key="{self.api_key}", algorithm="hmac-sha256", headers="host date request-line", signature="{signature}"'
            authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode('utf-8')

            # 构建认证参数
            auth_params = {
                'authorization': authorization,
                'date': now,
                'host': host
            }
            auth_url_params = urlencode(auth_params)
            auth_url = f"{self.ws_url}?{auth_url_params}"

            # 生成评测参数
            params = {
                'common': {
                    'app_id': self.app_id
                },
                'business': {
                    'aue': 'raw',  # 音频格式：raw(PCM)
                    'language': 'zh_cn',
                    'domain': 'ise',
                    'accent': 'mandarin',
                    'vtype': 1,
                    'dwa': 'wpgs',  # 评测结果格式：wpgs(详细结果)
                    'group': 'pupil',  # 学生评测
                    'ent': 'cn_vip',  # 中文VIP引擎
                    'category': 'read_sentence',  # 句子评测
                },
                'data': {
                    'status': 0,  # 0: 参数上传阶段
                    'text': text if text else '',  # 评测文本（带BOM标记）
                }
            }

            return {
                'app_id': self.app_id,
                'ws_url': self.ws_url,
                'auth_url': auth_url,
                'params': params
            }
        except Exception as e:
            logger.error(f"生成ISE认证token失败: {e}")
            return None

    def parse_ise_xml_result(self, xml_string):
        """
        解析ISE返回的XML评测结果
        
        Args:
            xml_string: ISE返回的XML字符串
        
        Returns:
            dict: {
                'total_score': float,
                'accuracy_score': float,
                'fluency_score': float,
                'integrity_score': float,
                'emotion_score': float,
                'phone_score': float,
                'tone_score': float,
                'time_len': int,
                'is_rejected': bool,
                'raw_xml': str
            } 或 None
        """
        if not xml_string:
            return None

        try:
            # 清理XML字符串（移除BOM等）
            xml_string = xml_string.strip()
            if xml_string.startswith('\ufeff'):
                xml_string = xml_string[1:]

            root = ET.fromstring(xml_string)
            read_sentence = root.find(".//rec_paper/read_sentence")
            if read_sentence is None or read_sentence.get("total_score") is None:
                read_sentence = next(
                    (
                        node
                        for node in root.findall(".//read_sentence")
                        if node.get("total_score") is not None
                    ),
                    None,
                )
            
            if read_sentence is None:
                logger.warning("ISE XML结果中未找到read_sentence节点")
                return None
            
            # 提取评分字段
            def safe_float(value, default=0.0):
                try:
                    return float(value) if value else default
                except (ValueError, TypeError):
                    return default

            def safe_int(value, default=0):
                try:
                    return int(value) if value else default
                except (ValueError, TypeError):
                    return default

            def safe_bool(value, default=False):
                if isinstance(value, bool):
                    return value
                if isinstance(value, str):
                    return value.lower() == 'true'
                return default

            result = {
                'total_score': safe_float(read_sentence.get('total_score')),
                'accuracy_score': safe_float(read_sentence.get('accuracy_score')),
                'fluency_score': safe_float(read_sentence.get('fluency_score')),
                'integrity_score': safe_float(read_sentence.get('integrity_score')),
                'emotion_score': safe_float(read_sentence.get('emotion_score')),
                'phone_score': safe_float(read_sentence.get('phone_score')),
                'tone_score': safe_float(read_sentence.get('tone_score')),
                'time_len': safe_int(read_sentence.get('time_len')),
                'is_rejected': safe_bool(read_sentence.get('is_rejected')),
                'raw_xml': xml_string,  # 保存原始XML
            }

            logger.info(f"成功解析ISE评测结果: total_score={result['total_score']}")
            return result

        except ET.ParseError as e:
            logger.error(f"解析ISE XML结果失败（XML格式错误）: {e}")
            return None
        except Exception as e:
            logger.error(f"解析ISE XML结果失败: {e}")
            return None

    def parse_ise_status_message(self, message):
        """
        解析ISE状态消息
        
        Args:
            message: ISE返回的状态消息，格式如 {'data': None, 'status': 1}
        
        Returns:
            dict: {
                'status': int,  # 0: 参数阶段, 1: 上传中, 2: 完成
                'data': str or None  # 评测结果数据（如果有）
            }
        """
        if isinstance(message, dict):
            return {
                'status': message.get('status', 0),
                'data': message.get('data')
            }
        return None
