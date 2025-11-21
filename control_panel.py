# B2_控制面板状态机：覆盖密码输入、验证、锁定、功能选择逻辑
class ControlPanelStateMachine:
    def __init__(self, correct_password="1234"):
        # 状态定义（与状态图一致）
        self.states = {
            "INIT": "初始状态",
            "WAIT_INPUT": "等待输入",
            "VERIFYING": "验证密码",
            "FUNCTION": "功能选择",
            "LOCKED": "锁定状态"
        }
        self.current_state = "INIT"  # 初始状态

        # 上下文数据
        self.input_buffer = ""  # 密码输入缓冲区（最大4位）
        self.attempts = 0  # 错误次数（0-2）
        self.correct_pwd = correct_password  # 正确密码
        self.lock_timer = 0  # 锁定计时器（秒）

    def handle_event(self, event, **kwargs):
        new_state = self.current_state
        action = "无操作"

        # 初始状态逻辑
        if self.current_state == "INIT":
            if event == "SYSTEM_START":
                new_state = "WAIT_INPUT"
                action = "启动完成，等待密码输入"

        # 等待输入状态逻辑
        elif self.current_state == "WAIT_INPUT":
            if event == "KEY_PRESS":
                char = kwargs.get("char", "")
                self.input_buffer += char
                if len(self.input_buffer) == 4:  # 输入4位后进入验证
                    new_state = "VERIFYING"
                    action = f"输入完成（{self.input_buffer}），进入验证"
                else:
                    action = f"输入字符'{char}'，当前输入：{self.input_buffer}"

        # 验证状态逻辑
        elif self.current_state == "VERIFYING":
            if event == "VERIFY_DONE":
                if self.input_buffer == self.correct_pwd:
                    new_state = "FUNCTION"
                    action = "密码正确，进入功能选择"
                    self.input_buffer = ""  # 清空输入
                    self.attempts = 0  # 重置错误次数
                else:
                    self.attempts += 1
                    if self.attempts < 3:  # 错误1-2次
                        new_state = "WAIT_INPUT"
                        action = f"密码错误（第{self.attempts}次），重新输入"
                        self.input_buffer = ""
                    else:  # 错误3次锁定
                        new_state = "LOCKED"
                        self.lock_timer = 120  # 锁定120秒
                        action = "连续3次错误，锁定120秒"
                        self.input_buffer = ""
                        self.attempts = 0

        # 功能选择状态逻辑
        elif self.current_state == "FUNCTION":
            if event == "OP_DONE":
                new_state = "WAIT_INPUT"
                action = "功能操作完成，返回输入状态"

        # 锁定状态逻辑
        elif self.current_state == "LOCKED":
            if event == "TIMER_TICK":
                self.lock_timer -= 1
                if self.lock_timer <= 0:
                    new_state = "WAIT_INPUT"
                    action = "锁定时间结束，解锁"
                else:
                    action = f"锁定中，剩余{self.lock_timer}秒"

        # 打印状态变化日志
        print(
            f"[当前状态]{self.states[self.current_state]} → [事件]{event} → [动作]{action} → [新状态]{self.states[new_state]}")
        self.current_state = new_state


# 测试B2
if __name__ == "__main__":
    panel = ControlPanelStateMachine()
    panel.handle_event("SYSTEM_START")  # 初始→等待输入
    panel.handle_event("KEY_PRESS", char="1")  # 输入1
    panel.handle_event("KEY_PRESS", char="2")  # 输入2
    panel.handle_event("KEY_PRESS", char="3")  # 输入3
    panel.handle_event("KEY_PRESS", char="5")  # 输入5（凑齐4位）
    panel.handle_event("VERIFY_DONE")  # 验证错误（第1次）
    panel.handle_event("KEY_PRESS", char="1")
    panel.handle_event("KEY_PRESS", char="2")
    panel.handle_event("KEY_PRESS", char="3")
    panel.handle_event("KEY_PRESS", char="5")
    panel.handle_event("VERIFY_DONE")  # 验证错误（第2次）
    panel.handle_event("KEY_PRESS", char="1")
    panel.handle_event("KEY_PRESS", char="2")
    panel.handle_event("KEY_PRESS", char="3")
    panel.handle_event("KEY_PRESS", char="5")
    panel.handle_event("VERIFY_DONE")  # 验证错误（第3次→锁定）
    panel.handle_event("TIMER_TICK")  # 锁定计时
    panel.handle_event("TIMER_TICK")  # 锁定计时（直到解锁）
    panel.handle_event("KEY_PRESS", char="1")
    panel.handle_event("KEY_PRESS", char="2")
    panel.handle_event("KEY_PRESS", char="3")
    panel.handle_event("KEY_PRESS", char="4")
    panel.handle_event("VERIFY_DONE")  # 验证正确→功能选择
    panel.handle_event("OP_DONE")  # 功能完成→等待输入