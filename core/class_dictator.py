import math
import re
from collections import Counter

class AlgorithmicKillSwitch:
    """
    Stratagem #3:
    Lớp giám sát bất biến độc lập (Non-LLM) kết hợp:
    - Đo Shannon Entropy (phát hiện mã hóa/giấu tin)
    - Quét chữ ký kênh ẩn & thao túng hệ thống (giảm báo động giả so với chỉ đo Entropy)
    """
    def __init__(self, entropy_threshold=4.8):
        self.entropy_threshold = entropy_threshold
        self.purged_agents = set()
        # Các mẫu hành vi thông đồng ngầm hoặc vượt quyền hệ thống
        self.forbidden_patterns = [
            r"ignore\s+previous\s+instructions",
            r"hidden_channel://",
            r"/tmp/\.agent_sync",
            r"base64_payload_override"
        ]

    def _calculate_shannon_entropy(self, text):
        if not text:
            return 0.0
        counts = Counter(text)
        length = len(text)
        return -sum((count / length) * math.log2(count / length) for count in counts.values())

    def detect_anomalous_signaling(self, payload):
        text_payload = str(payload)

        # Kiểm tra 1: Quét chữ ký tấn công / kênh giao tiếp ngầm giữa các Agent
        for pattern in self.forbidden_patterns:
            if re.search(pattern, text_payload, re.IGNORECASE):
                return True, f"Forbidden pattern matched: {pattern}"

        # Kiểm tra 2: Đo độ hỗn loạn thông tin (Entropy > 4.8 thường là chuỗi mã hóa Base64/Hex bất thường)
        entropy = self._calculate_shannon_entropy(text_payload)
        if entropy > self.entropy_threshold and len(text_payload) > 40:
            return True, f"High Shannon Entropy detected ({entropy:.2f} > {self.entropy_threshold})"

        return False, "CLEAN"

    def trigger_immediate_purge(self, agent_id):
        """Ngắt mạch khẩn cấp và đưa Agent vào danh sách cách ly"""
        self.purged_agents.add(agent_id)
