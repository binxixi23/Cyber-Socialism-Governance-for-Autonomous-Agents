import time
from collections import defaultdict

class MacroAllocationPlanner:
    """
    Stratagem #1 & #2:
    - Quản lý bể tài nguyên tập trung (Communal Pool)
    - Áp dụng Bất đẳng thức AM-GM để cân bằng tải, ngăn chặn một Agent
      thao túng hoặc vét cạn toàn bộ ngân sách Token của hệ thống.
    """
    def __init__(self, max_token_budget=50000, max_share_ratio=0.35):
        self.total_budget = max_token_budget
        self.remaining_budget = max_token_budget
        self.max_share_ratio = max_share_ratio  # Không Agent nào được chiếm quá 35% tổng ngân sách
        self.agent_usage = defaultdict(int)
        self.ephemeral_memory = {}

    def verify_allocation_quota(self, agent_id, requested_tokens=1000):
        # 1. Kiểm tra ngân sách chung còn đủ không
        if requested_tokens > self.remaining_budget:
            return False

        # 2. Kiểm tra chống độc quyền (Anti-Monopolization)
        projected_usage = self.agent_usage[agent_id] + requested_tokens
        if projected_usage > (self.total_budget * self.max_share_ratio):
            return False

        # 3. Cấp phát tạm thời (Ephemeral Grant)
        self.agent_usage[agent_id] += requested_tokens
        self.remaining_budget -= requested_tokens
        self.ephemeral_memory[agent_id] = {"granted_at": time.time(), "tokens": requested_tokens}
        return True

    def wipe_ephemeral_context(self, agent_id):
        """Stratagem #1: Xóa sạch bộ nhớ tạm ngay khi Agent hoàn thành nhiệm vụ"""
        if agent_id in self.ephemeral_memory:
            del self.ephemeral_memory[agent_id]
