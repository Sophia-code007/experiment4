# B1_恒温水箱状态机：覆盖启动、待机、加热、休眠、故障及恢复逻辑
class WaterTankStateMachine:
    def __init__(self):
        # 状态定义（与状态图一致）
        self.states = {
            "INIT": "初始状态",
            "STANDBY": "待机状态",
            "HEATING": "加热状态",
            "SLEEPING": "休眠状态",
            "BROKEN": "故障状态"
        }
        self.current_state = "INIT"  # 初始状态

        # 上下文数据
        self.temp = 25  # 当前温度（℃）
        self.has_water = True  # 是否有水
        self.alarm_active = False  # 故障警报状态

    def handle_event(self, event, **kwargs):
        new_state = self.current_state
        action = "无操作"

        # 初始状态逻辑
        if self.current_state == "INIT":
            if event == "SYSTEM_START":
                new_state = "STANDBY"
                action = "初始化监测模块，进入待机"

        # 待机状态逻辑
        elif self.current_state == "STANDBY":
            if event == "TEMP_CHANGE":
                self.temp = kwargs.get("new_temp", self.temp)
                if self.temp < 20 and self.has_water:
                    new_state = "HEATING"
                    action = f"水温{self.temp}℃<20℃，启动加热"
                elif self.temp >= 100:
                    action = f"水温{self.temp}℃≥100℃，停止加热"
            elif event == "TIME_23":
                new_state = "SLEEPING"
                action = "23:00，关闭电源进入休眠"
            elif event == "DETECT_BROKEN":
                new_state = "BROKEN"
                self.alarm_active = True
                action = "检测到故障，触发警报"

        # 加热状态逻辑
        elif self.current_state == "HEATING":
            if event == "TEMP_CHANGE":
                self.temp = kwargs.get("new_temp", self.temp)
                if self.temp >= 100:
                    new_state = "STANDBY"
                    action = f"水温{self.temp}℃≥100℃，停止加热"
            elif event == "TIME_23":
                new_state = "SLEEPING"
                action = "23:00，强制关闭加热进入休眠"
            elif event == "DETECT_BROKEN":
                new_state = "BROKEN"
                self.alarm_active = True
                action = "检测到故障，立即断电并报警"

        # 休眠状态逻辑
        elif self.current_state == "SLEEPING":
            if event == "TIME_07":
                new_state = "STANDBY"
                action = "07:00，唤醒进入待机"

        # 故障状态逻辑
        elif self.current_state == "BROKEN":
            if event == "REPAIR_DONE":
                new_state = "STANDBY"
                self.alarm_active = False
                action = "维修完成，重置故障状态"

        # 打印状态变化日志
        print(
            f"[当前状态]{self.states[self.current_state]} → [事件]{event} → [动作]{action} → [新状态]{self.states[new_state]}")
        self.current_state = new_state


# 测试B1
if __name__ == "__main__":
    tank = WaterTankStateMachine()
    tank.handle_event("SYSTEM_START")  # 启动→待机
    tank.handle_event("TEMP_CHANGE", new_temp=15)  # 待机→加热
    tank.handle_event("TEMP_CHANGE", new_temp=100)  # 加热→待机
    tank.handle_event("TIME_23")  # 待机→休眠
    tank.handle_event("TIME_07")  # 休眠→待机
    tank.handle_event("DETECT_BROKEN")  # 待机→故障
    tank.handle_event("REPAIR_DONE")  # 故障→待机