"""
run_test(execution_id, case_id) -> "Pass" | "Fail" | "Timeout"
 
collect_logs(execution_id) -> list[str]
# 返回日志文件路径
 
analyze_root_cause(log_refs) -> {
    "root_cause": str,
    "evidence": list[str],
}
execution_id 标识一次测试执行。
"""
from typing import TypedDict
from langgraph.graph import StateGraph, END


# ========== 1. 状态定义 ==========
class S(TypedDict):
    case: str
    log: str | None
    reason: str | None
    confidence: float | None
    retry: int


# ========== 2. 节点函数实现 ==========
def run_case(state: S) -> S:
    """执行测试用例，只打印信息，不生成日志，日志交给collect_log"""
    print(f"\n【run_case】执行测试用例: {state['case']}")
    # 这里不修改log，log由collect_log负责获取
    return state


def collect_log(state: S) -> S:
    """收集日志节点，重试次数+1
    模拟：当retry<2时，故意返回log=None；retry>=2拿到日志
    你可以修改这个模拟逻辑来测试不同分支
    """
    print(f"【collect_log】开始收集日志，当前重试次数={state['retry']}")
    # 每次进入收集日志，重试计数+1
    state["retry"] += 1

    # =====模拟逻辑，你可以改这里测试不同场景=====
    # 场景A：前2次拿不到日志，第3次成功拿到日志
    if state["retry"] < 2:
        state["log"] = None
        print("【collect_log】日志采集失败，log=None")
    else:
        state["log"] = "ERROR: service timeout, root cause: db slow query"
        print("【collect_log】日志采集成功！")
    # ===========================================
    return state


def analyze_root_cause(state: S) -> S:
    """根因分析节点：只有log不为None的时候，才填充reason/confidence"""
    print("【analyze】开始根因分析")
    log = state.get("log")
    if log is not None:
        state["reason"] = "数据库慢查询导致服务超时"
        state["confidence"] = 0.92
        print(f"【analyze】分析完成，根因：{state['reason']}，置信度{state['confidence']}")
    else:
        print("【analyze】缺少日志，无法分析")
    return state


# ========== 3. 路由函数（条件边） ==========
def after_analyze(state: S) -> str:
    if not state.get("log"):        # 没拿到日志 → 回去取
        return "retry_log"
    if state.get("retry", 0) >= 2:  # 命中回退上限 → 出残缺报告、转人工
        return "emit_partial"
    return "emit"                   # 分析成功 → 出报告


# ========== 4. 构建状态图 ==========
def build_graph():
    g = StateGraph(S)
    # 添加节点
    g.add_node("run_case", run_case)
    g.add_node("collect_log", collect_log)
    g.add_node("analyze", analyze_root_cause)

    # 入口节点
    g.set_entry_point("run_case")

    # 普通边
    g.add_edge("run_case", "collect_log")
    g.add_edge("collect_log", "analyze")

    # 条件分支边
    g.add_conditional_edges(
        "analyze",
        after_analyze,
        {
            "retry_log": "collect_log",
            "emit": END,
            "emit_partial": END,
        }
    )
    return g.compile()


# ========== 5. 运行测试 ==========
if __name__ == "__main__":
    graph = build_graph()

    # 初始状态：retry=0，log=None，reason/confidence=None
    init_state: S = {
        "case": "test_case_001",
        "log": None,
        "reason": None,
        "confidence": None,
        "retry": 0
    }

    # 执行图
    result = graph.invoke(init_state)
    print("\n===== 最终输出状态 =====")
    print(result)

    # 分支判断输出报告
    if result["log"] is not None:
        print("\n✅ 完整报告输出")
    else:
        print("\n⚠️ 达到重试上限，输出残缺报告，转人工")
