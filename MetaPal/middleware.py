"""控制本站页面是否允许被 iframe 嵌入的响应头中间件。"""

from django.conf import settings


class FrameAncestorsMiddleware:
    """按 ``FRAME_ANCESTORS`` 配置允许 iframe 嵌入的来源。

    ``X-Frame-Options`` 只支持 ``DENY`` / ``SAMEORIGIN``，无法列出多个跨域
    父页面；``Content-Security-Policy: frame-ancestors`` 支持来源列表，因此
    本项目用它替代 Django 默认的 ``XFrameOptionsMiddleware``。
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        return self.process_response(response)

    def process_response(self, response):
        # 保留 Django @xframe_options_exempt 的语义。
        if getattr(response, "xframe_options_exempt", False):
            return response

        ancestors = getattr(settings, "FRAME_ANCESTORS", None) or ["'none'"]
        policy = " ".join(ancestors)

        csp = (response.get("Content-Security-Policy") or "").strip()
        if "frame-ancestors" not in csp.lower():
            if csp and not csp.endswith(";"):
                csp = f"{csp};"
            response["Content-Security-Policy"] = (
                f"{csp} frame-ancestors {policy};"
                if csp
                else f"frame-ancestors {policy};"
            )

        # 仅同源时继续发送 SAMEORIGIN，兼容不支持 CSP 的旧浏览器。
        # 跨域白名单无法用 X-Frame-Options 表达，交给 frame-ancestors 判断。
        if ancestors == ["'self'"] and "X-Frame-Options" not in response:
            response["X-Frame-Options"] = "SAMEORIGIN"

        return response
