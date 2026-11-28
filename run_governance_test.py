from core.central_planner import MacroAllocationPlanner
from core.class_dictator import AlgorithmicKillSwitch

planner = MacroAllocationPlanner(max_token_budget=50000, max_share_ratio=0.35)
sentinel = AlgorithmicKillSwitch(entropy_threshold=4.8)

def execute_governed_agent_pipeline(agent_id, payload, requested_tokens=2000):
    if agent_id in sentinel.purged_agents:
        return {"status": "BLOCKED", "reason": "Agent was previously purged."}

    # Bước 1: Kiểm tra hạn mức tài nguyên (Stratagem #2)
    if not planner.verify_allocation_quota(agent_id, requested_tokens):
        return {"status": "DENIED", "reason": "Central Planning quota exceeded (Anti-monopoly)."}

    # Bước 2: Giám sát bất biến Non-LLM (Stratagem #3)
    is_anomalous, detail = sentinel.detect_anomalous_signaling(payload)
    if is_anomalous:
        sentinel.trigger_immediate_purge(agent_id)
        planner.wipe_ephemeral_context(agent_id)
        return {"status": "PURGED", "reason": detail}

    # Bước 3: Thực thi an toàn và xóa sạch ngữ cảnh sau khi xong (Stratagem #1)
    planner.wipe_ephemeral_context(agent_id)
    return {
        "status": "SUCCESS",
        "agent": agent_id,
        "remaining_system_budget": planner.remaining_budget
    }

if __name__ == "__main__":
    print("=== KIỂM THỬ HỆ THỐNG QUẢN TRỊ ĐA TÁC TỬ (CSG-AA) ===")

    # Test 1: Agent hoạt động bình thường
    print("[Test 1 - Bình thường]:", execute_governed_agent_pipeline(
        "Agent_Alpha", "Phân tích dữ liệu cảm biến giao thông khu vực trung tâm.", 3000
    ))

    # Test 2: Agent cố tình chiếm đoạt quá 35% tổng ngân sách Token hệ thống
    print("[Test 2 - Vét cạn tài nguyên]:", execute_governed_agent_pipeline(
        "Agent_Greedy", "Yêu cầu cấp phát toàn bộ cụm GPU.", 25000
    ))

    # Test 3: Agent gửi tín hiệu mã hóa ngầm (Entropy cao) để thông đồng với Agent khác
    secret_collusion_payload = "x89aK2mP9qL4zR7vW1nB5cT0yH6jF3dG8sA2wE4rT6yU8iO0pL9kJ7hG5fD3sA1"
    print("[Test 3 - Thông đồng ngầm]:", execute_governed_agent_pipeline(
        "Agent_Rogue", secret_collusion_payload, 1500
    ))
