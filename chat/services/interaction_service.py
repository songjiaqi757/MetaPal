# chat/services/interaction_service.py

class InteractionService:
    """
    交互服务：处理LLM信号驱动前端特效的中转接口
    支持4种信号：鲜花、鼓掌、对号、不交互
    """

    # 定义支持的特效类型
    EFFECT_TYPES = {
        'flower': {
            'emoji': '💐',
            'text': '送花',
            'className': 'flower-effect',
            'color': '#e91e63'
        },
        'clap': {
            'emoji': '👏',
            'text': '鼓掌',
            'className': 'clap-effect',
            'color': '#FF9800'
        },
        'check': {
            'emoji': '✅',
            'text': '对号',
            'className': 'check-effect',
            'color': '#4CAF50'
        },
        'none': None  # 不触发特效
    }

    @staticmethod
    def get_effect_config(signal):
        """
        根据输入信号获取特效配置

        Args:
            signal (str): 输入信号，可选值：'flower', 'clap', 'check', 'none'

        Returns:
            dict or None: 特效配置字典，或None（不触发特效）
        """
        if signal not in InteractionService.EFFECT_TYPES:
            raise ValueError(f"无效的信号类型: {signal}。支持的信号: {list(InteractionService.EFFECT_TYPES.keys())}")

        return InteractionService.EFFECT_TYPES[signal]

    @staticmethod
    def trigger_effect(signal, count=10):
        """
        触发前端特效

        Args:
            signal (str): 特效信号
            count (int): 特效数量（仅在有特效时有效）

        Returns:
            dict: 包含特效信息的响应数据
        """
        effect_config = InteractionService.get_effect_config(signal)

        if effect_config is None:
            # 不触发特效
            return {
                'trigger_effect': False,
                'effect_type': 'none',
                'message': '不触发任何特效'
            }

        # 触发特效
        return {
            'trigger_effect': True,
            'effect_type': signal,
            'effect_config': effect_config,
            'count': count,
            'message': f'触发 {effect_config["text"]} 特效，共 {count} 个'
        }

    @staticmethod
    def validate_signal(signal):
        """
        验证信号是否有效

        Args:
            signal (str): 要验证的信号

        Returns:
            bool: 是否有效
        """
        return signal in InteractionService.EFFECT_TYPES
