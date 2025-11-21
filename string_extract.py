# B3_字符串提取状态机：覆盖文本扫描、匹配、处理、完成逻辑
class StringExtractStateMachine:
    def __init__(self, target_str="target"):
        # 状态定义（与状态图一致）
        self.states = {
            "INIT": "初始状态",
            "SEARCHING": "搜索字符串",
            "IN_STRING": "处理字符串",
            "FINISH": "完成状态"
        }
        self.current_state = "INIT"  # 初始状态

        # 上下文数据
        self.target = target_str  # 目标字符串
        self.text = ""  # 待扫描文本
        self.results = []  # 提取结果
        self.current_pos = 0  # 当前扫描位置

    def handle_event(self, event, **kwargs):
        new_state = self.current_state
        action = "无操作"

        # 初始状态逻辑
        if self.current_state == "INIT":
            if event == "START_EXTRACT":
                self.text = kwargs.get("text", "")  # 传入待扫描文本
                new_state = "SEARCHING"
                action = f"开始提取，待扫描文本：{self.text[:20]}..."  # 显示前20字符

        # 搜索状态逻辑
        elif self.current_state == "SEARCHING":
            if event == "SCAN_NEXT":
                if self.current_pos >= len(self.text):  # 扫描完毕未找到
                    new_state = "FINISH"
                    action = "扫描完成，未找到目标字符串"
                else:
                    # 检查当前位置是否匹配目标字符串
                    end_pos = self.current_pos + len(self.target)
                    if end_pos <= len(self.text) and self.text[self.current_pos:end_pos] == self.target:
                        new_state = "IN_STRING"
                        action = f"在位置{self.current_pos}找到目标字符串"
                    else:
                        self.current_pos += 1  # 移动到下一个字符
                        action = f"扫描位置{self.current_pos}，未匹配"

        # 处理字符串状态逻辑
        elif self.current_state == "IN_STRING":
            if event == "PROCESS":
                # 提取并处理（这里简单去空格）
                start = self.current_pos
                end = start + len(self.target)
                extracted = self.text[start:end].strip()
                self.results.append((start, end, extracted))  # 记录结果
                self.current_pos = end  # 移动到下一个位置
                new_state = "SEARCHING"
                action = f"处理完成：{extracted}，继续搜索"
            elif event == "FINISH_PROCESS":
                new_state = "FINISH"
                action = f"所有匹配处理完成，共找到{len(self.results)}个结果"

        # 打印状态变化日志
        print(
            f"[当前状态]{self.states[self.current_state]} → [事件]{event} → [动作]{action} → [新状态]{self.states[new_state]}")
        self.current_state = new_state


# 测试B3
if __name__ == "__main__":
    extractor = StringExtractStateMachine(target_str="test")
    # 待扫描文本：包含多个"test"
    test_text = "this is a test. another Test? no, test here again."
    extractor.handle_event("START_EXTRACT", text=test_text)  # 初始→搜索
    # 循环扫描直到完成
    while extractor.current_state != "FINISH":
        extractor.handle_event("SCAN_NEXT")
        if extractor.current_state == "IN_STRING":
            extractor.handle_event("PROCESS")  # 处理找到的字符串
    extractor.handle_event("FINISH_PROCESS")  # 最终完成